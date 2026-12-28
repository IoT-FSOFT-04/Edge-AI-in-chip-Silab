#ifndef YES_NO_VOICE_LED_H
#define YES_NO_VOICE_LED_H

#include "led_control.h"

// Micro Speech labels: silence, unknown, yes, no.
// The caller already checked confidence, consecutive hits and cooldown.
static inline void apply_voice_command(int label)
{
  if (label != 2 && label != 3) {
    return;
  }
  // BLE and the timer may have changed the LED since the last utterance.
  // Only led_control updates PWM and signals BLE after unlocking its mutex.
  const bool turn_on = label == 2;
  if (led_get_state() != turn_on) {
    led_set_state(turn_on);
  }
}

#endif
