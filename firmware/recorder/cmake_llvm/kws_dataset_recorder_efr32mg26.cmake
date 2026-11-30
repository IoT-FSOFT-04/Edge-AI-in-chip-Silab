####################################################################
# Automatically-generated file. Do not edit!                       #
####################################################################

set(SDK_PATH "C:/Users/Phong/.silabs/slt/installs/conan/p/simplf21f16a407b39/p")
set(COPIED_SDK_PATH "simplicity_sdk_2026.6.2")
set(PKG_PATH "C:/Users/Phong/.silabs/slt/installs")

add_library(slc OBJECT
    "${SDK_PATH}/boards/hardware/board/src/sl_board_control_gpio.c"
    "${SDK_PATH}/boards/hardware/board/src/sl_board_init.c"
    "${SDK_PATH}/boards/hardware/driver/mic/src/sl_mic_i2s.c"
    "${SDK_PATH}/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.c"
    "${SDK_PATH}/cmsis/RTOS2/Source/os_systick.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/collections/bitmap.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/collections/map.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/collections/slist.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/common/common.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/kal/kal_kernel.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/lib/lib_ascii.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/lib/lib_math.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/lib/lib_mem.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/lib/lib_str.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/logging/logging.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/cpu/source/cpu_core.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/cmsis_os2.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_cfg_app.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_core.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_dbg.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_flag.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_mon.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_msg.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_mutex.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_prio.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_q.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_sem.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_stat.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_task.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_time.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_tmr.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source/os_var.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.c"
    "${SDK_PATH}/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.S"
    "${SDK_PATH}/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.S"
    "${SDK_PATH}/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.c"
    "${SDK_PATH}/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.c"
    "${SDK_PATH}/platform_core/platform/common/src/sl_assert.c"
    "${SDK_PATH}/platform_core/platform/common/src/sl_cmsis_os2_common.c"
    "${SDK_PATH}/platform_core/platform/common/src/sl_core_cortexm.c"
    "${SDK_PATH}/platform_core/platform/common/src/sl_slist.c"
    "${SDK_PATH}/platform_core/platform/common/src/sl_string.c"
    "${SDK_PATH}/platform_core/platform/common/src/sl_syscalls.c"
    "${SDK_PATH}/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.c"
    "${SDK_PATH}/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.c"
    "${SDK_PATH}/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.c"
    "${SDK_PATH}/platform_core/platform/driver/debug/src/sl_debug_swo.c"
    "${SDK_PATH}/platform_core/platform/driver/dma_channel/src/sl_dma_channel.c"
    "${SDK_PATH}/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.c"
    "${SDK_PATH}/platform_core/platform/driver/gpio/src/sl_gpio.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_burtc.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_cmu.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_emu.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_eusart.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_gpio.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_msc.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_prs.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_system.c"
    "${SDK_PATH}/platform_core/platform/emlib/src/em_timer.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_eusart.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_gpio.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_ldma.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_prs.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_syscfg.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_sysrtc.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_system.c"
    "${SDK_PATH}/platform_core/platform/peripheral/src/sl_hal_usart.c"
    "${SDK_PATH}/platform_core/platform/service/clock_manager/src/sl_clock_manager.c"
    "${SDK_PATH}/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.c"
    "${SDK_PATH}/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.c"
    "${SDK_PATH}/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.c"
    "${SDK_PATH}/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.c"
    "${SDK_PATH}/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/src/sl_device_clock.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/src/sl_device_dma.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/src/sl_device_gpio.c"
    "${SDK_PATH}/platform_core/platform/service/device_manager/src/sl_device_peripheral.c"
    "${SDK_PATH}/platform_core/platform/service/dma_manager/src/sl_dma_manager.c"
    "${SDK_PATH}/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.c"
    "${SDK_PATH}/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.c"
    "${SDK_PATH}/platform_core/platform/service/iostream/src/sl_iostream.c"
    "${SDK_PATH}/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.c"
    "${SDK_PATH}/platform_core/platform/service/iostream/src/sl_iostream_eusart.c"
    "${SDK_PATH}/platform_core/platform/service/iostream/src/sl_iostream_uart.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.cpp"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.c"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.c"
    "${SDK_PATH}/platform_core/platform/service/sl_main/src/rtos/main_retarget.c"
    "${SDK_PATH}/platform_core/platform/service/sl_main/src/sl_main_init.c"
    "${SDK_PATH}/platform_core/platform/service/sl_main/src/sl_main_init_memory.c"
    "${SDK_PATH}/platform_core/platform/service/sl_main/src/sl_main_kernel.c"
    "${SDK_PATH}/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.c"
    "${SDK_PATH}/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.c"
    "${SDK_PATH}/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.c"
    "${SDK_PATH}/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.c"
    "${SDK_PATH}/platform_core/platform/service/udelay/src/sl_udelay.c"
    "${SDK_PATH}/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.S"
    "../../audio_capture_service.cc"
    "../app_recorder.c"
    "../autogen/sl_board_default_init.c"
    "../autogen/sl_dma_manager_instances.c"
    "../autogen/sl_event_handler.c"
    "../autogen/sl_iostream_handles.c"
    "../autogen/sl_iostream_init_eusart_instances.c"
    "../main.c"
)

target_include_directories(slc PUBLIC
   "../config"
   "../autogen"
   "../.."
    "${SDK_PATH}/platform_core/platform/Device/SiliconLabs/EFR32MG26/Include"
    "${SDK_PATH}/platform_core/platform/common/inc"
    "${SDK_PATH}/boards/hardware/board/inc"
    "${SDK_PATH}/platform_core/platform/service/clock_manager/inc"
    "${SDK_PATH}/platform_core/platform/service/clock_manager/src"
    "${SDK_PATH}/cmsis/Core/Include"
    "${SDK_PATH}/cmsis/Core/Include/m-profile"
    "${SDK_PATH}/cmsis/Core/Include/a-profile"
    "${SDK_PATH}/cmsis/RTOS2/Include"
    "${SDK_PATH}/platform_core/hardware/driver/configuration_over_swo/inc"
    "${SDK_PATH}/platform_core/platform/driver/debug/inc"
    "${SDK_PATH}/platform_core/platform/service/device_manager/inc"
    "${SDK_PATH}/platform_core/platform/service/device_init/inc"
    "${SDK_PATH}/platform_core/platform/driver/dma_channel/inc"
    "${SDK_PATH}/platform_core/platform/service/dma_manager/inc"
    "${SDK_PATH}/platform_core/platform/service/dma_manager/src"
    "${SDK_PATH}/platform_core/platform/emlib/inc"
    "${SDK_PATH}/platform_core/platform/common/errno_error_codes/inc"
    "${SDK_PATH}/platform_core/platform/driver/gpio/inc"
    "${SDK_PATH}/platform_core/platform/peripheral/inc"
    "${SDK_PATH}/platform_core/platform/service/interrupt_manager/inc"
    "${SDK_PATH}/platform_core/platform/service/interrupt_manager/src"
    "${SDK_PATH}/platform_core/platform/service/interrupt_manager/inc/arm"
    "${SDK_PATH}/platform_core/platform/service/iostream/inc"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/inc"
    "${SDK_PATH}/platform_core/platform/service/memory_manager/src"
    "${SDK_PATH}/boards/hardware/driver/mic/inc"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/source"
    "${SDK_PATH}/micriumos/platform/micrium_os/common/include"
    "${SDK_PATH}/micriumos/platform/micrium_os/cpu/include"
    "${SDK_PATH}/micriumos/platform/micrium_os/ports/source"
    "${SDK_PATH}/micriumos/platform/micrium_os"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/source"
    "${SDK_PATH}/micriumos/platform/micrium_os/kernel/include"
    "${SDK_PATH}/boards/hardware/driver/mx25_flash_shutdown/inc/sl_mx25_flash_shutdown_eusart"
    "${SDK_PATH}/platform_core/platform/service/sl_main/inc"
    "${SDK_PATH}/platform_core/platform/service/sl_main/src"
    "${SDK_PATH}/platform_core/platform/service/sleeptimer/inc"
    "${SDK_PATH}/platform_core/platform/service/sleeptimer/src"
    "${SDK_PATH}/platform_core/platform/service/udelay/inc"
)

target_compile_definitions(slc PUBLIC
    "DEBUG_EFM=1"
    "EFR32MG26B510F3200IM68=1"
    "SL_CODE_COMPONENT_SYSTEM=system"
    "HARDWARE_BOARD_DEFAULT_RF_BAND_2400=1"
    "HARDWARE_BOARD_SUPPORTS_1_RF_BAND=1"
    "HARDWARE_BOARD_SUPPORTS_RF_BAND_2400=1"
    "HFXO_FREQ=39000000"
    "SL_BOARD_NAME=\"BRD2608A\""
    "SL_BOARD_REV=\"A04\""
    "SL_CODE_COMPONENT_CLOCK_MANAGER=clock_manager"
    "configNUM_SDK_THREAD_LOCAL_STORAGE_POINTERS=2"
    "_RTE_=1"
    "SL_COMPONENT_CATALOG_PRESENT=1"
    "SL_CODE_COMPONENT_DEVICE_PERIPHERAL=device_peripheral"
    "SL_CODE_COMPONENT_DMA_CHANNEL=dma_channel"
    "SL_CODE_COMPONENT_DMA_MANAGER=dma_manager"
    "SL_CODE_COMPONENT_GPIO=gpio"
    "SL_CODE_COMPONENT_HAL_COMMON=hal_common"
    "SL_CODE_COMPONENT_HAL_GPIO=hal_gpio"
    "SL_CODE_COMPONENT_HAL_LDMA=hal_ldma"
    "SL_CODE_COMPONENT_HAL_SYSRTC=hal_sysrtc"
    "SL_CODE_COMPONENT_INTERRUPT_MANAGER=interrupt_manager"
    "CMSIS_NVIC_VIRTUAL=1"
    "CMSIS_NVIC_VIRTUAL_HEADER_FILE=\"cmsis_nvic_virtual.h\""
    "SL_CODE_COMPONENT_MEMORY_MANAGER=memory_manager"
    "SL_CODE_COMPONENT_MICRIUMOS_KERNEL=micriumos_kernel"
    "SL_CODE_COMPONENT_CORE=core"
    "SL_CODE_COMPONENT_SLEEPTIMER=sleeptimer"
    "SLI_BUILT_WITH_LLVM=1"
)

target_link_libraries(slc PUBLIC
    "-Wl,--start-group"
    "c++"
    "c"
    "m"
    "nosys"
    "crt0-nosys"
    "-Wl,--end-group"
)
target_compile_options(slc PUBLIC
    "$<$<COMPILE_LANGUAGE:C>:SHELL:--target=arm-none-eabi -mcpu=cortex-m33>"
    $<$<COMPILE_LANGUAGE:C>:-mthumb>
    $<$<COMPILE_LANGUAGE:C>:-mfpu=fpv5-sp-d16>
    $<$<COMPILE_LANGUAGE:C>:-mfloat-abi=hard>
    $<$<COMPILE_LANGUAGE:C>:-mcmse>
    $<$<COMPILE_LANGUAGE:C>:-Wall>
    $<$<COMPILE_LANGUAGE:C>:-Wextra>
    $<$<COMPILE_LANGUAGE:C>:-Oz>
    $<$<COMPILE_LANGUAGE:C>:-fdata-sections>
    $<$<COMPILE_LANGUAGE:C>:-ffunction-sections>
    $<$<COMPILE_LANGUAGE:C>:-fomit-frame-pointer>
    $<$<COMPILE_LANGUAGE:C>:-g>
    $<$<COMPILE_LANGUAGE:C>:--config=newlib-nano.cfg>
    $<$<COMPILE_LANGUAGE:C>:-Wno-implicit-exception-spec-mismatch>
    $<$<COMPILE_LANGUAGE:C>:-Wno-unknown-warning-option>
    $<$<COMPILE_LANGUAGE:C>:-Wno-unknown-pragmas>
    $<$<COMPILE_LANGUAGE:C>:-Wno-vla-cxx-extension>
    $<$<COMPILE_LANGUAGE:C>:-fno-lto>
    "$<$<COMPILE_LANGUAGE:CXX>:SHELL:--target=arm-none-eabi -mcpu=cortex-m33>"
    $<$<COMPILE_LANGUAGE:CXX>:-mthumb>
    $<$<COMPILE_LANGUAGE:CXX>:-mfpu=fpv5-sp-d16>
    $<$<COMPILE_LANGUAGE:CXX>:-mfloat-abi=hard>
    $<$<COMPILE_LANGUAGE:CXX>:-fno-rtti>
    $<$<COMPILE_LANGUAGE:CXX>:-fno-exceptions>
    $<$<COMPILE_LANGUAGE:CXX>:-mcmse>
    $<$<COMPILE_LANGUAGE:CXX>:-Wall>
    $<$<COMPILE_LANGUAGE:CXX>:-Wextra>
    $<$<COMPILE_LANGUAGE:CXX>:-Oz>
    $<$<COMPILE_LANGUAGE:CXX>:-fdata-sections>
    $<$<COMPILE_LANGUAGE:CXX>:-ffunction-sections>
    $<$<COMPILE_LANGUAGE:CXX>:-fomit-frame-pointer>
    $<$<COMPILE_LANGUAGE:CXX>:-g>
    $<$<COMPILE_LANGUAGE:CXX>:--config=newlib-nano.cfg>
    $<$<COMPILE_LANGUAGE:CXX>:-Wno-implicit-exception-spec-mismatch>
    $<$<COMPILE_LANGUAGE:CXX>:-Wno-unknown-warning-option>
    $<$<COMPILE_LANGUAGE:CXX>:-Wno-unknown-pragmas>
    $<$<COMPILE_LANGUAGE:CXX>:-Wno-vla-cxx-extension>
    $<$<COMPILE_LANGUAGE:CXX>:-fno-lto>
    "$<$<COMPILE_LANGUAGE:ASM>:SHELL:--target=arm-none-eabi -mcpu=cortex-m33>"
    $<$<COMPILE_LANGUAGE:ASM>:-mthumb>
    $<$<COMPILE_LANGUAGE:ASM>:-mfpu=fpv5-sp-d16>
    $<$<COMPILE_LANGUAGE:ASM>:-mfloat-abi=hard>
    $<$<COMPILE_LANGUAGE:ASM>:--config=newlib-nano.cfg>
    "$<$<COMPILE_LANGUAGE:ASM>:SHELL:-x assembler-with-cpp>"
)

set(post_build_command )
set_property(TARGET slc PROPERTY C_STANDARD 17)
set_property(TARGET slc PROPERTY CXX_STANDARD 17)
set_property(TARGET slc PROPERTY CXX_EXTENSIONS OFF)

target_link_options(slc INTERFACE
    "SHELL:--target=arm-none-eabi -mcpu=cortex-m33"
    -mthumb
    -mfpu=fpv5-sp-d16
    -mfloat-abi=hard
    "-T${CMAKE_CURRENT_LIST_DIR}/../autogen/linkerfile.ld"
    -fno-rtti
    -fno-exceptions
    --config=newlib-nano.cfg
    -Oz
    -Wl,-Map=$<TARGET_FILE_DIR:kws_dataset_recorder_efr32mg26>/kws_dataset_recorder_efr32mg26.map
    -nostartfiles
    "SHELL:-Wl,--wrap=_free_r -Wl,--wrap=_malloc_r -Wl,--wrap=_calloc_r -Wl,--wrap=_realloc_r"
    "SHELL:-Wl,--undefined=_Znwj -Wl,--undefined=_Znaj -Wl,--undefined=_ZnwjRKSt9nothrow_t -Wl,--undefined=_ZnajRKSt9nothrow_t -Wl,--undefined=_ZnwjSt11align_val_t -Wl,--undefined=_ZnajSt11align_val_t -Wl,--undefined=_ZnwjSt11align_val_tRKSt9nothrow_t -Wl,--undefined=_ZnajSt11align_val_tRKSt9nothrow_t"
    -Wl,--wrap=main
    -fno-lto
    "SHELL:-Xlinker --gc-sections"
)

# BEGIN_SIMPLICITY_STUDIO_METADATA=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END_SIMPLICITY_STUDIO_METADATA