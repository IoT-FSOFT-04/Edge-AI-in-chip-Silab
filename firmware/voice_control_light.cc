/***************************************************************************//**
 * @file
 * @brief Google Micro Speech YES/NO keyword spotting integrated with BLE LED.
 ******************************************************************************/
#include "os.h"
#include "sl_assert.h"
#include "sl_mic.h"
#include "sl_power_manager.h"
#include "sl_sleeptimer.h"
#include "sl_status.h"
#include "voice_control_light.h"
#include "voice_led.h"
#include "microfrontend/lib/frontend_util.h"
#include "sl_ml_model_micro_speech_quantized.h"
#include "sl_ml_tflite_micro_model.h"

#include <algorithm>
#include <atomic>
#include <cstdio>
#include <cstring>

namespace {

constexpr unsigned hop = 320, bands = 40, rows = 49, slots = 16;

FrontendState frontend{};
int16_t dma[2 * hop], queue[slots][hop];
std::atomic<unsigned> head{0}, tail{0}, drops{0};
static_assert(std::atomic<unsigned>::is_always_lock_free);

OS_TCB task;
CPU_STK stack[2048];

// Single producer in the mic DMA callback, single consumer in the MicriumOS task.
void receive(const void *pcm, uint32_t count)
{
  unsigned h = head.load();
  if (count != hop || h - tail.load() >= slots) {
    ++drops;
    return;
  }
  std::memcpy(queue[h % slots], pcm, sizeof(queue[0]));
  head.store(h + 1);
}

bool init_frontend()
{
  FrontendConfig cfg{};
  FrontendFillConfigWithDefaults(&cfg);
  cfg.window.size_ms = 30;
  cfg.window.step_size_ms = 20;
  cfg.filterbank.num_channels = bands;
  cfg.filterbank.lower_band_limit = 125;
  cfg.filterbank.upper_band_limit = 7500;
  cfg.dc_notch_filter.enable_dc_notch_filter = false;
  cfg.activity_detection.enable_activation_detection = false;

  auto &noise = cfg.noise_reduction;
  noise.enable_noise_reduction = true;
  noise.smoothing_bits = 10;
  noise.even_smoothing = 0.025f;
  noise.odd_smoothing = 0.06f;
  noise.min_signal_remaining = 0.05f;

  cfg.pcan_gain_control.enable_pcan = true;
  cfg.pcan_gain_control.strength = 0.95f;
  cfg.pcan_gain_control.offset = 80.f;
  cfg.pcan_gain_control.gain_bits = 21;

  cfg.log_scale.enable_log = true;
  cfg.log_scale.scale_shift = 6;

  return FrontendPopulateState(&cfg, &frontend, 16000) != 0;
}

// Keep consuming PCM even when the sound gate suppresses inference.
bool append_audio(const int16_t *pcm, int8_t *history)
{
  size_t left = hop;
  bool produced = false;
  while (left) {
    size_t used = 0;
    auto row = FrontendProcessSamples(&frontend, pcm, left, &used);
    if (!used || used > left) {
      return false;
    }
    pcm += used;
    left -= used;
    if (!row.values) {
      continue;
    }
    if (row.size != bands) {
      return false;
    }
    std::memmove(history, history + bands, (rows - 1) * bands);
    for (unsigned f = 0; f < bands; ++f) {
      int q = (int(row.values[f]) * 256 + 333) / 666 - 128;
      history[(rows - 1) * bands + f] = static_cast<int8_t>(std::clamp(q, -128, 127));
    }
    produced = true;
  }
  return produced;
}

// Provisional thresholds in PCM counts (RMS squared) and score units.
int score_threshold(uint32_t power)
{
  if (power < 32 * 32) {
    return 256;
  }
  if (power < 500 * 500) {
    return 195;
  }
  return power < 3000 * 3000 ? 200 : 220;
}

void listen(void *arg)
{
  (void)arg;

  printf("Voice Control Light (YES/NO) + BLE\r\n");

  if (sl_ml_model_init(&sl_ml_micro_speech_quantized_model_handle) != SL_STATUS_OK) {
    puts("Failed to load YES/NO model");
    return;
  }

  TfLiteTensor *x = sl_ml_micro_speech_quantized_model_handle.input_tensor(0);
  TfLiteTensor *y = sl_ml_micro_speech_quantized_model_handle.output_tensor(0);
  if (!x || !y || x->type != kTfLiteInt8 || y->type != kTfLiteInt8
      || x->bytes != rows * bands || y->bytes != 4) {
    puts("Tensor mismatch");
    return;
  }

  printf("YES/NO BLE MVPv1 ready (timer_hz=%lu)\r\n",
         (unsigned long)sl_sleeptimer_get_timer_frequency());

  // Ensure LED PWM starts initialized even if voice task runs standalone.
  led_init();

  // Add EM1 requirement to allow continuous I2S microphone DMA sampling.
  sl_power_manager_add_em_requirement(SL_POWER_MANAGER_EM1);

  if (!init_frontend()) {
    puts("Frontend init failed");
    return;
  }

  static int8_t history[rows * bands];

  if (sl_mic_init(16000, 1) != SL_STATUS_OK
      || sl_mic_start_streaming(dma, hop, receive) != SL_STATUS_OK) {
    puts("Mic init failed");
    return;
  }

  printf("YES/NO mic 16kHz - warming up 3s\r\n");
  unsigned max_power = 0;
  unsigned warmup = 150;
  // Keep classifying while the word moves into the middle of the 990 ms input.
  unsigned hold = 0;
  int threshold = 256;
  unsigned valid = 0, lost = 0;
  uint32_t last_ms = 0;
  int previous = -1;
  uint32_t peak_power = 0;

  while (true) {
    unsigned t = tail.load();
    if (lost != drops.load()) {
      lost = drops.load();
      tail.store(head.load());
      FrontendReset(&frontend);
      valid = 0;
      peak_power = 0;
      warmup = 150;
      hold = 0;
      previous = -1;
      printf("PCM drops %u\r\n", lost);
      continue;
    }

    if (t == head.load()) {
      RTOS_ERR err;
      OSTimeDly(1, OS_OPT_TIME_DLY, &err);
      continue;
    }

    auto &pcm = queue[t % slots];
    int32_t sum = 0;
    uint64_t squares = 0;
    for (int32_t s : pcm) {
      sum += s;
      squares += uint64_t(s * s);
    }
    uint32_t power = static_cast<uint32_t>(
      (squares * hop - uint64_t(int64_t(sum) * sum)) / (hop * hop));
    peak_power = std::max(peak_power, power);
    max_power = std::max(max_power, unsigned(power));

    if ((t + 1) % 100 == 0) {
      printf("mic blocks=%u max_power=%u drops=%u\r\n",
             t + 1, max_power, drops.load());
      max_power = 0;
    }

    bool ready = append_audio(pcm, history);
    tail.store(t + 1);

    if (warmup && --warmup == 0) {
      printf("Listening YES/NO...\r\n");
    }
    if (!ready || ++valid < rows) {
      continue;
    }

    valid = rows - 5; // Run inference every 5 fresh rows (100 ms)
    const int level_threshold = score_threshold(peak_power);
    const unsigned window_power = peak_power;
    peak_power = 0;

    if (warmup) {
      continue;
    }

    if (level_threshold <= 255) {
      threshold = level_threshold;
      hold = 6;
    } else if (hold) {
      --hold;
    } else {
      previous = -1;
      continue;
    }

    std::memcpy(x->data.int8, history, sizeof(history));
    uint32_t start = sl_sleeptimer_get_tick_count();
    if (sl_ml_model_run(&sl_ml_micro_speech_quantized_model_handle) != SL_STATUS_OK) {
      previous = -1;
      puts("Invoke failed");
      continue;
    }
    uint32_t end = sl_sleeptimer_get_tick_count();

    auto *scores = y->data.int8;
    int best = static_cast<int>(std::max_element(scores, scores + 4) - scores);
    int score = scores[best] + 128;

    printf("block=%u power=%u scores=%d,%d,%d,%d class=%d score=%d threshold=%d ticks=%lu\r\n",
           t + 1,
           window_power,
           scores[0] + 128,
           scores[1] + 128,
           scores[2] + 128,
           scores[3] + 128,
           best,
           score,
           threshold,
           (unsigned long)(end - start));

    if (best < 2 || score < threshold) {
      previous = -1;
      continue;
    }

    uint32_t now = sl_sleeptimer_tick_to_ms(end);
    if (previous == best && now - last_ms >= 800) {
      apply_voice_command(best);
      printf("Heard %s (%d) @%lums\r\n",
             best == 2 ? "yes" : "no",
             score,
             (unsigned long)now);
      last_ms = now;
    }
    previous = best;
  }
}

} // namespace

extern "C" void voice_control_light_init(void)
{
  RTOS_ERR err;
  static char name[] = "YES NO BLE";
  OSTaskCreate(&task,
               name,
               listen,
               nullptr,
               20,
               stack,
               204,
               2048,
               0,
               0,
               nullptr,
               OS_OPT_TASK_STK_CLR,
               &err);
  EFM_ASSERT(RTOS_ERR_CODE_GET(err) == RTOS_ERR_NONE);
}
