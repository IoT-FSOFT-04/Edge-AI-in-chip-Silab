"""BLE GATT protocol definitions and payload codecs for EFR32 VoiceLED.

Matches firmware implementation in firmware/ble_led_service.c and
firmware/config/btconf/gatt_configuration.btconf.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, IntEnum
import struct
from typing import Union

DEVICE_NAME = "EFR32 VoiceLED"

UUID_LED_SERVICE = "a1b2c3d4-e5f6-4789-9012-3456789abc00"
UUID_LED_STATE = "a1b2c3d4-e5f6-4789-9012-3456789abc01"
UUID_LED_BRIGHTNESS = "a1b2c3d4-e5f6-4789-9012-3456789abc02"
UUID_LED_TIMER = "a1b2c3d4-e5f6-4789-9012-3456789abc03"
# Optional future characteristic if firmware adds dedicated AI result Notify.
UUID_AI_RESULT = "a1b2c3d4-e5f6-4789-9012-3456789abc04"

MIN_BRIGHTNESS = 0
MAX_BRIGHTNESS = 100
DEFAULT_BRIGHTNESS = 100

MIN_TIMER_SECONDS = 1
MAX_TIMER_SECONDS = 86400

STATE_PAYLOAD_LEN = 1
BRIGHTNESS_PAYLOAD_LEN = 1
TIMER_PAYLOAD_LEN = 5
TIMER_STRUCT_FMT = "<BI"

PayloadBytes = Union[bytes, bytearray, memoryview]


class TimerAction(IntEnum):
    """Scheduled LED action matching BLE_LED_TIMER_* in firmware."""

    NONE = 0x00
    ON = 0x01
    OFF = 0x02

    @property
    def label_vi(self) -> str:
        if self is TimerAction.ON:
            return "Hẹn BẬT"
        if self is TimerAction.OFF:
            return "Hẹn TẮT"
        return "Không có"


class AiResult(Enum):
    """Latest recognized AI keyword status displayed in GUI."""

    UNKNOWN = "Chờ lệnh"
    YES = "YES"
    NO = "NO"


@dataclass(frozen=True)
class DeviceInfo:
    """Discovered BLE device summary."""

    name: str
    address: str
    rssi: int | None = None

    def display_label(self) -> str:
        rssi_text = f" ({self.rssi} dBm)" if self.rssi is not None else ""
        return f"{self.name} [{self.address}]{rssi_text}"


@dataclass(frozen=True)
class TimerStatus:
    """Active or inactive LED schedule timer."""

    action: TimerAction = TimerAction.NONE
    remaining_seconds: int = 0

    @property
    def is_active(self) -> bool:
        return self.action is not TimerAction.NONE and self.remaining_seconds > 0


@dataclass(frozen=True)
class LedSnapshot:
    """Full synchronized LED state read from GATT characteristics."""

    is_on: bool
    brightness: int
    timer: TimerStatus


@dataclass(frozen=True)
class PacketRecord:
    """Single transmitted (TX) or received (RX) BLE GATT payload."""

    direction: str
    operation: str
    characteristic: str
    uuid: str
    payload: bytes
    summary: str = ""

    @property
    def short_uuid(self) -> str:
        return f"...{self.uuid[-5:]}" if len(self.uuid) >= 5 else self.uuid

    @property
    def hex_str(self) -> str:
        return format_hex(self.payload)

    def format_brief(self) -> str:
        suffix = f" ({self.summary})" if self.summary else ""
        return f"{self.operation} [{self.short_uuid}] {self.hex_str}{suffix}"

    def format_log(self) -> str:
        suffix = f" -> {self.summary}" if self.summary else ""
        return (
            f"{self.direction} {self.operation:<6} [{self.short_uuid}] "
            f"{self.characteristic} ({len(self.payload)}B): {self.hex_str}{suffix}"
        )


def format_hex(data: PayloadBytes) -> str:
    """Format raw bytes as uppercase space-separated hex string."""
    raw = bytes(data)
    return " ".join(f"{b:02X}" for b in raw) if raw else "(trống)"


def encode_state(is_on: bool) -> bytes:
    """Encode LED ON/OFF state into 1-byte GATT payload."""
    if not isinstance(is_on, bool):
        raise TypeError("is_on must be a bool")
    return bytes([0x01 if is_on else 0x00])


def decode_state(data: PayloadBytes) -> bool:
    """Decode 1-byte LED State GATT payload into bool."""
    raw = bytes(data)
    if len(raw) != STATE_PAYLOAD_LEN:
        raise ValueError(
            f"LED State payload must be {STATE_PAYLOAD_LEN} byte, got {len(raw)}"
        )
    value = raw[0]
    if value not in (0x00, 0x01):
        raise ValueError(f"LED State value must be 0x00 or 0x01, got 0x{value:02x}")
    return value == 0x01


def encode_brightness(percent: int) -> bytes:
    """Encode LED brightness (0..100%) into 1-byte GATT payload."""
    if isinstance(percent, bool) or not isinstance(percent, int):
        raise TypeError("percent must be an integer in range 0..100")
    if not (MIN_BRIGHTNESS <= percent <= MAX_BRIGHTNESS):
        raise ValueError(
            f"Brightness must be between {MIN_BRIGHTNESS} and {MAX_BRIGHTNESS}, got {percent}"
        )
    return bytes([percent])


def decode_brightness(data: PayloadBytes) -> int:
    """Decode 1-byte LED Brightness GATT payload into int (0..100)."""
    raw = bytes(data)
    if len(raw) != BRIGHTNESS_PAYLOAD_LEN:
        raise ValueError(
            f"LED Brightness payload must be {BRIGHTNESS_PAYLOAD_LEN} byte, got {len(raw)}"
        )
    value = raw[0]
    if not (MIN_BRIGHTNESS <= value <= MAX_BRIGHTNESS):
        raise ValueError(
            f"Brightness value must be {MIN_BRIGHTNESS}..{MAX_BRIGHTNESS}, got {value}"
        )
    return value


def encode_timer(action: TimerAction | int, seconds: int = 0) -> bytes:
    """Encode LED Timer command into 5-byte little-endian <BI payload."""
    if isinstance(action, bool):
        raise TypeError("action must be TimerAction or int (0, 1, 2)")
    try:
        timer_action = TimerAction(action)
    except ValueError as exc:
        raise ValueError(f"Unsupported timer action: {action}") from exc

    if timer_action is TimerAction.NONE:
        return struct.pack(TIMER_STRUCT_FMT, int(TimerAction.NONE), 0)

    if isinstance(seconds, bool) or not isinstance(seconds, int):
        raise TypeError("seconds must be an integer")
    if not (MIN_TIMER_SECONDS <= seconds <= MAX_TIMER_SECONDS):
        raise ValueError(
            f"Timer seconds must be between {MIN_TIMER_SECONDS} and {MAX_TIMER_SECONDS}, "
            f"got {seconds}"
        )
    return struct.pack(TIMER_STRUCT_FMT, int(timer_action), seconds)


def decode_timer(data: PayloadBytes) -> TimerStatus:
    """Decode 5-byte little-endian <BI LED Timer payload."""
    raw = bytes(data)
    if len(raw) != TIMER_PAYLOAD_LEN:
        raise ValueError(
            f"LED Timer payload must be {TIMER_PAYLOAD_LEN} bytes, got {len(raw)}"
        )
    action_raw, remaining = struct.unpack(TIMER_STRUCT_FMT, raw)
    try:
        action = TimerAction(action_raw)
    except ValueError as exc:
        raise ValueError(f"Unsupported timer action byte: 0x{action_raw:02x}") from exc

    if action is TimerAction.NONE or remaining == 0:
        return TimerStatus(action=TimerAction.NONE, remaining_seconds=0)

    if remaining > MAX_TIMER_SECONDS:
        raise ValueError(
            f"Timer remaining seconds exceeds max ({MAX_TIMER_SECONDS}): {remaining}"
        )
    return TimerStatus(action=action, remaining_seconds=remaining)


def decode_ai_result(data: PayloadBytes) -> AiResult:
    """Decode optional AI Result characteristic payload (1-byte or UTF-8 text)."""
    raw = bytes(data)
    if not raw:
        return AiResult.UNKNOWN
    if len(raw) == 1:
        if raw[0] == 0x01:
            return AiResult.YES
        if raw[0] == 0x00:
            return AiResult.NO
    text = raw.decode("utf-8", errors="ignore").strip().upper()
    if text in ("YES", "ON", "1"):
        return AiResult.YES
    if text in ("NO", "OFF", "0"):
        return AiResult.NO
    return AiResult.UNKNOWN


def format_duration(seconds: int) -> str:
    """Format duration in seconds into HH:MM:SS or MM:SS."""
    clamped = max(0, int(seconds))
    hours, rem = divmod(clamped, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def compute_total_seconds(hours: int, minutes: int, seconds: int) -> int:
    """Compute and validate total timer duration in seconds (1..86400)."""
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (hours, minutes, seconds)):
        raise TypeError("hours, minutes, and seconds must be integers")
    if hours < 0 or minutes < 0 or seconds < 0:
        raise ValueError("Thời gian hẹn giờ không được âm")
    total = hours * 3600 + minutes * 60 + seconds
    if not (MIN_TIMER_SECONDS <= total <= MAX_TIMER_SECONDS):
        raise ValueError(
            f"Tổng thời gian phải từ {MIN_TIMER_SECONDS} đến {MAX_TIMER_SECONDS} giây (24 giờ)"
        )
    return total
