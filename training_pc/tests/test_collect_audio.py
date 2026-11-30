from __future__ import annotations

import sys
import tempfile
import unittest
import wave
import zlib
from pathlib import Path


TOOLS_DIR = (
    Path(__file__).resolve().parents[1]
    / "tools"
    / "audio_capture"
)
sys.path.insert(0, str(TOOLS_DIR))

from protocol import (  # noqa: E402
    PACKET_CRC,
    PACKET_HEADER,
    PACKET_MAGIC,
    PROTOCOL_VERSION,
    ProtocolError,
    decode_data_packet,
    next_clip_path,
    parse_record_ready,
    verify_clip,
    write_wav_exclusive,
)


class RecordingProtocolTests(unittest.TestCase):
    def test_parse_record_ready_checks_pcm_shape_and_packet_count(self) -> None:
        metadata = parse_record_ready("RECORD_READY,16000,1,16,16000,32000,63,123")

        self.assertEqual(metadata.sample_rate_hz, 16000)
        self.assertEqual(metadata.channels, 1)
        self.assertEqual(metadata.bits_per_sample, 16)
        self.assertEqual(metadata.payload_bytes, 32000)
        self.assertEqual(metadata.packet_count, 63)

    def test_parse_record_ready_rejects_inconsistent_lengths(self) -> None:
        with self.assertRaises(ProtocolError):
            parse_record_ready("RECORD_READY,16000,1,16,16000,16000,32,123")

    def test_decode_data_packet_validates_sequence_and_crc(self) -> None:
        payload = bytes(range(64))
        header = PACKET_HEADER.pack(
            PACKET_MAGIC,
            PROTOCOL_VERSION,
            7,
            len(payload),
        )
        checksum = PACKET_CRC.pack(zlib.crc32(header + payload) & 0xFFFFFFFF)

        sequence, decoded_payload, _packet_crc = decode_data_packet(
            header,
            payload,
            checksum,
            expected_sequence=7,
        )

        self.assertEqual(sequence, 7)
        self.assertEqual(decoded_payload, payload)

        with self.assertRaisesRegex(ProtocolError, "Out-of-order"):
            decode_data_packet(header, payload, checksum, expected_sequence=6)

        damaged_checksum = PACKET_CRC.pack(0)
        with self.assertRaisesRegex(ProtocolError, "CRC mismatch"):
            decode_data_packet(header, payload, damaged_checksum, expected_sequence=7)

    def test_verify_clip_checks_payload_length_and_crc(self) -> None:
        pcm_data = b"\x01\x00" * 160
        metadata = parse_record_ready(
            f"RECORD_READY,16000,1,16,160,320,1,{zlib.crc32(pcm_data) & 0xFFFFFFFF}"
        )

        verify_clip(pcm_data, metadata)
        with self.assertRaises(ProtocolError):
            verify_clip(pcm_data[:-2], metadata)

    def test_wav_uses_received_format_and_unique_names(self) -> None:
        pcm_data = b"\x01\x00" * 160
        with tempfile.TemporaryDirectory() as temporary_directory:
            dataset_dir = Path(temporary_directory)
            first_path = next_clip_path(dataset_dir, "BAT_DEN")
            write_wav_exclusive(first_path, pcm_data, 16000, 1, 16)

            second_path = next_clip_path(dataset_dir, "BAT_DEN")
            self.assertEqual(second_path.name, "BAT_DEN_0002.wav")
            with wave.open(str(first_path), "rb") as wav_file:
                self.assertEqual(wav_file.getnchannels(), 1)
                self.assertEqual(wav_file.getsampwidth(), 2)
                self.assertEqual(wav_file.getframerate(), 16000)
                self.assertEqual(wav_file.getnframes(), 160)


if __name__ == "__main__":
    unittest.main()
