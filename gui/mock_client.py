"""Mock BLE LED client simulating EFR32 VoiceLED firmware for offline UI testing.

Mirrors the exact behavior of firmware/ble_led_service.c:
- Initial state: OFF, brightness = 100%, no active timer.
- Echo Notify when state or brightness changes (even from GUI writes).
- Non-blocking timer countdown using monotonic clock.
- Helpers to simulate Edge AI YES/NO voice commands and unexpected disconnects.
"""

from __future__ import annotations

import asyncio
import math
import time

from gui.client_base import BaseLedClient, ClientCallbacks
from gui.protocol import (
    AiResult,
    DEFAULT_BRIGHTNESS,
    DEVICE_NAME,
    DeviceInfo,
    LedSnapshot,
    TimerAction,
    TimerStatus,
    decode_brightness,
    decode_state,
    decode_timer,
    encode_brightness,
    encode_state,
    encode_timer,
)

MOCK_DEVICE_ADDRESS = "00:11:22:33:44:55"


class MockLedClient(BaseLedClient):
    """In-memory simulator for EFR32 VoiceLED BLE GATT server."""

    def __init__(self, callbacks: ClientCallbacks | None = None) -> None:
        super().__init__(callbacks)
        self._connected = False
        self._is_on = False
        self._brightness = DEFAULT_BRIGHTNESS
        self._timer_action = TimerAction.NONE
        self._timer_deadline: float | None = None
        self._timer_task: asyncio.Task[None] | None = None

    @property
    def is_connected(self) -> bool:
        return self._connected

    @property
    def has_ai_result_characteristic(self) -> bool:
        return True

    def _require_connected(self) -> None:
        if not self._connected:
            raise ConnectionError("Mock: Chưa kết nối thiết bị")

    def _current_timer_status(self) -> TimerStatus:
        if self._timer_action is TimerAction.NONE or self._timer_deadline is None:
            return TimerStatus(TimerAction.NONE, 0)
        remaining = math.ceil(self._timer_deadline - time.monotonic())
        if remaining <= 0:
            return TimerStatus(TimerAction.NONE, 0)
        return TimerStatus(self._timer_action, int(remaining))

    def _stop_timer_task(self) -> None:
        if self._timer_task and not self._timer_task.done():
            self._timer_task.cancel()
        self._timer_task = None
        self._timer_action = TimerAction.NONE
        self._timer_deadline = None

    async def _timer_worker(self, action: TimerAction, seconds: int) -> None:
        try:
            await asyncio.sleep(seconds)
        except asyncio.CancelledError:
            return
        self._timer_action = TimerAction.NONE
        self._timer_deadline = None
        self._timer_task = None

        target_state = action is TimerAction.ON
        self._emit_log(
            f"Mock Timer hết giờ -> Đèn {'ON' if target_state else 'OFF'}"
        )
        self._apply_state(target_state)

    def _apply_state(self, is_on: bool) -> None:
        if self._is_on != is_on:
            self._is_on = is_on
            if self._connected:
                self._emit_log(
                    f"Mock Notify: LED State -> {'ON' if self._is_on else 'OFF'}"
                )
                self._emit_state(self._is_on)

    def _apply_brightness(self, percent: int) -> None:
        if self._brightness != percent:
            self._brightness = percent
            if self._connected:
                self._emit_log(f"Mock Notify: LED Brightness -> {self._brightness}%")
                self._emit_brightness(self._brightness)

    async def scan(
        self, timeout: float = 5.0, include_all: bool = False
    ) -> list[DeviceInfo]:
        _ = (timeout, include_all)
        self._emit_log("Mock: Đang quét thiết bị giả lập...")
        await asyncio.sleep(0.35)
        device = DeviceInfo(
            name=f"{DEVICE_NAME} (Mock)",
            address=MOCK_DEVICE_ADDRESS,
            rssi=-42,
        )
        self._emit_log("Mock: Tìm thấy 1 thiết bị giả lập.")
        return [device]

    async def connect(self, address: str) -> LedSnapshot:
        _ = address
        await asyncio.sleep(0.2)
        self._connected = True
        snapshot = await self.read_snapshot()
        self._emit_log(
            "Mock: Kết nối thành công "
            f"(State={'ON' if snapshot.is_on else 'OFF'}, "
            f"Brightness={snapshot.brightness}%)."
        )
        return snapshot

    async def disconnect(self) -> None:
        if not self._connected:
            return
        self._connected = False
        self._emit_log("Mock: Đã ngắt kết nối.")
        self._emit_disconnected("Đã ngắt kết nối (Mock)")

    async def read_snapshot(self) -> LedSnapshot:
        self._require_connected()
        return LedSnapshot(
            is_on=self._is_on,
            brightness=self._brightness,
            timer=self._current_timer_status(),
        )

    async def set_state(self, is_on: bool) -> None:
        self._require_connected()
        # Exercise full codec path just like real BLE writes.
        decoded = decode_state(encode_state(is_on))
        self._emit_log(f"Mock Write: LED State -> {'ON' if decoded else 'OFF'}")
        self._apply_state(decoded)

    async def set_brightness(self, percent: int) -> None:
        self._require_connected()
        decoded = decode_brightness(encode_brightness(percent))
        self._emit_log(f"Mock Write: LED Brightness -> {decoded}%")
        self._apply_brightness(decoded)

    async def set_timer(self, action: TimerAction, seconds: int) -> TimerStatus:
        self._require_connected()
        status = decode_timer(encode_timer(action, seconds))
        self._stop_timer_task()
        if status.is_active:
            self._timer_action = status.action
            self._timer_deadline = time.monotonic() + status.remaining_seconds
            self._timer_task = asyncio.create_task(
                self._timer_worker(status.action, status.remaining_seconds)
            )
            self._emit_log(
                f"Mock Write: LED Timer -> {status.action.label_vi} sau "
                f"{status.remaining_seconds}s"
            )
        return self._current_timer_status()

    async def cancel_timer(self) -> TimerStatus:
        self._require_connected()
        _ = decode_timer(encode_timer(TimerAction.NONE, 0))
        self._stop_timer_task()
        self._emit_log("Mock Write: Đã hủy hẹn giờ")
        return self._current_timer_status()

    async def read_timer(self) -> TimerStatus:
        self._require_connected()
        return self._current_timer_status()

    async def simulate_voice_keyword(self, result: AiResult) -> None:
        """Simulate Edge AI recognizing YES (turn ON) or NO (turn OFF)."""
        self._require_connected()
        self._emit_log(f"Mock AI: Nhận diện từ khóa '{result.value}'")
        self._emit_ai_result(result)
        if result is AiResult.YES:
            self._apply_state(True)
        elif result is AiResult.NO:
            self._apply_state(False)

    async def simulate_disconnect(self) -> None:
        """Simulate an unexpected BLE link drop."""
        if not self._connected:
            return
        self._connected = False
        self._emit_log("Mock: Mô phỏng mất kết nối BLE bất ngờ!")
        self._emit_disconnected("Mất kết nối BLE (Mock)")
