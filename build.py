from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import argparse
root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser()
parser.add_argument("--bundled", action="store_true")
args = parser.parse_args()
addon = root / "addon"
worker = addon / "globalPlugins/identificadorMusica/shazam-worker"
if args.bundled and not (worker / "shazam-worker.exe").is_file():
    parser.error("Build the worker first (see README.md)")
name = "identificadorMusica-2.0" + ("" if args.bundled else "-source") + ".nvda-addon"
with ZipFile(root / name, "w", ZIP_DEFLATED) as z:
    for p in sorted(addon.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and (args.bundled or worker not in p.parents) and p.name.lower() != "fpcalc.exe":
            z.write(p, p.relative_to(addon).as_posix())
