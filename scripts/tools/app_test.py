#!/usr/bin/env python3
"""Play the real app on the emulator by touch and check the game's live state after every step.
Usage: python3 scripts/tools/app_test.py <agent-device path given by device_open> [move] [fight] [ride] [garage] [ramp] [heroes] [outfits] [menus] [phone] [rate] [closing] [police] [soak]
With no part named it runs them all except soak, the long one.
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
    for _ in range(16):   # a new screen may still be opening
        out = run(DEVICE, "get", "attrs", f'label="{name}"', "--json").stdout
        found = re.search(r'"rect":\s*(\{[^}]*\})', out)
        if found:
            break
        time.sleep(.5)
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
    run(DEVICE, "close", "com.multicodegenius.junglecity")
    run(*ADB, "shell", "am", "force-stop", "com.multicodegenius.junglecity")   # close alone may leave it talking
    for _ in range(20):
        if not run(*ADB, "shell", "pidof", "com.multicodegenius.junglecity").stdout.strip():
            break
        time.sleep(.5)
    time.sleep(.5); run(*ADB, "logcat", "-c")   # the app is gone, so nothing old can be read as new
    start = time.time()
    run(DEVICE, "open", "com.multicodegenius.junglecity", "--relaunch", "--no-snapshot",
        "--launch-args", "--ez", "--launch-args", "jc_probe", "--launch-args", "true")
    expect(name, wait=45, screen="play", **want)
    if failed and not state():
        sys.exit("The game did not start:\n" + "\n".join(log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E").splitlines()[:12]))
    print(f"     playable after {time.time() - start:.0f} s")

launch("app opens")
free = [spot("Change view")[0], str(round(float(spot("Move")[1]) - box("Move")["height"]))]   # empty screen on the right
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
    tap("Change view"); expect("first person", first=True); shot("first")
    tap("Change view"); time.sleep(.5); check("camera button goes back behind", abs(state()["yaw"]) < 5, str(state()["yaw"]))
    tap("Roar"); time.sleep(.5); shot("roar")
    tap("Jump"); shot("jump"); time.sleep(1)
    m = box("Move"); side = [str(round(m["x"] + m["width"] * .9)), str(round(m["y"] + m["height"] / 2))]
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)   # run round behind the test wall
    during("tap", *stick, *free, "--hold-ms", "5200"); tap("Change view"); tap("Change view"); time.sleep(.4)
    seen = during("tap", *side, *free, "--hold-ms", "3900")
    check("camera steps in front of a wall", min(q["arm"] for q in seen) < 2.5, str(seen[-1]["arm"])); shot("wall")

def fight():
    fists = spot("Attack")   # practice partners: a bear that hits back, a doe that runs
    def practice():
        tap("Phone"); tap("Practice"); tap("Close"); expect("practice", screen="play", foe=True, others=["idle", "idle"])
    def saw(name, found, *want):
        check(name, set(want) <= found, str(sorted(found)))
    practice()
    seen = during("tap", *fists, *free, "--count", "8", "--hold-ms", "60", "--pause-ms", "300")
    saw("combo of three punches", clips(seen), "punch", "punch_2", "hook"); check("an animal finisher ends it", bool(clips(seen) & {"headbutt", "claw_left", "claw_right", "back_kick", "tail_sweep", "wing_slap", "spin_kick"}), str(clips(seen)))
    saw("bear is hit from the front and falls", clips(seen, 0), "hit_front", "fall_back")
    check("the bear's health is shown", any(q["rival"] and q["rival"][0] == "Bear" for q in seen), str(seen[-1]))
    seen = watch(lambda: shot("fight"), 4); saw("bear gets up", clips(seen, 0), "get_up")
    seen = watch(lambda: None, 7); check("bear strikes back", bool(clips(seen, 0) & {"punch", "punch_2", "hook", "claw_left", "claw_right"}), str(clips(seen, 0))); check("his blow counts", bool(clips(seen) & {"hit_front", "fall_back"}), str(clips(seen))); shot("hit_back")
    practice(); guard = spot("Guard")
    seen = during("tap", *guard, *free, "--hold-ms", "1200"); saw("guard while held", clips(seen), "block"); expect("guard ends", clip="idle")
    seen = watch(lambda: tap("Guard"), .3); saw("tap on guard dodges", clips(seen), "dodge")
    practice(); seen = watch(lambda: tap("Roar"), 5); saw("roar scares the doe", clips(seen, 1), "run_scared", "scared"); shot("scared")
    practice(); seen = watch(lambda: tap("Phone") or tap("Wave") or tap("Close"), 1); saw("wave", clips(seen), "emote_wave")

def ride():
    tap("Phone"); tap("Rain"); expect("monsoon", weather="monsoon"); tap("Start"); tap("Close"); expect("vehicle in reach", near=True)
    tap("Enter"); expect("enter vehicle", driving=True); shot("ride")
    seen = during("tap", *spot("Forward"), *spot("Left"), "--hold-ms", "1500")
    check("drive and steer together", max(q["speed"] for q in seen) > 15 and abs(seen[-1]["yaw"]) > 5, str(seen[-1])); let_go("pedals let go")
    tap("Forward", 2000); fast = state().get("speed", 0)
    check("vehicle drives", fast > 20, f"{fast} km/h"); shot("drive")
    seen = watch(lambda: tap("Backward", 4000)); shot("backward")
    check("backward pedal stops, then drives backward", not seen[0]["backward"] and min(q["speed"] for q in seen) < 20 and seen[-1]["backward"], str(seen[-1]))
    seen = watch(lambda: tap("Forward", 2500)); check("forward pedal drives forward again", not seen[-1]["backward"] and seen[-1]["speed"] > 10, str(seen[-1]))
    seen = watch(lambda: tap("Brake", 2500)); check("brake stops and does not drive backward", seen[-1]["speed"] == 0 and not any(q["backward"] for q in seen), str(seen[-1])); shot("brake")
    tap("Horn"); tap("Backward", 1200); tap("Exit"); expect("leave vehicle", driving=False)
    tap("Phone"); tap("Start"); tap("Close"); tap("Enter"); expect("back on the vehicle", driving=True)
    tap("Phone"); tap("Practice"); tap("Close"); time.sleep(.5)   # the vehicle now stands in front of the bear
    seen = watch(lambda: tap("Forward", 900), 1.5); shot("bump")
    check("vehicle knocks the bear away", bool(clips(seen, 0) & {"stumble", "fall_back", "fall_front"}), str(clips(seen, 0)))
    tap("Phone"); tap("Start"); tap("Close"); tap("Exit"); expect("vehicle back at start", driving=False)

def touching(name, seen):
    """Wheels on the ground, hands on the bar and feet on their rests, in centimetres. Bumps and kerbs allow a little more."""
    check(f"{name} stands on its wheels", min(q["gap"] for q in seen[-3:]) <= 1.5 and max(q["gap"] for q in seen) < 8, str([q["gap"] for q in seen]))
    check(f"{name} is held by hands and feet", max(q["miss"] for q in seen) <= 1, str(max(q["miss"] for q in seen)))

def garage():
    for name in ("Bike", "Auto", "Car", "Jeep", "Police"):   # every vehicle comes when called and drives, also on monster tyres
        tap("Phone"); tap("Stunt park"); tap(name); tap("Close"); expect(f"{name} comes", screen="play", near=True); shot(f"park_{name}")
        tap("Enter"); expect(f"get in {name}", driving=True); shot(f"in_{name}"); touching(name, watch(lambda: None, 1.2))
        seen = during("tap", *spot("Forward"), *spot("Left"), "--hold-ms", "1500"); shot(f"turn_{name}")
        touching(name + " in a bend", seen); check(f"{name} drives", max(q["speed"] for q in seen) > 15, str(seen[-1]["speed"]))
        tap("Phone"); tap("Monster"); expect(f"{name} monster tyres", monster=True); tap("Close"); shot(f"monster_{name}")
        tap("Phone"); tap("Monster"); expect(f"{name} normal tyres", monster=False); tap("Close"); tap("Exit"); expect(f"leave {name}", driving=False)
    tap("Phone"); tap("Start"); tap("Bike"); tap("Close")   # leave one within reach for the next part

def ramp():
    """Full speed at the first ramp of the stunt park: the wheels climb it, then the bike flies off its end and lands."""
    tap("Phone"); tap("Stunt park"); tap("Bike"); tap("Close"); time.sleep(.6); tap("Enter"); expect("on the bike", driving=True)
    seen = during("tap", *spot("Forward"), *free, "--hold-ms", "3500"); gaps = [q["gap"] for q in seen]; high = gaps.index(max(gaps))
    check("bike flies off the ramp", max(gaps) > 100, str(gaps))
    check("wheels stay on the ramp until its end", sum(12 < g < 100 for g in gaps[:high]) <= 2, str(gaps))   # one or two readings may fall right after the end
    time.sleep(1); check("bike lands on its wheels", state()["gap"] < 1.5, str(state()["gap"])); tap("Brake", 1500); tap("Exit"); tap("Phone"); tap("Start"); tap("Bike"); tap("Close")

def heroes():
    for name in ("Bear", "SheBear", "Stag", "Doe"):   # every hero loads, walks up to the vehicle and rides
        tap("Phone"); tap("Hero"); tap(name); time.sleep(.6); shot(f"pick_{name}"); tap(f"Play as {name}")
        expect(f"hero {name}", hero=name, screen="play")
        tap("Phone"); tap("Start"); tap("Close"); expect(f"{name} at start", screen="play", near=True); shot(name)
        tap("Enter"); expect(f"{name} rides", driving=True); shot(f"ride_{name}"); touching(name, during("tap", *spot("Left"), *free, "--hold-ms", "1200")); tap("Exit"); expect(f"{name} gets off", driving=False)

def powers():
    for name, title, *clip in (("Bear", "Slam", "slam"), ("Tigress", "Pounce", "pounce"), ("Doe", "Leap", "leap_high"), ("Stag", "Charge", "charge")):   # every animal has its own special move
        tap("Phone"); tap("Hero"); tap(name); tap(f"Play as {name}"); tap("Phone"); tap("Practice"); tap("Close"); expect("practice", screen="play", foe=True)
        before = state()["at"]; seen = watch(lambda: tap(title), 2.5); check(f"{name} can {title}", clip[0] in clips(seen), str(sorted(clips(seen)))); shot(title)
        if title in ("Slam", "Pounce", "Charge"):
            check(f"{title} hits somebody", bool((clips(seen, 0) | clips(seen, 1)) & {"hit_front", "hit_back", "hit_heavy", "fall_back", "fall_front"}), str(clips(seen, 0) | clips(seen, 1)))
        if title == "Leap":
            check("Doe jumps high", max(q["at"][1] for q in seen) >= before[1] + 3, str([q["at"][1] for q in seen]))
        check(f"{title} needs a rest", min(q["charge"] for q in seen) < .7, str(seen[-1]["charge"]))
    tap("Phone"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")

def outfits():
    for name, cloth, look in (("Tiger", "Kurta", "TigerKurta"), ("Tigress", "Zip jacket", "TigressJacket")):   # new clothes load, walk, ride and stay
        tap("Phone"); tap("Hero"); tap(name); tap(cloth); time.sleep(.6); shot(f"pick_{look}"); tap(f"Play as {name}")
        expect(f"wears {look}", hero=look, screen="play"); tap("Phone"); tap("Start"); tap("Close")
        seen = during("tap", *stick, *free, "--hold-ms", "900"); check(f"{look} runs", "run" in clips(seen)); shot(look)
        tap("Phone"); tap("Start"); tap("Close"); tap("Enter"); expect(f"{look} rides", driving=True); shot(f"ride_{look}"); tap("Exit"); expect(f"{look} gets off", driving=False)

def menus():
    tap("Phone"); expect("phone opens", screen="phone"); shot("phone")
    tap("High"); expect("quality high", quality=2)
    tap("Close"); time.sleep(.5); layers = run(*ADB, "shell", "dumpsys", "SurfaceFlinger").stdout; shot("after_quality")
    drawn = re.search(r"Output Layer \S+\(com.multicodegenius.junglecity\S*MainActivity#\d+\).*?visibleNonTransparentRegion[^\n]*\n\s*\[\s*(-?\d+),\s*(-?\d+),\s*(\d+),\s*(\d+)", layers, re.S)
    size = sorted(map(int, re.search(r"(\d+)x(\d+)", run(*ADB, "shell", "wm", "size").stdout).groups()))
    check("no button is cut off after a quality change", drawn and sorted(map(int, drawn.groups()[2:])) == size and drawn[1] == drawn[2] == "0", drawn and str(drawn.groups()) or "not found")
    tap("Phone")
    tap("Night"); expect("night", weather="night")
    tap("Hero"); expect("hero picker", screen="creator"); tap("Tigress"); time.sleep(.6); shot("picker")
    tap("Play as Tigress"); expect("hero Tigress", hero="Tigress", screen="play"); shot("night")
    tap("Pause"); expect("pause", screen="pause"); tap("Resume"); expect("resume", screen="play")
    launch("restart keeps hero, weather, quality", hero="Tigress", weather="night", quality=2)

def pid():
    return run(*ADB, "shell", "pidof", "com.multicodegenius.junglecity").stdout.strip()

def memory():
    text = run(*ADB, "shell", "dumpsys", "meminfo", "com.multicodegenius.junglecity").stdout
    return {k: round(int(re.search(k + r":?\s+(\d+)", text)[1]) / 1024) for k in ("Native Heap", "Graphics", "TOTAL PSS")}

# New theme colours and system updates send the same message, "asset paths changed", which once closed the game on many phones.
THEME = """'{"android.theme.customization.system_palette":"%s","android.theme.customization.color_source":"preset"}'"""

def phone(bar=True):
    """The phone's own changes: leaving and coming back, text size, screen density, dark mode. The game must go on.
    Android before 15 rebuilds the screen when the navigation bar changes and no app can refuse, so there the app must come back by itself."""
    first = pid(); old = int(run(*ADB, "shell", "getprop", "ro.build.version.sdk").stdout) < 35
    bars = "cmd overlay enable-exclusive --category com.android.internal.systemui.navbar."
    now = re.search(r"\[x\] com.android.internal.systemui.navbar.(\w+)", run(*ADB, "shell", "cmd", "overlay", "list").stdout)
    now = now[1] if now else "threebutton"
    run(DEVICE, "home"); time.sleep(2); run(DEVICE, "open", "com.multicodegenius.junglecity"); time.sleep(2)
    check("still running after leaving", pid() == first)
    for name, change, undo in (("text size", "settings put system font_scale 1.15", "settings put system font_scale 1.0"),
                               ("density", "wm density 440", "wm density reset"), ("dark mode", "cmd uimode night yes", "cmd uimode night no"),
                               ("theme colour", *[f"settings put secure theme_customization_overlay_packages {THEME % c}" for c in ("B1611C", "1C61B1")]),
                               ("navigation bar", bars + ("gestural" if now == "threebutton" else "threebutton"), bars + now)):
        if name == "navigation bar" and not bar:
            continue
        for step in (change, undo):
            run(*ADB, "shell", *step.split()); time.sleep(1.5)
        if old and name == "navigation bar" and pid() != first:
            time.sleep(12); check("back by itself after navigation bar", pid(), "the app is gone"); launch("opens again"); return
        check(f"still running after {name}", pid() == first, f"{first} became {pid()}")
    expect("still playing", screen="play")

def rate():
    """Low runs at the full rate of the screen: 60, or HZ=120 in front for the big phone. In the menu it rests."""
    full = int(os.environ.get("HZ", 60))
    tap("Phone"); tap("Low"); tap("Sun"); tap("Start"); time.sleep(1.5); check("menu rests", state()["fps"] <= 31, str(state()["fps"])); tap("Close"); time.sleep(3)
    for name, act in (("standing", lambda: None), ("running", lambda: during("tap", *stick, *free, "--hold-ms", "5000"))):
        seen = [q["fps"] for q in watch(act, 3 if name == "standing" else 0)][-20:]
        check(f"{full} FPS on Low, {name}", sorted(seen)[len(seen) // 2] >= full * .95, str(seen)); print("     FPS", min(seen), "to", max(seen))

def closing():
    """After a crash the next start says so, and Report opens the share sheet with the reason."""
    run(*ADB, "shell", "am", "crash", "com.multicodegenius.junglecity"); time.sleep(1)
    launch("opens after a crash"); time.sleep(1); check("says that it closed", "closed last time" in log("JungleCity")); shot("closed")
    note = run(*ADB, "shell", "dumpsys", "activity", "exit-info", "com.multicodegenius.junglecity").stdout
    check("notes what the game was doing", "state=empty" not in note.split("ApplicationExitInfo #1")[0], note[:600])
    tap("Phone"); tap("Report"); time.sleep(1.5); shot("report"); run(DEVICE, "back"); time.sleep(.5); expect("back from the share sheet", screen="phone"); tap("Close")

def police():
    """The patrol drives its loop by itself. Taking the car puts the officer on the street."""
    launch("app opens again"); tap("Phone"); tap("Sun"); tap("Stunt park"); tap("Close"); 
    seen = watch(lambda: None, 60); way = [q["patrol"] for q in seen if q["patrol"]]; shot("patrol")
    check("patrol drives round its loop", min(p[0] for p in way) < -50 and max(p[0] for p in way) > 30, str(way[::40]))
    tap("Phone"); tap("Police"); tap("Close"); expect("police car comes", near=True, patrol=None); shot("police")
    tap("Enter"); expect("in the police car", driving=True); tap("Forward", 1500); shot("police_drive"); tap("Exit")

def soak():
    """Ten rounds of everything, about eight minutes, or ROUNDS=40 in front for a long one. Stops at the first problem. Memory must not keep growing."""
    first = pid(); used = []
    looks = [("Bear",), ("Tiger", "Kurta"), ("Stag",), ("Tigress", "Zip jacket"), ("Doe",), ("Tiger", "Jacket"), ("SheBear",)]
    for turn in range(int(os.environ.get("ROUNDS", 10))):
        hero, *cloth = looks[turn % len(looks)]
        tap("Phone"); tap("Hero"); tap(hero); [tap(c) for c in cloth]; tap(f"Play as {hero}")
        tap("Phone"); tap(("Sun", "Rain", "Night")[turn % 3]); tap(("Low", "Medium", "High")[turn // 2 % 3]); tap("Practice"); tap("Close")
        during("tap", *spot("Attack"), *free, "--count", "8", "--hold-ms", "60", "--pause-ms", "300")
        during("tap", *stick, *free, "--hold-ms", "4000")
        tap("Phone"); tap("Start"); tap(("Bike", "Auto", "Car", "Jeep")[turn % 4]); tap("Close"); tap("Enter")
        tap("Forward", 5000); tap("Backward", 3000); tap("Exit")
        phone(bar=False)
        used.append(memory()); print(f"     round {turn + 1}, {state().get('fps')} FPS, {state().get('objects')} objects, MB {used[-1]}")
        check("same run of the game", pid() == first, f"{first} became {pid()}")
        if failed:
            return
    check("memory stays level", used[-1]["TOTAL PSS"] < used[4]["TOTAL PSS"] * 1.1, str(used))

parts = dict(move=move, fight=fight, ride=ride, garage=garage, ramp=ramp, heroes=heroes, powers=powers, outfits=outfits, menus=menus, phone=phone, rate=rate, closing=closing, police=police, soak=soak)
for _ in range(60):   # right after a start the device tool may still see an old screen
    if '"Change view"' in run(DEVICE, "snapshot").stdout:
        break
    time.sleep(1)
else:
    sys.exit("STOP: the play buttons never showed, nothing was tested")
for part in sys.argv[2:] or [p for p in parts if p != "soak"]:
    print("--", part)
    parts[part]()
bad = [l for l in log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E", "libc:F").splitlines()
       if re.search(r"ERROR|FATAL|Exception|Fatal signal", l) and "shell-induced" not in l]
check("no errors in log", not bad, "\n".join(bad[:5]))
print("ALL PASS" if not failed else f"{len(failed)} FAILED: {failed}")
sys.exit(bool(failed))
