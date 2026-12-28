"""Build the release files into dist/: MolNympheas.py (PyMOL) and the ChimeraX wheel.

    python tools/build.py [TAG]

Needs setuptools and ChimeraX-BundleBuilder (see .github/workflows/build.yml). Stops when the version
numbers disagree with each other, or with TAG (such as V6.2.0) when it is given.
"""
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "MolNympheas.py"
BUNDLE = ROOT / "chimerax_bundle"
DIST = ROOT / "dist"


def find(pattern, path):
    m = re.search(pattern, path.read_text(encoding="utf-8"), re.M)
    if not m:
        sys.exit(f"No version found in {path.name}")
    return m.group(1)


versions = {
    "MolNympheas.py header": find(r"^# Version: (\S+)", SCRIPT),
    "MolNympheas.py APP_VERSION": find(r'^APP_VERSION = "(.+?)"', SCRIPT),
    "chimerax_bundle/pyproject.toml": find(r'^version = "(.+?)"', BUNDLE / "pyproject.toml"),
}
if len(sys.argv) > 1:
    versions["release tag"] = sys.argv[1].lstrip("vV")
if len(set(versions.values())) != 1:
    sys.exit("Version numbers disagree:\n" + "\n".join(f"  {k}: {v}" for k, v in versions.items()))

shutil.rmtree(DIST, ignore_errors=True)
DIST.mkdir()
shutil.copy2(SCRIPT, DIST)
subprocess.run([sys.executable, "-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-w", str(DIST),
                str(BUNDLE)], check=True)

wheel, = DIST.glob("*.whl")
with zipfile.ZipFile(wheel) as z:
    names = z.namelist()
    if z.read("chimerax/molnympheas/MolNympheas.py") != SCRIPT.read_bytes():
        sys.exit("The wheel does not hold the current MolNympheas.py")
    meta = z.read(next(n for n in names if n.endswith("/METADATA"))).decode("utf-8")
    for kind in ("Tool :: MolNympheas", "Command :: molnympheas"):
        if f"ChimeraX :: {kind} ::" not in meta:
            sys.exit(f"The wheel does not declare: {kind}")
print("Built:", *(p.name for p in sorted(DIST.iterdir())), sep="\n  ")
