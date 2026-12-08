"""Read-only validation; NumPy normalization is an independent test oracle only."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--baseline", type=Path, help="Optional historical package for selection comparison")
    default_exe = Path(__file__).parent / "build/kws_features.exe"
    if not default_exe.is_file():
        repo_exe = Path(__file__).resolve().parents[3] / "tools/feature_extraction/build/kws_features.exe"
        if repo_exe.is_file():
            default_exe = repo_exe
    parser.add_argument("--exe", type=Path, default=default_exe)
    args = parser.parse_args()
    package, exe = args.package.resolve(), args.exe.resolve()
    baseline = args.baseline.resolve() if args.baseline else None
    checks = json.loads((package / "checksums.json").read_text(encoding="utf-8"))
    for name, expected in checks.items():
        assert sha(package / name) == expected, name
    assert not list(package.rglob("*.u16.npy"))
    assert not list(package.rglob("X_raw_uint16.npy"))
    assert not list(package.rglob("X_int8.npy"))
    groups, summary, representatives = {}, {}, {}
    for split in ["train", "evaluation"]:
        folder = package / split
        rows = [json.loads(s) for s in (folder / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
        if baseline:
            old = [json.loads(s) for s in (baseline / split / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
            keys = ["source", "source_sha256", "pcm_sha256", "label_id", "added_train_copy"]
            assert [[r[k] for k in keys] for r in rows] == [[r[k] for k in keys] for r in old]
        x = np.load(folder / "X_normalized_float32.npy", allow_pickle=False)
        y = np.load(folder / "y.npy", allow_pickle=False)
        assert x.dtype == np.float32 and x.shape == (len(rows), 199, 68)
        assert np.isfinite(x).all()
        if baseline:
            np.testing.assert_array_equal(y, np.load(baseline / split / "y.npy"))
            np.testing.assert_array_equal(
                x, np.load(baseline / split / "X_normalized_float32.npy", allow_pickle=False)
            )
        wav_by_source = {}
        for i, row in enumerate(rows):
            if "normalized_feature" in row:
                individual = package / row["normalized_feature"]
                np.testing.assert_array_equal(x[i], np.load(individual, allow_pickle=False))
                assert sha(individual) == row["normalized_feature_sha256"]
            else:
                assert row["feature_index"] == i
                assert not (folder / "features_normalized").exists()
                if row["added_train_copy"]:
                    assert row["wav"] == wav_by_source[row["source"]]
                else:
                    wav_by_source[row["source"]] = row["wav"]
            assert sha(package / row["wav"]) == row["source_sha256"]
            assert int(y[i]) == row["label_id"]
            representatives.setdefault(row["label"], (row, x[i]))
        means = x.mean(axis=(1, 2), dtype=np.float64)
        stds = x.std(axis=(1, 2), dtype=np.float64)
        constant = stds == 0
        assert np.all(x[constant] == 0)
        assert np.max(np.abs(means)) < 5e-4
        assert np.allclose(stds[~constant], 1, atol=5e-4, rtol=0)
        groups[split] = {r["pcm_sha256"] for r in rows}
        summary[split] = dict(shape=list(x.shape), dtype=str(x.dtype),
                              max_abs_mean=float(np.abs(means).max()),
                              max_std_error=float(np.max(np.abs(stds[~constant]-1), initial=0)),
                              constant_samples=int(constant.sum()),
                              minimum=float(x.min()), maximum=float(x.max()))
    assert not groups["train"] & groups["evaluation"]
    max_error = 0.0
    # Re-extract one real sample per class and compare against MLTK's formula.
    with tempfile.TemporaryDirectory(prefix="kws_normalization_check_") as temp:
        for label, (row, expected_feature) in representatives.items():
            prefix = Path(temp) / label
            subprocess.run([str(exe), str(package / row["wav"]), str(prefix)], check=True, capture_output=True)
            raw = np.load(str(prefix)+".u16.npy").astype(np.float32)
            ref = raw - raw.mean()
            ref /= ref.std() + 1e-6
            actual = np.load(str(prefix)+".f32.npy")
            np.testing.assert_allclose(actual, ref, atol=5e-4, rtol=5e-4)
            np.testing.assert_array_equal(actual, expected_feature)
            max_error = max(max_error, float(np.abs(actual-ref).max()))
    print(json.dumps(dict(splits=summary, unchanged_baseline_selection=True if baseline else None,
                          pcm_overlap=0, checked_files=len(checks),
                          mltk_reference_samples=len(representatives),
                          mltk_max_absolute_error=max_error,
                          reference_atol=5e-4, reference_rtol=5e-4,
                          hardware_parity_verified=False), indent=2))


if __name__ == "__main__":
    main()

