/***************************************************************************//**
 * @file led_control.c
 * @brief Thread-safe shared PWM LED0 controller for AI and BLE modules.
 ******************************************************************************/
#include "led_control.h"

#include "os.h"
#include "sl_assert.h"
#include "sl_pwm.h"
#include "sl_pwm_instances.h"

#include <stddef.h>

#define LED_MAX_BRIGHTNESS_PERCENT 100u

static OS_MUTEX led_mutex;
static bool led_initialized = false;
static bool led_state_on = false;
static uint8_t led_brightness_percent = LED_MAX_BRIGHTNESS_PERCENT;
static led_change_callback_t led_change_cb = NULL;

static void apply_pwm_locked(void)
{
  uint8_t duty = led_state_on ? led_brightness_percent : 0u;
  sl_pwm_set_duty_cycle(&sl_pwm_led0, duty);
}

static void lock_led(void)
{
  RTOS_ERR err;
  OSMutexPend(&led_mutex, 0u, OS_OPT_PEND_BLOCKING, DEF_NULL, &err);
  EFM_ASSERT(RTOS_ERR_CODE_GET(err) == RTOS_ERR_NONE);
}

static void unlock_led(void)
{
  RTOS_ERR err;
  OSMutexPost(&led_mutex, OS_OPT_POST_NONE, &err);
  EFM_ASSERT(RTOS_ERR_CODE_GET(err) == RTOS_ERR_NONE);
}

void led_init(void)
{
  RTOS_ERR err;

  if (led_initialized) {
    return;
  }

  OSMutexCreate(&led_mutex, (CPU_CHAR *)"LED Mutex", &err);
  EFM_ASSERT(RTOS_ERR_CODE_GET(err) == RTOS_ERR_NONE);

  led_state_on = false;
  led_brightness_percent = LED_MAX_BRIGHTNESS_PERCENT;
  led_initialized = true;

  sl_pwm_start(&sl_pwm_led0);
  sl_pwm_set_duty_cycle(&sl_pwm_led0, 0u);
}

void led_set_state(bool on)
{
  bool changed = false;
  led_change_callback_t cb = NULL;

  EFM_ASSERT(led_initialized);

  lock_led();
  if (led_state_on != on) {
    led_state_on = on;
    apply_pwm_locked();
    changed = true;
    cb = led_change_cb;
  }
  unlock_led();

  if (changed && (cb != NULL)) {
    cb(true, false);
  }
}

void led_set_brightness(uint8_t percent)
{
  bool changed = false;
  led_change_callback_t cb = NULL;

  if (percent > LED_MAX_BRIGHTNESS_PERCENT) {
    percent = LED_MAX_BRIGHTNESS_PERCENT;
  }

  EFM_ASSERT(led_initialized);

  lock_led();
  if (led_brightness_percent != percent) {
    led_brightness_percent = percent;
    if (led_state_on) {
      apply_pwm_locked();
    }
    changed = true;
    cb = led_change_cb;
  }
  unlock_led();

  if (changed && (cb != NULL)) {
    cb(false, true);
  }
}

bool led_get_state(void)
{
  bool current_state;

  EFM_ASSERT(led_initialized);

  lock_led();
  current_state = led_state_on;
  unlock_led();

  return current_state;
}

uint8_t led_get_brightness(void)
{
  uint8_t current_brightness;

  EFM_ASSERT(led_initialized);

  lock_led();
  current_brightness = led_brightness_percent;
  unlock_led();

  return current_brightness;
}

void led_register_change_callback(led_change_callback_t callback)
{
  EFM_ASSERT(led_initialized);

  lock_led();
  led_change_cb = callback;
  unlock_led();
}
