"""Compile the actual LED controller and voice handler with host RTOS/PWM stubs."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parent
fw = root.parent / "firmware"
with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    (work / "os.h").write_text("""
#include <assert.h>
typedef int RTOS_ERR;
typedef char CPU_CHAR;
typedef int OS_MUTEX;
#define RTOS_ERR_NONE 0
#define RTOS_ERR_CODE_GET(e) (e)
#define OSMutexCreate(m, name, err) (*(m)=0, *(err)=0)
#define OSMutexPend(m, t, opts, ts, err) (assert(!*(m)), *(m)=1, *(err)=0)
#define OSMutexPost(m, opts, err) (assert(*(m)), *(m)=0, *(err)=0)
""")
    (work / "sl_assert.h").write_text("#define EFM_ASSERT assert\n")
    (work / "sl_pwm_instances.h").write_text("extern int sl_pwm_led0;\n")
    (work / "sl_pwm.h").write_text("""
#define sl_pwm_start(p) ((void)(p))
#define sl_pwm_set_duty_cycle(p, duty) (*(p)=(duty))
""")
    test = work / "test.c"
    test.write_text("""
#include <assert.h>
#include "voice_led.h"
int sl_pwm_led0 = -1;
static unsigned states, brightness;
static void changed(bool state, bool level) {
  // Reading here also verifies that the callback runs outside the mutex.
  assert(sl_pwm_led0 == (led_get_state() ? led_get_brightness() : 0));
  states += state;
  brightness += level;
}
int main(void) {
  led_init();
  led_register_change_callback(changed);
  assert(!led_get_state() && led_get_brightness()==100 && sl_pwm_led0==0);
  apply_voice_command(0);
  apply_voice_command(1);
  led_set_brightness(30);
  assert(brightness==1 && sl_pwm_led0==0 && states==0);
  apply_voice_command(2);
  apply_voice_command(2);
  assert(states==1 && sl_pwm_led0==30);
  led_set_state(false); // GUI OFF
  apply_voice_command(2);
  assert(states==3 && sl_pwm_led0==30);
  led_set_state(false); // timer OFF
  assert(states==4 && sl_pwm_led0==0);
  apply_voice_command(2);
  assert(states==5 && sl_pwm_led0==30);
  apply_voice_command(3);
  apply_voice_command(3);
  assert(states==6 && sl_pwm_led0==0 && led_get_brightness()==30);
}
""")
    exe = work / "voice_test.exe"
    subprocess.run(["gcc", "-std=c11", "-Wall", "-Werror", "-I", root, "-I", fw,
                    "-I", work, fw / "led_control.c", test, "-o", exe], check=True)
    subprocess.run([exe], check=True)
print("VoiceLED state, brightness, callback and repeat-command checks passed")
