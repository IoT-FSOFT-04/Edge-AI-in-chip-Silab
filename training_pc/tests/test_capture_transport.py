"""Regression tests for retries, serial fragmentation and repeated recordings."""
import queue
import sys
import threading
import time
import unittest
import zlib
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/audio_capture"))
from protocol import PACKET_HEADER, PACKET_CRC, ProtocolError, parse_record_ready
from transport import Packet, WireReader, receive_clip
from capture_gui import CaptureGui


def packet(sequence, payload):
    header = PACKET_HEADER.pack(b"SLAD", 1, sequence, len(payload))
    return header + payload + PACKET_CRC.pack(zlib.crc32(header + payload) & 0xffffffff)


def recording(pcm):
    crc = zlib.crc32(pcm) & 0xffffffff
    count = (len(pcm)+511)//512
    ready = f"RECORD_READY,16000,1,16,{len(pcm)//2},{len(pcm)},{count},{crc}"
    done = f"RECORD_DONE,{len(pcm)//2},{len(pcm)},{crc}\r\n".encode()
    packets = [packet(i, pcm[i*512:(i+1)*512]) for i in range(count)]
    return ready, done, packets


class Serial:
    def __init__(self, data, fragment=4096, stop=None):
        self.data = bytearray(data)
        self.fragment = fragment
        self.stop = stop
        self.is_open = True
        self.written = []

    @property
    def in_waiting(self):
        return min(self.fragment, len(self.data))

    def read(self, count):
        data = bytes(self.data[:min(count, self.fragment)])
        del self.data[:len(data)]
        if not data:
            if self.stop:
                self.stop.set()
            time.sleep(.001)
        return data

    def write(self, data):
        self.written.append(data.decode().strip())
        return len(data)

    def flush(self):
        pass


class CaptureTransportTests(unittest.TestCase):
    def receive(self, pcm, sequence, fragment=4096):
        ready, done, packets = recording(pcm)
        connection = Serial(b"".join(packets[i] for i in sequence) + done, fragment)
        acks = []
        received = receive_clip(WireReader(connection), parse_record_ready(ready), acks.append)
        self.assertEqual(received, pcm)
        return acks

    def test_final_packet_retransmitted_before_done(self):
        pcm = bytes(range(256))*4
        acks = self.receive(pcm, [0, 1, 1, 1])
        self.assertEqual([x.split(",")[1] for x in acks], ["0", "1", "1", "1"])

    def test_full_duplicate_before_short_final_packet(self):
        self.receive(bytes(range(256))*2+b"\x12\x00"*20, [0, 0, 1, 1])

    def test_many_duplicates_do_not_consume_next_packet_retry_budget(self):
        self.receive(bytes(range(256))*4, [0, 0, 0, 0, 1])

    def test_fragmentation_at_every_byte(self):
        self.receive(bytes(range(256))*2+b"\0\0"*9, [0, 0, 1, 1], fragment=1)

    def test_partial_text_survives_timeout(self):
        connection = Serial(b"RECORD_STA")
        reader = WireReader(connection)
        self.assertIsNone(reader.read_message(.003))
        connection.data.extend(b"TUS,IDLE_MODE,0,0\r\n")
        self.assertEqual(reader.read_message(), "RECORD_STATUS,IDLE_MODE,0,0")

    def test_crc_retry_then_success(self):
        pcm = bytes(range(256))*2
        ready, done, packets = recording(pcm)
        damaged = packets[0][:-1] + bytes([packets[0][-1] ^ 0xff])
        acks = []
        result = receive_clip(WireReader(Serial(damaged+packets[0]+done)),
                              parse_record_ready(ready), acks.append)
        self.assertEqual(result, pcm)
        self.assertEqual(acks[0], "NACK,0")

    def test_changed_duplicate_and_early_done_are_rejected(self):
        pcm = b"\x12\x00"*512
        ready, done, packets = recording(pcm)
        for wire in [packets[0]+packet(0,b"\x11\x00"*256)+packets[1]+done, packets[0]+done]:
            with self.assertRaises(ProtocolError):
                receive_clip(WireReader(Serial(wire)), parse_record_ready(ready), lambda line: None)

    def test_board_error_is_read_as_text_during_binary_transfer(self):
        ready, _, _ = recording(bytes(512))
        with self.assertRaisesRegex(ProtocolError, "PACKET_RETRY_LIMIT"):
            receive_clip(WireReader(Serial(b"RECORD_ERROR,PACKET_RETRY_LIMIT\r\n")),
                         parse_record_ready(ready), lambda line: None)

    def test_twenty_recordings_through_gui_worker_no_tk_or_real_port(self):
        pcm = bytes(range(256))*2+b"\x12\x00"*20
        ready, done, packets = recording(pcm)
        wire = (ready.encode()+b"\r\n"+packets[0]+packets[0]+packets[1]+packets[1]+done
                +b"RECORD_STATUS,IDLE_MODE,0,0\r\n")
        stop, transferring = threading.Event(), threading.Event()
        connection = Serial(wire*20, fragment=37, stop=stop)
        gui = object.__new__(CaptureGui)
        gui.recording_label = "BAT_DEN"
        gui.write_lock = threading.Lock()
        events = queue.Queue()
        with patch("capture_gui.save_clip", return_value=Path("test.wav")) as save:
            gui._reader(connection, stop, events, transferring)
        collected = list(events.queue)
        self.assertFalse(any(e[0]=="fatal" for e in collected))
        self.assertEqual(sum(e[0]=="saved" for e in collected),20)
        self.assertEqual(save.call_count,20)
        self.assertTrue(all(call.args[1]==pcm for call in save.call_args_list))
        self.assertFalse(transferring.is_set())
        self.assertEqual(sum(line.startswith("ACK_DONE,") for line in connection.written),20)

    def test_transfer_blocks_status_writes(self):
        gui = object.__new__(CaptureGui)
        gui.transferring = threading.Event()
        gui.transferring.set()
        # No serial_connection needed: command must be discarded before access.
        gui.send_command("RECORD_STATUS")


if __name__ == "__main__":
    unittest.main()
