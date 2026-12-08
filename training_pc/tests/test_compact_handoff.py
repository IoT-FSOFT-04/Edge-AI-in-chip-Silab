import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools/feature_extraction"))
from prepare_training_dataset import main


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class CompactHandoffTests(unittest.TestCase):
    def test_feature_tensor_and_original_wavs_are_stored_once(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "features"
            dataset = root / "dataset"
            output = root / "compact"
            source.mkdir()
            wav_dir = dataset / "BAT_DEN"
            wav_dir.mkdir(parents=True)

            source_x = np.stack([
                np.zeros((199, 68), dtype=np.float32),
                np.ones((199, 68), dtype=np.float32),
            ])
            np.save(source / "X_normalized_float32.npy", source_x)
            (source / "classes.yaml").write_text("classes: [BAT_DEN]\n", encoding="utf-8")
            (source / "sources.sha256").write_text("source hash\n", encoding="utf-8")
            (source / "label_map.json").write_text('{"BAT_DEN": 0}\n', encoding="utf-8")
            config = {
                "sample_rate_hz": 16000,
                "window_size_ms": 20,
                "window_step_ms": 10,
                "fft_length": 512,
                "channels": 68,
                "lower_band_hz": 125,
                "upper_band_hz": 8000,
                "window": "test",
                "dc_notch": {"enabled": 1},
                "noise_reduction": {"enabled": 1},
                "pcan": {"enabled": 0},
                "log": {"scale_shift": 6},
                "audio_gain": 1,
            }
            (source / "frontend_config.json").write_text(
                json.dumps(config), encoding="utf-8"
            )
            (source / "dataset_report.json").write_text(
                json.dumps({"rejected": 0, "conflicting_label_groups": []}),
                encoding="utf-8",
            )

            rows = []
            for index in range(2):
                relative = f"BAT_DEN/sample_{index}.wav"
                wav = dataset / relative
                wav.write_bytes(f"wav-{index}".encode("ascii"))
                rows.append({
                    "source": relative,
                    "source_sha256": digest(wav),
                    "sample_id": f"sample-{index}",
                    "label": "BAT_DEN",
                    "label_id": 0,
                    "pcm_sha256": f"pcm-{index}",
                    "group_id": f"pcm-{index}",
                    "feature_index": index,
                    "samples": 32000,
                    "frames": 199,
                    "channels": 68,
                    "warnings": [],
                })
            (source / "manifest.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in rows), encoding="utf-8"
            )
            (source / "checksums.json").write_text(json.dumps({
                path.name: digest(path)
                for path in source.iterdir()
                if path.name != "checksums.json"
            }), encoding="utf-8")

            with patch("sys.argv", [
                    "prepare_training_dataset.py",
                    "--features", str(source),
                    "--dataset", str(dataset),
                    "--output", str(output),
                    "--target", "3",
                    "--seed", "123",
            ]), redirect_stdout(io.StringIO()):
                main()

            train = output / "train"
            self.assertTrue((output / "validate_normalized_dataset.py").is_file())
            actual_x = np.load(train / "X_normalized_float32.npy", allow_pickle=False)
            self.assertEqual(actual_x.shape, (3, 199, 68))
            self.assertEqual(len(list((train / "wav").rglob("*.wav"))), 2)
            self.assertFalse((train / "features_normalized").exists())
            self.assertEqual(
                len(list(train.glob("*.npy"))), 2
            )

            packaged_rows = [
                json.loads(line)
                for line in (train / "manifest.jsonl").read_text(encoding="utf-8").splitlines()
            ]
            copy = next(row for row in packaged_rows if row["added_train_copy"])
            original = next(
                row for row in packaged_rows
                if row["source"] == copy["source"] and not row["added_train_copy"]
            )
            self.assertEqual(copy["wav"], original["wav"])
            self.assertEqual(copy["source_feature_index"], original["source_feature_index"])
            self.assertEqual(copy["feature_index"], 2)
            np.testing.assert_array_equal(
                actual_x[copy["feature_index"]],
                source_x[copy["source_feature_index"]],
            )


if __name__ == "__main__":
    unittest.main()
