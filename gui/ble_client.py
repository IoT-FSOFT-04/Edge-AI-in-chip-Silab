"""Bleak BLE GATT client for EFR32 VoiceLED (EFR32MG26 / BRD2608A)."""

from __future__ import annotations

from typing import Any

from bleak import BleakClient, BleakScanner

from gui.client_base import BaseLedClient, ClientCallbacks
from gui.protocol import (
    DEVICE_NAME,
    DeviceInfo,
    LedSnapshot,
    PacketRecord,
    TimerAction,
    TimerStatus,
    UUID_AI_RESULT,
    UUID_LED_BRIGHTNESS,
    UUID_LED_SERVICE,
    UUID_LED_STATE,
    UUID_LED_TIMER,
    decode_ai_result,
    decode_brightness,
    decode_state,
    decode_timer,
    encode_brightness,
    encode_state,
    encode_timer,
)


class BleLedClient(BaseLedClient):
    """Concrete BLE GATT client built on top of bleak."""

    def __init__(self, callbacks: ClientCallbacks | None = None) -> None:
        super().__init__(callbacks)
        self._client: BleakClient | None = None
        self._intentional_disconnect = False
        self._has_ai_char = False
        self._discovered_devices: dict[str, Any] = {}

    @property
    def is_connected(self) -> bool:
        return bool(self._client and self._client.is_connected)

    @property
    def has_ai_result_characteristic(self) -> bool:
        return self._has_ai_char

    def _require_client(self) -> BleakClient:
        if not self._client or not self._client.is_connected:
            raise ConnectionError("Chưa kết nối tới thiết bị BLE")
        return self._client

    def _handle_disconnect(self, _client: BleakClient) -> None:
        was_intentional = self._intentional_disconnect
        self._intentional_disconnect = False
        self._has_ai_char = False
        self._client = None
        if was_intentional:
            self._emit_log("BLE: Đã ngắt kết nối theo yêu cầu.")
            self._emit_disconnected("Đã ngắt kết nối")
        else:
            self._emit_log("BLE: Mất kết nối bất ngờ với thiết bị!")
            self._emit_disconnected("Mất kết nối BLE")

    def _on_state_char_notify(self, _sender: Any, data: bytearray) -> None:
        raw = bytes(data)
        try:
            state = decode_state(raw)
        except ValueError as exc:
            self._emit_log(f"BLE Notify State lỗi payload ({raw.hex(' ').upper()}): {exc}")
            return
        self._emit_packet(
            PacketRecord(
                direction="RX",
                operation="Notify",
                characteristic="LED State",
                uuid=UUID_LED_STATE,
                payload=raw,
                summary="ON" if state else "OFF",
            )
        )
        self._emit_state(state)

    def _on_brightness_char_notify(self, _sender: Any, data: bytearray) -> None:
        raw = bytes(data)
        try:
            brightness = decode_brightness(raw)
        except ValueError as exc:
            self._emit_log(
                f"BLE Notify Brightness lỗi payload ({raw.hex(' ').upper()}): {exc}"
            )
            return
        self._emit_packet(
            PacketRecord(
                direction="RX",
                operation="Notify",
                characteristic="LED Brightness",
                uuid=UUID_LED_BRIGHTNESS,
                payload=raw,
                summary=f"{brightness}%",
            )
        )
        self._emit_brightness(brightness)

    def _on_ai_char_notify(self, _sender: Any, data: bytearray) -> None:
        raw = bytes(data)
        result = decode_ai_result(raw)
        self._emit_packet(
            PacketRecord(
                direction="RX",
                operation="Notify",
                characteristic="AI Result",
                uuid=UUID_AI_RESULT,
                payload=raw,
                summary=result.value,
            )
        )
        self._emit_ai_result(result)

    async def scan(
        self, timeout: float = 5.0, include_all: bool = False
    ) -> list[DeviceInfo]:
        self._emit_log(f"BLE: Đang quét thiết bị ({timeout:.0f}s)...")
        discovered = await BleakScanner.discover(timeout=timeout, return_adv=True)

        matches: list[tuple[bool, int, DeviceInfo]] = []
        target_name = DEVICE_NAME.lower()
        target_uuid = UUID_LED_SERVICE.lower()

        for device, adv_data in discovered.values():
            self._discovered_devices[device.address.upper()] = device
            name = (adv_data.local_name or device.name or "").strip()
            service_uuids = {u.lower() for u in (adv_data.service_uuids or [])}
            is_target = (target_name in name.lower()) or (target_uuid in service_uuids)

            if not is_target and not include_all:
                continue

            display_name = name or "(Không tên)"
            rssi = getattr(adv_data, "rssi", None)
            sort_rssi = rssi if isinstance(rssi, int) else -999
            matches.append(
                (
                    is_target,
                    sort_rssi,
                    DeviceInfo(name=display_name, address=device.address, rssi=rssi),
                )
            )

        # Put matching EFR32 VoiceLED devices first, then strongest RSSI.
        matches.sort(key=lambda item: (item[0], item[1]), reverse=True)
        devices = [item[2] for item in matches]
        self._emit_log(f"BLE: Tìm thấy {len(devices)} thiết bị phù hợp.")
        return devices

    async def connect(self, address: str) -> LedSnapshot:
        if self.is_connected:
            await self.disconnect()

        self._intentional_disconnect = False
        self._has_ai_char = False
        self._emit_log(f"BLE: Đang kết nối tới {address}...")

        target = self._discovered_devices.get(address.upper(), address)
        client = BleakClient(
            target,
            disconnected_callback=self._handle_disconnect,
            services=[UUID_LED_SERVICE],
            timeout=12.0,
            winrt={"use_cached_services": False},
        )
        await client.connect()
        self._client = client

        try:
            services = client.services
            required = {UUID_LED_STATE, UUID_LED_BRIGHTNESS, UUID_LED_TIMER}
            available = {
                char.uuid.lower()
                for service in services
                for char in service.characteristics
            }
            missing = [u for u in required if u.lower() not in available]
            if missing:
                raise RuntimeError(
                    "Thiết bị không có đủ GATT Characteristics của EFR32 VoiceLED "
                    f"(thiếu: {', '.join(missing)})"
                )

            await client.start_notify(UUID_LED_STATE, self._on_state_char_notify)
            await client.start_notify(
                UUID_LED_BRIGHTNESS, self._on_brightness_char_notify
            )

            if UUID_AI_RESULT.lower() in available:
                await client.start_notify(UUID_AI_RESULT, self._on_ai_char_notify)
                self._has_ai_char = True
                self._emit_log("BLE: Đã bật Notify cho characteristic AI Result.")
            else:
                self._emit_log(
                    "BLE: Firmware chưa có characteristic AI Result riêng; "
                    "GUI sẽ suy luận trạng thái AI từ LED State Notify."
                )

            snapshot = await self.read_snapshot()
            self._emit_log(
                "BLE: Kết nối & đồng bộ thành công "
                f"(State={'ON' if snapshot.is_on else 'OFF'}, "
                f"Brightness={snapshot.brightness}%, "
                f"Timer={snapshot.timer.action.label_vi} {snapshot.timer.remaining_seconds}s)."
            )
            return snapshot
        except Exception:
            await self.disconnect()
            raise

    async def disconnect(self) -> None:
        client = self._client
        if not client:
            return

        self._intentional_disconnect = True
        try:
            if client.is_connected:
                for uuid in (UUID_LED_STATE, UUID_LED_BRIGHTNESS):
                    try:
                        await client.stop_notify(uuid)
                    except Exception:
                        pass
                if self._has_ai_char:
                    try:
                        await client.stop_notify(UUID_AI_RESULT)
                    except Exception:
                        pass
                await client.disconnect()
        finally:
            self._has_ai_char = False
            self._client = None

    async def read_snapshot(self) -> LedSnapshot:
        client = self._require_client()
        raw_state = bytes(await client.read_gatt_char(UUID_LED_STATE))
        state = decode_state(raw_state)
        self._emit_packet(
            PacketRecord(
                direction="RX",
                operation="Read",
                characteristic="LED State",
                uuid=UUID_LED_STATE,
                payload=raw_state,
                summary="ON" if state else "OFF",
            )
        )

        raw_brightness = bytes(await client.read_gatt_char(UUID_LED_BRIGHTNESS))
        brightness = decode_brightness(raw_brightness)
        self._emit_packet(
            PacketRecord(
                direction="RX",
                operation="Read",
                characteristic="LED Brightness",
                uuid=UUID_LED_BRIGHTNESS,
                payload=raw_brightness,
                summary=f"{brightness}%",
            )
        )

        timer = await self.read_timer()
        return LedSnapshot(is_on=state, brightness=brightness, timer=timer)

    async def set_state(self, is_on: bool) -> None:
        client = self._require_client()
        payload = encode_state(is_on)
        await client.write_gatt_char(UUID_LED_STATE, payload, response=True)
        self._emit_packet(
            PacketRecord(
                direction="TX",
                operation="Write",
                characteristic="LED State",
                uuid=UUID_LED_STATE,
                payload=payload,
                summary="ON" if is_on else "OFF",
            )
        )

    async def set_brightness(self, percent: int) -> None:
        client = self._require_client()
        payload = encode_brightness(percent)
        await client.write_gatt_char(UUID_LED_BRIGHTNESS, payload, response=True)
        self._emit_packet(
            PacketRecord(
                direction="TX",
                operation="Write",
                characteristic="LED Brightness",
                uuid=UUID_LED_BRIGHTNESS,
                payload=payload,
                summary=f"{percent}%",
            )
        )

    async def set_timer(self, action: TimerAction, seconds: int) -> TimerStatus:
        client = self._require_client()
        payload = encode_timer(action, seconds)
        await client.write_gatt_char(UUID_LED_TIMER, payload, response=True)
        self._emit_packet(
            PacketRecord(
                direction="TX",
                operation="Write",
                characteristic="LED Timer",
                uuid=UUID_LED_TIMER,
                payload=payload,
                summary=f"{action.label_vi} sau {seconds}s",
            )
        )
        return await self.read_timer()

    async def cancel_timer(self) -> TimerStatus:
        client = self._require_client()
        payload = encode_timer(TimerAction.NONE, 0)
        await client.write_gatt_char(UUID_LED_TIMER, payload, response=True)
        self._emit_packet(
            PacketRecord(
                direction="TX",
                operation="Write",
                characteristic="LED Timer",
                uuid=UUID_LED_TIMER,
                payload=payload,
                summary="Hủy hẹn giờ",
            )
        )
        return await self.read_timer()

    async def read_timer(self) -> TimerStatus:
        client = self._require_client()
        raw = bytes(await client.read_gatt_char(UUID_LED_TIMER))
        status = decode_timer(raw)
        summary = (
            f"{status.action.label_vi} còn {status.remaining_seconds}s"
            if status.is_active
            else "Không có hẹn giờ"
        )
        self._emit_packet(
            PacketRecord(
                direction="RX",
                operation="Read",
                characteristic="LED Timer",
                uuid=UUID_LED_TIMER,
                payload=raw,
                summary=summary,
            )
        )
        return status
