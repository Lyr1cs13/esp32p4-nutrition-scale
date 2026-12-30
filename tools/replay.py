"""Run the firmware's NutriCook implementation using a host C++17 compiler."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from pack_nutricook_models import MODEL_NAMES

ROOT = Path(__file__).resolve().parents[1]
METHODS = ("raw", "boil", "braise", "deep_fry", "pan_fry", "roast", "steam", "stir_fry")


def build(out):
    model = ROOT / "components/nutrition_model"
    host = ROOT / "tools/host"
    exe = out / ("replay.exe" if os.name == "nt" else "replay")
    blob = out / "nutricook_models.bin"
    subprocess.run([sys.executable, ROOT / "tools/pack_nutricook_models.py",
                    ROOT / "nutricook/models", blob], check=True, stdout=sys.stderr)
    subprocess.run([os.environ.get("CXX", "g++"), "-std=c++17", "-O2", "-DNUTRICOOK_HOST",
                    "-I", host, "-I", model / "include", host / "replay.cpp",
                    model / "src/nutricook_inference.cpp", "-o", exe], check=True)
    return exe, blob


def predict(program, method, items):
    output = subprocess.check_output([*program, method, *items], text=True)
    values = list(map(float, output.splitlines()))
    if len(values) != len(MODEL_NAMES):
        raise ValueError("Unexpected model output length")
    return dict(zip(MODEL_NAMES, values))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", nargs="+", metavar="food:grams")
    parser.add_argument("--method", choices=METHODS, default="steam")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as directory:
        try:
            program = build(Path(directory))
        except FileNotFoundError:
            parser.error("Install g++ or set CXX to a C++17 compiler.")
        try:
            report = {m: predict(program, m, args.items) for m in dict.fromkeys(("raw", args.method))}
        except subprocess.CalledProcessError:
            parser.error("Check food names, 1 to 4 positive weights, and the model pack.")
        print(json.dumps(report, indent=2))
