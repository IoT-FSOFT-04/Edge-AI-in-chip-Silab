"""Python GUI (CustomTkinter) + BLE Client for EFR32 VoiceLED.

Run from repository root:
    python -m gui.app
or directly:
    python gui/app.py
"""

from __future__ import annotations

from concurrent.futures import Future
from datetime import datetime
from pathlib import Path
import queue
import sys
import time
import tkinter as tk
from typing import Any, Callable

# Allow launching directly via `python gui/app.py` from any working directory.
if __package__ in (None, ""):
    _repo_root = str(Path(__file__).resolve().parent.parent)
    if _repo_root not in sys.path:
        sys.path.insert(0, _repo_root)

import customtkinter as ctk

from gui.ble_client import BleLedClient
from gui.client_base import BaseLedClient, ClientCallbacks
from gui.mock_client import MockLedClient
from gui.protocol import (
    AiResult,
    DEFAULT_BRIGHTNESS,
    DeviceInfo,
    LedSnapshot,
    PacketRecord,
    TimerAction,
    TimerStatus,
    compute_total_seconds,
    format_duration,
)

POLL_INTERVAL_MS = 50
TIMER_RESYNC_PERIOD_S = 10
ECHO_SUPPRESS_WINDOW_S = 2.5


def _blend_amber_color(is_on: bool, brightness: int) -> tuple[str, str]:
    """Return (fill_hex, ring_hex) reflecting LED ON/OFF and brightness."""
    if not is_on or brightness <= 0:
        return ("#2B303A", "#434B59")
    ratio = max(0.15, min(1.0, brightness / 100.0))
    r = int(110 + (255 - 110) * ratio)
    g = int(85 + (208 - 85) * ratio)
    b = int(35 + (64 - 35) * ratio)
    ring_r = min(255, r + 20)
    ring_g = min(255, g + 15)
    ring_b = min(255, b + 40)
    return (f"#{r:02x}{g:02x}{b:02x}", f"#{ring_r:02x}{ring_g:02x}{ring_b:02x}")


class VoiceLedApp(ctk.CTk):
    """Main desktop window controlling EFR32 VoiceLED over BLE GATT."""

    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("EFR32 VoiceLED — Điều khiển đèn BLE & Edge AI")
        self.geometry("920x680")
        self.minsize(840, 620)

        self._events: queue.Queue[tuple[str, Any]] = queue.Queue()
        self._client: BaseLedClient | None = None
        self._devices: list[DeviceInfo] = []
        self._device_map: dict[str, DeviceInfo] = {}

        # Synchronized device state
        self._connected = False
        self._is_on = False
        self._brightness = DEFAULT_BRIGHTNESS
        self._timer_status = TimerStatus()
        self._timer_ticks_since_sync = 0
        self._ai_result = AiResult.UNKNOWN
        self._ai_source_note = "Đang chờ nhận diện từ kit"

        # Guards against write-echo Notify loops and AI vs GUI attribution
        self._updating_ui = False
        self._pending_gui_state: tuple[bool, float] | None = None
        self._timer_expiring_until: float = 0.0

        self._mode_var = ctk.StringVar(value="BLE thật")
        self._include_all_var = ctk.BooleanVar(value=False)
        self._device_var = ctk.StringVar(value="Chưa quét thiết bị")
        self._timer_action_var = ctk.StringVar(value="Hẹn TẮT")
        self._minutes_var = ctk.StringVar(value="0")
        self._seconds_var = ctk.StringVar(value="10")

        self._build_layout()
        self._switch_client_mode("BLE thật", log_change=False)
        self._set_controls_enabled(False)
        self._update_led_visuals()
        self._update_timer_display()
        self._update_ai_display()

        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(POLL_INTERVAL_MS, self._process_events)
        self.after(1000, self._tick_timer)

    # ------------------------------------------------------------------ UI Build
    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_connection_bar()

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=16, pady=(0, 14))
        body.grid_columnconfigure(0, weight=1, uniform="col")
        body.grid_columnconfigure(1, weight=1, uniform="col")
        body.grid_rowconfigure(0, weight=1)

        left_col = ctk.CTkFrame(body, fg_color="transparent")
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_col.grid_columnconfigure(0, weight=1)
        left_col.grid_rowconfigure(0, weight=1)

        right_col = ctk.CTkFrame(body, fg_color="transparent")
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        right_col.grid_columnconfigure(0, weight=1)
        right_col.grid_rowconfigure(1, weight=1)

        self._build_led_card(left_col)
        self._build_timer_card(left_col)
        self._build_ai_card(right_col)
        self._build_log_card(right_col)

    def _build_connection_bar(self) -> None:
        bar = ctk.CTkFrame(self, corner_radius=12)
        bar.grid(row=0, column=0, sticky="ew", padx=16, pady=14)
        bar.grid_columnconfigure(2, weight=1)

        mode_seg = ctk.CTkSegmentedButton(
            bar,
            values=["BLE thật", "Mock Mode"],
            variable=self._mode_var,
            command=self._on_mode_selected,
            width=180,
        )
        mode_seg.grid(row=0, column=0, padx=(12, 8), pady=12)

        self._scan_btn = ctk.CTkButton(
            bar, text="Quét BLE", width=96, command=self._on_scan_clicked
        )
        self._scan_btn.grid(row=0, column=1, padx=4, pady=12)

        self._device_menu = ctk.CTkOptionMenu(
            bar,
            variable=self._device_var,
            values=["Chưa quét thiết bị"],
            dynamic_resizing=False,
        )
        self._device_menu.grid(row=0, column=2, sticky="ew", padx=6, pady=12)

        self._connect_btn = ctk.CTkButton(
            bar,
            text="Kết nối",
            width=110,
            fg_color="#1F7A4C",
            hover_color="#19633D",
            command=self._on_connect_toggle,
        )
        self._connect_btn.grid(row=0, column=3, padx=6, pady=12)

        self._conn_badge = ctk.CTkLabel(
            bar,
            text="● Chưa kết nối",
            text_color="#F87171",
            font=ctk.CTkFont(size=13, weight="bold"),
            width=128,
        )
        self._conn_badge.grid(row=0, column=4, padx=(6, 12), pady=12)

        # Secondary options row: show all BLE devices & Mock simulator triggers
        sub = ctk.CTkFrame(bar, fg_color="transparent")
        sub.grid(row=1, column=0, columnspan=5, sticky="ew", padx=12, pady=(0, 8))
        sub.grid_columnconfigure(1, weight=1)

        self._all_devices_chk = ctk.CTkCheckBox(
            sub,
            text="Hiện tất cả thiết bị BLE (khi debug)",
            variable=self._include_all_var,
            font=ctk.CTkFont(size=12),
        )
        self._all_devices_chk.grid(row=0, column=0, sticky="w")

        self._mock_bar = ctk.CTkFrame(sub, fg_color="transparent")
        self._mock_bar.grid(row=0, column=1, sticky="e")

        self._mock_yes_btn = ctk.CTkButton(
            self._mock_bar,
            text="Giả lập AI: YES",
            width=118,
            height=26,
            fg_color="#2563EB",
            command=lambda: self._on_mock_voice(AiResult.YES),
        )
        self._mock_yes_btn.pack(side="left", padx=4)

        self._mock_no_btn = ctk.CTkButton(
            self._mock_bar,
            text="Giả lập AI: NO",
            width=112,
            height=26,
            fg_color="#64748B",
            command=lambda: self._on_mock_voice(AiResult.NO),
        )
        self._mock_no_btn.pack(side="left", padx=4)

        self._mock_drop_btn = ctk.CTkButton(
            self._mock_bar,
            text="Giả lập rớt BLE",
            width=118,
            height=26,
            fg_color="#B91C1C",
            hover_color="#991B1B",
            command=self._on_mock_disconnect,
        )
        self._mock_drop_btn.pack(side="left", padx=(4, 0))
        self._mock_bar.grid_remove()

    def _build_led_card(self, parent: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(parent, corner_radius=12)
        card.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        card.grid_columnconfigure(0, weight=1)

        header = ctk.CTkLabel(
            card,
            text="Điều khiển đèn LED0",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        header.grid(row=0, column=0, sticky="w", padx=16, pady=(14, 6))

        # Canvas visual bulb
        self._bulb_canvas = tk.Canvas(
            card,
            width=136,
            height=136,
            bg="#2B2B2B",
            highlightthickness=0,
        )
        self._bulb_canvas.grid(row=1, column=0, pady=(4, 4))
        self._bulb_ring = self._bulb_canvas.create_oval(
            10, 10, 126, 126, width=4, outline="#434B59", fill="#2B303A"
        )
        self._bulb_text = self._bulb_canvas.create_text(
            68, 68, text="TẮT", fill="#E5E7EB", font=("Segoe UI", 16, "bold")
        )

        self._state_detail_lbl = ctk.CTkLabel(
            card,
            text="Trạng thái: OFF  •  Độ sáng lưu: 100%",
            font=ctk.CTkFont(size=13),
            text_color="#CBD5E1",
        )
        self._state_detail_lbl.grid(row=2, column=0, pady=(2, 10))

        self._toggle_btn = ctk.CTkButton(
            card,
            text="BẬT ĐÈN",
            height=42,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._on_toggle_led,
        )
        self._toggle_btn.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 14))

        # Brightness control
        bright_header = ctk.CTkFrame(card, fg_color="transparent")
        bright_header.grid(row=4, column=0, sticky="ew", padx=20)
        bright_header.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            bright_header,
            text="Độ sáng PWM (0–100%)",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self._brightness_val_lbl = ctk.CTkLabel(
            bright_header,
            text="100%",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#FBBF24",
        )
        self._brightness_val_lbl.grid(row=0, column=1, sticky="e")

        self._brightness_slider = ctk.CTkSlider(
            card,
            from_=0,
            to=100,
            number_of_steps=100,
            command=self._on_brightness_slide,
        )
        self._brightness_slider.set(DEFAULT_BRIGHTNESS)
        self._brightness_slider.grid(row=5, column=0, sticky="ew", padx=20, pady=(6, 8))
        self._brightness_slider.bind("<ButtonRelease-1>", self._on_brightness_release)

        presets = ctk.CTkFrame(card, fg_color="transparent")
        presets.grid(row=6, column=0, sticky="ew", padx=20, pady=(0, 14))
        self._brightness_preset_btns: list[ctk.CTkButton] = []
        for idx, pct in enumerate((0, 30, 60, 100)):
            presets.grid_columnconfigure(idx, weight=1)
            btn = ctk.CTkButton(
                presets,
                text=f"{pct}%",
                height=28,
                fg_color="#334155",
                hover_color="#475569",
                command=lambda p=pct: self._apply_brightness_preset(p),
            )
            btn.grid(row=0, column=idx, sticky="ew", padx=3)
            self._brightness_preset_btns.append(btn)

    def _build_timer_card(self, parent: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(parent, corner_radius=12)
        card.grid(row=1, column=0, sticky="ew")
        card.grid_columnconfigure(0, weight=1)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 8))
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top,
            text="Hẹn giờ bật / tắt đèn",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        self._sync_timer_btn = ctk.CTkButton(
            top,
            text="Đọc Timer",
            width=90,
            height=26,
            fg_color="#334155",
            hover_color="#475569",
            command=self._on_read_timer_clicked,
        )
        self._sync_timer_btn.grid(row=0, column=1, sticky="e")

        self._timer_status_lbl = ctk.CTkLabel(
            card,
            text="Chưa có hẹn giờ",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#94A3B8",
        )
        self._timer_status_lbl.grid(row=1, column=0, padx=16, pady=(0, 8))

        self._timer_action_seg = ctk.CTkSegmentedButton(
            card,
            values=["Hẹn BẬT", "Hẹn TẮT"],
            variable=self._timer_action_var,
        )
        self._timer_action_seg.grid(row=2, column=0, sticky="ew", padx=16, pady=(0, 8))

        inputs = ctk.CTkFrame(card, fg_color="transparent")
        inputs.grid(row=3, column=0, sticky="ew", padx=16, pady=(0, 8))
        inputs.grid_columnconfigure(1, weight=1)
        inputs.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(inputs, text="Phút:").grid(row=0, column=0, padx=(0, 6))
        self._min_entry = ctk.CTkEntry(inputs, textvariable=self._minutes_var, width=70)
        self._min_entry.grid(row=0, column=1, sticky="ew", padx=(0, 12))

        ctk.CTkLabel(inputs, text="Giây:").grid(row=0, column=2, padx=(0, 6))
        self._sec_entry = ctk.CTkEntry(inputs, textvariable=self._seconds_var, width=70)
        self._sec_entry.grid(row=0, column=3, sticky="ew")

        quick = ctk.CTkFrame(card, fg_color="transparent")
        quick.grid(row=4, column=0, sticky="ew", padx=16, pady=(0, 8))
        self._timer_preset_btns: list[ctk.CTkButton] = []
        for idx, (label, m, s) in enumerate(
            [("10s", 0, 10), ("30s", 0, 30), ("1 phút", 1, 0), ("5 phút", 5, 0)]
        ):
            quick.grid_columnconfigure(idx, weight=1)
            btn = ctk.CTkButton(
                quick,
                text=label,
                height=26,
                fg_color="#334155",
                hover_color="#475569",
                command=lambda mins=m, secs=s: self._fill_timer_preset(mins, secs),
            )
            btn.grid(row=0, column=idx, sticky="ew", padx=3)
            self._timer_preset_btns.append(btn)

        actions = ctk.CTkFrame(card, fg_color="transparent")
        actions.grid(row=5, column=0, sticky="ew", padx=16, pady=(0, 14))
        actions.grid_columnconfigure(0, weight=1)
        actions.grid_columnconfigure(1, weight=1)

        self._set_timer_btn = ctk.CTkButton(
            actions,
            text="Đặt hẹn giờ",
            height=34,
            command=self._on_set_timer_clicked,
        )
        self._set_timer_btn.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self._cancel_timer_btn = ctk.CTkButton(
            actions,
            text="Hủy hẹn giờ",
            height=34,
            fg_color="#991B1B",
            hover_color="#7F1D1D",
            command=self._on_cancel_timer_clicked,
        )
        self._cancel_timer_btn.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _build_ai_card(self, parent: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(parent, corner_radius=12)
        card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card,
            text="Kết quả nhận diện Edge AI (YES / NO)",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).grid(row=0, column=0, sticky="w", padx=16, pady=(14, 8))

        self._ai_badge = ctk.CTkLabel(
            card,
            text="Chờ lệnh",
            corner_radius=10,
            height=64,
            fg_color="#334155",
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        self._ai_badge.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))

        self._ai_note_lbl = ctk.CTkLabel(
            card,
            text=self._ai_source_note,
            font=ctk.CTkFont(size=12),
            text_color="#94A3B8",
        )
        self._ai_note_lbl.grid(row=2, column=0, sticky="w", padx=16, pady=(0, 14))

    def _build_log_card(self, parent: ctk.CTkFrame) -> None:
        card = ctk.CTkFrame(parent, corner_radius=12)
        card.grid(row=1, column=0, sticky="nsew")
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(2, weight=1)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", padx=16, pady=(12, 6))
        top.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            top,
            text="Dữ liệu truyền BLE (HEX) & Nhật ký",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).grid(row=0, column=0, sticky="w")

        ctk.CTkButton(
            top,
            text="Xóa log",
            width=72,
            height=24,
            fg_color="#334155",
            hover_color="#475569",
            command=self._clear_log,
        ).grid(row=0, column=1, sticky="e")

        # Live latest TX / RX raw packet monitor
        pkt_box = ctk.CTkFrame(card, corner_radius=8, fg_color="#1E293B")
        pkt_box.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 8))
        pkt_box.grid_columnconfigure(1, weight=1)

        mono_font = ctk.CTkFont(family="Consolas", size=12)
        mono_bold = ctk.CTkFont(family="Consolas", size=12, weight="bold")

        ctk.CTkLabel(
            pkt_box, text="TX (Gửi):", font=mono_bold, text_color="#38BDF8"
        ).grid(row=0, column=0, sticky="w", padx=(10, 6), pady=(6, 2))
        self._last_tx_lbl = ctk.CTkLabel(
            pkt_box,
            text="Chưa gửi gói nào",
            font=mono_font,
            text_color="#E2E8F0",
            anchor="w",
        )
        self._last_tx_lbl.grid(row=0, column=1, sticky="ew", padx=(0, 10), pady=(6, 2))

        ctk.CTkLabel(
            pkt_box, text="RX (Nhận):", font=mono_bold, text_color="#4ADE80"
        ).grid(row=1, column=0, sticky="w", padx=(10, 6), pady=(2, 6))
        self._last_rx_lbl = ctk.CTkLabel(
            pkt_box,
            text="Chưa nhận gói nào",
            font=mono_font,
            text_color="#E2E8F0",
            anchor="w",
        )
        self._last_rx_lbl.grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(2, 6))

        self._log_box = ctk.CTkTextbox(
            card,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="word",
            state="disabled",
        )
        self._log_box.grid(row=2, column=0, sticky="nsew", padx=16, pady=(0, 14))
        self._log_box.tag_config("tx", foreground="#38BDF8")
        self._log_box.tag_config("rx", foreground="#4ADE80")
        self._log_box.tag_config("err", foreground="#F87171")
        self._log_box.tag_config("info", foreground="#E2E8F0")

    # ------------------------------------------------------------- Client Wiring
    def _make_callbacks(self) -> ClientCallbacks:
        return ClientCallbacks(
            on_state_notify=lambda s: self._events.put(("state_notify", s)),
            on_brightness_notify=lambda b: self._events.put(("brightness_notify", b)),
            on_ai_result_notify=lambda r: self._events.put(("ai_notify", r)),
            on_disconnected=lambda msg: self._events.put(("disconnected", msg)),
            on_log=lambda msg: self._events.put(("log", msg)),
            on_packet=lambda pkt: self._events.put(("packet", pkt)),
        )

    def _switch_client_mode(self, mode: str, log_change: bool = True) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None

        self._connected = False
        self._devices = []
        self._device_map = {}
        self._device_menu.configure(values=["Chưa quét thiết bị"])
        self._device_var.set("Chưa quét thiết bị")
        self._set_controls_enabled(False)
        self._update_connection_badge(False)

        callbacks = self._make_callbacks()
        if mode == "Mock Mode":
            self._client = MockLedClient(callbacks)
            self._mock_bar.grid()
            self._all_devices_chk.grid_remove()
            if log_change:
                self._append_log("Chuyển sang Mock Mode (giả lập chip EFR32 VoiceLED).")
            self._on_scan_clicked()
        else:
            self._client = BleLedClient(callbacks)
            self._mock_bar.grid_remove()
            self._all_devices_chk.grid()
            if log_change:
                self._append_log("Chuyển sang chế độ BLE thật (Bleak).")

    def _run_async(
        self,
        coro: Any,
        on_success: Callable[[Any], None] | None = None,
        on_error: Callable[[Exception], None] | None = None,
    ) -> None:
        if self._client is None:
            return
        future: Future[Any] = self._client.submit(coro)

        def _done(f: Future[Any]) -> None:
            try:
                result = f.result()
            except Exception as exc:
                self._events.put(("future_err", (on_error, exc)))
            else:
                self._events.put(("future_ok", (on_success, result)))

        future.add_done_callback(_done)

    # ------------------------------------------------------------ Event Pumping
    def _process_events(self) -> None:
        try:
            while True:
                kind, payload = self._events.get_nowait()
                if kind == "log":
                    self._append_log(str(payload))
                elif kind == "packet":
                    self._handle_packet(payload)
                elif kind == "state_notify":
                    self._handle_state_notify(bool(payload))
                elif kind == "brightness_notify":
                    self._handle_brightness_notify(int(payload))
                elif kind == "ai_notify":
                    self._handle_ai_notify(payload, inferred=False)
                elif kind == "disconnected":
                    self._handle_disconnected(str(payload))
                elif kind == "future_ok":
                    cb, result = payload
                    if cb:
                        cb(result)
                elif kind == "future_err":
                    cb, exc = payload
                    if cb:
                        cb(exc)
                    else:
                        self._append_log(f"LỖI: {exc}")
        except queue.Empty:
            pass
        finally:
            if self.winfo_exists():
                self.after(POLL_INTERVAL_MS, self._process_events)

    def _handle_state_notify(self, is_on: bool) -> None:
        self._is_on = is_on
        self._update_led_visuals()

        now = time.monotonic()
        from_gui = False
        if self._pending_gui_state is not None:
            expected_state, ts = self._pending_gui_state
            if now - ts <= ECHO_SUPPRESS_WINDOW_S and expected_state == is_on:
                from_gui = True
            self._pending_gui_state = None

        from_timer = now <= self._timer_expiring_until

        # If firmware has no dedicated AI characteristic yet, infer external
        # state transitions (neither GUI write nor timer expiry) as AI commands.
        if (
            self._client is not None
            and not self._client.has_ai_result_characteristic
            and not from_gui
            and not from_timer
        ):
            inferred = AiResult.YES if is_on else AiResult.NO
            self._handle_ai_notify(inferred, inferred=True)

        if self._timer_status.is_active and self._connected and self._client is not None:
            self._run_async(self._client.read_timer(), on_success=self._apply_timer_status)

    def _handle_brightness_notify(self, brightness: int) -> None:
        self._brightness = brightness
        self._updating_ui = True
        try:
            self._brightness_slider.set(brightness)
        finally:
            self._updating_ui = False
        self._update_led_visuals()

    def _handle_ai_notify(self, result: AiResult, inferred: bool) -> None:
        self._ai_result = result
        ts = datetime.now().strftime("%H:%M:%S")
        if inferred:
            self._ai_source_note = (
                f"Cập nhật lúc {ts} (suy luận từ LED State Notify — chưa có UUID AI riêng)"
            )
        else:
            self._ai_source_note = f"Nhận trực tiếp lúc {ts}"
        self._update_ai_display()

    def _handle_disconnected(self, reason: str) -> None:
        self._connected = False
        self._timer_status = TimerStatus()
        self._set_controls_enabled(False)
        self._update_connection_badge(False, label=reason)
        self._update_timer_display()

    # --------------------------------------------------------------- UI Actions
    def _on_mode_selected(self, mode: str) -> None:
        self._switch_client_mode(mode, log_change=True)

    def _on_scan_clicked(self) -> None:
        if self._client is None:
            return
        self._scan_btn.configure(state="disabled", text="Đang quét...")
        include_all = bool(self._include_all_var.get())

        def _ok(devices: list[DeviceInfo]) -> None:
            self._scan_btn.configure(state="normal", text="Quét BLE")
            self._devices = devices
            self._device_map = {d.display_label(): d for d in devices}
            if devices:
                labels = list(self._device_map.keys())
                self._device_menu.configure(values=labels)
                self._device_var.set(labels[0])
            else:
                self._device_menu.configure(values=["Không tìm thấy EFR32 VoiceLED"])
                self._device_var.set("Không tìm thấy EFR32 VoiceLED")

        def _err(exc: Exception) -> None:
            self._scan_btn.configure(state="normal", text="Quét BLE")
            self._append_log(f"LỖI quét BLE: {exc}")

        self._run_async(
            self._client.scan(timeout=5.0, include_all=include_all),
            on_success=_ok,
            on_error=_err,
        )

    def _on_connect_toggle(self) -> None:
        if self._client is None:
            return
        if self._connected:
            self._connect_btn.configure(state="disabled")
            self._run_async(
                self._client.disconnect(),
                on_success=lambda _: self._connect_btn.configure(state="normal"),
                on_error=lambda exc: (
                    self._connect_btn.configure(state="normal"),
                    self._append_log(f"LỖI ngắt kết nối: {exc}"),
                ),
            )
            return

        selected = self._device_map.get(self._device_var.get())
        if selected is None:
            self._append_log("Vui lòng bấm 'Quét BLE' và chọn thiết bị trước khi kết nối.")
            return

        self._connect_btn.configure(state="disabled", text="Đang nối...")
        self._scan_btn.configure(state="disabled")

        def _ok(snapshot: LedSnapshot) -> None:
            self._connected = True
            self._scan_btn.configure(state="normal")
            self._connect_btn.configure(state="normal")
            self._update_connection_badge(True)
            self._set_controls_enabled(True)
            self._apply_snapshot(snapshot)

        def _err(exc: Exception) -> None:
            self._connected = False
            self._scan_btn.configure(state="normal")
            self._connect_btn.configure(state="normal")
            self._update_connection_badge(False)
            self._set_controls_enabled(False)
            self._append_log(f"LỖI kết nối BLE: {exc}")

        self._run_async(
            self._client.connect(selected.address),
            on_success=_ok,
            on_error=_err,
        )

    def _on_toggle_led(self) -> None:
        if not self._connected or self._client is None:
            return
        target = not self._is_on
        self._pending_gui_state = (target, time.monotonic())

        def _ok(_: Any) -> None:
            self._is_on = target
            self._update_led_visuals()

        def _err(exc: Exception) -> None:
            self._pending_gui_state = None
            self._append_log(f"LỖI bật/tắt đèn: {exc}")

        self._run_async(
            self._client.set_state(target), on_success=_ok, on_error=_err
        )

    def _on_brightness_slide(self, value: float) -> None:
        if self._updating_ui:
            return
        pct = int(round(value))
        self._brightness = pct
        self._update_led_visuals()

    def _on_brightness_release(self, _event: Any) -> None:
        if not self._connected or self._client is None or self._updating_ui:
            return
        pct = int(round(self._brightness_slider.get()))
        self._send_brightness(pct)

    def _apply_brightness_preset(self, pct: int) -> None:
        if not self._connected or self._client is None:
            return
        self._updating_ui = True
        try:
            self._brightness_slider.set(pct)
        finally:
            self._updating_ui = False
        self._brightness = pct
        self._update_led_visuals()
        self._send_brightness(pct)

    def _send_brightness(self, pct: int) -> None:
        if self._client is None:
            return
        self._run_async(
            self._client.set_brightness(pct),
            on_error=lambda exc: self._append_log(f"LỖI chỉnh độ sáng: {exc}"),
        )

    def _fill_timer_preset(self, minutes: int, seconds: int) -> None:
        self._minutes_var.set(str(minutes))
        self._seconds_var.set(str(seconds))

    def _on_set_timer_clicked(self) -> None:
        if not self._connected or self._client is None:
            return
        try:
            mins = int((self._minutes_var.get() or "0").strip())
            secs = int((self._seconds_var.get() or "0").strip())
            total = compute_total_seconds(0, mins, secs)
        except (TypeError, ValueError) as exc:
            self._append_log(f"Giá trị hẹn giờ không hợp lệ: {exc}")
            return

        action = (
            TimerAction.ON
            if self._timer_action_var.get() == "Hẹn BẬT"
            else TimerAction.OFF
        )
        self._run_async(
            self._client.set_timer(action, total),
            on_success=self._apply_timer_status,
            on_error=lambda exc: self._append_log(f"LỖI đặt hẹn giờ: {exc}"),
        )

    def _on_cancel_timer_clicked(self) -> None:
        if not self._connected or self._client is None:
            return
        self._run_async(
            self._client.cancel_timer(),
            on_success=self._apply_timer_status,
            on_error=lambda exc: self._append_log(f"LỖI hủy hẹn giờ: {exc}"),
        )

    def _on_read_timer_clicked(self) -> None:
        if not self._connected or self._client is None:
            return

        self._run_async(
            self._client.read_timer(),
            on_success=self._apply_timer_status,
            on_error=lambda exc: self._append_log(f"LỖI đọc timer: {exc}"),
        )

    def _on_mock_voice(self, result: AiResult) -> None:
        if not isinstance(self._client, MockLedClient) or not self._connected:
            self._append_log("Hãy kết nối Mock device trước khi giả lập giọng nói AI.")
            return
        self._run_async(
            self._client.simulate_voice_keyword(result),
            on_error=lambda exc: self._append_log(f"LỖI giả lập AI: {exc}"),
        )

    def _on_mock_disconnect(self) -> None:
        if not isinstance(self._client, MockLedClient) or not self._connected:
            return
        self._run_async(self._client.simulate_disconnect())

    # ------------------------------------------------------------ State Rendering
    def _apply_snapshot(self, snapshot: LedSnapshot) -> None:
        self._is_on = snapshot.is_on
        self._brightness = snapshot.brightness
        self._updating_ui = True
        try:
            self._brightness_slider.set(snapshot.brightness)
        finally:
            self._updating_ui = False
        self._update_led_visuals()
        self._apply_timer_status(snapshot.timer)

    def _apply_timer_status(self, status: TimerStatus) -> None:
        self._timer_status = status
        self._timer_ticks_since_sync = 0
        self._update_timer_display()

    def _tick_timer(self) -> None:
        if self._connected and self._timer_status.is_active:
            next_remaining = max(0, self._timer_status.remaining_seconds - 1)
            if next_remaining == 0:
                self._timer_status = TimerStatus(TimerAction.NONE, 0)
                self._timer_expiring_until = time.monotonic() + ECHO_SUPPRESS_WINDOW_S
                self._update_timer_display()
                if self._client is not None:
                    # Confirm final state with MCU after timer expiry.
                    self.after(450, self._resync_after_timer_expiry)
            else:
                self._timer_status = TimerStatus(
                    self._timer_status.action, next_remaining
                )
                self._update_timer_display()
                self._timer_ticks_since_sync += 1
                if (
                    self._timer_ticks_since_sync >= TIMER_RESYNC_PERIOD_S
                    and self._client is not None
                ):
                    self._timer_ticks_since_sync = 0
                    self._run_async(
                        self._client.read_timer(),
                        on_success=self._apply_timer_status,
                    )

        if self.winfo_exists():
            self.after(1000, self._tick_timer)

    def _resync_after_timer_expiry(self) -> None:
        if not self._connected or self._client is None:
            return
        self._run_async(
            self._client.read_snapshot(),
            on_success=self._apply_snapshot,
        )

    def _update_connection_badge(
        self, connected: bool, label: str | None = None
    ) -> None:
        if connected:
            self._conn_badge.configure(text="● Đã kết nối", text_color="#4ADE80")
            self._connect_btn.configure(
                text="Ngắt kết nối", fg_color="#B91C1C", hover_color="#991B1B"
            )
        else:
            text = f"● {label}" if label else "● Chưa kết nối"
            self._conn_badge.configure(text=text, text_color="#F87171")
            self._connect_btn.configure(
                text="Kết nối", fg_color="#1F7A4C", hover_color="#19633D"
            )

    def _set_controls_enabled(self, enabled: bool) -> None:
        state = "normal" if enabled else "disabled"
        self._toggle_btn.configure(state=state)
        self._brightness_slider.configure(state=state)
        for btn in self._brightness_preset_btns:
            btn.configure(state=state)
        self._timer_action_seg.configure(state=state)
        self._min_entry.configure(state=state)
        self._sec_entry.configure(state=state)
        for btn in self._timer_preset_btns:
            btn.configure(state=state)
        self._set_timer_btn.configure(state=state)
        self._cancel_timer_btn.configure(state=state)
        self._sync_timer_btn.configure(state=state)
        self._mock_yes_btn.configure(state=state)
        self._mock_no_btn.configure(state=state)
        self._mock_drop_btn.configure(state=state)

    def _update_led_visuals(self) -> None:
        fill_hex, ring_hex = _blend_amber_color(self._is_on, self._brightness)
        self._bulb_canvas.itemconfigure(
            self._bulb_ring, fill=fill_hex, outline=ring_hex
        )
        if self._is_on:
            self._bulb_canvas.itemconfigure(
                self._bulb_text,
                text=f"BẬT\n{self._brightness}%",
                fill="#111827",
            )
            self._toggle_btn.configure(
                text="TẮT ĐÈN", fg_color="#D97706", hover_color="#B45309"
            )
            self._state_detail_lbl.configure(
                text=f"Trạng thái: ON  •  Độ sáng hiện tại: {self._brightness}%"
            )
        else:
            self._bulb_canvas.itemconfigure(
                self._bulb_text, text="TẮT", fill="#E5E7EB"
            )
            self._toggle_btn.configure(
                text="BẬT ĐÈN", fg_color="#2563EB", hover_color="#1D4ED8"
            )
            self._state_detail_lbl.configure(
                text=f"Trạng thái: OFF  •  Độ sáng lưu: {self._brightness}%"
            )
        self._brightness_val_lbl.configure(text=f"{self._brightness}%")

    def _update_timer_display(self) -> None:
        if self._timer_status.is_active:
            clock = format_duration(self._timer_status.remaining_seconds)
            self._timer_status_lbl.configure(
                text=f"{self._timer_status.action.label_vi} sau {clock}",
                text_color="#38BDF8",
            )
        else:
            self._timer_status_lbl.configure(
                text="Chưa có hẹn giờ",
                text_color="#94A3B8",
            )

    def _update_ai_display(self) -> None:
        if self._ai_result is AiResult.YES:
            self._ai_badge.configure(text="YES (Bật)", fg_color="#15803D")
        elif self._ai_result is AiResult.NO:
            self._ai_badge.configure(text="NO (Tắt)", fg_color="#B91C1C")
        else:
            self._ai_badge.configure(text="Chờ lệnh", fg_color="#334155")
        self._ai_note_lbl.configure(text=self._ai_source_note)

    def _handle_packet(self, packet: PacketRecord) -> None:
        brief = packet.format_brief()
        if packet.direction == "TX":
            self._last_tx_lbl.configure(text=brief)
            tag = "tx"
        else:
            self._last_rx_lbl.configure(text=brief)
            tag = "rx"
        self._append_log(packet.format_log(), tag=tag)

    def _append_log(self, message: str, tag: str | None = None) -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        if tag is None:
            tag = "err" if message.startswith("LỖI") else "info"
        self._log_box.configure(state="normal")
        self._log_box.insert("end", f"[{ts}] {message}\n", tag)
        self._log_box.see("end")
        self._log_box.configure(state="disabled")

    def _clear_log(self) -> None:
        self._log_box.configure(state="normal")
        self._log_box.delete("1.0", "end")
        self._log_box.configure(state="disabled")
        self._last_tx_lbl.configure(text="Chưa gửi gói nào")
        self._last_rx_lbl.configure(text="Chưa nhận gói nào")

    def _on_close(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
        self.destroy()


def main() -> None:
    app = VoiceLedApp()
    app.mainloop()


if __name__ == "__main__":
    main()
