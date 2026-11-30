// WAV validation and serialization only. All audio DSP lives in SDK sources.
#include "adapter.h"
#include <algorithm>
#include <cmath>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <vector>

namespace fs = std::filesystem;
static void require(bool ok, const char *message) { if (!ok) throw std::runtime_error(message); }
static uint16_t u16(const unsigned char *p) { return p[0] | (uint16_t(p[1]) << 8); }
static uint32_t u32(const unsigned char *p) { return u16(p) | (uint32_t(u16(p + 2)) << 16); }

static std::vector<int16_t> read_wav(const fs::path &path) {
  std::ifstream f(path, std::ios::binary);
  require(bool(f), "Cannot open WAV");
  auto length = fs::file_size(path);
  require(length >= 12 && length <= 64 * 1024 * 1024, "Invalid or oversized WAV (max 64 MiB)");
  std::vector<unsigned char> b(static_cast<size_t>(length));
  require(bool(f.read(reinterpret_cast<char *>(b.data()), b.size())), "Cannot read WAV");
  require(!std::memcmp(b.data(), "RIFF", 4) && !std::memcmp(b.data()+8, "WAVE", 4), "Expected RIFF/WAVE little-endian");
  require(uint64_t(u32(b.data()+4))+8 == b.size(), "RIFF size mismatch or trailing bytes");
  bool fmt = false, data = false;
  size_t data_start = 0, data_size = 0;
  for (size_t pos = 12; pos < b.size();) {
    require(b.size()-pos >= 8, "Truncated chunk header");
    auto h = b.data()+pos;
    size_t size = u32(h+4);
    pos += 8;
    require(size <= b.size()-pos, "Truncated chunk payload");
    if (!std::memcmp(h, "fmt ", 4)) {
      require(!fmt && size >= 16, "Invalid or duplicate fmt chunk");
      auto p = b.data()+pos;
      require(u16(p)==1 && u16(p+2)==1 && u16(p+14)==16, "Expected PCM format 1, mono, signed 16-bit");
      require(u32(p+4)==static_cast<unsigned>(kws_config()->sample_rate_hz), "WAV sample rate differs from frontend");
      require(u16(p+12)==2 && u32(p+8)==u32(p+4)*2, "Invalid block align / byte rate");
      fmt = true;
    } else if (!std::memcmp(h, "data", 4)) {
      require(!data && size > 0 && size%2==0, "Invalid or duplicate PCM data chunk");
      data = true; data_start = pos; data_size = size;
    }
    size_t padded = size + (size & 1);
    require(padded <= b.size()-pos, "Missing RIFF chunk padding");
    pos += padded;
  }
  require(fmt && data, "Missing fmt or data chunk");
  std::vector<int16_t> pcm(data_size/2);
  for (size_t i=0; i<pcm.size(); ++i) {
    uint16_t v = u16(b.data()+data_start+2*i);
    pcm[i] = static_cast<int16_t>(v < 32768 ? int(v) : int(v)-65536);
  }
  return pcm;
}

template<class T> static void npy(const fs::path &path, const std::vector<T> &v,
                                  size_t rows, size_t cols, const char *dtype) {
  require(!fs::exists(path), "Output exists; choose a new output prefix");
  std::string h = "{'descr': '" + std::string(dtype) + "', 'fortran_order': False, 'shape': ("
                  + std::to_string(rows) + ", " + std::to_string(cols) + "), }";
  h += std::string((64 - (10 + h.size() + 1)%64)%64, ' '); h += '\n';
  std::ofstream f(path, std::ios::binary);
  const unsigned char magic[] = {0x93,'N','U','M','P','Y',1,0};
  f.write(reinterpret_cast<const char *>(magic), 8);
  f.put(static_cast<char>(h.size() & 255)); f.put(static_cast<char>(h.size() >> 8));
  f.write(h.data(), h.size());
  for (T value : v) {
    if constexpr(sizeof(T)==4) {
      static_assert(sizeof(float)==4, "NPY f4 requires 32-bit float");
      uint32_t bits;
      std::memcpy(&bits, &value, sizeof(bits));
      for (int shift=0; shift<32; shift+=8) f.put(static_cast<char>((bits >> shift) & 255));
    } else {
      f.put(static_cast<char>(uint16_t(value) & 255));
      if constexpr(sizeof(T)==2) f.put(static_cast<char>(uint16_t(value) >> 8));
    }
  }
  f.close(); require(bool(f), "Failed writing NPY");
}

static void config_json() {
  auto c = kws_config(); auto &f = c->frontend_config;
  std::cout.precision(10);
  std::cout << "{\"schema_version\":1,\"instance\":\"sl_fe_audio_keyword_spotting_on_off_v2_cfg\""
    << ",\"sample_rate_hz\":" << c->sample_rate_hz
    << ",\"firmware_sample_length_ms\":" << c->sample_length_ms
    << ",\"window_size_ms\":" << f.window.size_ms << ",\"window_step_ms\":" << f.window.step_size_ms
    << ",\"fft_length\":" << c->fft_length << ",\"channels\":" << f.filterbank.num_channels
    << ",\"lower_band_hz\":" << f.filterbank.lower_band_limit << ",\"upper_band_hz\":" << f.filterbank.upper_band_limit
    << ",\"filterbank_output_scale_shift\":" << f.filterbank.output_scale_shift
    << ",\"noise_reduction\":{\"enabled\":" << f.noise_reduction.enable_noise_reduction
    << ",\"smoothing_bits\":" << f.noise_reduction.smoothing_bits
    << ",\"even_smoothing\":" << f.noise_reduction.even_smoothing
    << ",\"odd_smoothing\":" << f.noise_reduction.odd_smoothing
    << ",\"min_signal_remaining\":" << f.noise_reduction.min_signal_remaining << "}"
    << ",\"pcan\":{\"enabled\":" << f.pcan_gain_control.enable_pcan
    << ",\"strength\":" << f.pcan_gain_control.strength << ",\"offset\":" << f.pcan_gain_control.offset
    << ",\"gain_bits\":" << f.pcan_gain_control.gain_bits << "}"
    << ",\"log\":{\"enabled\":" << f.log_scale.enable_log << ",\"scale_shift\":" << f.log_scale.scale_shift << "}"
    << ",\"dc_notch\":{\"enabled\":" << f.dc_notch_filter.enable_dc_notch_filter
    << ",\"coefficient\":" << f.dc_notch_filter.coefficient << "}"
    << ",\"activity_detection\":{\"enabled\":" << f.activity_detection.enable_activation_detection
    << ",\"alpha_a\":" << f.activity_detection.alpha_a << ",\"alpha_b\":" << f.activity_detection.alpha_b
    << ",\"arm_threshold\":" << f.activity_detection.arm_threshold << ",\"trip_threshold\":" << f.activity_detection.trip_threshold << "}"
    << ",\"audio_gain\":" << c->audio_gain
    << ",\"audio_buffer_size\":" << c->audio_buffer_size << ",\"audio_buffer_chunk_size\":" << c->audio_buffer_chunk_size
    << ",\"quantization\":{\"dynamic\":" << c->quantize_dynamic_scale_enable
    << ",\"range_db\":" << c->quantize_dynamic_scale_range_db
    << ",\"range_min\":" << c->quantize_feature_range_min << ",\"range_max\":" << c->quantize_feature_range_max
    << ",\"scope\":\"whole_clip\"}"
    << ",\"samplewise_norm_rescale\":" << c->samplewise_norm_rescale
    << ",\"samplewise_norm_mean_and_std\":" << c->samplewise_norm_mean_and_std
    << ",\"pre_emphasis\":false,\"window\":\"half_sample_shifted_Hann_Q12\""
    << ",\"fft_backend\":\"SDK_sl_ml_fft_CMSIS_DSP_Q15_scalar\""
    << ",\"state_reset\":\"per_WAV\",\"resampling\":false,\"trim\":false,\"padding\":false"
    << ",\"normalization\":{\"enabled\":true,\"method\":\"sdk_mean_std\",\"input\":\"raw_uint16_before_int8_quantization\",\"output_dtype\":\"float32\",\"scope\":\"per_clip_all_time_and_mel\",\"variance\":\"population\",\"std_threshold\":1e-6,\"constant_output\":0,\"implementation\":\"sli_fe_audio_mean_std_normalize_f32\"}"
    << ",\"layout\":\"time,mel\",\"raw_dtype\":\"uint16\",\"encoded_dtype\":\"int8\",\"canonical_dtype\":\"float32\"}\n";
}

static int run_main(int argc, char **argv) {
  try {
    if (argc==2 && std::string(argv[1])=="--config") { config_json(); return 0; }
    if (argc<3 || argc>4) {
      std::cerr << "Usage: kws_features --config | input.wav output_prefix [chunk_samples]\n"; return 2;
    }
    size_t chunk = 512;
    if (argc==4) {
      std::string arg = argv[3];
      require(!arg.empty() && arg.find_first_not_of("0123456789")==std::string::npos, "Invalid chunk size");
      chunk = std::stoull(arg); require(chunk>0 && chunk<=1000000, "Invalid chunk size");
    }
    auto c=kws_config(); auto pcm=read_wav(fs::u8path(argv[1]));
    size_t win=c->frontend_config.window.size_ms*c->sample_rate_hz/1000;
    size_t step=c->frontend_config.window.step_size_ms*c->sample_rate_hz/1000;
    require(win>0 && step>0 && step<=win && pcm.size()>=win, "Clip too short or invalid framing");
    size_t frames=1+(pcm.size()-win)/step, channels=c->frontend_config.filterbank.num_channels;
    std::vector<uint16_t> raw(frames*channels);
    std::vector<int8_t> encoded(raw.size());
    std::vector<float> normalized(raw.size());
    require(kws_extract(pcm.data(), pcm.size(), chunk, raw.data(), encoded.data(), frames), "SDK frontend failed");
    require(kws_normalize(raw.data(), raw.size(), normalized.data()), "SDK normalization failed");
    for (float v : normalized) require(std::isfinite(v), "Non-finite normalized feature");
    auto prefix=fs::u8path(argv[2]);
    fs::path raw_path=prefix; raw_path += ".u16.npy";
    fs::path encoded_path=prefix; encoded_path += ".i8.npy";
    fs::path normalized_path=prefix; normalized_path += ".f32.npy";
    require(!fs::exists(raw_path) && !fs::exists(encoded_path) && !fs::exists(normalized_path), "Output exists; choose a new output prefix");
    npy(raw_path,raw,frames,channels,"<u2"); npy(encoded_path,encoded,frames,channels,"|i1");
    npy(normalized_path,normalized,frames,channels,"<f4");
    double sum=0, squares=0; size_t clipped=0, zeros=0; int peak=0;
    for (auto v:pcm) { sum+=v; squares+=double(v)*v; peak=std::max(peak,std::abs(int(v))); clipped+=(v==-32768 || v==32767); zeros+=(v==0); }
    double rms=std::sqrt(squares/pcm.size());
    std::cout.precision(12);
    std::cout << "{\"samples\":" << pcm.size() << ",\"duration_ms\":" << 1000.0*pcm.size()/c->sample_rate_hz
      << ",\"frames\":" << frames << ",\"channels\":" << channels
      << ",\"unframed_tail_samples\":" << pcm.size()-(win+(frames-1)*step)
      << ",\"peak\":" << peak << ",\"rms\":" << rms << ",\"mean_pcm\":" << sum/pcm.size()
      << ",\"clipped_samples\":" << clipped << ",\"zero_samples\":" << zeros << "}\n";
    return 0;
  } catch (const std::exception &e) { std::cerr << e.what() << '\n'; return 1; }
}

#ifdef _WIN32
// Windows CRT narrow argv uses the active code page. Preserve Vietnamese paths
// by accepting UTF-16 and converting explicitly to the UTF-8 used by u8path.
int wmain(int argc, wchar_t **argv) {
  std::vector<std::string> arguments;
  for (int i=0; i<argc; ++i) arguments.push_back(fs::path(argv[i]).u8string());
  std::vector<char *> pointers;
  for (auto &arg:arguments) pointers.push_back(arg.data());
  return run_main(argc, pointers.data());
}
#else
int main(int argc, char **argv) { return run_main(argc, argv); }
#endif
