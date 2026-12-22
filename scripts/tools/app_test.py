#!/usr/bin/env python3
"""Play the real app on the emulator by touch and check the game's live state after every step.
Usage: python3 scripts/tools/app_test.py <agent-device path given by device_open>
Screenshots go to tmp/test_*.png. Look at them: this script cannot judge how things look."""
import json, os, re, subprocess, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
DEVICE = sys.argv[1]
ADB = [os.path.join(os.environ.get("ANDROID_HOME", os.path.expanduser("~/Library/Android/sdk")), "platform-tools/adb"), "-s", "emulator-5554"]
failed = []
sys.stdout.reconfigure(line_buffering=True)

def run(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=60)

def log(*tags):
    return run(*ADB, "logcat", "-d", "-s", *tags).stdout

def state():
    lines = re.findall(r"JungleCity: state (\{.*\})", log("JungleCity"))
    return json.loads(lines[-1]) if lines else {}

def tap(name, hold=0):
    for _ in range(6):   # a new screen may still be opening
        out = run(DEVICE, "press", f'label="{name}"', *(["--hold-ms", str(hold)] if hold else []))
        if out.returncode == 0 or "did not match" not in out.stdout + out.stderr:
            break
        time.sleep(.5)
    if out.returncode:
        check(f"button {name}", False, (out.stdout + out.stderr).strip()[:160])

def check(name, ok, detail=""):
    print("PASS" if ok else "FAIL", name, detail if not ok else "")
    if not ok:
        failed.append(name)

def expect(name, wait=4, **want):
    end = time.time() + wait
    while True:
        now = state()
        if all(now.get(k) == v for k, v in want.items()):
            return check(name, True)
        if time.time() > end:
            return check(name, False, f"wanted {want}, got {now}")
        time.sleep(.2)

def stick():
    """Push the joystick up from its middle, then lift the finger."""
    out = run(DEVICE, "get", "attrs", 'label="Move"', "--json").stdout
    box = re.search(r'"rect":\s*(\{[^}]*\})', out)
    if not box:
        return check("joystick found", False, out[:200])
    r = json.loads(box.group(1))
    x, y = round(r["x"] + r["width"] / 2), round(r["y"] + r["height"] / 2)
    run(DEVICE, "gesture", "pan", str(x), str(y), "0", str(-round(r["height"] * .4)), "1200")

def shot(name):
    run(DEVICE, "screenshot", os.path.join(ROOT, f"tmp/test_{name}.png"), "--scale", "0.4")

def launch(name, **want):
    run(DEVICE, "close", "org.monsoon.world")
    run(*ADB, "logcat", "-c")   # the app is closed, so nothing old can be read as new
    start = time.time()
    run(DEVICE, "open", "org.monsoon.world", "--relaunch", "--no-snapshot",
        "--launch-args", "--ez", "--launch-args", "jc_probe", "--launch-args", "true")
    expect(name, wait=45, screen="play", **want)
    print(f"     playable after {time.time() - start:.0f} s")

launch("app opens")
for step in ("Phone", "Low", "Sun", "Hero", "Tiger", "Play as Tiger"):
    tap(step)
expect("hero Tiger", hero="Tiger", screen="play", quality=0, weather="sunny")
tap("Phone"); tap("Start"); tap("Close")
expect("back to start", screen="play"); shot("start")
stick()
moves = re.findall(r"input (\d+)", log("JungleCity"))
check("joystick moves and lets go", len(moves) >= 2 and moves[-2] != "0" and moves[-1] == "0", str(moves[-3:]))
tap("Roar"); time.sleep(.5); shot("roar")
tap("Jump"); shot("jump"); time.sleep(1)
tap("Phone"); tap("Rain"); expect("monsoon", weather="monsoon"); tap("Start"); tap("Close"); expect("vehicle in reach", near=True)
tap("Enter"); expect("enter vehicle", driving=True); shot("ride")
tap("Accelerate", 2000); fast = state().get("speed", 0)
check("vehicle drives", fast > 20, f"{fast} km/h"); shot("drive")
tap("Horn"); tap("Brake", 2000); tap("Exit"); expect("leave vehicle", driving=False)
for name in ("Bear", "SheBear", "Stag", "Doe"):   # every hero loads, walks up to the vehicle and rides
    tap("Phone"); tap("Hero"); tap(name); time.sleep(.6); shot(f"pick_{name}"); tap(f"Play as {name}")
    expect(f"hero {name}", hero=name, screen="play")
    tap("Phone"); tap("Start"); tap("Close"); expect(f"{name} at start", screen="play", near=True); shot(name)
    tap("Enter"); expect(f"{name} rides", driving=True); shot(f"ride_{name}"); tap("Exit"); expect(f"{name} gets off", driving=False)
tap("Phone"); expect("phone opens", screen="phone"); shot("phone")
tap("High"); expect("quality high", quality=2)
tap("Night"); expect("night", weather="night")
tap("Hero"); expect("hero picker", screen="creator"); tap("Tigress"); time.sleep(.6); shot("picker")
tap("Play as Tigress"); expect("hero Tigress", hero="Tigress", screen="play"); shot("night")
tap("Pause"); expect("pause", screen="pause"); tap("Resume"); expect("resume", screen="play")
launch("restart keeps hero, weather, quality", hero="Tigress", weather="night", quality=2)
bad = [l for l in log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E").splitlines()
       if re.search(r"ERROR|FATAL|Exception", l)]
check("no errors in log", not bad, "\n".join(bad[:5]))
print("ALL PASS" if not failed else f"{len(failed)} FAILED: {failed}")
sys.exit(bool(failed))
