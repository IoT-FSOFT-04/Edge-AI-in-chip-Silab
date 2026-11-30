# Isolated KWS dataset recorder firmware

This SLC project builds the temporary PCM recorder for BRD2608A / EFR32MG26.
It is kept separate from the inference project in the parent `firmware/`
directory; the parent project and inference sources remain unchanged.

The recorder target includes only its app entry point, the shared
`audio_capture_service.cc`, the microphone/VCOM configuration, and the SDK
components resolved from `dataset_recorder.slcp`. It uses the existing
`mic_driver`, `mic_i2s_driver`, MicriumOS, and VCOM components.

The PCM format, recording limits, and VCOM protocol are documented in
`../../training_pc/tools/audio_capture/README.md`. Build with the
`default_config` preset in `cmake_gcc/CMakePresets.json`.
