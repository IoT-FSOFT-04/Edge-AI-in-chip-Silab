/***************************************************************************//**
 * @file led_control.h
 * @brief Thread-safe shared PWM LED0 controller for AI and BLE modules.
 ******************************************************************************/
#ifndef LED_CONTROL_H
#define LED_CONTROL_H

#include <stdbool.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

/**
 * @brief Callback invoked after LED state or brightness changes.
 *
 * @param state_changed       True if the on/off state changed.
 * @param brightness_changed  True if the brightness percentage changed.
 */
typedef void (*led_change_callback_t)(bool state_changed, bool brightness_changed);

/**
 * @brief Initialize shared LED0 PWM control and its MicriumOS mutex.
 */
void led_init(void);

/**
 * @brief Turn LED0 on or off using the stored brightness level.
 *
 * @param on  True to turn LED0 on, false to turn LED0 off.
 */
void led_set_state(bool on);

/**
 * @brief Set LED0 brightness percentage (clamped to 0..100).
 *
 * Updates hardware PWM immediately when LED0 is currently on.
 *
 * @param percent  Brightness percentage from 0 to 100.
 */
void led_set_brightness(uint8_t percent);

/**
 * @brief Get the current logical on/off state of LED0.
 *
 * @return True if LED0 is on, false otherwise.
 */
bool led_get_state(void);

/**
 * @brief Get the configured LED0 brightness percentage (0..100).
 *
 * @return Current brightness percentage.
 */
uint8_t led_get_brightness(void);

/**
 * @brief Register a listener notified whenever LED state or brightness changes.
 *
 * @param callback  Function pointer or NULL to clear.
 */
void led_register_change_callback(led_change_callback_t callback);

#ifdef __cplusplus
}
#endif

#endif // LED_CONTROL_H
