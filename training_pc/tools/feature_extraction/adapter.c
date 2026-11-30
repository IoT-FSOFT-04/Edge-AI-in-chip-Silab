#include "adapter.h"
#include "sl_fe_audio_instances.h"
#include <string.h>
#include "profile.h"

int kws_normalize(const uint16_t *raw, size_t count, float *normalized) {
  if (!raw || !normalized || !count) return 0;
  /* Reviewed SDK helper, included unchanged and pinned in sources.sha256.
     SDK uses float Welford population variance; std < 1e-6 yields zeros. */
  sli_fe_audio_mean_std_normalize_f32(raw, count, 0, normalized);
  return 1;
}

const sl_fe_audio_config_t *kws_config(void) {
  static sl_fe_audio_config_t config;
  static int initialized;
  if (!initialized) {
    config = sl_fe_audio_keyword_spotting_on_off_v2_cfg;
    kws_customize_config(&config);
    initialized = 1;
  }
  return &config;
}

int kws_extract(const int16_t *pcm, size_t samples, size_t chunk,
                uint16_t *raw, int8_t *quantized, size_t frames) {
  const sl_fe_audio_config_t *cfg = kws_config();
  struct FrontendState state = {0};
  size_t offset = 0, produced = 0;
  const size_t channels = cfg->frontend_config.filterbank.num_channels;
  if (!pcm || !raw || !quantized || !chunk || cfg->audio_gain != 1) return 0;
  if (cfg->sample_rate_hz <= 0 || cfg->frontend_config.window.size_ms == 0 ||
      cfg->frontend_config.window.step_size_ms == 0 ||
      cfg->frontend_config.window.step_size_ms > cfg->frontend_config.window.size_ms ||
      channels == 0 || channels > 1024 ||
      cfg->frontend_config.filterbank.lower_band_limit < 0 ||
      cfg->frontend_config.filterbank.upper_band_limit > cfg->sample_rate_hz / 2.0f ||
      cfg->frontend_config.filterbank.lower_band_limit >= cfg->frontend_config.filterbank.upper_band_limit ||
      cfg->frontend_config.log_scale.scale_shift < 0 || cfg->frontend_config.log_scale.scale_shift > 15) return 0;
  if (!FrontendPopulateState(&cfg->frontend_config, &state, cfg->sample_rate_hz)) {
    FrontendFreeStateContents(&state);
    return 0;
  }
  if (state.fft.fft_size != cfg->fft_length) {
    FrontendFreeStateContents(&state);
    return 0;
  }
  while (offset < samples) {
    size_t count = samples - offset, used = 0;
    if (count > chunk) count = chunk;
    struct FrontendOutput out = FrontendProcessSamples(&state, pcm + offset, count, &used);
    if (!used || used > count || (out.size && (out.size != channels || produced >= frames))) {
      FrontendFreeStateContents(&state);
      return 0;
    }
    offset += used;
    if (out.size) {
      memcpy(raw + produced * channels, out.values, channels * sizeof(uint16_t));
      produced++;
    }
  }
  FrontendFreeStateContents(&state);
  if (produced != frames) return 0;
  /* Reviewed SDK common helpers, pinned by sources.sha256. No private globals.
     Quantization is FEATURE encoding, not model quantization. Scope: whole clip. */
  if (cfg->quantize_dynamic_scale_enable) {
    int range = sli_fe_audio_compute_dynamic_scale_range(1, cfg->quantize_dynamic_scale_range_db,
                                                         cfg->frontend_config.log_scale.scale_shift);
    if (range <= 0 || range > 65535) return 0;
    sli_fe_audio_dynamic_quantize_i8(raw, frames * channels, 0, (uint16_t)range, quantized);
  } else {
    if (cfg->quantize_feature_range_min >= cfg->quantize_feature_range_max) return 0;
    sli_fe_audio_quantize_i8(raw, frames * channels, 0, cfg->quantize_feature_range_min,
                           cfg->quantize_feature_range_max, quantized);
  }
  return 1;
}
