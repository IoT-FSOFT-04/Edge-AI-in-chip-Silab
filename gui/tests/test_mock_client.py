"""Integration tests for MockLedClient mirroring firmware BLE behavior."""

from __future__ import annotations

import threading
import time

from gui.client_base import ClientCallbacks
from gui.mock_client import MockLedClient
from gui.protocol import AiResult, PacketRecord, TimerAction


def test_mock_client_full_lifecycle() -> None:
    state_events: list[bool] = []
    brightness_events: list[int] = []
    ai_events: list[AiResult] = []
    packet_events: list[PacketRecord] = []
    disconnected_event = threading.Event()

    callbacks = ClientCallbacks(
        on_state_notify=state_events.append,
        on_brightness_notify=brightness_events.append,
        on_ai_result_notify=ai_events.append,
        on_packet=packet_events.append,
        on_disconnected=lambda _reason: disconnected_event.set(),
    )
    client = MockLedClient(callbacks)
    try:
        devices = client.run_sync(client.scan())
        assert len(devices) == 1
        assert "EFR32 VoiceLED" in devices[0].name

        snapshot = client.run_sync(client.connect(devices[0].address))
        assert client.is_connected is True
        assert snapshot.is_on is False
        assert snapshot.brightness == 100
        assert snapshot.timer.is_active is False

        # Brightness write + Notify
        client.run_sync(client.set_brightness(30))
        assert brightness_events == [30]
        assert any(
            p.direction == "TX" and p.hex_str == "1E" for p in packet_events
        )
        assert any(
            p.direction == "RX" and p.operation == "Notify" and p.hex_str == "1E"
            for p in packet_events
        )

        # AI voice YES turns LED ON and emits both AI & State Notify
        client.run_sync(client.simulate_voice_keyword(AiResult.YES))
        assert ai_events[-1] is AiResult.YES
        assert state_events[-1] is True

        # GUI turns LED OFF, then AI YES turns it back ON (2-way sync checklist)
        client.run_sync(client.set_state(False))
        assert state_events[-1] is False
        client.run_sync(client.simulate_voice_keyword(AiResult.YES))
        assert state_events[-1] is True

        # Timer OFF in 1s expires and turns LED OFF automatically
        status = client.run_sync(client.set_timer(TimerAction.OFF, 1))
        assert status.is_active is True
        assert status.action is TimerAction.OFF

        time.sleep(1.25)
        assert state_events[-1] is False
        final_timer = client.run_sync(client.read_timer())
        assert final_timer.is_active is False

        # Set and cancel timer
        client.run_sync(client.set_timer(TimerAction.ON, 60))
        canceled = client.run_sync(client.cancel_timer())
        assert canceled.is_active is False

        # Graceful disconnect
        client.run_sync(client.disconnect())
        assert disconnected_event.wait(timeout=2.0)
        assert client.is_connected is False
    finally:
        client.close()
