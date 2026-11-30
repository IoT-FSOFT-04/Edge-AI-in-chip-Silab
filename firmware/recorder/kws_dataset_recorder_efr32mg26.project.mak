####################################################################
# Automatically-generated file. Do not edit!                       #
# Makefile Version 21                                              #
####################################################################

BASE_SDK_PATH = C:/Users/Phong/.silabs/slt/installs/conan/p/simplf21f16a407b39/p
BASE_PKG_PATH = C:/Users/Phong/.silabs/slt/installs
UNAME:=$(shell $(POSIX_TOOL_PATH)uname -s | $(POSIX_TOOL_PATH)sed -e 's/^\(CYGWIN\).*/\1/' | $(POSIX_TOOL_PATH)sed -e 's/^\(MINGW\).*/\1/')
ifeq ($(UNAME),MINGW)
# Translate "C:/super" into "/C/super" for MinGW make.
SDK_PATH := /$(shell $(POSIX_TOOL_PATH)echo $(BASE_SDK_PATH) | sed s/://)
PKG_PATH := /$(shell $(POSIX_TOOL_PATH)echo $(BASE_PKG_PATH) | sed s/://)
endif
SDK_PATH ?= $(BASE_SDK_PATH)
PKG_PATH ?= $(BASE_PKG_PATH)
COPIED_SDK_PATH ?= simplicity_sdk_2026.6.2

# This uses the explicit build rules below
PROJECT_SOURCE_FILES =

C_SOURCE_FILES   += $(filter %.c, $(PROJECT_SOURCE_FILES))
CXX_SOURCE_FILES += $(filter %.cpp, $(PROJECT_SOURCE_FILES))
CXX_SOURCE_FILES += $(filter %.cc, $(PROJECT_SOURCE_FILES))
ASM_SOURCE_FILES += $(filter %.s, $(PROJECT_SOURCE_FILES))
ASM_SOURCE_FILES += $(filter %.S, $(PROJECT_SOURCE_FILES))
LIB_FILES        += $(filter %.a, $(PROJECT_SOURCE_FILES))

C_DEFS += \
 '-DDEBUG_EFM=1' \
 '-DEFR32MG26B510F3200IM68=1' \
 '-DSL_CODE_COMPONENT_SYSTEM=system' \
 '-DHARDWARE_BOARD_DEFAULT_RF_BAND_2400=1' \
 '-DHARDWARE_BOARD_SUPPORTS_1_RF_BAND=1' \
 '-DHARDWARE_BOARD_SUPPORTS_RF_BAND_2400=1' \
 '-DHFXO_FREQ=39000000' \
 '-DSL_BOARD_NAME="BRD2608A"' \
 '-DSL_BOARD_REV="A04"' \
 '-DSL_CODE_COMPONENT_CLOCK_MANAGER=clock_manager' \
 '-DconfigNUM_SDK_THREAD_LOCAL_STORAGE_POINTERS=2' \
 '-D_RTE_=1' \
 '-DSL_COMPONENT_CATALOG_PRESENT=1' \
 '-DSL_CODE_COMPONENT_DEVICE_PERIPHERAL=device_peripheral' \
 '-DSL_CODE_COMPONENT_DMA_CHANNEL=dma_channel' \
 '-DSL_CODE_COMPONENT_DMA_MANAGER=dma_manager' \
 '-DSL_CODE_COMPONENT_GPIO=gpio' \
 '-DSL_CODE_COMPONENT_HAL_COMMON=hal_common' \
 '-DSL_CODE_COMPONENT_HAL_GPIO=hal_gpio' \
 '-DSL_CODE_COMPONENT_HAL_LDMA=hal_ldma' \
 '-DSL_CODE_COMPONENT_HAL_SYSRTC=hal_sysrtc' \
 '-DSL_CODE_COMPONENT_INTERRUPT_MANAGER=interrupt_manager' \
 '-DCMSIS_NVIC_VIRTUAL=1' \
 '-DCMSIS_NVIC_VIRTUAL_HEADER_FILE="cmsis_nvic_virtual.h"' \
 '-DSL_CODE_COMPONENT_MEMORY_MANAGER=memory_manager' \
 '-DSL_CODE_COMPONENT_MICRIUMOS_KERNEL=micriumos_kernel' \
 '-DSL_CODE_COMPONENT_CORE=core' \
 '-DSL_CODE_COMPONENT_SLEEPTIMER=sleeptimer'

ASM_DEFS += \
 '-DDEBUG_EFM=1' \
 '-DEFR32MG26B510F3200IM68=1' \
 '-DSL_CODE_COMPONENT_SYSTEM=system' \
 '-DHARDWARE_BOARD_DEFAULT_RF_BAND_2400=1' \
 '-DHARDWARE_BOARD_SUPPORTS_1_RF_BAND=1' \
 '-DHARDWARE_BOARD_SUPPORTS_RF_BAND_2400=1' \
 '-DHFXO_FREQ=39000000' \
 '-DSL_BOARD_NAME="BRD2608A"' \
 '-DSL_BOARD_REV="A04"' \
 '-DSL_CODE_COMPONENT_CLOCK_MANAGER=clock_manager' \
 '-DconfigNUM_SDK_THREAD_LOCAL_STORAGE_POINTERS=2' \
 '-D_RTE_=1' \
 '-DSL_COMPONENT_CATALOG_PRESENT=1' \
 '-DSL_CODE_COMPONENT_DEVICE_PERIPHERAL=device_peripheral' \
 '-DSL_CODE_COMPONENT_DMA_CHANNEL=dma_channel' \
 '-DSL_CODE_COMPONENT_DMA_MANAGER=dma_manager' \
 '-DSL_CODE_COMPONENT_GPIO=gpio' \
 '-DSL_CODE_COMPONENT_HAL_COMMON=hal_common' \
 '-DSL_CODE_COMPONENT_HAL_GPIO=hal_gpio' \
 '-DSL_CODE_COMPONENT_HAL_LDMA=hal_ldma' \
 '-DSL_CODE_COMPONENT_HAL_SYSRTC=hal_sysrtc' \
 '-DSL_CODE_COMPONENT_INTERRUPT_MANAGER=interrupt_manager' \
 '-DCMSIS_NVIC_VIRTUAL=1' \
 '-DCMSIS_NVIC_VIRTUAL_HEADER_FILE="cmsis_nvic_virtual.h"' \
 '-DSL_CODE_COMPONENT_MEMORY_MANAGER=memory_manager' \
 '-DSL_CODE_COMPONENT_MICRIUMOS_KERNEL=micriumos_kernel' \
 '-DSL_CODE_COMPONENT_CORE=core' \
 '-DSL_CODE_COMPONENT_SLEEPTIMER=sleeptimer'

INCLUDES += \
 -Iconfig \
 -Iautogen \
 -I.. \
 -I$(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Include \
 -I$(SDK_PATH)/platform_core/platform/common/inc \
 -I$(SDK_PATH)/boards/hardware/board/inc \
 -I$(SDK_PATH)/platform_core/platform/service/clock_manager/inc \
 -I$(SDK_PATH)/platform_core/platform/service/clock_manager/src \
 -I$(SDK_PATH)/cmsis/Core/Include \
 -I$(SDK_PATH)/cmsis/Core/Include/m-profile \
 -I$(SDK_PATH)/cmsis/Core/Include/a-profile \
 -I$(SDK_PATH)/cmsis/RTOS2/Include \
 -I$(SDK_PATH)/platform_core/hardware/driver/configuration_over_swo/inc \
 -I$(SDK_PATH)/platform_core/platform/driver/debug/inc \
 -I$(SDK_PATH)/platform_core/platform/service/device_manager/inc \
 -I$(SDK_PATH)/platform_core/platform/service/device_init/inc \
 -I$(SDK_PATH)/platform_core/platform/driver/dma_channel/inc \
 -I$(SDK_PATH)/platform_core/platform/service/dma_manager/inc \
 -I$(SDK_PATH)/platform_core/platform/service/dma_manager/src \
 -I$(SDK_PATH)/platform_core/platform/emlib/inc \
 -I$(SDK_PATH)/platform_core/platform/common/errno_error_codes/inc \
 -I$(SDK_PATH)/platform_core/platform/driver/gpio/inc \
 -I$(SDK_PATH)/platform_core/platform/peripheral/inc \
 -I$(SDK_PATH)/platform_core/platform/service/interrupt_manager/inc \
 -I$(SDK_PATH)/platform_core/platform/service/interrupt_manager/src \
 -I$(SDK_PATH)/platform_core/platform/service/interrupt_manager/inc/arm \
 -I$(SDK_PATH)/platform_core/platform/service/iostream/inc \
 -I$(SDK_PATH)/platform_core/platform/service/memory_manager/inc \
 -I$(SDK_PATH)/platform_core/platform/service/memory_manager/src \
 -I$(SDK_PATH)/boards/hardware/driver/mic/inc \
 -I$(SDK_PATH)/micriumos/platform/micrium_os/common/source \
 -I$(SDK_PATH)/micriumos/platform/micrium_os/common/include \
 -I$(SDK_PATH)/micriumos/platform/micrium_os/cpu/include \
 -I$(SDK_PATH)/micriumos/platform/micrium_os/ports/source \
 -I$(SDK_PATH)/micriumos/platform/micrium_os \
 -I$(SDK_PATH)/micriumos/platform/micrium_os/kernel/source \
 -I$(SDK_PATH)/micriumos/platform/micrium_os/kernel/include \
 -I$(SDK_PATH)/boards/hardware/driver/mx25_flash_shutdown/inc/sl_mx25_flash_shutdown_eusart \
 -I$(SDK_PATH)/platform_core/platform/service/sl_main/inc \
 -I$(SDK_PATH)/platform_core/platform/service/sl_main/src \
 -I$(SDK_PATH)/platform_core/platform/service/sleeptimer/inc \
 -I$(SDK_PATH)/platform_core/platform/service/sleeptimer/src \
 -I$(SDK_PATH)/platform_core/platform/service/udelay/inc

GROUP_START =-Wl,--start-group
GROUP_END =-Wl,--end-group

PROJECT_LIBS = \
 -lstdc++ \
 -lgcc \
 -lc \
 -lm \
 -lnosys

LIBS += $(GROUP_START) $(PROJECT_LIBS) $(GROUP_END)

LIB_FILES += $(filter %.a, $(PROJECT_LIBS))

C_FLAGS += \
 -mcpu=cortex-m33 \
 -mthumb \
 -mfpu=fpv5-sp-d16 \
 -mfloat-abi=hard \
 -std=c18 \
 -mcmse \
 -Wall \
 -Wextra \
 -Os \
 -fdata-sections \
 -ffunction-sections \
 -fomit-frame-pointer \
 -g \
 --specs=nano.specs \
 -mfp16-format=ieee \
 -fno-lto

CXX_FLAGS += \
 -mcpu=cortex-m33 \
 -mthumb \
 -mfpu=fpv5-sp-d16 \
 -mfloat-abi=hard \
 -std=c++17 \
 -fno-rtti \
 -fno-exceptions \
 -mcmse \
 -Wall \
 -Wextra \
 -Os \
 -fdata-sections \
 -ffunction-sections \
 -fomit-frame-pointer \
 -g \
 --specs=nano.specs \
 -mfp16-format=ieee \
 -fno-lto

ASM_FLAGS += \
 -mcpu=cortex-m33 \
 -mthumb \
 -mfpu=fpv5-sp-d16 \
 -mfloat-abi=hard \
 -x assembler-with-cpp

LD_FLAGS += \
 -mcpu=cortex-m33 \
 -mthumb \
 -mfpu=fpv5-sp-d16 \
 -mfloat-abi=hard \
 -T"autogen/linkerfile.ld" \
 --specs=nano.specs \
 -Wl,-Map=$(OUTPUT_DIR)/$(PROJECTNAME).map \
 -Wl,--wrap=_free_r -Wl,--wrap=_malloc_r -Wl,--wrap=_calloc_r -Wl,--wrap=_realloc_r \
 -Wl,--undefined=_Znwj -Wl,--undefined=_Znaj -Wl,--undefined=_ZnwjRKSt9nothrow_t -Wl,--undefined=_ZnajRKSt9nothrow_t -Wl,--undefined=_ZnwjSt11align_val_t -Wl,--undefined=_ZnajSt11align_val_t -Wl,--undefined=_ZnwjSt11align_val_tRKSt9nothrow_t -Wl,--undefined=_ZnajSt11align_val_tRKSt9nothrow_t \
 -Wl,--wrap=main \
 -fno-lto \
 -Wl,--gc-sections


####################################################################
# Pre/Post Build Rules                                             #
####################################################################
pre-build:
	# No pre-build defined

post-build: $(OUTPUT_DIR)/$(PROJECTNAME).out
	# No post-build defined

####################################################################
# SDK Build Rules                                                  #
####################################################################
$(OUTPUT_DIR)/sdk/boards/hardware/board/src/sl_board_control_gpio.o: $(SDK_PATH)/boards/hardware/board/src/sl_board_control_gpio.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/boards/hardware/board/src/sl_board_control_gpio.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/boards/hardware/board/src/sl_board_control_gpio.c
CDEPS += $(OUTPUT_DIR)/sdk/boards/hardware/board/src/sl_board_control_gpio.d
OBJS += $(OUTPUT_DIR)/sdk/boards/hardware/board/src/sl_board_control_gpio.o

$(OUTPUT_DIR)/sdk/boards/hardware/board/src/sl_board_init.o: $(SDK_PATH)/boards/hardware/board/src/sl_board_init.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/boards/hardware/board/src/sl_board_init.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/boards/hardware/board/src/sl_board_init.c
CDEPS += $(OUTPUT_DIR)/sdk/boards/hardware/board/src/sl_board_init.d
OBJS += $(OUTPUT_DIR)/sdk/boards/hardware/board/src/sl_board_init.o

$(OUTPUT_DIR)/sdk/boards/hardware/driver/mic/src/sl_mic_i2s.o: $(SDK_PATH)/boards/hardware/driver/mic/src/sl_mic_i2s.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/boards/hardware/driver/mic/src/sl_mic_i2s.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/boards/hardware/driver/mic/src/sl_mic_i2s.c
CDEPS += $(OUTPUT_DIR)/sdk/boards/hardware/driver/mic/src/sl_mic_i2s.d
OBJS += $(OUTPUT_DIR)/sdk/boards/hardware/driver/mic/src/sl_mic_i2s.o

$(OUTPUT_DIR)/sdk/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.o: $(SDK_PATH)/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.c
CDEPS += $(OUTPUT_DIR)/sdk/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.d
OBJS += $(OUTPUT_DIR)/sdk/boards/hardware/driver/mx25_flash_shutdown/src/sl_mx25_flash_shutdown_eusart/sl_mx25_flash_shutdown.o

$(OUTPUT_DIR)/sdk/cmsis/RTOS2/Source/os_systick.o: $(SDK_PATH)/cmsis/RTOS2/Source/os_systick.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/cmsis/RTOS2/Source/os_systick.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/cmsis/RTOS2/Source/os_systick.c
CDEPS += $(OUTPUT_DIR)/sdk/cmsis/RTOS2/Source/os_systick.d
OBJS += $(OUTPUT_DIR)/sdk/cmsis/RTOS2/Source/os_systick.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/bitmap.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/bitmap.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/bitmap.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/bitmap.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/bitmap.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/bitmap.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/map.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/map.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/map.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/map.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/map.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/map.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/slist.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/slist.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/slist.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/collections/slist.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/slist.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/collections/slist.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/common/common.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/common/common.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/common/common.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/common/common.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/common/common.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/common/common.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/kal/kal_kernel.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/kal/kal_kernel.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/kal/kal_kernel.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/kal/kal_kernel.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/kal/kal_kernel.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/kal/kal_kernel.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_ascii.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_ascii.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_ascii.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_ascii.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_ascii.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_ascii.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_math.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_math.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_math.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_math.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_math.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_math.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_mem.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_mem.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_mem.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_mem.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_mem.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_mem.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_str.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_str.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_str.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/lib/lib_str.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_str.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/lib/lib_str.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/logging/logging.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/logging/logging.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/logging/logging.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/logging/logging.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/logging/logging.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/logging/logging.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/platform_mgr/platform_mgr.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/ring_buf/ring_buf.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/rtos/rtos_err_str.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.o: $(SDK_PATH)/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/common/source/rtos/rtos_utils.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/cpu/source/cpu_core.o: $(SDK_PATH)/micriumos/platform/micrium_os/cpu/source/cpu_core.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/cpu/source/cpu_core.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/cpu/source/cpu_core.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/cpu/source/cpu_core.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/cpu/source/cpu_core.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/cmsis_os2.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/cmsis_os2.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/cmsis_os2.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/cmsis_os2.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/cmsis_os2.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/cmsis_os2.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_cfg_app.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_cfg_app.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_cfg_app.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_cfg_app.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_cfg_app.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_cfg_app.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_core.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_core.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_core.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_core.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_core.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_core.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_dbg.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_dbg.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_dbg.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_dbg.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_dbg.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_dbg.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_flag.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_flag.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_flag.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_flag.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_flag.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_flag.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_mon.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_mon.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_mon.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_mon.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_mon.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_mon.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_msg.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_msg.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_msg.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_msg.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_msg.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_msg.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_mutex.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_mutex.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_mutex.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_mutex.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_mutex.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_mutex.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_prio.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_prio.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_prio.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_prio.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_prio.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_prio.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_q.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_q.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_q.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_q.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_q.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_q.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_sem.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_sem.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_sem.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_sem.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_sem.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_sem.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_stat.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_stat.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_stat.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_stat.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_stat.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_stat.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_task.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_task.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_task.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_task.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_task.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_task.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_time.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_time.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_time.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_time.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_time.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_time.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_tmr.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_tmr.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_tmr.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_tmr.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_tmr.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_tmr.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_var.o: $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_var.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_var.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/kernel/source/os_var.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_var.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/kernel/source/os_var.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.o: $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/generic/arm_cpu_dwt_ts.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.o: $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv7m_cpu_c.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.o: $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.S
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.S'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(ASMFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.S
ASMDEPS_S += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_cpu_a.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.o: $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.S
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.S'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(ASMFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.S
ASMDEPS_S += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_a.o

$(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.o: $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.c
CDEPS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.d
OBJS += $(OUTPUT_DIR)/sdk/micriumos/platform/micrium_os/ports/source/gnu/armv8m_os_cpu_c.o

$(OUTPUT_DIR)/sdk/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.o: $(SDK_PATH)/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/hardware/driver/configuration_over_swo/src/sl_cos.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_assert.o: $(SDK_PATH)/platform_core/platform/common/src/sl_assert.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sl_assert.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sl_assert.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_assert.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_assert.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_cmsis_os2_common.o: $(SDK_PATH)/platform_core/platform/common/src/sl_cmsis_os2_common.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sl_cmsis_os2_common.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sl_cmsis_os2_common.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_cmsis_os2_common.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_cmsis_os2_common.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_core_cortexm.o: $(SDK_PATH)/platform_core/platform/common/src/sl_core_cortexm.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sl_core_cortexm.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sl_core_cortexm.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_core_cortexm.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_core_cortexm.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_slist.o: $(SDK_PATH)/platform_core/platform/common/src/sl_slist.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sl_slist.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sl_slist.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_slist.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_slist.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_string.o: $(SDK_PATH)/platform_core/platform/common/src/sl_string.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sl_string.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sl_string.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_string.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_string.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_syscalls.o: $(SDK_PATH)/platform_core/platform/common/src/sl_syscalls.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sl_syscalls.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sl_syscalls.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_syscalls.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sl_syscalls.o

$(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.o: $(SDK_PATH)/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/common/src/sli_cmsis_os2_ext_task_register.o

$(OUTPUT_DIR)/sdk/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.o: $(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/startup_efr32mg26.o

$(OUTPUT_DIR)/sdk/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.o: $(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/Device/SiliconLabs/EFR32MG26/Source/system_efr32mg26.o

$(OUTPUT_DIR)/sdk/platform_core/platform/driver/debug/src/sl_debug_swo.o: $(SDK_PATH)/platform_core/platform/driver/debug/src/sl_debug_swo.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/driver/debug/src/sl_debug_swo.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/driver/debug/src/sl_debug_swo.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/debug/src/sl_debug_swo.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/debug/src/sl_debug_swo.o

$(OUTPUT_DIR)/sdk/platform_core/platform/driver/dma_channel/src/sl_dma_channel.o: $(SDK_PATH)/platform_core/platform/driver/dma_channel/src/sl_dma_channel.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/driver/dma_channel/src/sl_dma_channel.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/driver/dma_channel/src/sl_dma_channel.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/dma_channel/src/sl_dma_channel.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/dma_channel/src/sl_dma_channel.o

$(OUTPUT_DIR)/sdk/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.o: $(SDK_PATH)/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/dma_channel/src/sl_dma_descriptor_allocator.o

$(OUTPUT_DIR)/sdk/platform_core/platform/driver/gpio/src/sl_gpio.o: $(SDK_PATH)/platform_core/platform/driver/gpio/src/sl_gpio.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/driver/gpio/src/sl_gpio.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/driver/gpio/src/sl_gpio.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/gpio/src/sl_gpio.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/driver/gpio/src/sl_gpio.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_burtc.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_burtc.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_burtc.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_burtc.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_burtc.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_burtc.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_cmu.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_cmu.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_cmu.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_cmu.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_cmu.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_cmu.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_emu.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_emu.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_emu.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_emu.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_emu.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_emu.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_eusart.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_eusart.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_eusart.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_eusart.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_eusart.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_eusart.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_gpio.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_gpio.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_gpio.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_gpio.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_gpio.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_gpio.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_msc.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_msc.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_msc.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_msc.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_msc.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_msc.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_prs.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_prs.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_prs.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_prs.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_prs.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_prs.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_system.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_system.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_system.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_system.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_system.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_system.o

$(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_timer.o: $(SDK_PATH)/platform_core/platform/emlib/src/em_timer.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/emlib/src/em_timer.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/emlib/src/em_timer.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_timer.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/emlib/src/em_timer.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_eusart.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_eusart.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_eusart.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_eusart.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_eusart.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_eusart.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_gpio.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_gpio.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_gpio.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_gpio.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_gpio.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_gpio.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_ldma.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_ldma.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_ldma.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_ldma.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_ldma.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_ldma.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_prs.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_prs.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_prs.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_prs.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_prs.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_prs.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_syscfg.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_syscfg.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_syscfg.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_syscfg.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_syscfg.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_syscfg.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_sysrtc.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_sysrtc.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_sysrtc.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_sysrtc.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_sysrtc.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_sysrtc.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_sysrtc_subsystem.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_system.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_system.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_system.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_system.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_system.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_system.o

$(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_usart.o: $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_usart.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_usart.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/peripheral/src/sl_hal_usart.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_usart.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/peripheral/src/sl_hal_usart.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager.o: $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.o: $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_hal_s2.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.o: $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_init.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.o: $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/clock_manager/src/sl_clock_manager_init_hal_s2.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.o: $(SDK_PATH)/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_init/src/sl_device_init_dcdc_s2.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.o: $(SDK_PATH)/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_init/src/sl_device_init_emu_s2.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.o: $(SDK_PATH)/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/clocks/sl_device_clock_efr32xg26.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.o: $(SDK_PATH)/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/devices/sl_device_peripheral_hal_efr32xg26.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.o: $(SDK_PATH)/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/dma/sl_device_dma_s2.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_clock.o: $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_clock.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_clock.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_clock.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_clock.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_clock.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_dma.o: $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_dma.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_dma.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_dma.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_dma.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_dma.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_gpio.o: $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_gpio.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_gpio.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_gpio.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_gpio.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_gpio.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_peripheral.o: $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_peripheral.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_peripheral.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/device_manager/src/sl_device_peripheral.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_peripheral.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/device_manager/src/sl_device_peripheral.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/dma_manager/src/sl_dma_manager.o: $(SDK_PATH)/platform_core/platform/service/dma_manager/src/sl_dma_manager.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/dma_manager/src/sl_dma_manager.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/dma_manager/src/sl_dma_manager.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/dma_manager/src/sl_dma_manager.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/dma_manager/src/sl_dma_manager.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.o: $(SDK_PATH)/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/dma_manager/src/sl_dma_manager_hal_ldma.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.o: $(SDK_PATH)/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/interrupt_manager/src/sl_interrupt_manager_cortexm.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream.o: $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.o: $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_dmadrv.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_eusart.o: $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_eusart.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_eusart.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_eusart.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_eusart.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_eusart.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_uart.o: $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_uart.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_uart.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/iostream/src/sl_iostream_uart.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_uart.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/iostream/src/sl_iostream_uart.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.cpp
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.cpp'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CXX) $(CXXFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.cpp
CXXDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_cpp.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_dynamic_reservation.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_pool_common.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_region.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sl_memory_manager_retarget.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.o: $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/memory_manager/src/sli_memory_manager_common.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/rtos/main_retarget.o: $(SDK_PATH)/platform_core/platform/service/sl_main/src/rtos/main_retarget.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sl_main/src/rtos/main_retarget.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sl_main/src/rtos/main_retarget.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/rtos/main_retarget.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/rtos/main_retarget.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_init.o: $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_init.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_init.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_init.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_init.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_init.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_init_memory.o: $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_init_memory.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_init_memory.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_init_memory.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_init_memory.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_init_memory.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_kernel.o: $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_kernel.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_kernel.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sl_main/src/sl_main_kernel.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_kernel.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sl_main/src/sl_main_kernel.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.o: $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.o: $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_burtc.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.o: $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_sysrtc.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.o: $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/sleeptimer/src/sl_sleeptimer_hal_timer.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/udelay/src/sl_udelay.o: $(SDK_PATH)/platform_core/platform/service/udelay/src/sl_udelay.c
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/udelay/src/sl_udelay.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/udelay/src/sl_udelay.c
CDEPS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/udelay/src/sl_udelay.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/udelay/src/sl_udelay.o

$(OUTPUT_DIR)/sdk/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.o: $(SDK_PATH)/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.S
	@$(POSIX_TOOL_PATH)echo 'Building $(SDK_PATH)/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.S'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(ASMFLAGS) -c -o $@ $(SDK_PATH)/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.S
ASMDEPS_S += $(OUTPUT_DIR)/sdk/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.d
OBJS += $(OUTPUT_DIR)/sdk/platform_core/platform/service/udelay/src/sl_udelay_armv6m_gcc.o

$(OUTPUT_DIR)/project/_/audio_capture_service.o: ../audio_capture_service.cc
	@$(POSIX_TOOL_PATH)echo 'Building ../audio_capture_service.cc'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CXX) $(CXXFLAGS) -c -o $@ ../audio_capture_service.cc
CXXDEPS += $(OUTPUT_DIR)/project/_/audio_capture_service.d
OBJS += $(OUTPUT_DIR)/project/_/audio_capture_service.o

$(OUTPUT_DIR)/project/app_recorder.o: app_recorder.c
	@$(POSIX_TOOL_PATH)echo 'Building app_recorder.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ app_recorder.c
CDEPS += $(OUTPUT_DIR)/project/app_recorder.d
OBJS += $(OUTPUT_DIR)/project/app_recorder.o

$(OUTPUT_DIR)/project/autogen/sl_board_default_init.o: autogen/sl_board_default_init.c
	@$(POSIX_TOOL_PATH)echo 'Building autogen/sl_board_default_init.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ autogen/sl_board_default_init.c
CDEPS += $(OUTPUT_DIR)/project/autogen/sl_board_default_init.d
OBJS += $(OUTPUT_DIR)/project/autogen/sl_board_default_init.o

$(OUTPUT_DIR)/project/autogen/sl_dma_manager_instances.o: autogen/sl_dma_manager_instances.c
	@$(POSIX_TOOL_PATH)echo 'Building autogen/sl_dma_manager_instances.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ autogen/sl_dma_manager_instances.c
CDEPS += $(OUTPUT_DIR)/project/autogen/sl_dma_manager_instances.d
OBJS += $(OUTPUT_DIR)/project/autogen/sl_dma_manager_instances.o

$(OUTPUT_DIR)/project/autogen/sl_event_handler.o: autogen/sl_event_handler.c
	@$(POSIX_TOOL_PATH)echo 'Building autogen/sl_event_handler.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ autogen/sl_event_handler.c
CDEPS += $(OUTPUT_DIR)/project/autogen/sl_event_handler.d
OBJS += $(OUTPUT_DIR)/project/autogen/sl_event_handler.o

$(OUTPUT_DIR)/project/autogen/sl_iostream_handles.o: autogen/sl_iostream_handles.c
	@$(POSIX_TOOL_PATH)echo 'Building autogen/sl_iostream_handles.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ autogen/sl_iostream_handles.c
CDEPS += $(OUTPUT_DIR)/project/autogen/sl_iostream_handles.d
OBJS += $(OUTPUT_DIR)/project/autogen/sl_iostream_handles.o

$(OUTPUT_DIR)/project/autogen/sl_iostream_init_eusart_instances.o: autogen/sl_iostream_init_eusart_instances.c
	@$(POSIX_TOOL_PATH)echo 'Building autogen/sl_iostream_init_eusart_instances.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ autogen/sl_iostream_init_eusart_instances.c
CDEPS += $(OUTPUT_DIR)/project/autogen/sl_iostream_init_eusart_instances.d
OBJS += $(OUTPUT_DIR)/project/autogen/sl_iostream_init_eusart_instances.o

$(OUTPUT_DIR)/project/main.o: main.c
	@$(POSIX_TOOL_PATH)echo 'Building main.c'
	@$(POSIX_TOOL_PATH)mkdir -p $(@D)
	$(ECHO)$(CC) $(CFLAGS) -c -o $@ main.c
CDEPS += $(OUTPUT_DIR)/project/main.d
OBJS += $(OUTPUT_DIR)/project/main.o

# Automatically-generated Simplicity Studio Metadata
# Please do not edit or delete these lines!
# SIMPLICITY_STUDIO_METADATA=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=END_SIMPLICITY_STUDIO_METADATA
# END OF METADATA