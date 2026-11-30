"""Buffered mixed ASCII/binary receiver for recorder protocol v1.

One reader owns the serial stream. Retried packets, including the final packet,
are acknowledged again without appending PCM twice.
"""
from __future__ import annotations

import time
from dataclasses import dataclass

from protocol import (
    PACKET_CRC, PACKET_DATA_SIZE, PACKET_HEADER, PACKET_MAGIC, PROTOCOL_VERSION,
    ProtocolError, decode_data_packet, verify_clip,
)


@dataclass(frozen=True)
class Packet:
    header: bytes
    payload: bytes
    checksum: bytes


class WireReader:
    def __init__(self, connection, stopped=lambda: False):
        self.connection = connection
        self.stopped = stopped
        self.buffer = bytearray()

    def read_message(self, timeout=5.0):
        deadline = time.monotonic() + timeout
        while not self.stopped():
            if len(self.buffer) >= 4 and self.buffer[:4] == PACKET_MAGIC:
                if len(self.buffer) >= PACKET_HEADER.size:
                    header = bytes(self.buffer[:PACKET_HEADER.size])
                    _, version, _, size = PACKET_HEADER.unpack(header)
                    if version != PROTOCOL_VERSION or not 0 < size <= PACKET_DATA_SIZE:
                        raise ProtocolError("Invalid binary packet header; stream cannot be framed safely")
                    total = PACKET_HEADER.size + size + PACKET_CRC.size
                    if len(self.buffer) >= total:
                        payload = bytes(self.buffer[PACKET_HEADER.size:total-PACKET_CRC.size])
                        checksum = bytes(self.buffer[total-PACKET_CRC.size:total])
                        del self.buffer[:total]
                        return Packet(header, payload, checksum)
            elif len(self.buffer) >= 4 or b"\n" in self.buffer:
                end = self.buffer.find(b"\n")
                if end >= 0:
                    raw = bytes(self.buffer[:end+1])
                    del self.buffer[:end+1]
                    if len(raw) > 256:
                        raise ProtocolError("Control line too long")
                    try:
                        return raw.decode("ascii").strip()
                    except UnicodeDecodeError as error:
                        raise ProtocolError("Invalid text at a control-message boundary") from error
                if len(self.buffer) > 256:
                    raise ProtocolError("Control line too long")
            if time.monotonic() >= deadline:
                # Keep partial messages across serial timeouts.
                return None
            chunk = self.connection.read(max(1, min(self.connection.in_waiting, 4096)))
            if chunk:
                self.buffer.extend(chunk)
        raise ProtocolError("Serial reader stopped")


def receive_clip(reader, metadata, send_line, progress=lambda received, total: None,
                 timeout=5.0, max_retries=3):
    pcm = bytearray()
    expected = 0
    failures = 0
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise ProtocolError(f"Timed out waiting for packet {expected} / RECORD_DONE")
        message = reader.read_message(remaining)
        if message is None:
            continue
        if isinstance(message, Packet):
            sequence = PACKET_HEADER.unpack(message.header)[2]
            try:
                sequence, payload, crc = decode_data_packet(
                    message.header, message.payload, message.checksum, sequence)
            except ProtocolError:
                failures += 1
                send_line(f"NACK,{expected}")
                if failures >= max_retries:
                    raise ProtocolError(f"Packet {expected} CRC retry limit")
                continue
            if sequence >= metadata.packet_count:
                raise ProtocolError("Packet sequence outside declared clip")
            size = min(PACKET_DATA_SIZE, metadata.payload_bytes - sequence * PACKET_DATA_SIZE)
            if len(payload) != size:
                raise ProtocolError("Packet length disagrees with RECORD_READY")
            if sequence < expected:
                start = sequence * PACKET_DATA_SIZE
                if pcm[start:start+size] != payload:
                    raise ProtocolError("Retried packet differs from accepted PCM")
                send_line(f"ACK,{sequence},{crc}")
                # Duplicate is not a failed attempt and does not extend the deadline.
                continue
            if sequence > expected:
                failures += 1
                send_line(f"NACK,{expected}")
                if failures >= max_retries:
                    raise ProtocolError(f"Out-of-order packet retry limit at {expected}")
                continue
            pcm.extend(payload)
            expected += 1
            failures = 0
            send_line(f"ACK,{sequence},{crc}")
            progress(len(pcm), metadata.payload_bytes)
            deadline = time.monotonic() + timeout
            continue
        if message.startswith("RECORD_ERROR,"):
            raise ProtocolError(message)
        if not message or message.startswith("RECORD_STATUS,"):
            continue
        if not message.startswith("RECORD_DONE,"):
            raise ProtocolError(f"Unexpected control message during transfer: {message}")
        try:
            values = tuple(int(value, 10) for value in message.split(",")[1:])
        except ValueError as error:
            raise ProtocolError("Non-numeric RECORD_DONE metadata") from error
        if expected != metadata.packet_count or values != (
            metadata.frame_count, metadata.payload_bytes, metadata.clip_crc32
        ):
            raise ProtocolError("RECORD_DONE does not match the received clip")
        verify_clip(bytes(pcm), metadata)
        return bytes(pcm)
