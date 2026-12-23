"""Check saved payment decisions and rebuild the figures offline."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def verify_hashes(folder, mapping):
    for name, expected in mapping.items():
        if hashlib.sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(f"File differs from recorded version: {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Also replay the slow sampling analysis")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        with zipfile.ZipFile(ROOT / "evidence.zip") as bundle:
            bundle.extractall(folder)
        for name in ("invoice_check.py", "oracle.py", "t2_rules.md"):
            shutil.copyfile(ROOT / name, folder / name)
        verify_hashes(folder, json.loads((folder / "LOCK.json").read_bytes()))
        verify_hashes(folder, json.loads((folder / "work/experiment/PRECOMMIT.json").read_bytes())["files"])
        allocation = folder / "allocation"
        freeze = json.loads((allocation / "PRECOMMIT_ALLOCATION.json").read_bytes())
        verify_hashes(folder, freeze["root_files"])
        verify_hashes(allocation, freeze["allocation_files"])
        scripts = ["work/experiment/test_score.py", "invoice_check.py", "diagnostics.py",
                   "allocation/test_allocation.py", "allocation/score_allocation.py",
                   "figures/test_figures.py", "figures/build_figures.py"]
        if args.full:
            scripts.append("check_replay.py")
        for script in scripts:
            print(f"Checking {script}", flush=True)
            subprocess.run([sys.executable, "-B", script], cwd=folder, check=True)
        for svg in (folder / "figures").glob("fig*.svg"):
            if svg.read_text(encoding="utf-8") != (ROOT / svg.name).read_text(encoding="utf-8"):
                raise ValueError(f"Figure not reproduced: {svg.name}")
        print("Offline checks passed.")


if __name__ == "__main__":
    main()
