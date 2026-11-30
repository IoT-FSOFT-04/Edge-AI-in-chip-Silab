cmake_minimum_required(VERSION 3.25)
project(kws_features LANGUAGES C CXX)
set(CMAKE_C_STANDARD 11)
set(CMAKE_CXX_STANDARD 17)
set(AIML_ROOT "" CACHE PATH "Installed Silicon Labs AIML extension root")
set(SDK_ROOT "" CACHE PATH "Installed Simplicity SDK root")
get_filename_component(FIRMWARE_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/../../../firmware" ABSOLUTE)
foreach(p "${AIML_ROOT}/microfrontend/lib/frontend.c" "${SDK_ROOT}/cmsis_dsp/Source/TransformFunctions/arm_rfft_q15.c")
  if(NOT EXISTS "${p}")
    message(FATAL_ERROR "Missing SDK source: ${p}. Set AIML_ROOT and SDK_ROOT.")
  endif()
endforeach()
# The SDK's desktop FFT header references an absent legacy TFLM path. Select
# its existing CMSIS state declaration in a BUILD-LOCAL header only. No DSP edits.
file(READ "${AIML_ROOT}/inc/dsp/sl_ml_fft.h" fft_header)
set(selector "#if defined(__arm__) || defined(__ICCARM__) || defined(__ARM_ARCH)")
string(FIND "${fft_header}" "${selector}" selector_pos)
if(selector_pos EQUAL -1)
  message(FATAL_ERROR "SDK FFT header changed; review host portability patch")
endif()
string(REPLACE "${selector}" "#if 1 /* HOST PORT: use SDK CMSIS state layout, no DSP change */" fft_header "${fft_header}")
file(MAKE_DIRECTORY "${CMAKE_CURRENT_BINARY_DIR}/host/inc/dsp")
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/host/inc/dsp/sl_ml_fft.h" "${fft_header}")
file(GLOB frontend_sources CONFIGURE_DEPENDS "${AIML_ROOT}/microfrontend/lib/*.c")
set(dsp "${SDK_ROOT}/cmsis_dsp")
set(dsp_sources
  ${dsp}/Source/BasicMathFunctions/arm_shift_q15.c
  ${dsp}/Source/TransformFunctions/arm_rfft_q15.c
  ${dsp}/Source/TransformFunctions/arm_cfft_q15.c
  ${dsp}/Source/TransformFunctions/arm_cfft_radix4_q15.c
  ${dsp}/Source/TransformFunctions/arm_bitreversal.c
  ${dsp}/Source/TransformFunctions/arm_bitreversal2.c
  ${dsp}/Source/CommonTables/arm_common_tables.c
  ${dsp}/Source/CommonTables/arm_const_structs.c)
add_library(silabs_frontend STATIC ${frontend_sources} ${dsp_sources}
  "${AIML_ROOT}/src/dsp/sl_ml_fft.cc"
  "${AIML_ROOT}/feature_generator/audio/src/sl_fe_audio_common.c"
  "${FIRMWARE_ROOT}/autogen/sl_fe_audio_instances.c"
  adapter.c)
target_include_directories(silabs_frontend PUBLIC
  "${CMAKE_CURRENT_BINARY_DIR}/host" "${CMAKE_CURRENT_SOURCE_DIR}/host"
  "${AIML_ROOT}" "${AIML_ROOT}/feature_generator/audio/inc"
  "${SDK_ROOT}/platform_core/platform/common/inc"
  "${dsp}/Include" "${dsp}/PrivateInclude"
  "${FIRMWARE_ROOT}/config" "${FIRMWARE_ROOT}/autogen"
  "${CMAKE_CURRENT_SOURCE_DIR}")
if(CMAKE_C_COMPILER_ID MATCHES "GNU|Clang")
  target_compile_definitions(silabs_frontend PUBLIC __GNUC_PYTHON__)
  target_compile_options(silabs_frontend PRIVATE -fwrapv -fno-strict-aliasing)
endif()
add_executable(kws_features main.cpp)
target_link_libraries(kws_features PRIVATE silabs_frontend)
if(MINGW)
  target_link_options(kws_features PRIVATE -static -municode)
endif()
# Record the actual source/header inputs, including SDK and generated config.
file(GLOB_RECURSE sdk_headers
  "${AIML_ROOT}/microfrontend/lib/*.h"
  "${AIML_ROOT}/feature_generator/audio/inc/*.h"
  "${dsp}/Include/*.h" "${dsp}/PrivateInclude/*.h")
set(provenance_files ${frontend_sources} ${dsp_sources} ${sdk_headers}
  "${AIML_ROOT}/src/dsp/sl_ml_fft.cc" "${AIML_ROOT}/inc/dsp/sl_ml_fft.h"
  "${AIML_ROOT}/feature_generator/audio/src/sl_fe_audio_common.c"
  "${FIRMWARE_ROOT}/autogen/sl_fe_audio_instances.c"
  "${FIRMWARE_ROOT}/autogen/sl_fe_audio_instances.h"
  "${FIRMWARE_ROOT}/autogen/keyword_spotting_on_off_v2_generated_parameters.h"
  "${FIRMWARE_ROOT}/config/sl_fe_audio_keyword_spotting_on_off_v2_config.h"
  "${CMAKE_CURRENT_SOURCE_DIR}/adapter.c"
  "${CMAKE_CURRENT_SOURCE_DIR}/adapter.h"
  "${CMAKE_CURRENT_SOURCE_DIR}/profile.h"
  "${CMAKE_CURRENT_SOURCE_DIR}/main.cpp"
  "${CMAKE_CURRENT_SOURCE_DIR}/CMakeLists.txt"
  "${CMAKE_CURRENT_SOURCE_DIR}/host/sl_component_catalog.h"
  "${SDK_ROOT}/platform_core/platform/common/inc/sl_status.h")
list(REMOVE_DUPLICATES provenance_files)
file(WRITE "${CMAKE_CURRENT_BINARY_DIR}/sources.sha256" "")
foreach(p IN LISTS provenance_files)
  file(SHA256 "${p}" digest)
  file(APPEND "${CMAKE_CURRENT_BINARY_DIR}/sources.sha256" "${digest}  ${p}\n")
endforeach()
