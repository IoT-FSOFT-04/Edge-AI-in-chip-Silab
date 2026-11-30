#!/usr/bin/env python
"""GUI for recording labeled KWS clips from a BRD2608A over VCOM."""

from __future__ import annotations

import queue
import threading
import time
import tkinter as tk
import wave
from pathlib import Path
from tkinter import messagebox, ttk

import serial
import yaml
from serial.tools import list_ports

from protocol import (
    ProtocolError,
    RecordingMetadata,
    next_clip_path,
    parse_record_ready,
    write_wav_exclusive,
)

from transport import Packet, WireReader, receive_clip


REPOSITORY_ROOT = Path(__file__).resolve().parents[3]
CLASSES_FILE = REPOSITORY_ROOT / "training_pc" / "config" / "classes.yaml"
DATASET_DIR = REPOSITORY_ROOT / "training_pc" / "data" / "dataset"
BAUD_RATE = 115200
SERIAL_TIMEOUT_SECONDS = 0.1
PACKET_TIMEOUT_SECONDS = 5.0
MAX_PACKET_RETRIES = 3


def load_labels() -> list[str]:
    with CLASSES_FILE.open("r", encoding="utf-8") as config_file:
        config = yaml.safe_load(config_file)
    labels = config.get("classes") if isinstance(config, dict) else None
    expected = [
        "BAT_DEN",
        "TAT_DEN",
        "TANG_DO_SANG",
        "GIAM_DO_SANG",
        "MO_REM",
        "DONG_REM",
        "UNKNOWN",
        "SILENCE",
    ]
    if labels != expected:
        raise ValueError(f"{CLASSES_FILE} must contain the eight project labels in order")
    return labels


def save_clip(
    label: str,
    pcm_data: bytes,
    metadata: RecordingMetadata,
) -> Path:
    while True:
        output_path = next_clip_path(DATASET_DIR, label)
        try:
            write_wav_exclusive(
                output_path,
                pcm_data,
                metadata.sample_rate_hz,
                metadata.channels,
                metadata.bits_per_sample,
            )
            return output_path
        except FileExistsError:
            continue


class CaptureGui:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("BRD2608A KWS Dataset Recorder")
        self.root.geometry("680x520")
        self.labels = load_labels()
        self.events: queue.Queue[tuple] = queue.Queue()
        self.serial_connection: serial.Serial | None = None
        self.reader_thread: threading.Thread | None = None
        self.reader_stop = threading.Event()
        self.write_lock = threading.Lock()
        self.transferring = threading.Event()
        self.state = "DISCONNECTED"
        self.recording_label = self.labels[0]
        self.target_bytes = 0
        self.capture_started_at: float | None = None
        self.capture_duration_seconds = 0.0

        self.port_var = tk.StringVar()
        self.label_var = tk.StringVar(value=self.labels[0])
        self.duration_var = tk.StringVar(value="2000")
        self.status_var = tk.StringVar(value="Disconnected")
        self.progress_var = tk.DoubleVar(value=0.0)
        self.capture_time_var = tk.StringVar(value="Sẵn sàng — nhấn Start recording để thu")

        self._build_widgets()
        self.refresh_ports()
        self.refresh_clips()
        self.root.after(50, self._drain_events)
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def _build_widgets(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill=tk.BOTH, expand=True)
        container.columnconfigure(1, weight=1)

        ttk.Label(container, text="VCOM port").grid(row=0, column=0, sticky="w")
        self.port_combo = ttk.Combobox(
            container, textvariable=self.port_var, state="readonly", width=18
        )
        self.port_combo.grid(row=0, column=1, sticky="w", padx=8, pady=4)
        ttk.Button(container, text="Refresh", command=self.refresh_ports).grid(
            row=0, column=2, padx=4
        )
        self.connect_button = ttk.Button(
            container, text="Connect", command=self.connect
        )
        self.connect_button.grid(row=0, column=3, padx=4)

        ttk.Label(container, text="Label").grid(row=1, column=0, sticky="w")
        self.label_combo = ttk.Combobox(
            container, textvariable=self.label_var, values=self.labels, state="readonly"
        )
        self.label_combo.grid(row=1, column=1, sticky="ew", padx=8, pady=4)
        self.label_combo.bind("<<ComboboxSelected>>", lambda _event: self.refresh_clips())

        ttk.Label(container, text="Duration (ms, 100-5000)").grid(
            row=2, column=0, sticky="w"
        )
        self.duration_entry = ttk.Entry(container, textvariable=self.duration_var, width=12)
        self.duration_entry.grid(row=2, column=1, sticky="w", padx=8, pady=4)

        controls = ttk.Frame(container)
        controls.grid(row=3, column=0, columnspan=4, sticky="ew", pady=(8, 4))
        self.start_button = ttk.Button(
            controls, text="Start recording", command=self.start_recording, state=tk.DISABLED
        )
        self.start_button.pack(side=tk.LEFT, padx=(0, 6))
        self.stop_button = ttk.Button(
            controls, text="Stop recording", command=self.stop_recording, state=tk.DISABLED
        )
        self.stop_button.pack(side=tk.LEFT, padx=6)
        self.status_button = ttk.Button(
            controls, text="Get status", command=lambda: self.send_command("RECORD_STATUS")
        )
        self.status_button.pack(side=tk.LEFT, padx=6)

        ttk.Label(container, textvariable=self.status_var).grid(
            row=4, column=0, columnspan=4, sticky="w", pady=6
        )
        ttk.Label(
            container, textvariable=self.capture_time_var,
            font=("Segoe UI", 11, "bold"), wraplength=640,
        ).grid(row=5, column=0, columnspan=4, sticky="w", pady=(2, 8))
        self.progress = ttk.Progressbar(
            container, variable=self.progress_var, maximum=100, mode="determinate"
        )
        self.progress.grid(row=6, column=0, columnspan=4, sticky="new", pady=(0, 8))

        ttk.Label(container, text="Saved clips").grid(
            row=7, column=0, columnspan=4, sticky="w"
        )
        self.clip_list = tk.Listbox(container, height=12)
        self.clip_list.grid(row=8, column=0, columnspan=4, sticky="nsew", pady=(4, 0))
        container.rowconfigure(8, weight=1)

    def refresh_ports(self) -> None:
        ports = [port.device for port in list_ports.comports()]
        self.port_combo["values"] = ports
        if ports and self.port_var.get() not in ports:
            self.port_var.set(ports[0])

    def connect(self) -> None:
        if self.serial_connection is not None:
            self.close_connection()
            return
        port = self.port_var.get()
        if not port:
            messagebox.showerror("VCOM", "Select a COM port first.")
            return
        try:
            connection = serial.Serial(
                port=port,
                baudrate=BAUD_RATE,
                timeout=SERIAL_TIMEOUT_SECONDS,
                write_timeout=2.0,
            )
            connection.reset_input_buffer()
        except serial.SerialException as error:
            messagebox.showerror("VCOM connection failed", str(error))
            return

        self.serial_connection = connection
        # Each connection owns its stop flag, queue and stream. A previous reader
        # cannot consume a newly connected COM port or post a stale fatal event.
        self.reader_stop = threading.Event()
        self.transferring = threading.Event()
        self.events = queue.Queue()
        self.reader_thread = threading.Thread(
            target=self._reader,
            args=(connection, self.reader_stop, self.events, self.transferring),
            daemon=True,
        )
        self.reader_thread.start()
        self.state = "CONNECTING"
        self.status_var.set(f"Connected to {port}; querying recorder")
        self.connect_button.configure(text="Disconnect")
        self._update_controls()
        self.send_command("RECORD_STATUS")

    def close_connection(self) -> None:
        self.reader_stop.set()
        connection = self.serial_connection
        self.serial_connection = None
        if connection is not None:
            try:
                connection.close()
            except serial.SerialException:
                pass
        # A closed port unblocks reads; never re-use this reader's stop Event.
        self.events = queue.Queue()
        self.transferring.clear()
        self.state = "DISCONNECTED"
        self.capture_started_at = None
        self.capture_time_var.set("Đã ngắt kết nối")
        self.status_var.set("Disconnected")
        self.connect_button.configure(text="Connect")
        self._update_controls()

    def send_command(self, command: str) -> None:
        if self.transferring.is_set():
            return  # Only ACK/NACK may be written during the binary transaction.
        connection = self.serial_connection
        if connection is None or not connection.is_open:
            self.status_var.set("Not connected")
            return
        try:
            with self.write_lock:
                connection.write((command + "\n").encode("ascii"))
                connection.flush()
        except (serial.SerialException, OSError) as error:
            self.events.put(("error", f"VCOM write failed: {error}"))

    def start_recording(self) -> None:
        try:
            duration_ms = int(self.duration_var.get())
        except ValueError:
            messagebox.showerror("Duration", "Duration must be a whole number of milliseconds.")
            return
        if not 100 <= duration_ms <= 5000:
            messagebox.showerror("Duration", "Duration must be between 100 and 5000 ms.")
            return

        self.recording_label = self.label_var.get()
        self.progress_var.set(0.0)
        self.state = "START_PENDING"
        self.capture_started_at = None
        self.capture_time_var.set("CHỜ BẮT ĐẦU — đang chờ board xác nhận")
        self.status_var.set("Requesting recording")
        self._update_controls()
        self.send_command(
            f"RECORD_START,{duration_ms},{self.recording_label}"
        )

    def stop_recording(self) -> None:
        self.send_command("RECORD_STOP")
        self.capture_started_at = None
        self.capture_time_var.set("Đã yêu cầu dừng — chờ board kết thúc thu")
        self.status_var.set("Stop requested")
        self.stop_button.configure(state=tk.DISABLED)

    def _reader(self, connection, stop, events, transferring) -> None:
        reader = WireReader(connection, stop.is_set)
        while not stop.is_set():
            try:
                message = reader.read_message(0.5)
                if message is None:
                    continue
                if isinstance(message, Packet):
                    raise ProtocolError("Unexpected PCM outside a recording transfer")
                if message.startswith("RECORD_READY,"):
                    transferring.set()
                    self._receive_recording(connection, reader, message, events)
                    # Keep the transfer latch until firmware confirms IDLE, not just
                    # until a WAV has been saved. This also suppresses UI status polls.
                else:
                    if message.startswith("RECORD_STATUS,IDLE_MODE,"):
                        transferring.clear()
                    events.put(("line", message, time.monotonic()))
            except (ProtocolError, serial.SerialException, OSError, ValueError) as error:
                if not stop.is_set():
                    events.put(("fatal", str(error)))
                break

    def _receive_recording(self, connection, reader, ready_line, events) -> None:
        metadata = parse_record_ready(ready_line)
        label = self.recording_label
        events.put(("transfer", metadata.payload_bytes,
                    metadata.frame_count / metadata.sample_rate_hz))
        pcm_data = receive_clip(
            reader, metadata,
            lambda line: self._send_ack_line(connection, line),
            lambda received, total: events.put(("progress", received, total)),
            timeout=PACKET_TIMEOUT_SECONDS, max_retries=MAX_PACKET_RETRIES,
        )
        output_path = save_clip(label, pcm_data, metadata)
        self._send_ack_line(connection, f"ACK_DONE,{metadata.clip_crc32}")
        events.put(("saved", output_path, metadata))

    def _send_ack_line(self, connection, line: str) -> None:
        if not connection.is_open:
            raise ProtocolError("VCOM disconnected during transfer")
        with self.write_lock:
            connection.write((line + "\n").encode("ascii"))
            connection.flush()

    def _drain_events(self) -> None:
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            self._handle_event(event)
        self._update_capture_clock()
        self.root.after(50, self._drain_events)

    def _update_capture_clock(self) -> None:
        # Local display only: never send UART status requests from this timer.
        # ACCEPTED is received shortly after the microphone starts, so this is
        # an estimate. Only RECORD_READY confirms that capture actually ended.
        if self.state != "RECORDING_MODE" or self.capture_started_at is None:
            return
        duration = self.capture_duration_seconds
        elapsed = min(duration, max(0.0, time.monotonic() - self.capture_started_at))
        remaining = max(0.0, duration - elapsed)
        self.progress_var.set(100.0 * elapsed / duration)
        if remaining > 0:
            self.capture_time_var.set(
                f"ĐANG THU — NÓI NGAY | {elapsed:.1f} / {duration:.1f} s"
                f" | còn ~{remaining:.1f} s"
            )
        else:
            self.capture_time_var.set(
                f"Đủ ~{duration:.1f} s — chờ board xác nhận kết thúc thu"
            )

    def _handle_event(self, event: tuple) -> None:
        kind = event[0]
        if kind == "line":
            line = event[1]
            if line.startswith("RECORD_ACCEPTED,"):
                fields = line.split(",")
                if len(fields) >= 6:
                    try:
                        accepted_frames = int(fields[4])
                        accepted_rate = int(fields[1])
                    except ValueError:
                        self.state = "IDLE_MODE"
                        self.status_var.set("Error: malformed RECORD_ACCEPTED")
                    else:
                        if fields[5] != self.recording_label or accepted_rate <= 0 or accepted_frames <= 0:
                            self.state = "IDLE_MODE"
                            self.status_var.set("Error: recorder accepted different metadata")
                        else:
                            self.state = "RECORDING_MODE"
                            self.target_bytes = accepted_frames * 2
                            self.capture_duration_seconds = accepted_frames / accepted_rate
                            self.capture_started_at = event[2] if len(event) > 2 else time.monotonic()
                            self._update_capture_clock()
                            self.status_var.set(
                                f"Recording {fields[5]}: {accepted_frames} frames"
                            )
            elif line.startswith("RECORD_STATUS,"):
                fields = line.split(",")
                if len(fields) >= 4:
                    # Late status replies must not undo START_PENDING or transfer.
                    if self.state == "START_PENDING" and fields[1] == "IDLE_MODE":
                        return
                    if self.transferring.is_set() and fields[1] != "IDLE_MODE":
                        return
                    self.state = fields[1]
                    self.status_var.set(
                        f"{fields[1]} — {fields[2]}/{fields[3]} frames"
                    )
                    try:
                        captured, target = int(fields[2]), int(fields[3])
                    except ValueError:
                        captured, target = 0, 0
                    if target > 0:
                        self.progress_var.set(100.0 * captured / target)
            elif line.startswith("RECORD_ERROR,"):
                self.state = "IDLE_MODE"
                self.capture_started_at = None
                self.capture_time_var.set("Thu âm bị lỗi — xem thông báo bên trên")
                self.status_var.set(line.replace(",", ": ", 1))
            self._update_controls()
        elif kind == "transfer":
            self.state = "RECORDING_TRANSFER_MODE"
            self.capture_started_at = None
            self.capture_time_var.set(
                f"ĐÃ KẾT THÚC THU — {event[2]:.2f} s | đang chuyển WAV về PC"
            )
            self.progress_var.set(0.0)
            self.target_bytes = event[1]
            self.status_var.set("Receiving and verifying PCM packets")
            self._update_controls()
        elif kind == "progress":
            received, total = event[1], event[2]
            self.progress_var.set(100.0 * received / total)
            self.status_var.set(f"Receiving PCM: {received}/{total} bytes")
        elif kind == "saved":
            output_path, metadata = event[1], event[2]
            self.state = "RESTORE_IDLE_MODE"
            self.capture_started_at = None
            self.capture_time_var.set(
                f"ĐÃ LƯU WAV — {metadata.frame_count / metadata.sample_rate_hz:.2f} s"
            )
            self.progress_var.set(100.0)
            self.status_var.set(
                f"Saved {output_path.name}: {metadata.sample_rate_hz} Hz, "
                f"{metadata.channels} channel, {metadata.bits_per_sample}-bit PCM"
            )
            self.refresh_clips()
            self._update_controls()
        elif kind == "error":
            self.state = "IDLE_MODE"
            self.capture_started_at = None
            self.capture_time_var.set("Có lỗi — xem thông báo bên trên")
            self.status_var.set(f"Error: {event[1]}")
            self._update_controls()
        elif kind == "fatal":
            self.refresh_clips()
            self.close_connection()
            self.status_var.set(f"Connection error: {event[1]}")

    def _update_controls(self) -> None:
        connected = self.serial_connection is not None
        busy = self.state in (
            "CONNECTING",
            "RESTORE_IDLE_MODE",
            "START_PENDING",
            "RECORDING_MODE",
            "RECORDING_TRANSFER_MODE",
            "FAULT_MODE",
        )
        self.start_button.configure(
            state=tk.NORMAL if connected and self.state == "IDLE_MODE" and not self.transferring.is_set() else tk.DISABLED
        )
        self.stop_button.configure(
            state=tk.NORMAL if self.state == "RECORDING_MODE" else tk.DISABLED
        )
        self.status_button.configure(
            state=tk.NORMAL if connected and self.state == "IDLE_MODE" and not self.transferring.is_set()
            else tk.DISABLED
        )
        self.label_combo.configure(state=tk.DISABLED if busy else "readonly")
        self.duration_entry.configure(state=tk.DISABLED if busy else tk.NORMAL)

    def refresh_clips(self) -> None:
        label = self.label_var.get()
        label_dir = DATASET_DIR / label
        clips = sorted(label_dir.glob(f"{label}_*.wav")) if label_dir.exists() else []
        self.clip_list.delete(0, tk.END)
        for clip in clips:
            try:
                with wave.open(str(clip), "rb") as wav_file:
                    description = (
                        f"{clip.name} — {wav_file.getnframes()} frames, "
                        f"{wav_file.getframerate()} Hz"
                    )
            except (OSError, wave.Error):
                description = f"{clip.name} — invalid WAV"
            self.clip_list.insert(tk.END, description)

    def close(self) -> None:
        self.close_connection()
        self.root.destroy()


def main() -> None:
    root = tk.Tk()
    try:
        CaptureGui(root)
    except (OSError, ValueError, yaml.YAMLError) as error:
        messagebox.showerror("Recorder configuration error", str(error))
        root.destroy()
        return
    root.mainloop()


if __name__ == "__main__":
    main()
