#!/usr/bin/env python3
"""Build the app and stop it if free disk space drops below 15 GB.
Usage: python3 scripts/tools/build_app.py [--phone]
Default is a small build for the emulator. --phone also covers 32-bit phones, for the author's device.
Close the emulator first: both together use too much memory, and the Mac puts that on disk."""
import glob, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path
from texture_pack.check import check_apk, check_project

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
check_project(Path(ROOT))
MIN = 15 * 1024**3
free = lambda: shutil.disk_usage(ROOT).free
missing = sorted({f"{path} (used by {f})" for d in ("scripts", "world", "host", "assets") for f in glob.glob(f"{ROOT}/{d}/**/*", recursive=True)
                  if f.endswith((".gd", ".tres", ".tscn")) for path in re.findall(r'"res://([^"%]+\.\w+)"', open(f, encoding="utf-8", errors="ignore").read())
                  if not os.path.exists(os.path.join(ROOT, path))})
if missing:
    sys.exit("STOP: the game asks for files that are not there:\n" + "\n".join(missing))
sys.path.insert(0, os.path.join(ROOT, "scripts/models"))
import quality
if bad := quality.open_models():
    sys.exit("STOP: these models have not passed the quality check. Run python3 scripts/models/quality.py --fix and look at every tmp/check_*.png:\n" + "\n".join(f"{p.relative_to(ROOT)}: {why}" for p, why in bad))
if subprocess.run([sys.executable, os.path.join(ROOT, "scripts/hero/check_skins.py")]).returncode:
    sys.exit("STOP: the costume list has a mistake, see above and doc/skins.md.")
if subprocess.run(["sh", os.path.join(ROOT, "scripts/tools/lint.sh")]).returncode:
    sys.exit("STOP: a game script has an error, see above.")
if subprocess.run(["pgrep", "-f", "qemu-system"], stdout=subprocess.DEVNULL).returncode == 0:
    sys.exit("STOP: close the emulator before building.")
CHECK = ["sh", os.path.join(ROOT, "scripts/tools/mac_check.sh")]
if subprocess.run(CHECK).returncode:   # storage and memory before
    sys.exit("STOP: not enough room to build, see above.")
env = dict(os.environ, JUNGLE_ABIS="arm64-v8a,armeabi-v7a" if "--phone" in sys.argv else "arm64-v8a")
log = os.path.join(ROOT, "tmp/build.log")
low, start = free(), time.time()
with open(log, "w") as out:
    job = subprocess.Popen(["npm", "run", "android:apk"], cwd=os.path.join(ROOT, "app"), env=env,
                           stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
    while job.poll() is None:
        low = min(low, free())
        if low < MIN:
            os.killpg(job.pid, signal.SIGTERM)
            sys.exit(f"DISK STOP: {low / 1024**3:.1f} GB free. Build stopped. Run sh scripts/tools/clean.sh --builds, then ask the author.")
        time.sleep(1)
if job.returncode == 0:
    check_apk(Path(ROOT) / "build/JungleCity.apk")
print(f"{'BUILD OK' if job.returncode == 0 else 'BUILD FAILED'} in {time.time() - start:.0f} s, lowest free {low / 1024**3:.1f} GB, log tmp/build.log", flush=True)
subprocess.run(CHECK)   # and after
sys.exit(job.returncode)
