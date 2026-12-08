"""Orchestration/packaging only; WAV validation and ALL DSP run in the C/C++ CLI.

Requires numpy + PyYAML. No TensorFlow, librosa, scipy or Python DSP.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

import numpy as np
import yaml


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run(args):
    result = subprocess.run([str(a) for a in args], capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or result.stdout.strip())
    return json.loads(result.stdout)


def main():
    pc = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--exe", type=Path, default=Path(__file__).parent / "build/kws_features.exe")
    parser.add_argument("--dataset", type=Path, default=pc / "data/dataset")
    parser.add_argument("--classes", type=Path, default=pc / "config/classes.yaml")
    parser.add_argument("--output", type=Path, required=True, help="New directory; never overwritten")
    args = parser.parse_args()
    exe, dataset, output = args.exe.resolve(), args.dataset.resolve(), args.output.resolve()
    labels = yaml.safe_load(args.classes.read_text(encoding="utf-8"))["classes"]
    if not labels or len(set(labels)) != len(labels) or not all(isinstance(x, str) for x in labels):
        parser.error("Invalid/duplicate labels")
    if not dataset.is_dir():
        parser.error("Dataset does not exist")
    sources = exe.parent / "sources.sha256"
    if not sources.is_file():
        parser.error("sources.sha256 missing beside executable; configure/build first")
    # Prevent recording a newer SDK as provenance for an older binary.
    for line in sources.read_text(encoding="utf-8").splitlines():
        digest, path = line.split("  ", 1)
        if sha(Path(path)) != digest:
            parser.error(f"Source changed since configure: {path}; reconfigure/rebuild")
    config = run([exe, "--config"])
    files = sorted((p for p in dataset.rglob("*") if p.is_file() and p.suffix.lower()==".wav"),
                   key=lambda p: p.relative_to(dataset).as_posix())
    if not files:
        parser.error("No WAV files")
    output.mkdir(parents=True, exist_ok=False)
    shutil.copy2(args.classes, output / "classes.yaml")
    shutil.copy2(sources, output / "sources.sha256")
    dump(output / "frontend_config.json", config)
    counts = {label: 0 for label in labels}
    rows, rejected, by_pcm, features = [], [], {}, []
    with tempfile.TemporaryDirectory(prefix="kws_export_") as temp_dir:
        for path in files:
            relative = path.relative_to(dataset)
            label = relative.parts[0] if len(relative.parts)>1 else ""
            base = {"source": relative.as_posix(), "source_sha256": sha(path)}
            if label not in labels:
                rejected.append(dict(base, error="Unknown/missing label directory"))
                continue
            # Stable path-based ID supports nested directories and avoids stem collisions.
            sample_id = hashlib.sha256(relative.as_posix().encode()).hexdigest()[:20]
            prefix = Path(temp_dir) / sample_id
            try:
                metrics = run([exe, path, prefix])
                # Native diagnostic outputs are not retained in normalized datasets.
                prefix.with_suffix(".u16.npy").unlink()
                prefix.with_suffix(".i8.npy").unlink()
                feature = np.load(prefix.with_suffix(".f32.npy"), allow_pickle=False)
                if feature.dtype != np.float32 or not np.isfinite(feature).all():
                    raise ValueError("Native extractor returned invalid normalized float32 features")
                # Hash only original PCM bytes to detect duplicates despite WAV metadata.
                with wave.open(str(path), "rb") as wav:
                    pcm_sha = hashlib.sha256(wav.readframes(wav.getnframes())).hexdigest()
            except (RuntimeError, ValueError, OSError, wave.Error) as error:
                rejected.append(dict(base, error=str(error)))
                continue
            warnings = []
            if metrics["clipped_samples"]:
                warnings.append("clipping")
            if metrics["rms"] == 0:
                warnings.append("all_zero_audio")
            elif metrics["rms"] < 32.768:  # -60 dBFS; flag only, never remove/relabel.
                warnings.append("low_rms_below_minus_60_dbfs")
            if abs(metrics["mean_pcm"]) > 327.68:
                warnings.append("dc_offset_above_1_percent_full_scale")
            if metrics["unframed_tail_samples"]:
                warnings.append("incomplete_final_frame")
            row = dict(base, sample_id=sample_id, label=label, label_id=labels.index(label),
                       pcm_sha256=pcm_sha, group_id=pcm_sha, speaker_id=None, session_id=None,
                       warnings=warnings, **metrics)
            by_pcm.setdefault(pcm_sha, []).append(row)
            rows.append(row)
            features.append(feature)
            counts[label] += 1
    duplicates = [[r["source"] for r in group] for group in by_pcm.values() if len(group)>1]
    conflicts = [[r["source"] for r in group] for group in by_pcm.values()
                 if len({r["label"] for r in group})>1]
    for group in by_pcm.values():
        if len(group)>1:
            for row in group:
                row["warnings"].append("duplicate_pcm")
                if len({r["label"] for r in group})>1:
                    row["warnings"].append("conflicting_labels_for_identical_pcm")
    shapes = sorted({(r["frames"], r["channels"]) for r in rows})
    if len(shapes)==1:
        np.save(output / "X_normalized_float32.npy", np.stack(features))
        for index, row in enumerate(rows):
            row["feature_index"] = index
    else:
        (output / "features").mkdir()
        for index, (row, feature) in enumerate(zip(rows, features)):
            relative = f"features/{row['sample_id']}.f32.npy"
            np.save(output / relative, feature)
            row["normalized_feature"] = relative
            row["normalized_feature_sha256"] = sha(output / relative)
    with (output / "manifest.jsonl").open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    with (output / "manifest.csv").open("w", encoding="utf-8", newline="") as f:
        if rows:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(dict(r, warnings=";".join(r["warnings"])) for r in rows)
    np.save(output / "y.npy", np.asarray([r["label_id"] for r in rows], dtype=np.int32))
    dump(output / "label_map.json", {label: i for i, label in enumerate(labels)})
    dump(output / "rejected.json", rejected)
    report = dict(schema_version=2, discovered_wavs=len(files), exported=len(rows), rejected=len(rejected),
                  counts=counts, missing_labels=[label for label in labels if counts[label]==0],
                  unique_pcm_count=len(by_pcm),
                  unique_pcm_per_label={label: len({r["pcm_sha256"] for r in rows if r["label"]==label}) for label in labels},
                  shapes=shapes, stacked_arrays=len(shapes)==1, duplicate_groups=duplicates,
                  conflicting_label_groups=conflicts,
                  warning_counts={w: sum(w in r["warnings"] for r in rows)
                                  for w in sorted({w for r in rows for w in r["warnings"]})},
                  complete_label_coverage=all(counts.values()),
                  label_verification="Existing directory labels retained; no listening/semantic relabeling",
                  split="Not assigned; no speaker/session metadata available. Group duplicates and speakers before splitting.",
                  hardware_parity="Not verified against board output; CMSIS scalar host vs Cortex-M DSP may differ in rounding.",
                  executable_sha256=sha(exe), sources_manifest_sha256=sha(sources),
                  config_sha256=sha(output / "frontend_config.json"),
                  preprocessing="PCM validation; full clip; no resample/crop/pad/augmentation; SDK DC notch + noise reduction + raw spectrogram per-clip mean/std normalization",
                  stored_feature_dtype="float32",
                  quantization="No int8 quantization on canonical normalized feature path",
                  profile_status="Starting example configuration; not a finalized KWS training configuration",
                  firmware_window_note=f"Example instance sample_length_ms={config['firmware_sample_length_ms']}; exported features retain full clips, not the firmware rolling buffer.")
    dump(output / "dataset_report.json", report)
    # Copy the extractor and its source for a directly usable handoff.
    (output / "tool").mkdir()
    shutil.copy2(exe, output / "tool/kws_features.exe")
    for path in Path(__file__).parent.iterdir():
        if path.is_file() and path.suffix in {".c", ".cpp", ".h", ".py", ".txt", ".md"}:
            shutil.copy2(path, output / "tool" / path.name)
    shutil.copytree(Path(__file__).parent / "host", output / "tool/host")
    shutil.copy2(sources, output / "tool/sources.sha256")
    dump(output / "checksums.json", {p.relative_to(output).as_posix(): sha(p)
                                    for p in sorted(output.rglob("*")) if p.is_file()})
    print(json.dumps({k: report[k] for k in ["discovered_wavs", "exported", "rejected", "counts", "unique_pcm_count", "unique_pcm_per_label", "missing_labels", "shapes", "warning_counts"]}, indent=2))
    return 1 if rejected or conflicts or not rows else 0


if __name__ == "__main__":
    sys.exit(main())
