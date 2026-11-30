/***************************************************************************//**
 * @file
 * @brief BRD2608A recording service for the KWS dataset.
 *******************************************************************************
 * # License
 * <b>Copyright 2021 Silicon Laboratories Inc. www.silabs.com</b>
 *******************************************************************************
 *
 * The licensor of this software is Silicon Laboratories Inc. Your use of this
 * software is governed by the terms of Silicon Labs Master Software License
 * Agreement (MSLA) available at
 * www.silabs.com/about-us/legal/master-software-license-agreement. This
 * software is distributed to you in Source Code format and is governed by the
 * sections of the MSLA applicable to Source Code.
 *
 ******************************************************************************/

#include "audio_capture_service.h"
#include "config/audio_capture_config.h"

#include "em_assert.h"
#include "os.h"
#include "sl_component_catalog.h"
#include "sl_iostream.h"
#include "sl_iostream_init_eusart_instances.h"
#include "sl_iostream_uart.h"
#include "sl_mic.h"
#include "sl_sleeptimer.h"
#include "sl_status.h"

#include <cstddef>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

#define RECORDING_TASK_STACK_SIZE 768U
#define RECORDING_TASK_PRIORITY 20U
#define RECORDING_LINE_MAX_LENGTH 64U
#define RECORDING_ACK_TIMEOUT_MS 1000U
#define RECORDING_MAX_RETRIES 3U
#define RECORDING_TIMEOUT_MARGIN_MS 2000U

enum class RecordingState : uint8_t {
  IDLE_MODE,
  RECORDING_MODE,
  RECORDING_TRANSFER_MODE,
  RESTORE_IDLE_MODE,
  FAULT_MODE
};

static OS_TCB recording_task_tcb;
static CPU_STK recording_task_stack[RECORDING_TASK_STACK_SIZE];

static int16_t recording_pcm[AUDIO_CAPTURE_MAX_FRAMES];
static int16_t microphone_stream_buffer[2U * AUDIO_CAPTURE_STREAM_CHUNK_FRAMES];
static uint8_t packet_buffer[AUDIO_CAPTURE_PACKET_HEADER_SIZE
                             + AUDIO_CAPTURE_PACKET_DATA_SIZE
                             + AUDIO_CAPTURE_PACKET_CRC_SIZE];

static volatile uint32_t recording_frames;
static volatile bool recording_active;
static volatile bool recording_complete;
static volatile bool recording_callback_error;
static volatile bool recording_stop_requested;
static volatile bool serial_read_error;
static uint32_t recording_target_frames;
static uint32_t recording_start_tick;
static uint32_t recording_duration_ms;
static char recording_label[AUDIO_CAPTURE_LABEL_MAX_LENGTH];
static RecordingState recording_state = RecordingState::IDLE_MODE;

static char command_line[RECORDING_LINE_MAX_LENGTH];
static size_t command_line_length;

static void recording_task(void *arg);
static void microphone_buffer_ready_callback(const void *buffer, uint32_t n_frames);

static void delay_one_ms(void)
{
  RTOS_ERR err;
  OSTimeDlyHMSM(0U, 0U, 0U, 1U, OS_OPT_TIME_DLY, &err);
  EFM_ASSERT(RTOS_ERR_CODE_GET(err) == RTOS_ERR_NONE);
}

static sl_status_t write_serial(const void *data, size_t length)
{
  return sl_iostream_write(sl_iostream_vcom_handle, data, length);
}

static sl_status_t write_line(const char *line)
{
  return write_serial(line, strlen(line));
}

static void report_error(const char *reason)
{
  char line[RECORDING_LINE_MAX_LENGTH];
  const int length = snprintf(line, sizeof(line), "RECORD_ERROR,%s\r\n", reason);
  if (length > 0 && static_cast<size_t>(length) < sizeof(line)) {
    (void)write_serial(line, static_cast<size_t>(length));
  }
}

static const char *state_name(RecordingState state)
{
  switch (state) {
    case RecordingState::IDLE_MODE:
      return "IDLE_MODE";
    case RecordingState::RECORDING_MODE:
      return "RECORDING_MODE";
    case RecordingState::RECORDING_TRANSFER_MODE:
      return "RECORDING_TRANSFER_MODE";
    case RecordingState::RESTORE_IDLE_MODE:
      return "RESTORE_IDLE_MODE";
    case RecordingState::FAULT_MODE:
      return "FAULT_MODE";
    default:
      return "INVALID_MODE";
  }
}

static uint32_t crc32_update(uint32_t crc, const uint8_t *data, size_t length)
{
  for (size_t index = 0U; index < length; ++index) {
    crc ^= data[index];
    for (uint8_t bit = 0U; bit < 8U; ++bit) {
      const uint32_t mask = 0U - (crc & 1U);
      crc = (crc >> 1U) ^ (0xEDB88320UL & mask);
    }
  }
  return crc;
}

static uint32_t crc32(const uint8_t *data, size_t length)
{
  return ~crc32_update(0xFFFFFFFFUL, data, length);
}

static void write_u16_le(uint8_t *output, uint16_t value)
{
  output[0] = static_cast<uint8_t>(value);
  output[1] = static_cast<uint8_t>(value >> 8U);
}

static void write_u32_le(uint8_t *output, uint32_t value)
{
  output[0] = static_cast<uint8_t>(value);
  output[1] = static_cast<uint8_t>(value >> 8U);
  output[2] = static_cast<uint8_t>(value >> 16U);
  output[3] = static_cast<uint8_t>(value >> 24U);
}

static bool is_valid_label(const char *label)
{
  static const char *const labels[] = {
    "BAT_DEN",
    "TAT_DEN",
    "TANG_DO_SANG",
    "GIAM_DO_SANG",
    "MO_REM",
    "DONG_REM",
    "UNKNOWN",
    "SILENCE"
  };

  for (const char *candidate : labels) {
    if (strcmp(label, candidate) == 0) {
      return true;
    }
  }
  return false;
}

static sl_status_t start_recording(uint32_t duration_ms, const char *label)
{
  if (recording_state != RecordingState::IDLE_MODE) {
    return SL_STATUS_INVALID_STATE;
  }
  if (duration_ms < AUDIO_CAPTURE_MIN_DURATION_MS
      || duration_ms > AUDIO_CAPTURE_MAX_DURATION_MS
      || !is_valid_label(label)) {
    return SL_STATUS_INVALID_PARAMETER;
  }

  recording_duration_ms = duration_ms;
  recording_target_frames =
      (AUDIO_CAPTURE_SAMPLE_RATE_HZ * duration_ms) / 1000U;
  if (recording_target_frames == 0U
      || recording_target_frames > AUDIO_CAPTURE_MAX_FRAMES) {
    return SL_STATUS_INVALID_PARAMETER;
  }

  const size_t label_length = strlen(label);
  if (label_length >= sizeof(recording_label)) {
    return SL_STATUS_INVALID_PARAMETER;
  }
  memcpy(recording_label, label, label_length + 1U);

  recording_frames = 0U;
  recording_complete = false;
  recording_callback_error = false;
  recording_stop_requested = false;
  recording_active = true;

  sl_status_t status =
      sl_mic_init(AUDIO_CAPTURE_SAMPLE_RATE_HZ, AUDIO_CAPTURE_CHANNELS);
  if (status != SL_STATUS_OK) {
    recording_active = false;
    recording_state = RecordingState::FAULT_MODE;
    return status;
  }

  status = sl_mic_start_streaming(microphone_stream_buffer,
                                 AUDIO_CAPTURE_STREAM_CHUNK_FRAMES,
                                 microphone_buffer_ready_callback);
  if (status != SL_STATUS_OK) {
    recording_active = false;
    if (sl_mic_deinit() != SL_STATUS_OK) {
      recording_state = RecordingState::FAULT_MODE;
    }
    return status;
  }

  recording_start_tick = sl_sleeptimer_get_tick_count();
  recording_state = RecordingState::RECORDING_MODE;

  char line[RECORDING_LINE_MAX_LENGTH];
  const int length = snprintf(line,
                              sizeof(line),
                              "RECORD_ACCEPTED,%lu,1,16,%lu,%s\r\n",
                              static_cast<unsigned long>(AUDIO_CAPTURE_SAMPLE_RATE_HZ),
                              static_cast<unsigned long>(recording_target_frames),
                              recording_label);
  if (length <= 0 || static_cast<size_t>(length) >= sizeof(line)) {
    recording_active = false;
    (void)sl_mic_stop();
    if (sl_mic_deinit() != SL_STATUS_OK) {
      recording_state = RecordingState::FAULT_MODE;
    } else {
      recording_state = RecordingState::IDLE_MODE;
    }
    return SL_STATUS_FAIL;
  }
  status = write_serial(line, static_cast<size_t>(length));
  if (status != SL_STATUS_OK) {
    recording_active = false;
    (void)sl_mic_stop();
    recording_state = sl_mic_deinit() == SL_STATUS_OK
        ? RecordingState::RESTORE_IDLE_MODE
        : RecordingState::FAULT_MODE;
  }
  return status;
}

static void microphone_buffer_ready_callback(const void *buffer, uint32_t n_frames)
{
  if (!recording_active) {
    return;
  }
  if (buffer == nullptr || n_frames == 0U) {
    recording_callback_error = true;
    recording_active = false;
    return;
  }

  const uint32_t frames_remaining = recording_target_frames - recording_frames;
  const uint32_t frames_to_copy =
      n_frames < frames_remaining ? n_frames : frames_remaining;
  memcpy(&recording_pcm[recording_frames],
         buffer,
         static_cast<size_t>(frames_to_copy) * sizeof(int16_t));
  recording_frames += frames_to_copy;

  if (recording_frames >= recording_target_frames) {
    recording_active = false;
    recording_complete = true;
  }
}

static bool read_serial_character(char *character)
{
  uint8_t input = 0U;
  size_t bytes_read = 0U;
  const sl_status_t status =
      sl_iostream_read(sl_iostream_vcom_handle, &input, sizeof(input), &bytes_read);
  if (status == SL_STATUS_EMPTY || (status == SL_STATUS_OK && bytes_read == 0U)) {
    return false;
  }
  if (status != SL_STATUS_OK || bytes_read != 1U) {
    serial_read_error = true;
    return false;
  }
  *character = static_cast<char>(input);
  return true;
}

static void handle_command(const char *line)
{
  if (strcmp(line, "RECORD_STATUS") == 0) {
    char response[RECORDING_LINE_MAX_LENGTH];
    const int length = snprintf(response,
                                sizeof(response),
                                "RECORD_STATUS,%s,%lu,%lu\r\n",
                                state_name(recording_state),
                                static_cast<unsigned long>(recording_frames),
                                static_cast<unsigned long>(recording_target_frames));
    if (length > 0 && static_cast<size_t>(length) < sizeof(response)) {
      (void)write_serial(response, static_cast<size_t>(length));
    }
    return;
  }

  if (strcmp(line, "RECORD_STOP") == 0) {
    if (recording_state != RecordingState::RECORDING_MODE) {
      report_error("NOT_RECORDING");
    } else {
      recording_stop_requested = true;
    }
    return;
  }

  static const char start_prefix[] = "RECORD_START,";
  if (strncmp(line, start_prefix, sizeof(start_prefix) - 1U) == 0) {
    const char *arguments = line + sizeof(start_prefix) - 1U;
    char *end = nullptr;
    const unsigned long duration_ms = strtoul(arguments, &end, 10);
    char label[AUDIO_CAPTURE_LABEL_MAX_LENGTH];
    if (end == arguments || *end != ','
        || duration_ms > UINT32_MAX) {
      report_error("INVALID_START_COMMAND");
      return;
    }
    ++end;
    const size_t label_length = strlen(end);
    if (label_length == 0U || label_length >= sizeof(label)
        || strchr(end, ',') != nullptr) {
      report_error("INVALID_START_COMMAND");
      return;
    }
    memcpy(label, end, label_length + 1U);

    const sl_status_t status =
        start_recording(static_cast<uint32_t>(duration_ms), label);
    if (status != SL_STATUS_OK) {
      report_error(status == SL_STATUS_INVALID_STATE
                   ? "BUSY"
                   : "INVALID_START_REQUEST");
    }
    return;
  }

  if (line[0] != '\0') {
    report_error("UNKNOWN_COMMAND");
  }
}

static void service_serial_commands(void)
{
  char character = '\0';
  while (read_serial_character(&character)) {
    if (character == '\r') {
      continue;
    }
    if (character == '\n') {
      command_line[command_line_length] = '\0';
      handle_command(command_line);
      command_line_length = 0U;
      continue;
    }

    if (command_line_length + 1U >= sizeof(command_line)) {
      command_line_length = 0U;
      report_error("COMMAND_TOO_LONG");
      continue;
    }
    command_line[command_line_length++] = character;
  }
}

static bool read_line_with_timeout(char *line, size_t capacity, uint32_t timeout_ms)
{
  // Share the partial line with service_serial_commands(): a command may start
  // before capture completes and finish while the transfer is waiting for ACK.
  const uint32_t start_tick = sl_sleeptimer_get_tick_count();
  while (sl_sleeptimer_tick_to_ms(sl_sleeptimer_get_tick_count() - start_tick) < timeout_ms) {
    char character = '\0';
    while (read_serial_character(&character)) {
      if (character == '\r') {
        continue;
      }
      if (character == '\n') {
        if (command_line_length >= capacity) {
          command_line_length = 0U;
          return false;
        }
        memcpy(line, command_line, command_line_length);
        line[command_line_length] = '\0';
        command_line_length = 0U;
        return true;
      }
      if (command_line_length + 1U >= sizeof(command_line)) {
        command_line_length = 0U;
        return false;
      }
      command_line[command_line_length++] = character;
    }
    delay_one_ms();
  }
  // Preserve an incomplete ACK for the next wait; never interpret its suffix
  // as a fresh command after a timeout.
  return false;
}

static bool wait_for_packet_ack(uint32_t sequence, uint32_t packet_crc)
{
  char line[RECORDING_LINE_MAX_LENGTH];
  const uint32_t start_tick = sl_sleeptimer_get_tick_count();
  while (true) {
    const uint32_t elapsed_ms =
        sl_sleeptimer_tick_to_ms(sl_sleeptimer_get_tick_count() - start_tick);
    if (elapsed_ms >= RECORDING_ACK_TIMEOUT_MS
        || !read_line_with_timeout(line, sizeof(line), RECORDING_ACK_TIMEOUT_MS - elapsed_ms)) {
      return false;
    }
    unsigned long ack_sequence = 0UL;
    unsigned long ack_crc = 0UL;
    int consumed = 0;
    if (sscanf(line, "ACK,%lu,%lu%n", &ack_sequence, &ack_crc, &consumed) == 2
        && line[consumed] == '\0'
        && ack_sequence == sequence && ack_crc == packet_crc) {
      return true;
    }
    consumed = 0;
    if (sscanf(line, "NACK,%lu%n", &ack_sequence, &consumed) == 1
        && line[consumed] == '\0' && ack_sequence == sequence) {
      return false;
    }
    // Ignore delayed status/stop commands and stale ACKs within the SAME
    // deadline. Do not inject ASCII status into the binary packet stream.
  }
}

static bool wait_for_done_ack(uint32_t clip_crc)
{
  char line[RECORDING_LINE_MAX_LENGTH];
  const uint32_t start_tick = sl_sleeptimer_get_tick_count();
  const uint32_t timeout_ms = RECORDING_MAX_RETRIES * RECORDING_ACK_TIMEOUT_MS;
  while (true) {
    const uint32_t elapsed_ms =
        sl_sleeptimer_tick_to_ms(sl_sleeptimer_get_tick_count() - start_tick);
    if (elapsed_ms >= timeout_ms
        || !read_line_with_timeout(line, sizeof(line), timeout_ms - elapsed_ms)) {
      return false;
    }
    unsigned long ack_crc = 0UL;
    int consumed = 0;
    if (sscanf(line, "ACK_DONE,%lu%n", &ack_crc, &consumed) == 1
        && line[consumed] == '\0' && ack_crc == clip_crc) {
      return true;
    }
    // Late packet ACKs and status requests must not consume the final-ACK budget.
  }
}

static bool send_data_packet(uint32_t sequence,
                             const uint8_t *payload,
                             uint16_t payload_length)
{
  memcpy(packet_buffer, "SLAD", 4U);
  packet_buffer[4] = AUDIO_CAPTURE_PROTOCOL_VERSION;
  write_u32_le(&packet_buffer[5], sequence);
  write_u16_le(&packet_buffer[9], payload_length);
  memcpy(&packet_buffer[AUDIO_CAPTURE_PACKET_HEADER_SIZE], payload, payload_length);

  const size_t packet_content_size =
      AUDIO_CAPTURE_PACKET_HEADER_SIZE + static_cast<size_t>(payload_length);
  const uint32_t packet_crc = crc32(packet_buffer, packet_content_size);
  write_u32_le(&packet_buffer[packet_content_size], packet_crc);

  for (uint32_t attempt = 0U; attempt < RECORDING_MAX_RETRIES; ++attempt) {
    const sl_status_t status =
        write_serial(packet_buffer, packet_content_size + AUDIO_CAPTURE_PACKET_CRC_SIZE);
    if (status != SL_STATUS_OK) {
      return false;
    }
    if (wait_for_packet_ack(sequence, packet_crc)) {
      return true;
    }
  }
  return false;
}

static void transfer_recording(void)
{
  recording_state = RecordingState::RECORDING_TRANSFER_MODE;
  const uint32_t frame_count = recording_frames;
  const uint32_t payload_bytes = frame_count * sizeof(int16_t);
  if (frame_count == 0U || payload_bytes == 0U) {
    report_error("EMPTY_RECORDING");
    recording_state = RecordingState::RESTORE_IDLE_MODE;
    return;
  }

  const uint8_t *audio_bytes = reinterpret_cast<const uint8_t *>(recording_pcm);
  const uint32_t clip_crc = crc32(audio_bytes, payload_bytes);
  const uint32_t packet_count =
      (payload_bytes + AUDIO_CAPTURE_PACKET_DATA_SIZE - 1U)
      / AUDIO_CAPTURE_PACKET_DATA_SIZE;

  char line[RECORDING_LINE_MAX_LENGTH];
  int length = snprintf(line,
                        sizeof(line),
                        "RECORD_READY,%lu,1,16,%lu,%lu,%lu,%lu\r\n",
                        static_cast<unsigned long>(AUDIO_CAPTURE_SAMPLE_RATE_HZ),
                        static_cast<unsigned long>(frame_count),
                        static_cast<unsigned long>(payload_bytes),
                        static_cast<unsigned long>(packet_count),
                        static_cast<unsigned long>(clip_crc));
  if (length <= 0 || static_cast<size_t>(length) >= sizeof(line)
      || write_serial(line, static_cast<size_t>(length)) != SL_STATUS_OK) {
    report_error("TRANSFER_START_FAILED");
    recording_state = RecordingState::RESTORE_IDLE_MODE;
    return;
  }

  uint32_t offset = 0U;
  uint32_t sequence = 0U;
  while (offset < payload_bytes) {
    uint32_t remaining = payload_bytes - offset;
    uint16_t chunk_size = static_cast<uint16_t>(
        remaining < AUDIO_CAPTURE_PACKET_DATA_SIZE
        ? remaining
        : AUDIO_CAPTURE_PACKET_DATA_SIZE);

    if (!send_data_packet(sequence,
                          &audio_bytes[offset],
                          chunk_size)) {
      report_error("PACKET_RETRY_LIMIT");
      recording_state = RecordingState::RESTORE_IDLE_MODE;
      return;
    }

    offset += chunk_size;
    ++sequence;
  }

  length = snprintf(line,
                    sizeof(line),
                    "RECORD_DONE,%lu,%lu,%lu\r\n",
                    static_cast<unsigned long>(frame_count),
                    static_cast<unsigned long>(payload_bytes),
                    static_cast<unsigned long>(clip_crc));
  if (length <= 0 || static_cast<size_t>(length) >= sizeof(line)
      || write_serial(line, static_cast<size_t>(length)) != SL_STATUS_OK
      || !wait_for_done_ack(clip_crc)) {
    report_error("FINAL_ACK_TIMEOUT");
  }

  recording_state = RecordingState::RESTORE_IDLE_MODE;
}

static bool stop_microphone(void)
{
  recording_active = false;
  const sl_status_t stop_status = sl_mic_stop();
  const sl_status_t deinit_status = sl_mic_deinit();
  if (stop_status != SL_STATUS_OK || deinit_status != SL_STATUS_OK) {
    report_error("MICROPHONE_STOP_FAILED");
  }
  return deinit_status == SL_STATUS_OK;
}

static void complete_recording(void)
{
  if (!stop_microphone()) {
    recording_state = RecordingState::FAULT_MODE;
    return;
  }

  if (recording_callback_error) {
    report_error("MICROPHONE_CALLBACK_ERROR");
    recording_state = RecordingState::RESTORE_IDLE_MODE;
    return;
  }

  transfer_recording();
}

static void process_recording_state(void)
{
  if (recording_state != RecordingState::RECORDING_MODE) {
    return;
  }

  const uint32_t elapsed_ticks =
      sl_sleeptimer_get_tick_count() - recording_start_tick;
  const uint32_t elapsed_ms = sl_sleeptimer_tick_to_ms(elapsed_ticks);
  const bool timed_out =
      elapsed_ms > recording_duration_ms + RECORDING_TIMEOUT_MARGIN_MS;

  if (recording_complete || recording_stop_requested || timed_out
      || recording_callback_error) {
    if (timed_out && !recording_complete && !recording_stop_requested) {
      report_error("CAPTURE_TIMEOUT");
    }
    complete_recording();
  }
}

static void restore_idle_mode(void)
{
  if (recording_state == RecordingState::FAULT_MODE) {
    return;
  }
  recording_state = RecordingState::RESTORE_IDLE_MODE;
  recording_active = false;
  recording_stop_requested = false;
  recording_complete = false;
  recording_callback_error = false;
  recording_frames = 0U;
  recording_target_frames = 0U;
  recording_state = RecordingState::IDLE_MODE;
  (void)write_line("RECORD_STATUS,IDLE_MODE,0,0\r\n");
}

extern "C" void audio_capture_service_init(void)
{
  RTOS_ERR err;
  char task_name[] = "KWS dataset recorder";

  OSTaskCreate(&recording_task_tcb,
               task_name,
               recording_task,
               DEF_NULL,
               RECORDING_TASK_PRIORITY,
               &recording_task_stack[0],
               RECORDING_TASK_STACK_SIZE / 10U,
               RECORDING_TASK_STACK_SIZE,
               0U,
               0U,
               DEF_NULL,
               OS_OPT_TASK_STK_CLR,
               &err);

  EFM_ASSERT(RTOS_ERR_CODE_GET(err) == RTOS_ERR_NONE);
}

static void recording_task(void *arg)
{
  (void)arg;

#if defined(SL_CATALOG_KERNEL_PRESENT)
  // Keep serial polling non-blocking so recording timeouts and packet ACK timeouts run on schedule.
  sl_iostream_uart_set_read_block(sl_iostream_uart_vcom_handle, false);
#endif

  while (true) {
    service_serial_commands();
    if (serial_read_error) {
      serial_read_error = false;
      report_error("VCOM_READ_FAILED");
    }
    process_recording_state();
    if (recording_state == RecordingState::RESTORE_IDLE_MODE) {
      restore_idle_mode();
    }
    delay_one_ms();
  }
}
