#!/usr/bin/env python3
"""Play the real app on the emulator by touch and check the game's live state after every step.
Usage: python3 scripts/tools/app_test.py <agent-device path given by device_open> [move] [fight] [ride] [garage] [heroes] [menus]
With no part named it runs them all.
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

def box(name):
    out = run(DEVICE, "get", "attrs", f'label="{name}"', "--json").stdout
    found = re.search(r'"rect":\s*(\{[^}]*\})', out)
    if not found:
        check(f"{name} found", False, out[:200])
        return {"x": 0, "y": 0, "width": 0, "height": 0}
    return json.loads(found.group(1))

def spot(name, up=0.0):
    """Middle of a control. up=0.4 is near its top edge."""
    r = box(name)
    return [str(round(r["x"] + r["width"] / 2)), str(round(r["y"] + r["height"] * (.5 - up)))]

def during(*gesture):
    """Do a gesture and return every state the game reported meanwhile."""
    def act():
        out = run(DEVICE, "gesture", *gesture)
        if out.returncode:
            check("gesture " + gesture[0], False, (out.stdout + out.stderr).strip()[:200])
    return watch(act, .4)

def watch(act, rest=0):
    """Do something, wait, and return every state the game reported meanwhile."""
    before = len(re.findall(r"JungleCity: state ", log("JungleCity")))
    act()
    time.sleep(rest)
    return [json.loads(x) for x in re.findall(r"JungleCity: state (\{.*\})", log("JungleCity"))[before:]]

def clips(seen, who=None):
    return {q["clip"] if who is None else q["others"][who] for q in seen}

def let_go(name):
    moves = re.findall(r"input (\d+)", log("JungleCity"))
    check(name, len(moves) >= 2 and moves[-2] != "0" and moves[-1] == "0", str(moves[-3:]))

def shot(name):
    run(DEVICE, "screenshot", os.path.join(ROOT, f"tmp/test_{name}.png"), "--scale", "0.4")

def launch(name, **want):
    run(DEVICE, "close", "org.monsoon.world")
    run(*ADB, "logcat", "-c")   # the app is closed, so nothing old can be read as new
    start = time.time()
    run(DEVICE, "open", "org.monsoon.world", "--relaunch", "--no-snapshot",
        "--launch-args", "--ez", "--launch-args", "jc_probe", "--launch-args", "true")
    expect(name, wait=45, screen="play", **want)
    if failed and not state():
        sys.exit("The game did not start:\n" + "\n".join(log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E").splitlines()[:12]))
    print(f"     playable after {time.time() - start:.0f} s")

launch("app opens")
free = [spot("Reset camera")[0], str(round(float(spot("Move")[1]) - box("Move")["height"]))]   # empty screen on the right
for step in ("Phone", "Low", "Sun", "Hero", "Tiger", "Play as Tiger"):
    tap(step)
expect("hero Tiger", hero="Tiger", screen="play", quality=0, weather="sunny")
tap("Phone"); tap("Start"); tap("Close")
expect("back to start", screen="play"); shot("start")
stick = spot("Move", .4)   # two fingers from here on: one keeps running, one presses

def move():
    x, y = spot("Move")
    seen = during("pan", x, y, "0", str(-round(box("Move")["height"] * .4)), "1200")
    check("joystick runs", "run" in {q["clip"] for q in seen}); let_go("joystick lets go")
    seen = during("tap", *stick, *spot("Sprint"), "--hold-ms", "1500")
    check("run and sprint together", "sprint" in {q["clip"] for q in seen}, str({q["clip"] for q in seen})); let_go("both fingers let go")
    seen = during("tap", *stick, *spot("Jump"), "--hold-ms", "1200")
    check("run and jump together", {"run", "jump_start"} <= {q["clip"] for q in seen}, str({q["clip"] for q in seen})); let_go("nothing sticks after jump")
    seen = during("tap", *spot("Attack"), *free, "--hold-ms", "300")
    check("attack", "punch" in {q["clip"] for q in seen}); expect("attack ends", clip="idle")
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)
    yaw = state()["yaw"]; x, y = free
    during("pan", x, y, "-600", "0", "500")
    check("drag turns the camera", abs(state()["yaw"] - yaw) > 30, f"{yaw} to {state()['yaw']}"); shot("look")
    yaw = state()["yaw"]; time.sleep(1); check("camera stays where it was put", state()["yaw"] == yaw)
    tap("Reset camera"); time.sleep(.5); check("camera button goes back behind", abs(state()["yaw"]) < 5, str(state()["yaw"]))
    tap("Roar"); time.sleep(.5); shot("roar")
    tap("Jump"); shot("jump"); time.sleep(1)
    m = box("Move"); side = [str(round(m["x"] + m["width"] * .9)), str(round(m["y"] + m["height"] / 2))]
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)   # run round behind the test wall
    during("tap", *stick, *free, "--hold-ms", "5200"); tap("Reset camera"); time.sleep(.4)
    seen = during("tap", *side, *free, "--hold-ms", "3900")
    check("camera steps in front of a wall", min(q["arm"] for q in seen) < 2.5, str(seen[-1]["arm"])); shot("wall")

def fight():
    fists = spot("Attack")   # practice partners: a bear that hits back, a doe that runs
    def practice():
        tap("Phone"); tap("Practice"); tap("Close"); expect("practice", screen="play", foe=True, others=["idle", "idle"])
    def saw(name, found, *want):
        check(name, set(want) <= found, str(sorted(found)))
    practice()
    seen = during("tap", *fists, *free, "--count", "8", "--hold-ms", "60", "--pause-ms", "300"); shot("fight")
    saw("combo of two punches and a kick", clips(seen), "punch", "punch_2", "kick")
    saw("bear is hit from the front and falls", clips(seen, 0), "hit_front", "fall_back")
    seen = watch(lambda: None, 4); saw("bear gets up", clips(seen, 0), "get_up")
    seen = watch(lambda: None, 7); saw("bear hits back", clips(seen, 0) | clips(seen), "punch", "hit_front"); shot("hit_back")
    practice(); guard = spot("Guard")
    seen = during("tap", *guard, *free, "--hold-ms", "1200"); saw("guard while held", clips(seen), "block"); expect("guard ends", clip="idle")
    seen = watch(lambda: tap("Guard"), .3); saw("tap on guard dodges", clips(seen), "dodge")
    practice(); seen = watch(lambda: tap("Roar"), 5); saw("roar scares the doe", clips(seen, 1), "run_scared", "scared"); shot("scared")
    practice(); seen = watch(lambda: tap("Phone") or tap("Wave") or tap("Close"), 1); saw("wave", clips(seen), "emote_wave")

def ride():
    tap("Phone"); tap("Rain"); expect("monsoon", weather="monsoon"); tap("Start"); tap("Close"); expect("vehicle in reach", near=True)
    tap("Enter"); expect("enter vehicle", driving=True); shot("ride")
    seen = during("tap", *spot("Accelerate"), *spot("Left"), "--hold-ms", "1500")
    check("drive and steer together", max(q["speed"] for q in seen) > 15 and abs(seen[-1]["yaw"]) > 5, str(seen[-1])); let_go("pedals let go")
    tap("Accelerate", 2000); fast = state().get("speed", 0)
    check("vehicle drives", fast > 20, f"{fast} km/h"); shot("drive")
    tap("Horn"); tap("Brake", 2000); tap("Exit"); expect("leave vehicle", driving=False)
    tap("Phone"); tap("Start"); tap("Close"); tap("Enter"); expect("back on the vehicle", driving=True)
    tap("Phone"); tap("Practice"); tap("Close"); time.sleep(.5)   # the vehicle now stands in front of the bear
    seen = watch(lambda: tap("Accelerate", 900), 1.5); shot("bump")
    check("vehicle knocks the bear away", bool(clips(seen, 0) & {"stumble", "fall_back", "fall_front"}), str(clips(seen, 0)))
    tap("Phone"); tap("Start"); tap("Close"); tap("Exit"); expect("vehicle back at start", driving=False)

def garage():
    for name in ("Bike", "Auto", "Car", "Jeep"):   # every vehicle comes when called and drives, also on monster tyres
        tap("Phone"); tap("Stunt road"); tap(name); tap("Close"); expect(f"{name} comes", screen="play", near=True); shot(f"park_{name}")
        tap("Enter"); expect(f"get in {name}", driving=True); shot(f"in_{name}")
        seen = during("tap", *spot("Accelerate"), *spot("Left"), "--hold-ms", "1500"); shot(f"turn_{name}")
        check(f"{name} drives", max(q["speed"] for q in seen) > 15, str(seen[-1]["speed"]))
        tap("Phone"); tap("Monster"); expect(f"{name} monster tyres", monster=True); tap("Close"); shot(f"monster_{name}")
        tap("Phone"); tap("Monster"); expect(f"{name} normal tyres", monster=False); tap("Close"); tap("Exit"); expect(f"leave {name}", driving=False)
    tap("Phone"); tap("Start"); tap("Bike"); tap("Close")   # leave one within reach for the next part

def heroes():
    for name in ("Bear", "SheBear", "Stag", "Doe"):   # every hero loads, walks up to the vehicle and rides
        tap("Phone"); tap("Hero"); tap(name); time.sleep(.6); shot(f"pick_{name}"); tap(f"Play as {name}")
        expect(f"hero {name}", hero=name, screen="play")
        tap("Phone"); tap("Start"); tap("Close"); expect(f"{name} at start", screen="play", near=True); shot(name)
        tap("Enter"); expect(f"{name} rides", driving=True); shot(f"ride_{name}"); tap("Exit"); expect(f"{name} gets off", driving=False)

def menus():
    tap("Phone"); expect("phone opens", screen="phone"); shot("phone")
    tap("High"); expect("quality high", quality=2)
    tap("Night"); expect("night", weather="night")
    tap("Hero"); expect("hero picker", screen="creator"); tap("Tigress"); time.sleep(.6); shot("picker")
    tap("Play as Tigress"); expect("hero Tigress", hero="Tigress", screen="play"); shot("night")
    tap("Pause"); expect("pause", screen="pause"); tap("Resume"); expect("resume", screen="play")
    launch("restart keeps hero, weather, quality", hero="Tigress", weather="night", quality=2)

parts = dict(move=move, fight=fight, ride=ride, garage=garage, heroes=heroes, menus=menus)
for part in sys.argv[2:] or parts:
    print("--", part)
    parts[part]()
bad = [l for l in log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E").splitlines()
       if re.search(r"ERROR|FATAL|Exception", l)]
check("no errors in log", not bad, "\n".join(bad[:5]))
print("ALL PASS" if not failed else f"{len(failed)} FAILED: {failed}")
sys.exit(bool(failed))
