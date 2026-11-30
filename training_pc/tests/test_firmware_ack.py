"""Compile the actual firmware ACK wait functions with a deterministic UART/clock.

No DSP/hardware emulation: this checks the serial state machine only.
Requires a native g++; ARM firmware is built separately.
"""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


class FirmwareAckTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which("g++"), "Native g++ required")
    def test_actual_ack_functions_ignore_status_and_preserve_partial_lines(self):
        root = Path(__file__).resolve().parents[2]
        source = (root / "firmware/audio_capture_service.cc").read_text(encoding="utf-8")
        start = source.index("static bool read_line_with_timeout(")
        end = source.index("static bool send_data_packet(", start)
        harness = r'''
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <string>
#define RECORDING_LINE_MAX_LENGTH 64U
#define RECORDING_ACK_TIMEOUT_MS 1000U
#define RECORDING_MAX_RETRIES 3U
static char command_line[RECORDING_LINE_MAX_LENGTH];
static size_t command_line_length;
static uint32_t tick;
static std::string input, delayed;
static uint32_t delayed_at;
static uint32_t sl_sleeptimer_get_tick_count() { return tick; }
static uint32_t sl_sleeptimer_tick_to_ms(uint32_t n) { return n; }
static void delay_one_ms() { ++tick; }
static bool read_serial_character(char *c) {
  if (!delayed.empty() && tick >= delayed_at) { input += delayed; delayed.clear(); }
  if (input.empty()) return false;
  *c = input.front(); input.erase(0,1); return true;
}
static void reset(const char *s) {
  input=s; delayed.clear(); tick=0; command_line_length=0;
}
'''
        harness += source[start:end]
        harness += r'''
int main() {
  reset("RECORD_STATUS\nACK,3,999\nACK,4,123\n");
  assert(wait_for_packet_ack(4,123));
  assert(tick < 1000);
  reset("RECORD_STATUS\nNACK,4\n");
  assert(!wait_for_packet_ack(4,123));
  reset("ACK,4,999\nACK,3,123\n");
  assert(!wait_for_packet_ack(4,123) && tick==1000);
  reset("ACK,4,");
  delayed="123\n"; delayed_at=1005;
  assert(!wait_for_packet_ack(4,123));
  assert(command_line_length==6);
  assert(wait_for_packet_ack(4,123));
  reset("ACK,4,123\nRECORD_STATUS\nACK,4,123\nACK,4,123\nACK_DONE,456\n");
  assert(wait_for_done_ack(456));
  reset("ACK_DONE,999\n");
  assert(!wait_for_done_ack(456) && tick==3000);
  reset("STATUS\nACK,4,123\n");
  memcpy(command_line,"RECORD_",7); command_line_length=7;
  assert(wait_for_packet_ack(4,123));
  return 0;
}
'''
        with tempfile.TemporaryDirectory() as temp:
            cpp, exe = Path(temp)/"ack_test.cpp", Path(temp)/"ack_test.exe"
            cpp.write_text(harness, encoding="utf-8")
            result = subprocess.run([shutil.which("g++"), "-std=c++11", "-static",
                                     str(cpp), "-o", str(exe)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            result = subprocess.run([str(exe)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
