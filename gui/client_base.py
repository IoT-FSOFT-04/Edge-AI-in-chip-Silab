"""Common asynchronous client base and callback contracts for EFR32 VoiceLED."""

from __future__ import annotations

from abc import ABC, abstractmethod
import asyncio
from concurrent.futures import Future
from dataclasses import dataclass
import threading
from typing import Any, Callable, Coroutine, TypeVar

from gui.protocol import (
    AiResult,
    DeviceInfo,
    LedSnapshot,
    PacketRecord,
    TimerAction,
    TimerStatus,
)

T = TypeVar("T")


@dataclass
class ClientCallbacks:
    """Callbacks fired by the client worker thread when device events arrive."""

    on_state_notify: Callable[[bool], None] | None = None
    on_brightness_notify: Callable[[int], None] | None = None
    on_ai_result_notify: Callable[[AiResult], None] | None = None
    on_disconnected: Callable[[str], None] | None = None
    on_log: Callable[[str], None] | None = None
    on_packet: Callable[[PacketRecord], None] | None = None


class BaseLedClient(ABC):
    """Abstract LED BLE client with a dedicated background asyncio event loop."""

    def __init__(self, callbacks: ClientCallbacks | None = None) -> None:
        self.callbacks = callbacks or ClientCallbacks()
        self._loop = asyncio.new_event_loop()
        self._thread = threading.Thread(
            target=self._run_loop,
            name=f"{self.__class__.__name__}-AsyncLoop",
            daemon=True,
        )
        self._closed = False
        self._thread.start()

    def _run_loop(self) -> None:
        asyncio.set_event_loop(self._loop)
        self._loop.run_forever()
        # Clean up any leftover tasks before closing the loop.
        pending = asyncio.all_tasks(self._loop)
        for task in pending:
            task.cancel()
        if pending:
            self._loop.run_until_complete(
                asyncio.gather(*pending, return_exceptions=True)
            )
        self._loop.close()

    def submit(self, coro: Coroutine[Any, Any, T]) -> Future[T]:
        """Schedule a coroutine on the client's background event loop."""
        if self._closed or self._loop.is_closed():
            coro.close()
            raise RuntimeError("Client event loop has already been closed")
        return asyncio.run_coroutine_threadsafe(coro, self._loop)

    def run_sync(self, coro: Coroutine[Any, Any, T], timeout: float = 15.0) -> T:
        """Execute a coroutine synchronously and wait for its result."""
        return self.submit(coro).result(timeout=timeout)

    def _emit_log(self, message: str) -> None:
        if self.callbacks.on_log:
            self.callbacks.on_log(message)

    def _emit_state(self, is_on: bool) -> None:
        if self.callbacks.on_state_notify:
            self.callbacks.on_state_notify(is_on)

    def _emit_brightness(self, percent: int) -> None:
        if self.callbacks.on_brightness_notify:
            self.callbacks.on_brightness_notify(percent)

    def _emit_ai_result(self, result: AiResult) -> None:
        if self.callbacks.on_ai_result_notify:
            self.callbacks.on_ai_result_notify(result)

    def _emit_disconnected(self, reason: str) -> None:
        if self.callbacks.on_disconnected:
            self.callbacks.on_disconnected(reason)

    def _emit_packet(self, packet: PacketRecord) -> None:
        if self.callbacks.on_packet:
            self.callbacks.on_packet(packet)

    @property
    @abstractmethod
    def is_connected(self) -> bool:
        """Whether the client is currently connected to a device."""

    @property
    def has_ai_result_characteristic(self) -> bool:
        """Whether the connected device exposes a dedicated AI Result characteristic."""
        return False

    @abstractmethod
    async def scan(
        self, timeout: float = 5.0, include_all: bool = False
    ) -> list[DeviceInfo]:
        """Scan for EFR32 VoiceLED devices."""

    @abstractmethod
    async def connect(self, address: str) -> LedSnapshot:
        """Connect, subscribe to notifications, and read initial state."""

    @abstractmethod
    async def disconnect(self) -> None:
        """Gracefully disconnect from the device."""

    @abstractmethod
    async def read_snapshot(self) -> LedSnapshot:
        """Read State, Brightness, and Timer from the device."""

    @abstractmethod
    async def set_state(self, is_on: bool) -> None:
        """Write LED ON/OFF state."""

    @abstractmethod
    async def set_brightness(self, percent: int) -> None:
        """Write LED brightness (0..100%)."""

    @abstractmethod
    async def set_timer(self, action: TimerAction, seconds: int) -> TimerStatus:
        """Schedule LED ON/OFF timer and return synchronized TimerStatus."""

    @abstractmethod
    async def cancel_timer(self) -> TimerStatus:
        """Cancel active LED timer."""

    @abstractmethod
    async def read_timer(self) -> TimerStatus:
        """Read active timer action and remaining seconds."""

    def close(self) -> None:
        """Disconnect cleanly and stop the background asyncio thread."""
        if self._closed:
            return
        try:
            if not self._loop.is_closed():
                fut = asyncio.run_coroutine_threadsafe(self.disconnect(), self._loop)
                fut.result(timeout=5.0)
        except Exception:
            pass
        finally:
            self._closed = True
            if not self._loop.is_closed():
                self._loop.call_soon_threadsafe(self._loop.stop)
            if self._thread.is_alive():
                self._thread.join(timeout=3.0)
