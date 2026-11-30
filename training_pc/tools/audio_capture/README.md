# BRD2608A KWS dataset recorder

The recorder captures raw microphone PCM on the EFR32MG26 and saves it as WAV
files on the PC. The firmware does not run the example `on`/`off` model or LED
control logic. Dataset labels are selected manually in the PC application.

## Audio format and limits

- 16,000 samples/second, mono, signed 16-bit little-endian PCM
- Duration: 100–5,000 ms
- Maximum clip: 80,000 frames / 160,000 PCM bytes
- VCOM: 115200 baud, 8-N-1

The 16 kHz rate matches the active model metadata in the current frontend
configuration; the generated fallback value is not used. The EFR32MG26 linker
configuration provides 512 KiB RAM. The maximum capture buffer uses 160,000
bytes, plus a 2,048-byte I2S ping-pong buffer and a 527-byte packet buffer.
Capture mode does not initialize the example model or Audio Feature Generator.

At 115200 baud, one second of PCM takes at least about 2.8 seconds to transfer.
The firmware therefore captures the complete clip in RAM before transferring
it, with stop-and-wait acknowledgements so a packet is retried rather than
silently discarded.

## Firmware state flow

The firmware starts in `IDLE_MODE` and does not start recording automatically.
The state flow is:

```text
IDLE_MODE
  -> RECORDING_MODE
  -> RECORDING_TRANSFER_MODE
  -> RESTORE_IDLE_MODE
  -> IDLE_MODE
```

Only the recording service owns the microphone. It uses the SDK
`mic_driver` / `mic_i2s_driver` components and `sl_mic_init()`,
`sl_mic_start_streaming()`, `sl_mic_stop()`, and `sl_mic_deinit()`. The DMA
callback only copies a completed chunk into the preallocated clip buffer.
VCOM packet transmission happens in the Micrium task after capture stops.

Build and flash the isolated firmware project in `firmware/recorder/`.
It uses the shared `firmware/audio_capture_service.cc`; `app_recorder.c`
only initializes that service. No microphone, I2S, DMA,
pin, or clock configuration needs to be changed.

## PC setup and use

From `training_pc/`, install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the GUI from the repository root:

```powershell
python training_pc/tools/audio_capture/capture_gui.py
```

Connect the BRD2608A USB cable, select its VCOM COM port, select one of the
eight labels, enter a duration from 100 to 5000 ms, and press **Start
recording**. **Stop recording** ends the active capture early. WAV files are
saved as `training_pc/data/dataset/<LABEL>/<LABEL>_0001.wav`; the next available
number is selected so existing clips are not overwritten. The clip list shows
the selected label's saved WAV files.

Label meanings:

- `BAT_DEN`, `TAT_DEN`, `TANG_DO_SANG`, `GIAM_DO_SANG`, `MO_REM`, `DONG_REM`:
  the six target commands.
- `UNKNOWN`: speech or other audible events that are not one of the target
  commands.
- `SILENCE`: quiet intervals and real room ambience, including fans and air
  conditioning, without a target command.

The GUI queries status on connect and allows manual status queries while idle.
It deliberately does not poll during capture: a status command arriving at the
capture/transfer boundary made older firmware retransmit a packet. The progress
bar shows estimated capture time using a local monotonic clock, starting when
`RECORD_ACCEPTED` arrives. The display shows **ĐANG THU — NÓI NGAY**, elapsed
time and remaining seconds. This estimate includes serial notification delay;
only `RECORD_READY` changes the display to **ĐÃ KẾT THÚC THU** with the actual
captured duration. During transfer, the bar shows verified PCM received instead.
No extra UART commands are sent by the clock. Start is enabled again after firmware
reports IDLE, not just after the PC finishes saving.
The label is selected by the operator and is not inferred by firmware.

## VCOM protocol

Control messages are ASCII lines terminated with LF. Commands are:

```text
RECORD_START,<duration_ms>,<label>
RECORD_STOP
RECORD_STATUS
```

The board reports status using `RECORD_ACCEPTED`, `RECORD_STATUS`,
`RECORD_READY`, `RECORD_DONE`, or `RECORD_ERROR` lines. `RECORD_READY` has the
fields:

```text
RECORD_READY,<sample_rate>,<channels>,<bits>,<frames>,<bytes>,<packet_count>,<clip_crc32>
```

Each binary data packet is:

| Field | Encoding |
|---|---|
| Magic | 4 bytes, ASCII `SLAD` |
| Version | `uint8`, currently `1` |
| Sequence | `uint32` little-endian, starts at `0` |
| Payload length | `uint16` little-endian, up to 512 bytes |
| PCM payload | `payload length` bytes |
| Packet CRC | `uint32` little-endian CRC-32 over header and payload |

After validating a packet, the PC sends `ACK,<sequence>,<packet_crc32>`. A
corrupt, missing, or out-of-order packet is rejected with `NACK,<expected
sequence>`, and the board retries the same packet up to three times. The PC
also checks packet order, packet CRC-32, total byte/frame count, and whole-clip
CRC-32 before writing a WAV and acknowledging `RECORD_DONE`.

The WAV is mono PCM, 16-bit, little-endian, with the sample rate reported by
the board. The receiver rejects incomplete or corrupted clips and does not
write them to the dataset.

## Fix for disconnect after one or two recordings

The old receiver switched to ASCII-only reads after accepting the last packet.
If the board retransmitted that packet (for example, after a delayed status
request was mistaken for a failed ACK), it raised
`Non-text response before RECORD_DONE` and closed the COM port itself.
This message alone does not mean the USB cable physically disconnected.

The updated `transport.py` keeps a single buffered parser for ASCII and binary
messages, reads payload length from each packet header, and acknowledges valid
duplicates without adding their PCM again, including while waiting for DONE.
Partial serial reads survive read timeouts. Whole-clip and packet CRC checks
remain mandatory. Each connection has its own reader, stop flag and event queue.

The firmware ACK waits now ignore unrelated control lines/stale ACKs within a
real elapsed-time deadline. Only the correct NACK or timeout requests a retry.
Partial command/ACK lines are retained across the capture/transfer boundary.
No changes to microphone configuration, sample format or protocol version.

Close the old GUI, then double-click `run_gui.cmd` to use the project virtualenv.
Connect and wait for IDLE before starting. The corrected GUI supports the old
protocol-v1 firmware too. To apply the firmware-side fix, flash the rebuilt
`firmware/recorder/cmake_gcc/build/base/kws_dataset_recorder_efr32mg26.hex`.
If the previous transfer is still timing out, allow a few seconds before reconnecting.

Offline regression checks (from repository root):

```powershell
& training_pc/.venv/Scripts/python.exe -m unittest discover -s training_pc/tests -v
```

These cover 20 consecutive GUI-worker transfers, final-packet retries, short
final packets, CRC failure/retry, fragmented reads and rejected corrupt clips.
The firmware ACK functions are also compiled unchanged in a native test harness
with a simulated UART/clock (`g++` required). They do not replace a repeated
recording test on the physical board.
