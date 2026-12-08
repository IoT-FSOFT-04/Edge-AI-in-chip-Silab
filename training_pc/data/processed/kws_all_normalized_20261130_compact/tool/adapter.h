#ifndef KWS_ADAPTER_H
#define KWS_ADAPTER_H
#include <stddef.h>
#include <stdint.h>
#include "sl_fe_audio.h"
#ifdef __cplusplus
extern "C" {
#endif
const sl_fe_audio_config_t *kws_config(void);
/* SDK population mean/std across one complete time x Mel spectrogram.
   Input is pre-quantization uint16, never the dynamically clipped int8 output. */
int kws_normalize(const uint16_t *raw, size_t count, float *normalized);
/* Sequential use only: the unmodified SDK FFT owns singleton tables. */
int kws_extract(const int16_t *pcm, size_t samples, size_t chunk,
                uint16_t *raw, int8_t *quantized, size_t frames);
#ifdef __cplusplus
}
#endif
#endif
