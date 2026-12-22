#!/usr/bin/env python3
"""Build the app and stop it if free disk space drops below 15 GB.
Usage: python3 scripts/tools/build_app.py [--phone]
Default is a small build for the emulator. --phone also covers 32-bit phones, for the author's device.
Close the emulator first: both together use too much memory, and the Mac puts that on disk."""
import os, shutil, signal, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
MIN = 15 * 1024**3
free = lambda: shutil.disk_usage(ROOT).free
if subprocess.run(["pgrep", "-f", "qemu-system"], stdout=subprocess.DEVNULL).returncode == 0:
    sys.exit("STOP: close the emulator before building.")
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
print(f"{'BUILD OK' if job.returncode == 0 else 'BUILD FAILED'} in {time.time() - start:.0f} s, lowest free {low / 1024**3:.1f} GB, log tmp/build.log")
sys.exit(job.returncode)
