/***************************************************************************//**
 * @file ble_led_service.c
 * @brief BLE GATT LED Control Service, notifications, and non-blocking timer.
 ******************************************************************************/
#include "ble_led_service.h"

#include "gatt_db.h"
#include "led_control.h"
#include "sl_bt_api.h"
#include "sl_sleeptimer.h"

#include <stdbool.h>
#include <stddef.h>
#include <stdio.h>

#define BLE_INVALID_CONN_HANDLE          0xFFu
#define BLE_LED_TIMER_MAX_SECONDS        86400u
#define BLE_LED_TIMER_PAYLOAD_LEN        5u
#define BLE_LED_STATE_PAYLOAD_LEN        1u
#define BLE_LED_BRIGHTNESS_PAYLOAD_LEN   1u

#define BLE_EXT_SIG_STATE_NOTIFY         (1u << 0)
#define BLE_EXT_SIG_BRIGHTNESS_NOTIFY    (1u << 1)
#define BLE_EXT_SIG_TIMER_EXPIRED        (1u << 2)

#define ATT_ERR_SUCCESS                  0x00u
#define ATT_ERR_READ_NOT_PERMITTED       0x02u
#define ATT_ERR_WRITE_NOT_PERMITTED      0x03u
#define ATT_ERR_INVALID_OFFSET           0x0Bu
#define ATT_ERR_INVALID_ATTR_VALUE_LEN   0x0Du
#define ATT_ERR_VALUE_NOT_ALLOWED        0x80u

static uint8_t advertising_set_handle = 0xFFu;
static uint8_t active_connection = BLE_INVALID_CONN_HANDLE;
static bool state_notify_enabled = false;
static bool brightness_notify_enabled = false;

static sl_sleeptimer_timer_handle_t led_schedule_timer;
static volatile uint8_t scheduled_timer_action = BLE_LED_TIMER_NONE;

static void on_led_changed_callback(bool state_changed, bool brightness_changed)
{
  uint32_t signals = 0u;

  if (state_changed) {
    signals |= BLE_EXT_SIG_STATE_NOTIFY;
  }
  if (brightness_changed) {
    signals |= BLE_EXT_SIG_BRIGHTNESS_NOTIFY;
  }

  if (signals != 0u) {
    (void)sl_bt_external_signal(signals);
  }
}

static void on_sleep_timer_expired(sl_sleeptimer_timer_handle_t *handle, void *data)
{
  (void)handle;
  (void)data;

  // Defer LED and BLE calls from IRQ context into the BLE event handler task.
  (void)sl_bt_external_signal(BLE_EXT_SIG_TIMER_EXPIRED);
}

static uint32_t get_remaining_timer_seconds(void)
{
  bool is_running = false;
  uint32_t remaining_ticks = 0u;
  uint32_t freq;

  if (scheduled_timer_action == BLE_LED_TIMER_NONE) {
    return 0u;
  }

  if (sl_sleeptimer_is_timer_running(&led_schedule_timer, &is_running) != SL_STATUS_OK || !is_running) {
    return 0u;
  }

  if (sl_sleeptimer_get_timer_time_remaining(&led_schedule_timer, &remaining_ticks) != SL_STATUS_OK) {
    return 0u;
  }

  freq = sl_sleeptimer_get_timer_frequency();
  if (freq == 0u) {
    return 0u;
  }

  return (remaining_ticks + freq - 1u) / freq;
}

static uint8_t configure_led_timer(uint8_t action, uint32_t seconds)
{
  uint32_t freq;
  uint64_t ticks64;
  sl_status_t sc;

  if (action > BLE_LED_TIMER_OFF) {
    return ATT_ERR_VALUE_NOT_ALLOWED;
  }

  (void)sl_sleeptimer_stop_timer(&led_schedule_timer);
  scheduled_timer_action = BLE_LED_TIMER_NONE;

  if (action == BLE_LED_TIMER_NONE) {
    printf("BLE: Timer canceled\r\n");
    return ATT_ERR_SUCCESS;
  }

  if ((seconds == 0u) || (seconds > BLE_LED_TIMER_MAX_SECONDS)) {
    return ATT_ERR_VALUE_NOT_ALLOWED;
  }

  freq = sl_sleeptimer_get_timer_frequency();
  ticks64 = (uint64_t)seconds * (uint64_t)freq;
  if ((freq == 0u) || (ticks64 > 0xFFFFFFFFULL)) {
    return ATT_ERR_VALUE_NOT_ALLOWED;
  }

  scheduled_timer_action = action;
  sc = sl_sleeptimer_start_timer(&led_schedule_timer,
                                 (uint32_t)ticks64,
                                 on_sleep_timer_expired,
                                 NULL,
                                 0u,
                                 0u);
  if (sc != SL_STATUS_OK) {
    scheduled_timer_action = BLE_LED_TIMER_NONE;
    return ATT_ERR_VALUE_NOT_ALLOWED;
  }

  printf("BLE: Timer set -> %s in %lu s\r\n",
         (action == BLE_LED_TIMER_ON) ? "ON" : "OFF",
         (unsigned long)seconds);
  return ATT_ERR_SUCCESS;
}

static void handle_user_read_request(const sl_bt_evt_gatt_server_user_read_request_t *req)
{
  uint16_t sent_len = 0u;

  if (req->offset != 0u) {
    (void)sl_bt_gatt_server_send_user_read_response(req->connection,
                                                    req->characteristic,
                                                    ATT_ERR_INVALID_OFFSET,
                                                    0u,
                                                    NULL,
                                                    &sent_len);
    return;
  }

  if (req->characteristic == gattdb_led_state) {
    uint8_t value = led_get_state() ? 1u : 0u;
    (void)sl_bt_gatt_server_send_user_read_response(req->connection,
                                                    req->characteristic,
                                                    ATT_ERR_SUCCESS,
                                                    BLE_LED_STATE_PAYLOAD_LEN,
                                                    &value,
                                                    &sent_len);
  } else if (req->characteristic == gattdb_led_brightness) {
    uint8_t value = led_get_brightness();
    (void)sl_bt_gatt_server_send_user_read_response(req->connection,
                                                    req->characteristic,
                                                    ATT_ERR_SUCCESS,
                                                    BLE_LED_BRIGHTNESS_PAYLOAD_LEN,
                                                    &value,
                                                    &sent_len);
  } else if (req->characteristic == gattdb_led_timer) {
    uint32_t remaining = get_remaining_timer_seconds();
    uint8_t action = (remaining > 0u) ? scheduled_timer_action : BLE_LED_TIMER_NONE;
    uint8_t payload[BLE_LED_TIMER_PAYLOAD_LEN];

    payload[0] = action;
    payload[1] = (uint8_t)(remaining & 0xFFu);
    payload[2] = (uint8_t)((remaining >> 8) & 0xFFu);
    payload[3] = (uint8_t)((remaining >> 16) & 0xFFu);
    payload[4] = (uint8_t)((remaining >> 24) & 0xFFu);

    (void)sl_bt_gatt_server_send_user_read_response(req->connection,
                                                    req->characteristic,
                                                    ATT_ERR_SUCCESS,
                                                    BLE_LED_TIMER_PAYLOAD_LEN,
                                                    payload,
                                                    &sent_len);
  } else {
    (void)sl_bt_gatt_server_send_user_read_response(req->connection,
                                                    req->characteristic,
                                                    ATT_ERR_READ_NOT_PERMITTED,
                                                    0u,
                                                    NULL,
                                                    &sent_len);
  }
}

static void handle_user_write_request(const sl_bt_evt_gatt_server_user_write_request_t *req)
{
  uint8_t att_err = ATT_ERR_SUCCESS;

  if (req->offset != 0u) {
    att_err = ATT_ERR_INVALID_OFFSET;
  } else if (req->characteristic == gattdb_led_state) {
    if (req->value.len != BLE_LED_STATE_PAYLOAD_LEN) {
      att_err = ATT_ERR_INVALID_ATTR_VALUE_LEN;
    } else if (req->value.data[0] > 1u) {
      att_err = ATT_ERR_VALUE_NOT_ALLOWED;
    } else {
      bool on = (req->value.data[0] != 0u);
      led_set_state(on);
      printf("BLE: LED State -> %s\r\n", on ? "ON" : "OFF");
    }
  } else if (req->characteristic == gattdb_led_brightness) {
    if (req->value.len != BLE_LED_BRIGHTNESS_PAYLOAD_LEN) {
      att_err = ATT_ERR_INVALID_ATTR_VALUE_LEN;
    } else if (req->value.data[0] > 100u) {
      att_err = ATT_ERR_VALUE_NOT_ALLOWED;
    } else {
      uint8_t brightness = req->value.data[0];
      led_set_brightness(brightness);
      printf("BLE: LED Brightness -> %u%%\r\n", (unsigned int)brightness);
    }
  } else if (req->characteristic == gattdb_led_timer) {
    if (req->value.len != BLE_LED_TIMER_PAYLOAD_LEN) {
      att_err = ATT_ERR_INVALID_ATTR_VALUE_LEN;
    } else {
      uint8_t action = req->value.data[0];
      uint32_t seconds = ((uint32_t)req->value.data[1])
                         | ((uint32_t)req->value.data[2] << 8)
                         | ((uint32_t)req->value.data[3] << 16)
                         | ((uint32_t)req->value.data[4] << 24);
      att_err = configure_led_timer(action, seconds);
    }
  } else {
    att_err = ATT_ERR_WRITE_NOT_PERMITTED;
  }

  if (req->att_opcode == sl_bt_gatt_write_request) {
    (void)sl_bt_gatt_server_send_user_write_response(req->connection,
                                                     req->characteristic,
                                                     att_err);
  }
}

static void handle_external_signals(uint32_t signals)
{
  if ((signals & BLE_EXT_SIG_TIMER_EXPIRED) != 0u) {
    bool is_running = false;
    (void)sl_sleeptimer_is_timer_running(&led_schedule_timer, &is_running);
    if (!is_running) {
      uint8_t action = scheduled_timer_action;
      scheduled_timer_action = BLE_LED_TIMER_NONE;

      if (action == BLE_LED_TIMER_ON) {
        printf("BLE: Timer expired -> LED ON\r\n");
        led_set_state(true);
      } else if (action == BLE_LED_TIMER_OFF) {
        printf("BLE: Timer expired -> LED OFF\r\n");
        led_set_state(false);
      }
    }
  }

  if (active_connection == BLE_INVALID_CONN_HANDLE) {
    return;
  }

  if (((signals & BLE_EXT_SIG_STATE_NOTIFY) != 0u) && state_notify_enabled) {
    uint8_t state_val = led_get_state() ? 1u : 0u;
    (void)sl_bt_gatt_server_send_notification(active_connection,
                                               gattdb_led_state,
                                               BLE_LED_STATE_PAYLOAD_LEN,
                                               &state_val);
  }

  if (((signals & BLE_EXT_SIG_BRIGHTNESS_NOTIFY) != 0u) && brightness_notify_enabled) {
    uint8_t brightness_val = led_get_brightness();
    (void)sl_bt_gatt_server_send_notification(active_connection,
                                               gattdb_led_brightness,
                                               BLE_LED_BRIGHTNESS_PAYLOAD_LEN,
                                               &brightness_val);
  }
}

static void start_advertising(void)
{
  sl_status_t sc;

  sc = sl_bt_legacy_advertiser_generate_data(advertising_set_handle,
                                             sl_bt_advertiser_general_discoverable);
  if (sc != SL_STATUS_OK) {
    printf("BLE adv generate_data err: 0x%04lx\r\n", (unsigned long)sc);
    return;
  }

  sc = sl_bt_legacy_advertiser_start(advertising_set_handle,
                                     sl_bt_legacy_advertiser_connectable);
  if (sc != SL_STATUS_OK) {
    printf("BLE adv start err: 0x%04lx\r\n", (unsigned long)sc);
  }
}

void ble_led_service_init(void)
{
  led_register_change_callback(on_led_changed_callback);
}

void ble_led_notify_state(void)
{
  (void)sl_bt_external_signal(BLE_EXT_SIG_STATE_NOTIFY);
}

void ble_led_notify_brightness(void)
{
  (void)sl_bt_external_signal(BLE_EXT_SIG_BRIGHTNESS_NOTIFY);
}

void sl_bt_on_event(sl_bt_msg_t *evt)
{
  sl_status_t sc;

  switch (SL_BT_MSG_ID(evt->header)) {
    case sl_bt_evt_system_boot_id:
      sc = sl_bt_advertiser_create_set(&advertising_set_handle);
      if (sc == SL_STATUS_OK) {
        (void)sl_bt_advertiser_set_timing(advertising_set_handle,
                                          160u,
                                          160u,
                                          0u,
                                          0u);
        start_advertising();
        printf("BLE: Advertising started (EFR32 VoiceLED)\r\n");
      } else {
        printf("BLE advertiser create err: 0x%04lx\r\n", (unsigned long)sc);
      }
      break;

    case sl_bt_evt_connection_opened_id:
      active_connection = evt->data.evt_connection_opened.connection;
      state_notify_enabled = false;
      brightness_notify_enabled = false;
      printf("BLE: Connection opened (handle=%u)\r\n",
             (unsigned int)active_connection);
      break;

    case sl_bt_evt_connection_closed_id:
      printf("BLE: Connection closed (reason=0x%04x)\r\n",
             (unsigned int)evt->data.evt_connection_closed.reason);
      active_connection = BLE_INVALID_CONN_HANDLE;
      state_notify_enabled = false;
      brightness_notify_enabled = false;
      start_advertising();
      break;

    case sl_bt_evt_gatt_server_characteristic_status_id:
    {
      const sl_bt_evt_gatt_server_characteristic_status_t *st =
        &evt->data.evt_gatt_server_characteristic_status;

      if ((st->connection == active_connection)
          && (st->status_flags == sl_bt_gatt_server_client_config)) {
        bool notify_on = ((st->client_config_flags & sl_bt_gatt_server_notification) != 0u);
        if (st->characteristic == gattdb_led_state) {
          state_notify_enabled = notify_on;
        } else if (st->characteristic == gattdb_led_brightness) {
          brightness_notify_enabled = notify_on;
        }
      }
      break;
    }

    case sl_bt_evt_gatt_server_user_read_request_id:
      handle_user_read_request(&evt->data.evt_gatt_server_user_read_request);
      break;

    case sl_bt_evt_gatt_server_user_write_request_id:
      handle_user_write_request(&evt->data.evt_gatt_server_user_write_request);
      break;

    case sl_bt_evt_system_external_signal_id:
      handle_external_signals(evt->data.evt_system_external_signal.extsignals);
      break;

    default:
      break;
  }
}
