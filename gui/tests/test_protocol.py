"""Unit tests for gui.protocol payload encoding/decoding and validation."""

from __future__ import annotations

import struct
import pytest

from gui.protocol import (
    AiResult,
    MAX_TIMER_SECONDS,
    PacketRecord,
    TimerAction,
    TimerStatus,
    UUID_LED_TIMER,
    compute_total_seconds,
    decode_ai_result,
    decode_brightness,
    decode_state,
    decode_timer,
    encode_brightness,
    encode_state,
    encode_timer,
    format_duration,
    format_hex,
)


class TestStateCodec:
    def test_encode_state(self) -> None:
        assert encode_state(False) == b"\x00"
        assert encode_state(True) == b"\x01"

    def test_encode_state_rejects_non_bool(self) -> None:
        with pytest.raises(TypeError):
            encode_state(1)  # type: ignore[arg-type]

    def test_decode_state(self) -> None:
        assert decode_state(b"\x00") is False
        assert decode_state(b"\x01") is True
        assert decode_state(bytearray([1])) is True

    @pytest.mark.parametrize("payload", [b"", b"\x00\x01", b"\x02", b"\xff"])
    def test_decode_state_invalid(self, payload: bytes) -> None:
        with pytest.raises(ValueError):
            decode_state(payload)


class TestBrightnessCodec:
    @pytest.mark.parametrize("value", [0, 1, 30, 60, 100])
    def test_roundtrip_brightness(self, value: int) -> None:
        encoded = encode_brightness(value)
        assert encoded == bytes([value])
        assert decode_brightness(encoded) == value

    @pytest.mark.parametrize("invalid", [-1, 101, 255])
    def test_encode_brightness_out_of_range(self, invalid: int) -> None:
        with pytest.raises(ValueError):
            encode_brightness(invalid)

    def test_encode_brightness_rejects_bool(self) -> None:
        with pytest.raises(TypeError):
            encode_brightness(True)

    @pytest.mark.parametrize("payload", [b"", b"\x65", b"\xff", b"\x32\x00"])
    def test_decode_brightness_invalid(self, payload: bytes) -> None:
        with pytest.raises(ValueError):
            decode_brightness(payload)


class TestTimerCodec:
    def test_encode_cancel_timer(self) -> None:
        assert encode_timer(TimerAction.NONE) == b"\x00\x00\x00\x00\x00"
        assert encode_timer(0, 999) == b"\x00\x00\x00\x00\x00"

    def test_encode_and_decode_active_timer(self) -> None:
        payload = encode_timer(TimerAction.OFF, 30)
        assert payload == struct.pack("<BI", 2, 30)
        status = decode_timer(payload)
        assert status == TimerStatus(action=TimerAction.OFF, remaining_seconds=30)
        assert status.is_active is True

    def test_encode_max_timer_boundary(self) -> None:
        payload = encode_timer(TimerAction.ON, MAX_TIMER_SECONDS)
        status = decode_timer(payload)
        assert status == TimerStatus(
            action=TimerAction.ON, remaining_seconds=MAX_TIMER_SECONDS
        )

    @pytest.mark.parametrize("seconds", [0, -5, MAX_TIMER_SECONDS + 1])
    def test_encode_timer_invalid_seconds(self, seconds: int) -> None:
        with pytest.raises(ValueError):
            encode_timer(TimerAction.ON, seconds)

    def test_encode_timer_invalid_action(self) -> None:
        with pytest.raises(ValueError):
            encode_timer(3, 10)

    def test_decode_timer_zero_remaining_normalizes_to_none(self) -> None:
        raw = struct.pack("<BI", 1, 0)
        status = decode_timer(raw)
        assert status == TimerStatus(action=TimerAction.NONE, remaining_seconds=0)
        assert status.is_active is False

    @pytest.mark.parametrize(
        "raw",
        [
            b"\x00\x00\x00\x00",
            b"\x00\x00\x00\x00\x00\x00",
            struct.pack("<BI", 5, 10),
            struct.pack("<BI", 1, MAX_TIMER_SECONDS + 1),
        ],
    )
    def test_decode_timer_invalid(self, raw: bytes) -> None:
        with pytest.raises(ValueError):
            decode_timer(raw)


class TestAiAndTimeHelpers:
    def test_decode_ai_result_numeric_and_text(self) -> None:
        assert decode_ai_result(b"\x01") is AiResult.YES
        assert decode_ai_result(b"\x00") is AiResult.NO
        assert decode_ai_result(b"YES") is AiResult.YES
        assert decode_ai_result(b"no\n") is AiResult.NO
        assert decode_ai_result(b"on") is AiResult.YES
        assert decode_ai_result(b"off") is AiResult.NO
        assert decode_ai_result(b"unknown") is AiResult.UNKNOWN

    def test_format_duration(self) -> None:
        assert format_duration(0) == "00:00"
        assert format_duration(65) == "01:05"
        assert format_duration(3661) == "01:01:01"

    def test_compute_total_seconds(self) -> None:
        assert compute_total_seconds(0, 0, 10) == 10
        assert compute_total_seconds(1, 2, 3) == 3723
        with pytest.raises(ValueError):
            compute_total_seconds(0, 0, 0)
        with pytest.raises(ValueError):
            compute_total_seconds(25, 0, 0)

    def test_packet_record_formatting(self) -> None:
        payload = encode_timer(TimerAction.OFF, 10)
        assert format_hex(payload) == "02 0A 00 00 00"
        pkt = PacketRecord(
            direction="TX",
            operation="Write",
            characteristic="LED Timer",
            uuid=UUID_LED_TIMER,
            payload=payload,
            summary="Hẹn TẮT sau 10s",
        )
        assert pkt.short_uuid == "...abc03"
        assert "02 0A 00 00 00" in pkt.format_log()
        assert "5B" in pkt.format_log()
        assert "Write [...abc03] 02 0A 00 00 00 (Hẹn TẮT sau 10s)" == pkt.format_brief()
