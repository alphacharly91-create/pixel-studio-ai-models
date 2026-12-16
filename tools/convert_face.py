"""Convertit des modèles TFLite MediaPipe en ONNX et vérifie que chaque ONNX
donne les mêmes sorties que le TFLite d'origine.

Usage :
  python tools/convert_face.py <face_landmarker.task> <dossier_sortie>
  python tools/convert_face.py <modele.tflite> <dossier_sortie> <nom.onnx>
"""

import hashlib
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np
import onnxruntime as ort
import tensorflow as tf

MODELS = {
    "face_detector.tflite": "face_detector.onnx",
    "face_landmarks_detector.tflite": "face_landmarks.onnx",
}
TOLERANCE = 1e-3


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(tflite: Path, onnx: Path) -> dict:
    interp = tf.lite.Interpreter(model_path=str(tflite))
    interp.allocate_tensors()
    sess = ort.InferenceSession(str(onnx), providers=["CPUExecutionProvider"])
    rng = np.random.default_rng(0)
    worst = 0.0
    for _ in range(5):
        feeds = {}
        for t_in, o_in in zip(interp.get_input_details(), sess.get_inputs()):
            x = rng.uniform(-1.0, 1.0, t_in["shape"]).astype(np.float32)
            interp.set_tensor(t_in["index"], x)
            feeds[o_in.name] = x
        interp.invoke()
        ref = {d["name"]: interp.get_tensor(d["index"]) for d in interp.get_output_details()}
        got = dict(zip([o.name for o in sess.get_outputs()], sess.run(None, feeds)))
        for name, r in ref.items():
            g = got[name]
            scale = max(1.0, float(np.abs(r).max()))
            worst = max(worst, float(np.abs(r - g).max()) / scale)
    return {
        "inputs": [{"name": i.name, "shape": i.shape} for i in sess.get_inputs()],
        "outputs": [{"name": o.name, "shape": o.shape} for o in sess.get_outputs()],
        "max_relative_error": worst,
    }


def main() -> None:
    task, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    report = {"source": task.name, "source_sha256": sha256(task), "models": {}}
    if task.suffix == ".tflite":
        sources = {task.name: (sys.argv[3], task.read_bytes())}
    else:
        with zipfile.ZipFile(task) as z:
            sources = {src: (dst, z.read(src)) for src, dst in MODELS.items()}
    for src, (dst, data) in sources.items():
        tflite = out / src
        tflite.write_bytes(data)
        onnx = out / dst
        subprocess.run(
            [sys.executable, "-m", "tf2onnx.convert", "--tflite", str(tflite),
             "--output", str(onnx), "--opset", "17"],
            check=True,
        )
        info = compare(tflite, onnx)
        info.update(size=onnx.stat().st_size, sha256=sha256(onnx), tflite_sha256=sha256(tflite))
        report["models"][dst] = info
        tflite.unlink()
        if info["max_relative_error"] > TOLERANCE:
            print(json.dumps(report, indent=2))
            sys.exit(f"{dst}: écart ONNX/TFLite trop grand")
    (out / "conversion-report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
