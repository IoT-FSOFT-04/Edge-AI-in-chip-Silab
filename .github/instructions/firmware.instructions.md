---
applyTo: "firmware/**/*.{c,h,cc,cpp,hpp}"
---

# Firmware conventions

- Preserve the separation between the recorder target and the inference demo.
  Check `BUILD_RECORDER_ONLY` and the selected `.slcp` before changing runtime
  behavior.
- Never edit `firmware/**/autogen/**` directly. Change the source project or
  configuration and regenerate through the Silicon Labs workflow.
- Reuse the board, microphone, DMA, RTOS, and peripheral components already
  selected by the project. Do not replace SDK drivers or alter board pin/clock
  setup without a requirement and hardware evidence.
- Keep C/C++ interfaces explicit, check SDK return statuses, and follow the
  surrounding file's naming and formatting style.
- Before changing low-level C, ISR, buffer, or memory code, consult
  `firmware/tailieu/embedded-c-for-mcu-iot.md`. Treat it as project guidance,
  not a substitute for the target compiler, MCU reference manual, or SDK API.
- This repository's current firmware uses MicriumOS. Consult
  `firmware/tailieu/freertos-on-efr32.md` only when working on a FreeRTOS target
  or comparing RTOS concepts; never insert FreeRTOS APIs into the MicriumOS
  application or assume the two kernels have interchangeable behavior.
- For model inference changes, verify input/output shape and dtype, tensor
  quantization, frontend settings, label order, and memory use against the
  model's deployment metadata.
- Test the intended build target. Do not describe a successful compile as
  hardware validation.
