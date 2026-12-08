"""Evaluate existing TFLite on the held-out package; no training or DSP in Python."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import numpy as np

os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def portable_path(path, root):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.name


def main():
    pc = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=pc / "data/processed/kws_train70_normalized_20261130_compact")
    parser.add_argument("--model-dir", type=Path, default=pc / "models/checkpoints/ds_cnn_minh")
    parser.add_argument("--exe", type=Path, default=pc / "tools/feature_extraction/build/kws_features.exe")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    package, model_dir = args.package.resolve(), args.model_dir.resolve()
    if args.output.exists():
        parser.error("Output must be a new directory")
    model = model_dir / "kws_int8.tflite"
    deployment = json.loads((model_dir / "deployment.json").read_text(encoding="utf-8"))
    label_map = json.loads((package / "label_map.json").read_text(encoding="utf-8"))
    assert deployment["label_map"] == label_map
    labels = sorted(label_map, key=label_map.get)
    rows = [json.loads(s) for s in (package / "evaluation/manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    train = [json.loads(s) for s in (package / "train/manifest.jsonl").read_text(encoding="utf-8").splitlines()]
    assert not {r["pcm_sha256"] for r in rows} & {r["pcm_sha256"] for r in train}
    checks = json.loads((package / "checksums.json").read_text(encoding="utf-8"))
    for name in ["evaluation/X_normalized_float32.npy", "evaluation/y.npy", "evaluation/manifest.jsonl", "label_map.json"]:
        assert sha(package / name) == checks[name], name
    x = np.load(package / "evaluation/X_normalized_float32.npy", allow_pickle=False)
    y = np.load(package / "evaluation/y.npy", allow_pickle=False)
    assert x.dtype == np.float32 and x.shape == (len(rows), 199, 68) and np.isfinite(x).all()
    assert len(y) == len(rows)
    print("Loading TFLite interpreter...", flush=True)
    import tensorflow as tf
    interpreter = tf.lite.Interpreter(model_path=str(model), num_threads=1)
    interpreter.allocate_tensors()
    inp, out = interpreter.get_input_details()[0], interpreter.get_output_details()[0]
    for kind, info in [("input", inp), ("output", out)]:
        assert info["dtype"] == np.int8
        assert info["shape"].tolist() == deployment[kind + "_shape"]
        scale, zero = info["quantization"]
        expected = deployment[kind + "_quantization"]
        assert scale > 0 and scale == expected["scale"] and zero == expected["zero_point"]
    si, zi = inp["quantization"]
    so, zo = out["quantization"]
    threshold = deployment["suggested_min_probability"]
    results, confusion = [], np.zeros((len(labels), len(labels)), dtype=int)
    with tempfile.TemporaryDirectory(prefix="kws_evaluation_") as temp:
        for i, row in enumerate(rows):
            wav = package / row["wav"]
            assert sha(wav) == row["source_sha256"]
            assert int(y[i]) == row["label_id"]
            if "normalized_feature" in row:
                feature = package / row["normalized_feature"]
                assert sha(feature) == row["normalized_feature_sha256"]
                np.testing.assert_array_equal(x[i], np.load(feature, allow_pickle=False))
            prefix = Path(temp) / str(i)
            subprocess.run([str(args.exe.resolve()), str(wav), str(prefix)], check=True, capture_output=True)
            # Confirms WAV -> native DSP -> normalization matches the exported feature.
            np.testing.assert_array_equal(x[i], np.load(str(prefix) + ".f32.npy", allow_pickle=False))
            before_clip = np.rint(x[i] / si) + zi
            q = np.clip(before_clip, -128, 127).astype(np.int8)[None, ..., None]
            interpreter.set_tensor(inp["index"], q)
            interpreter.invoke()
            scores = interpreter.get_tensor(out["index"])[0]
            probabilities = (scores.astype(np.float32) - zo) * so
            predicted = int(np.argmax(scores))
            confidence = float(probabilities[predicted])
            correct = predicted == int(y[i])
            confusion[int(y[i]), predicted] += 1
            results.append(dict(sample_id=row["sample_id"], source=row["source"],
                                pcm_sha256=row["pcm_sha256"], expected=row["label"],
                                predicted=labels[predicted], correct=correct,
                                confidence=confidence, passes_threshold=confidence >= threshold,
                                accepted_command=labels[predicted] if confidence >= threshold and predicted in deployment["command_ids"] else None,
                                input_clipped_elements=int(((before_clip < -128) | (before_clip > 127)).sum()),
                                probabilities={label: float(probabilities[j]) for j, label in enumerate(labels)}))
    unique = {}
    for row in results:
        unique.setdefault(row["pcm_sha256"], row)
    correct = sum(r["correct"] for r in results)
    report = dict(model_sha256=sha(model), deployment_sha256=sha(model_dir / "deployment.json"),
                  tensorflow_version=tf.__version__,
                  model=portable_path(model, pc.parent), dataset=portable_path(package, pc.parent),
                  sample_count=len(results), correct=correct, accuracy=correct / len(results),
                  unique_pcm_count=len(unique), unique_pcm_correct=sum(r["correct"] for r in unique.values()),
                  threshold=threshold,
                  correct_and_passes_threshold=sum(r["correct"] and r["passes_threshold"] for r in results),
                  pcm_overlap_with_packaged_train=0, native_reextraction_matches=True,
                  input_rounding="numpy.rint ties-to-even then add zero-point and saturate",
                  labels=labels, confusion_true_rows_predicted_columns=confusion.tolist(),
                  limitation="Same speaker; only two true classes, duplicate recordings present. Actual model training/evaluation history not available, so unseen-by-model status is not verified.",
                  results=results)
    args.output.mkdir(parents=True, exist_ok=False)
    (args.output / "results.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# Kết quả thử DS-CNN trên các file dư", "",
             f"- Đúng top-1: **{correct}/{len(results)} ({100*correct/len(results):.2f}%)**.",
             f"- PCM duy nhất: {len(unique)}; đúng {report['unique_pcm_correct']}/{len(unique)}.",
             f"- Đúng và vượt ngưỡng {threshold:.6f}: {report['correct_and_passes_threshold']}/{len(results)}.",
             "- Đã tái trích xuất bằng native C từ từng WAV, khớp feature lưu sẵn.",
             "- Không train hoặc chỉnh ngưỡng bằng tập này. Đây không phải đánh giá đủ 8 lớp.",
             "- Chưa có lịch sử training của model để xác nhận các mẫu này chưa từng được dùng khi train/chọn model.", "",
             "| File nguồn | Nhãn thật | Dự đoán | Xác suất | Đúng | Qua ngưỡng |",
             "|---|---|---|---:|---|---|"]
    for r in results:
        lines.append(f"| {r['source']} | {r['expected']} | {r['predicted']} | {r['confidence']:.6f} | {r['correct']} | {r['passes_threshold']} |")
    lines += ["", "## Bảng nhầm lẫn", "", "Hàng là nhãn thật, cột là dự đoán. Hàng toàn zero là lớp không có mẫu test.", "",
              "| Nhãn thật | " + " | ".join(labels) + " |", "|---|" + "---:|" * len(labels)]
    for label, values in zip(labels, confusion):
        lines.append("| " + label + " | " + " | ".join(map(str, values)) + " |")
    lines += ["", "Model SHA256: " + report["model_sha256"],
              "", "Runtime: TensorFlow Lite Interpreter trên PC; chưa chạy MCU.",
              "API: https://www.tensorflow.org/api_docs/python/tf/lite/Interpreter", ""]
    (args.output / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ["sample_count", "correct", "accuracy", "unique_pcm_count", "unique_pcm_correct", "correct_and_passes_threshold"]}, indent=2))


if __name__ == "__main__":
    main()
