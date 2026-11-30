#ifndef KWS_HOST_PROFILE_H
#define KWS_HOST_PROFILE_H
/* Starting profile: the existing example's resolved frontend configuration.
 * Change frontend parameters HERE for experiments without editing firmware or
 * autogen. Rebuild, run tests, then export to a NEW dataset directory.
 * --config always exports the effective values after this function.
 * Example: cfg->frontend_config.filterbank.num_channels = 40;
 * Keep sample_rate_hz=16000 for the Recorder WAVs. FFT length is derived by
 * the SDK from the window size; cfg->fft_length must agree with that value.
 * audio_gain other than 1 is intentionally rejected by the host adapter.
 */
static inline void kws_customize_config(sl_fe_audio_config_t *cfg) {
  (void)cfg;
}
#endif
