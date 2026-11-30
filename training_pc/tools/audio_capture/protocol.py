"""Wire protocol helpers for the BRD2608A KWS dataset recorder."""

from __future__ import annotations

import re
import struct
import wave
import zlib
from dataclasses import dataclass
from pathlib import Path


PROTOCOL_VERSION = 1
PACKET_MAGIC = b"SLAD"
PACKET_HEADER = struct.Struct("<4sBIH")
PACKET_CRC = struct.Struct("<I")
PACKET_DATA_SIZE = 512
PCM_SAMPLE_WIDTH = 2


class ProtocolError(ValueError):
    """Raised when a VCOM response does not match the capture protocol."""


@dataclass(frozen=True)
class RecordingMetadata:
    sample_rate_hz: int
    channels: int
    bits_per_sample: int
    frame_count: int
    payload_bytes: int
    packet_count: int
    clip_crc32: int


def parse_record_ready(line: str) -> RecordingMetadata:
    fields = line.strip().split(",")
    if len(fields) != 8 or fields[0] != "RECORD_READY":
        raise ProtocolError("Invalid RECORD_READY metadata")

    try:
        sample_rate_hz, channels, bits_per_sample, frame_count, payload_bytes, packet_count, clip_crc32 = (
            int(value, 10) for value in fields[1:]
        )
    except ValueError as error:
        raise ProtocolError("Non-numeric RECORD_READY metadata") from error

    if sample_rate_hz <= 0 or channels != 1 or bits_per_sample != 16:
        raise ProtocolError("Unsupported PCM format in RECORD_READY")
    expected_bytes = frame_count * channels * (bits_per_sample // 8)
    expected_packets = (expected_bytes + PACKET_DATA_SIZE - 1) // PACKET_DATA_SIZE
    if (
        frame_count <= 0
        or payload_bytes != expected_bytes
        or packet_count != expected_packets
        or packet_count <= 0
        or not 0 <= clip_crc32 <= 0xFFFFFFFF
    ):
        raise ProtocolError("Inconsistent RECORD_READY lengths or checksum")

    return RecordingMetadata(
        sample_rate_hz,
        channels,
        bits_per_sample,
        frame_count,
        payload_bytes,
        packet_count,
        clip_crc32,
    )


def decode_data_packet(
    header: bytes,
    payload: bytes,
    checksum_bytes: bytes,
    expected_sequence: int,
) -> tuple[int, bytes, int]:
    if len(header) != PACKET_HEADER.size:
        raise ProtocolError("Invalid data packet header size")
    if len(checksum_bytes) != PACKET_CRC.size:
        raise ProtocolError("Invalid data packet checksum size")

    magic, version, sequence, payload_length = PACKET_HEADER.unpack(header)
    if magic != PACKET_MAGIC or version != PROTOCOL_VERSION:
        raise ProtocolError("Invalid data packet marker or version")
    if sequence != expected_sequence:
        raise ProtocolError(
            f"Out-of-order packet: expected {expected_sequence}, received {sequence}"
        )
    if payload_length != len(payload) or not 0 < payload_length <= PACKET_DATA_SIZE:
        raise ProtocolError("Invalid data packet payload length")

    expected_crc = zlib.crc32(header + payload) & 0xFFFFFFFF
    (received_crc,) = PACKET_CRC.unpack(checksum_bytes)
    if received_crc != expected_crc:
        raise ProtocolError(
            f"Data packet CRC mismatch for sequence {sequence}"
        )
    return sequence, payload, received_crc


def verify_clip(pcm_data: bytes, metadata: RecordingMetadata) -> None:
    if len(pcm_data) != metadata.payload_bytes:
        raise ProtocolError(
            f"Received {len(pcm_data)} bytes; expected {metadata.payload_bytes}"
        )
    actual_crc = zlib.crc32(pcm_data) & 0xFFFFFFFF
    if actual_crc != metadata.clip_crc32:
        raise ProtocolError("Whole-clip CRC mismatch")


def next_clip_path(dataset_dir: Path, label: str) -> Path:
    label_dir = dataset_dir / label
    label_dir.mkdir(parents=True, exist_ok=True)
    pattern = re.compile(rf"{re.escape(label)}_(\d+)\.wav$")
    highest_index = 0
    for path in label_dir.iterdir():
        match = pattern.fullmatch(path.name)
        if match:
            highest_index = max(highest_index, int(match.group(1)))
    return label_dir / f"{label}_{highest_index + 1:04d}.wav"


def write_wav_exclusive(
    path: Path,
    pcm_data: bytes,
    sample_rate_hz: int,
    channels: int,
    bits_per_sample: int,
) -> None:
    if bits_per_sample != 16 or channels != 1:
        raise ProtocolError("Only mono signed 16-bit PCM is supported")
    if len(pcm_data) % (channels * PCM_SAMPLE_WIDTH):
        raise ProtocolError("PCM byte count is not aligned to complete frames")

    with path.open("xb") as output_file:
        with wave.open(output_file, "wb") as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(PCM_SAMPLE_WIDTH)
            wav_file.setframerate(sample_rate_hz)
            wav_file.writeframes(pcm_data)
