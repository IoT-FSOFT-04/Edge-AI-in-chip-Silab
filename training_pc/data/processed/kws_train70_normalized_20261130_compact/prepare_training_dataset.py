"""Package native Silicon Labs features; group split BEFORE train-only copies.

This script does not compute DSP or train a model. Original WAVs are read-only.
"""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_dataset_readme(output, result):
    """Generate the Vietnamese handoff from actual split/config metadata."""
    template = Path(__file__).with_name("README_DATASET_TEMPLATE.md")
    text = template.read_text(encoding="utf-8")
    config = json.loads((output / "frontend_config.json").read_text(encoding="utf-8"))
    label_map = json.loads((output / "label_map.json").read_text(encoding="utf-8"))
    counts = [
        "| ID | Nhãn | WAV nguồn | PCM nguồn duy nhất | Train | Copy thêm | Evaluation |",
        "|---:|---|---:|---:|---:|---:|---:|",
    ]
    for label, stats in result["labels"].items():
        counts.append(
            f"| {label_map[label]} | {label} | {stats['source_files']} | "
            f"{stats['source_unique_pcm']} | {stats['train_files']} | "
            f"{stats['train_added_copies']} | {stats['evaluation_files']} |"
        )
    shapes = ["| Split | Shape X | Kiểu X | Shape y | Kiểu y |",
              "|---|---|---|---|---|"]
    for split, stats in result["splits"].items():
        shape = ([stats["files"], *stats["shapes"][0]] if stats["stacked"]
                 else "Không có X ghép; xem từng file")
        shapes.append(f"| {split} | {shape} | float32 | [{stats['files']}] | int32 |")
    cfg = [
        ("Sample rate", f"{config['sample_rate_hz']} Hz"),
        ("Frame / hop", f"{config['window_size_ms']} / {config['window_step_ms']} ms"),
        ("FFT", config["fft_length"]),
        ("Số kênh Mel", config["channels"]),
        ("Dải tần", f"{config['lower_band_hz']}–{config['upper_band_hz']} Hz"),
        ("Window", config["window"]),
        ("DC notch", "Bật" if config["dc_notch"]["enabled"] else "Tắt"),
        ("Noise reduction", "Bật" if config["noise_reduction"]["enabled"] else "Tắt"),
        ("PCAN", "Bật" if config["pcan"]["enabled"] else "Tắt"),
        ("Log scale shift", config["log"]["scale_shift"]),
        ("Audio gain", config["audio_gain"]),
    ]
    replacements = {
        "COUNTS_TABLE": "\n".join(counts),
        "SHAPES_TABLE": "\n".join(shapes),
        "CONFIG_TABLE": "\n".join(["| Thông số | Giá trị |", "|---|---|"] +
                                   [f"| {key} | {value} |" for key, value in cfg]),
        "TRAIN_COUNT": str(result["splits"]["train"]["files"]),
        "EVAL_COUNT": str(result["splits"]["evaluation"]["files"]),
        "COPY_COUNT": str(sum(s["train_added_copies"] for s in result["labels"].values())),
        "SEED": str(result["seed"]),
        "TARGET": str(result["target_per_label"]),
    }
    for key, value in replacements.items():
        text = text.replace("{{" + key + "}}", value)
    (output / "README.md").write_text(text, encoding="utf-8")


def select_groups(rows, target, seed):
    """Exact subset-sum where possible; never divide identical PCM across splits."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["pcm_sha256"]].append(row)
    keys = sorted(groups, key=lambda key: hashlib.sha256(f"{seed}:{key}".encode()).hexdigest())
    choices = {0: ()}
    for key in keys:
        size = len(groups[key])
        for count, selected in list(choices.items()):
            if count + size <= target and count + size not in choices:
                choices[count + size] = selected + (key,)
    chosen = set(choices[max(choices)])
    train = [r for r in rows if r["pcm_sha256"] in chosen]
    evaluation = [r for r in rows if r["pcm_sha256"] not in chosen]
    if not train:
        raise ValueError("No complete PCM group fits train target; manual split required")
    return train, evaluation


def add_train_copies(rows, target, seed):
    """Fill from selected train originals, preferring least represented PCM."""
    output = [(r, False) for r in rows]
    counts = Counter(r["pcm_sha256"] for r in rows)
    representatives = {}
    # Prefer a normal recorder filename over an existing 'Sao chép' filename.
    for row in sorted(rows, key=lambda r: ("Sao chép" in r["source"], r["source"])):
        representatives.setdefault(row["pcm_sha256"], row)
    order = {key: hashlib.sha256(f"{seed}:{key}".encode()).hexdigest() for key in counts}
    while len(output) < target:
        key = min(counts, key=lambda k: (counts[k], order[k]))
        output.append((representatives[key], True))
        counts[key] += 1
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--features", type=Path, required=True, help="Completed export_dataset.py output")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="New directory, never overwritten")
    parser.add_argument("--target", type=int, default=70)
    parser.add_argument("--seed", type=int, default=20261129)
    args = parser.parse_args()
    if args.target < 1:
        parser.error("--target must be positive")
    source, dataset, output = args.features.resolve(), args.dataset.resolve(), args.output.resolve()
    report = json.loads((source / "dataset_report.json").read_text(encoding="utf-8"))
    if report["rejected"] or report["conflicting_label_groups"]:
        parser.error("Resolve rejected files / conflicting labels before packaging")
    checks = json.loads((source / "checksums.json").read_text(encoding="utf-8"))
    for name, expected in checks.items():
        if digest(source / name) != expected:
            parser.error(f"Feature package checksum mismatch: {name}")
    rows = [json.loads(line) for line in (source / "manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    source_x_path = source / "X_normalized_float32.npy"
    source_x = np.load(source_x_path, allow_pickle=False) if source_x_path.is_file() else None
    if source_x is not None and not all(
        row.get("feature_index") == index for index, row in enumerate(rows)
    ):
        if all("normalized_feature" in row for row in rows):
            source_x = None
        else:
            parser.error("Stacked feature tensor has no valid row indices in the source manifest")
    if source_x is not None and (
        source_x.dtype != np.float32 or len(source_x) != len(rows) or not np.isfinite(source_x).all()
    ):
        parser.error("Stacked feature tensor does not match the source manifest")
    labels = json.loads((source / "label_map.json").read_text(encoding="utf-8"))
    if set(labels) != {r["label"] for r in rows}:
        parser.error("At least one label has no recording; cannot create copies from nothing")
    for row_index, row in enumerate(rows):
        if digest(dataset / row["source"]) != row["source_sha256"]:
            parser.error(f"Original WAV changed since extraction: {row['source']}")
        if source_x is not None:
            if row.get("feature_index") != row_index:
                parser.error(f"Invalid feature index for source WAV: {row['source']}")
        elif "normalized_feature" not in row:
            parser.error(f"Missing normalized feature for source WAV: {row['source']}")
        if (row["frames"], row["channels"], row["samples"]) != (199, 68, 32000):
            parser.error("Expected normalized 2-second 199x68 features; re-export source WAVs")
    if source_x is not None and source_x.shape != (len(rows), 199, 68):
        parser.error("Expected stacked source tensor shape [N,199,68]")

    def source_feature(row):
        if source_x is not None:
            return source_x[row["feature_index"]]
        feature_path = source / row["normalized_feature"]
        if digest(feature_path) != row["normalized_feature_sha256"]:
            parser.error(f"Feature checksum mismatch: {row['normalized_feature']}")
        return np.load(feature_path, allow_pickle=False)

    plans = {"train": [], "evaluation": []}
    summary = {}
    for label in labels:
        originals = [r for r in rows if r["label"] == label]
        if label == "UNKNOWN":
            train, evaluation = originals, []
            planned = [(r, False) for r in train]
        else:
            train, evaluation = select_groups(originals, args.target, args.seed)
            planned = add_train_copies(train, args.target, args.seed)
        plans["train"].extend(planned)
        plans["evaluation"].extend((r, False) for r in evaluation)
        summary[label] = dict(source_files=len(originals),
                              source_unique_pcm=len({r["pcm_sha256"] for r in originals}),
                              train_original_files=len(train),
                              train_added_copies=sum(copy for _, copy in planned),
                              train_files=len(planned),
                              train_unique_pcm=len({r["pcm_sha256"] for r in train}),
                              evaluation_files=len(evaluation),
                              evaluation_unique_pcm=len({r["pcm_sha256"] for r in evaluation}))
    train_groups = {r["pcm_sha256"] for r, _ in plans["train"]}
    eval_groups = {r["pcm_sha256"] for r, _ in plans["evaluation"]}
    if train_groups & eval_groups:
        raise ValueError("PCM leakage between train and evaluation")
    output.mkdir(parents=True, exist_ok=False)
    for filename in ["frontend_config.json", "label_map.json", "classes.yaml", "sources.sha256"]:
        shutil.copy2(source / filename, output / filename)
    shutil.copy2(source / "dataset_report.json", output / "all_recordings_report.json")
    shutil.copy2(Path(__file__), output / Path(__file__).name)
    shutil.copy2(Path(__file__).with_name("README_DATASET_TEMPLATE.md"),
                 output / "README_DATASET_TEMPLATE.md")
    shutil.copy2(Path(__file__).with_name("validate_normalized_dataset.py"),
                 output / "validate_normalized_dataset.py")
    pc_root = Path(__file__).resolve().parents[2]
    for relative, filename in [
        ("EXAMPLE_INPUT_AUDIT.md", "EXAMPLE_INPUT_AUDIT.md"),
        ("config/training_input_contract.json", "training_input_contract.json"),
    ]:
        origin = pc_root / relative
        if not origin.is_file():
            origin = Path(__file__).with_name(filename)
        if not origin.is_file():
            raise FileNotFoundError(f"Missing training handoff document: {relative}")
        shutil.copy2(origin, output / filename)
    split_reports = {}
    wav_by_source = {}
    for split, planned in plans.items():
        records, features = [], []
        serials = Counter()
        for row, added_copy in planned:
            label = row["label"]
            serials[label] += 1
            stem = f"{label}_{serials[label]:04d}"
            if row["source"] in wav_by_source:
                wav = Path(wav_by_source[row["source"]])
            else:
                if added_copy:
                    raise ValueError(f"Training copy has no stored source WAV: {row['source']}")
                wav = Path(split) / "wav" / label / f"{stem}.wav"
                (output / wav).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(dataset / row["source"], output / wav)
                wav_by_source[row["source"]] = wav.as_posix()
            feature = source_feature(row)
            if feature.dtype != np.float32 or feature.shape != (199, 68):
                parser.error(f"Invalid feature shape or dtype for {row['source']}")
            feature_index = len(records)
            record = dict(row, split=split, sample_id=f"{split}/{stem}",
                          source_sample_id=row["sample_id"], added_train_copy=added_copy,
                          copied_from_source=row["source"] if added_copy else None,
                          source_feature_index=row.get("feature_index"),
                          wav=wav.as_posix(), feature_index=feature_index,
                          speaker_id=None if label == "SILENCE" else "user_001",
                          speaker_provenance="User reports one speaker; not inferred from audio",
                          session_id=None)
            if "normalized_feature" in record:
                record["source_feature_sha256"] = record.pop("normalized_feature_sha256", None)
                record.pop("normalized_feature")
            record.pop("raw_feature", None)
            record.pop("raw_feature_sha256", None)
            records.append(record)
            features.append(feature)
        split_dir = output / split
        split_dir.mkdir(exist_ok=True)
        (split_dir / "manifest.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records), encoding="utf-8")
        with (split_dir / "manifest.csv").open("w", encoding="utf-8", newline="") as f:
            if records:
                writer = csv.DictWriter(f, fieldnames=list(records[0]))
                writer.writeheader()
                writer.writerows(dict(r, warnings=";".join(r["warnings"])) for r in records)
        np.save(split_dir / "y.npy", np.array([r["label_id"] for r in records], dtype=np.int32))
        shapes = sorted({(r["frames"], r["channels"]) for r in records})
        if len(shapes) == 1:
            np.save(split_dir / "X_normalized_float32.npy", np.stack(features))
        split_reports[split] = dict(files=len(records), wav_files=len({
            r["source"] for r in records if not r["added_train_copy"]
        }), shapes=shapes, stacked=len(shapes)==1)
    result = dict(schema_version=1, target_per_label=args.target, seed=args.seed, labels=summary,
                  splits=split_reports, pcm_overlap_count=0,
                  source_features=str(source), source_manifest_sha256=digest(source/"manifest.jsonl"),
                  source_dataset=str(dataset), unknown_policy="All original files in train, no copies added",
                  copy_policy="Split PCM groups first; fill train with exact copies of train originals",
                  selection="Seeded SHA256 group ordering + subset sum closest <= target; no feature ranking",
                  speaker_scope="One speaker. Evaluation is same-speaker, not unseen-speaker validation.",
                  evaluation_scope="Only excess files; missing classes have no evaluation coverage; no accuracy computed.",
                  feature_weights="None assigned; keep full time x Mel matrix for training",
                  training_performed=False)
    write_json(output / "split_report.json", result)
    render_dataset_readme(output, result)
    write_json(output / "checksums.json", {
        path.relative_to(output).as_posix(): digest(path)
        for path in sorted(output.rglob("*")) if path.is_file()
    })
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
