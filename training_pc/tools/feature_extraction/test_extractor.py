"""Native pipeline integration tests. Python creates fixtures, never features."""
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import numpy as np

EXE = Path(os.environ.get("KWS_FEATURES_EXE", str(Path(__file__).parent / "build/kws_features.exe"))).resolve()


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.count = 0
        self.cfg = json.loads(subprocess.check_output([str(EXE), "--config"], text=True))

    def tearDown(self):
        self.tmp.cleanup()

    def wav(self, pcm, rate=16000, channels=1, width=2):
        path = self.root / f"input{self.count}.wav"
        self.count += 1
        with wave.open(str(path), "wb") as f:
            f.setparams((channels, width, rate, 0, "NONE", "not compressed"))
            f.writeframes(pcm)
        return path

    def extract(self, path, chunk=512, valid=True):
        prefix = self.root / f"out{self.count}"
        self.count += 1
        run = subprocess.run([str(EXE), str(path), str(prefix), str(chunk)], capture_output=True, text=True)
        if not valid:
            self.assertNotEqual(run.returncode, 0)
            self.assertFalse(Path(str(prefix)+".u16.npy").exists())
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        raw = np.load(str(prefix)+".u16.npy", allow_pickle=False)
        self.normalized = np.load(str(prefix)+".f32.npy", allow_pickle=False)
        self.assertEqual(self.normalized.dtype, np.dtype("float32"))
        self.assertTrue(np.isfinite(self.normalized).all())
        # Independent MLTK/NumPy reference for validation only, not production DSP.
        ref = raw.astype(np.float32)
        ref -= np.mean(ref)
        ref /= np.std(ref) + 1e-6
        np.testing.assert_allclose(self.normalized, ref, atol=5e-4, rtol=5e-4)
        return (json.loads(run.stdout), raw,
                np.load(str(prefix)+".i8.npy", allow_pickle=False))

    def test_silence_and_shapes(self):
        for n in [320, 479, 480, 16000, 32000, 32017]:
            stats, raw, encoded = self.extract(self.wav(bytes(2*n)))
            self.assertEqual(raw.shape, (1+(n-320)//160, self.cfg["channels"]))
            self.assertEqual(raw.dtype, np.dtype("uint16"))
            self.assertEqual(encoded.dtype, np.dtype("int8"))
            self.assertTrue(np.all(raw==0))
            self.assertTrue(np.all(encoded==-128))
            self.assertTrue(np.all(self.normalized==0))
            self.assertEqual(stats["unframed_tail_samples"], (n-320)%160)

    def test_chunk_invariance_and_state_reset(self):
        pcm = np.random.default_rng(1234).integers(-16000,16001,32000,dtype=np.int16)
        path = self.wav(pcm.astype("<i2").tobytes())
        baseline = self.extract(path)
        normalized = self.normalized.copy()
        for chunk in [1, 7, 159, 160, 319, 320, 511, 997, 32000]:
            result = self.extract(path, chunk)
            np.testing.assert_array_equal(baseline[1], result[1])
            np.testing.assert_array_equal(baseline[2], result[2])
            np.testing.assert_array_equal(normalized, self.normalized)
        self.assertGreater(int(baseline[1].max()),0)
        self.assertEqual(int(baseline[2].max()),127)

    def test_wrong_formats_and_short_clip(self):
        for rate, channels, width in [(8000,1,2), (16000,2,2), (16000,1,1), (16000,1,3)]:
            self.extract(self.wav(bytes(3200*channels*width), rate, channels, width), valid=False)
        self.extract(self.wav(bytes(638)), valid=False)

    def test_riff_extra_chunk_and_padding(self):
        path = self.wav(bytes(32000))
        original = path.read_bytes()
        chunk = b"JUNK"+struct.pack("<I",3)+b"abc\0"
        modified = original[:12]+chunk+original[12:]
        modified = modified[:4]+struct.pack("<I",len(modified)-8)+modified[8:]
        path.write_bytes(modified)
        self.extract(path)

    def test_corruption_rejected(self):
        good = self.wav(bytes(32000)).read_bytes()
        for bad in [good[:-1], b"RIFX"+good[4:], good+b"extra", good[:34]+b"\x18\x00"+good[36:],
                    good[:28]+b"\0\0\0\0"+good[32:]]:
            path = self.root / "bad.wav"
            path.write_bytes(bad)
            self.extract(path, valid=False)

    def test_endian_and_clipping_metrics(self):
        pcm = np.array([-32768,32767,-1000,1000]*4000,dtype="<i2")
        stats, _, _ = self.extract(self.wav(pcm.tobytes()))
        self.assertEqual(stats["clipped_samples"],8000)
        self.assertEqual(stats["peak"],32768)
        self.assertAlmostEqual(stats["mean_pcm"],-.25)

    def test_unicode_input_and_output(self):
        path = self.wav(bytes(32000))
        unicode_dir = self.root / "thu âm tiếng Việt"
        unicode_dir.mkdir()
        renamed = unicode_dir / "BAT_DEN - Sao chép (2).wav"
        path.rename(renamed)
        self.root = unicode_dir
        self.extract(renamed)

    def test_dataset_packaging_keeps_label_ids_and_duplicates(self):
        dataset = self.root / "dataset"
        (dataset / "TAT_DEN").mkdir(parents=True)
        wav = self.wav(bytes(32000))
        for name in ["original.wav", "Sao chép.wav"]:
            (dataset / "TAT_DEN" / name).write_bytes(wav.read_bytes())
        classes = self.root / "classes.yaml"
        classes.write_text("classes:\n  - BAT_DEN\n  - TAT_DEN\n", encoding="utf-8")
        output = self.root / "package"
        run = subprocess.run([sys.executable, str(Path(__file__).with_name("export_dataset.py")),
                              "--exe", str(EXE), "--dataset", str(dataset),
                              "--classes", str(classes), "--output", str(output)],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode,0,run.stderr)
        report = json.loads((output / "dataset_report.json").read_text())
        self.assertEqual(report["exported"],2)
        self.assertEqual(report["unique_pcm_count"],1)
        self.assertEqual(report["missing_labels"],["BAT_DEN"])
        np.testing.assert_array_equal(np.load(output / "y.npy"),[1,1])
        self.assertEqual(np.load(output / "X_normalized_float32.npy").shape,(2,99,self.cfg["channels"]))
        self.assertFalse((output / "X_int8.npy").exists())
        self.assertFalse((output / "X_raw_uint16.npy").exists())
        self.assertFalse(list(output.rglob("*.u16.npy")))


if __name__ == "__main__":
    unittest.main()
