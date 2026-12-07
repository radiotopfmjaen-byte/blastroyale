"""Restore external Quantum SDK files locally; never commit SDK binaries."""
import argparse
from pathlib import Path
from zipfile import ZipFile
import shutil
import tempfile

p = argparse.ArgumentParser()
p.add_argument("sdk", type=Path)
args = p.parse_args()
root = Path(__file__).resolve().parents[1]
mapping = {"assemblies/": "Quantum/assemblies/", "tools/": "Quantum/tools/", "quantum_code/quantum.console.runner/": "Quantum/quantum_code/quantum.console.runner/", "quantum_code/quantum.console.spectator/": "Quantum/quantum_code/quantum.console.spectator/"}
with ZipFile(args.sdk) as z:
    names = z.namelist()
    for prefix in mapping:
        if not any(n.startswith(prefix) and not n.endswith("/") for n in names):
            raise SystemExit("Missing SDK directory: " + prefix)
    for prefix, dest in mapping.items():
        count = 0
        for n in names:
            if not n.startswith(prefix) or n.endswith("/"):
                continue
            base = (root / dest).resolve()
            target = (base / n[len(prefix):]).resolve()
            if not target.is_relative_to(base):
                raise ValueError("Unsafe archive path")
            target.parent.mkdir(parents=True, exist_ok=True)
            if not target.exists():
                with z.open(n) as src, target.open("wb") as out:
                    shutil.copyfileobj(src, out)
                count += 1
        print(dest, count, "new files")
    packages = [n for n in names if n.endswith(".unitypackage")]
    for n in packages:
        target = Path(tempfile.gettempdir()) / Path(n).name
        with z.open(n) as src, target.open("wb") as out:
            shutil.copyfileobj(src, out)
        print("Unity package (manual import and layout review required):", target)
print("Do not commit restored SDK files. Unity integration and compilation are still required.")
