/***************************************************************************//**
 * @file ble_led_service.h
 * @brief BLE GATT LED Control Service, notifications, and non-blocking timer.
 ******************************************************************************/
#ifndef BLE_LED_SERVICE_H
#define BLE_LED_SERVICE_H

#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Timer action codes for the BLE LED Timer characteristic.
 */
typedef enum {
  BLE_LED_TIMER_NONE = 0x00u,
  BLE_LED_TIMER_ON   = 0x01u,
  BLE_LED_TIMER_OFF  = 0x02u
} ble_led_timer_action_t;

/**
 * @brief Register LED change listener so AI/timer updates trigger BLE Notify.
 */
void ble_led_service_init(void);

/**
 * @brief Request an asynchronous BLE notification for LED state changes.
 *
 * Safe to call from any MicriumOS task (for example, the AI task).
 */
void ble_led_notify_state(void);

/**
 * @brief Request an asynchronous BLE notification for LED brightness changes.
 */
void ble_led_notify_brightness(void);

#ifdef __cplusplus
}
#endif

#endif // BLE_LED_SERVICE_H
