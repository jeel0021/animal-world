#!/usr/bin/env python3
"""Play the real app on the emulator by touch and check the game's live state after every step.
Usage: python3 scripts/tools/app_test.py <agent-device path given by device_open> [move] [fight] [ride] [garage] [ramp] [heroes] [flight] [outfits] [skins] [menus] [phone] [rate] [closing] [missions] [shops] [signals] [police] [soak] [air]
With no part named it runs them all except soak and air (a flight over the whole island), the long ones.
Screenshots go to tmp/test_*.png. Look at them: this script cannot judge how things look."""
import threading, json, math, os, re, signal, subprocess, sys, time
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

# The phone shows one group at a time: a button in a group needs the group opened first.
GROUPS = {name: group for group, names in {"Vehicles": "Bike,Auto,Car,Jeep,Police,Rocket,Monster",
          "World": "Start,Stunt park,Sun,Rain,Night,Practice,Wave", "Settings": "Low,Medium,High,Music,Sound,Report"}.items() for name in names.split(",")}
PLACES = {place[0] for place in json.load(open(os.path.join(ROOT, 'app/src/places.json')))['places']}
SKIN_TITLES = {skin['title'] for skins in json.load(open(os.path.join(ROOT, 'assets/skins/skins.json'))).values() for skin in skins}

def tap(name, hold=0):
    if name in GROUPS:
        tap(GROUPS[name])
    if name in PLACES and state().get('screen') == 'map':
        for _ in range(6):
            snapshot = run(DEVICE, 'snapshot', '-i').stdout
            match = re.search(r'(@e[\w-]+) \[button\] "' + re.escape(name) + r'"', snapshot)
            if match:
                out = run(DEVICE, 'press', match[1], '--settle')
                if out.returncode == 0:
                    return
            run(DEVICE, 'gesture', 'pan', '1300', '600', '0', '-430', '500', '--settle')
        # The list can already be below the target after a previous trip; use
        # the distinct map marker before declaring the destination unreachable.
        marker = run(DEVICE, 'press', f'label="{name} on the map"', '--settle')
        if marker.returncode == 0:
            return
        raise RuntimeError(f'{name} not visible in map list or on map')
    for attempt in range(60):   # first launch and vehicle changes can show a loading screen for many seconds
        for pick in (f'label="{name}"', f'role=button label="{name}"'):   # a button's words can be listed a second time
            out = run(DEVICE, "press", pick, *(["--hold-ms", str(hold)] if hold else []))
            if "AMBIGUOUS_MATCH" not in out.stdout + out.stderr:
                break
        if name in SKIN_TITLES and 'off-screen element' in out.stdout + out.stderr:
            run(DEVICE, 'gesture', 'pan', '1390', '590', '-510', '0', '500', '--settle')
            continue
        if out.returncode == 0 or "did not match" not in out.stdout + out.stderr:
            break
        time.sleep(.5)
    if "wrong protocol" in out.stdout + out.stderr:   # the press was sent, only the reply was lost. The next check shows whether it worked
        print("NOTE reply lost for button", name)
    elif out.returncode:
        detail = (out.stdout + out.stderr).strip()[:160]
        check(f"button {name}", False, detail)
        raise RuntimeError(f'button {name}: {detail}')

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
        for pick in (f'label="{name}"', f'role=button label="{name}"'):   # a place is also a word on the map
            out = run(DEVICE, "get", "attrs", pick, "--json").stdout
            found = re.search(r'"rect":\s*(\{[^}]*\})', out)
            if found:
                break
        if found:
            break
        time.sleep(.5)
    if not found:
        check(f"{name} found", False, out[:200])
        raise RuntimeError(f'{name} not found on the current screen')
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
    before = log("JungleCity").rstrip().rpartition("\n")[2]   # the phone drops old lines, so counting them is not safe
    act()
    time.sleep(rest)
    text = log("JungleCity")
    seen = [json.loads(x) for x in re.findall(r"JungleCity: state (\{.*\})", text.partition(before)[2] if before and before in text else text)]
    return seen or [state()]

def clips(seen, who=None):
    return {q["clip"] if who is None else q["others"][who] for q in seen}

def let_go(name):
    moves = re.findall(r"input (\d+)", log("JungleCity"))
    check(name, len(moves) >= 2 and moves[-2] != "0" and moves[-1] == "0", str(moves[-3:]))

def shot(name):
    run(DEVICE, "screenshot", os.path.join(ROOT, f"tmp/test_{name}.png"), "--scale", "0.4")

def launch(name, **want):
    run(*ADB, "logcat", "-G", "8M")
    for _ in range(10):   # Android sometimes refuses to clear the log
        run(*ADB, "logcat", "-c")
        if not state():
            break
        time.sleep(.3)
    start = time.time()
    opened = run(DEVICE, "open", "com.multicodegenius.junglecity", "--relaunch", "--no-snapshot",
                 "--launch-args", "--ez", "--launch-args", "jc_probe", "--launch-args", "true")
    if opened.returncode:
        sys.exit("Device launch failed: " + (opened.stdout + opened.stderr).strip()[:500])
    expect("main menu", wait=120, screen="menu")
    if failed and not state():
        sys.exit("The game did not start:\n" + "\n".join(log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E").splitlines()[:12]))
    while time.time() - start < 120:   # the game can be ready while the start picture still covers it
        if run(DEVICE, "get", "attrs", 'role=button label="Load game"').returncode == 0:
            break
        time.sleep(.3)
    if state().get("saved"):
        tap("Load game"); expect("load game", screen="play"); tap("Phone"); tap("Start"); tap("Close")
    else:
        tap("New game"); tap("Play as Tiger")
    expect(name, wait=30, screen="play", **want)
    print(f"     playable after {time.time() - start:.0f} s")

def machines(when):
    """Storage and memory of the computer and of the phone, before and after every test."""
    room = True
    for which in ([], ["phone"]):
        out = run("sh", os.path.join(ROOT, "scripts/tools/mac_check.sh"), *which)
        print("    ", when, out.stdout.strip(), flush=True)
        room = room and out.returncode == 0
    return room

if not machines("BEFORE"):
    sys.exit("STOP: not enough room to test, see above")
launch("app opens")
free = [spot("Change view")[0], str(round(float(spot("Move")[1]) - box("Move")["height"]))]   # empty screen on the right
for step in ("Phone", "Low", "Sun", "Hero", "Tiger", "Play as Tiger"):
    tap(step)
expect("hero Tiger", hero="Tiger", screen="play", quality=0, weather="sunny")
tap("Phone"); tap("Start"); tap("Close")
expect("back to start", screen="play"); shot("start")
stick = spot("Move", .4)   # two fingers from here on: one keeps running, one presses

def move():
    if state().get("hero") != "Tiger":   # the part before may leave another hero, whose special move has another name
        tap("Phone"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)   # the part before may end beside a wall
    x, y = spot("Move")
    seen = during("pan", x, y, "0", str(-round(box("Move")["height"] * .4)), "1200")
    check("joystick runs", "run" in {q["clip"] for q in seen}); let_go("joystick lets go")
    seen = during("tap", *stick, *spot("Sprint"), "--hold-ms", "1500")
    check("run and sprint together", "sprint" in {q["clip"] for q in seen}, str({q["clip"] for q in seen})); let_go("both fingers let go")
    seen = during("tap", *stick, *spot("Jump"), "--hold-ms", "1200")
    check("run and jump together", "jump_start" in {q["clip"] for q in seen} and bool({"run", "run_start"} & {q["clip"] for q in seen}), str({q["clip"] for q in seen})); let_go("nothing sticks after jump")
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)   # out in the open: a policeman in reach would hit back
    seen = during("tap", *spot("Punch"), *free, "--hold-ms", "300")
    check("attack", "punch" in {q["clip"] for q in seen}); expect("attack ends", clip="idle")
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)
    yaw = state()["yaw"]; x, y = free
    during("pan", x, y, "-600", "0", "500")
    check("drag turns the camera", abs(state()["yaw"] - yaw) > 30, f"{yaw} to {state()['yaw']}"); shot("look")
    yaw = state()["yaw"]; time.sleep(1); check("camera stays where it was put", state()["yaw"] == yaw)
    tap("Change view"); expect("first person", first=True); shot("first")
    tap("Change view"); time.sleep(.5); check("camera button goes back behind", abs((state()["yaw"] + 180) % 360 - 180) < 5, str(state()["yaw"]))
    tap("Roar"); time.sleep(.5); shot("roar")
    tap("Jump"); shot("jump"); time.sleep(1)
    m = box("Move"); side = [str(round(m["x"] + m["width"] * .9)), str(round(m["y"] + m["height"] / 2))]
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)   # run round behind the test wall
    during("tap", *stick, *free, "--hold-ms", "5200"); tap("Change view"); tap("Change view"); time.sleep(.4)
    seen = during("tap", *side, *free, "--hold-ms", "3900")
    check("camera steps in front of a wall", min(q["arm"] for q in seen) < 2.5, str(seen[-1]["arm"])); shot("wall")

def fight():
    fists = spot("Punch")   # practice partners: a bear that hits back, a doe that runs
    def practice():
        tap("Phone"); tap("Practice"); tap("Close"); expect("practice", screen="play", foe=True, others=["idle", "idle"])
    def saw(name, found, *want):
        check(name, set(want) <= found, str(sorted(found)))
    practice()
    seen = during("tap", *fists, *free, "--count", "8", "--hold-ms", "60", "--pause-ms", "300")
    saw("combo of three punches", clips(seen), "punch", "punch_2", "hook"); check("an animal finisher ends it", bool(clips(seen) & {"headbutt", "claw_left", "claw_right", "back_kick", "tail_sweep", "wing_slap", "spin_kick"}), str(clips(seen)))
    saw("bear is hit from the front and falls", clips(seen, 0), "hit_front", "fall_back")
    check("the bear's health is shown", any(q["rival"] and q["rival"][0] == "Bear" for q in seen), str(seen[-1]))
    recovery = watch(lambda: shot("fight"), 11)
    got_up = next((i for i, q in enumerate(recovery) if q["others"][0] in {"get_up", "get_up_front"}), None)
    check("bear gets up", got_up is not None, str(clips(recovery, 0)))
    reply = recovery[got_up:] if got_up is not None else []
    replies = {"punch", "punch_2", "hook", "heavy", "claw_left", "claw_right"}
    check("bear strikes back", bool(clips(reply, 0) & replies), str(clips(reply, 0)))
    check("his blow counts", bool(clips(reply) & {"hit_front", "hit_heavy", "hit_left", "hit_right", "hit_back", "fall_front", "fall_back"}), str(clips(reply)))
    shot("hit_back")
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
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.6)   # the bend may end at a house
    tap("Forward", 2000); fast = state().get("speed", 0)
    check("vehicle drives", fast > 20, f"{fast} km/h"); shot("drive")
    seen = watch(lambda: tap("Backward", 4000)); shot("backward")
    check("backward pedal stops, then drives backward", not seen[0]["backward"] and min(q["speed"] for q in seen) < 20 and seen[-1]["backward"], str(seen[-1]))
    seen = watch(lambda: tap("Forward", 2500)); check("forward pedal drives forward again", not seen[-1]["backward"] and max(q["speed"] for q in seen if not q["backward"]) > 10, str([(q["at"], q["speed"]) for q in seen]))   # it may reach the wall before the finger lifts
    seen = watch(lambda: tap("Brake", 2500)); check("brake stops and does not drive backward", seen[-1]["speed"] == 0 and not any(q["backward"] for q in seen), str(seen[-1])); shot("brake")
    tap("Horn"); tap("Backward", 1200); tap("Exit"); expect("leave vehicle", driving=False)
    tap("Phone"); tap("Start"); tap("Bike"); tap("Close"); tap("Enter"); expect("back on the vehicle", driving=True)
    tap("Phone"); tap("Practice"); tap("Close"); time.sleep(.5)   # the vehicle now stands in front of the bear
    seen = watch(lambda: tap("Forward", 900), 1.5); shot("bump")
    check("vehicle knocks the bear away", bool(clips(seen, 0) & {"stumble", "fall_back", "fall_front"}), str(clips(seen, 0)))
    tap("Phone"); tap("Start"); tap("Close"); tap("Exit"); expect("vehicle back at start", driving=False); check("practice partners stand on the ground", not clips([state()], 0) & {"jump_air", "leap_air"}, str(state()["others"]))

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
    seen = during("tap", *spot("Forward"), *free, "--hold-ms", "3500"); gaps = [q["gap"] for q in seen]; high = next((i for i, g in enumerate(gaps) if g > 100), len(gaps))   # the first flight, a later ramp may throw it higher
    check("bike flies off the ramp", max(gaps) > 100, str(gaps))
    check("wheels stay on the ramp until its end", sum(12 < g < 100 for g in gaps[:high]) <= 2, str(gaps))   # one or two readings may fall right after the end
    after = watch(lambda: tap("Brake", 3000), 5); rest = after[-6:]   # it may cross the next ramp before it stands
    check("bike lands on its wheels", all(q["gap"] < 1.5 and q["speed"] == 0 for q in rest), str([(q["at"], q["speed"], q["gap"]) for q in after[::3]])); shot("landed"); tap("Exit"); tap("Phone"); tap("Start"); tap("Bike"); tap("Close")

def heroes():
    for name in ("Bear", "SheBear", "Stag", "Doe"):   # every hero loads, walks up to the vehicle and rides
        tap("Phone"); tap("Hero"); tap(name); time.sleep(.6); shot(f"pick_{name}"); tap(f"Play as {name}")
        expect(f"hero {name}", hero=name, screen="play")
        tap("Phone"); tap("Start"); tap("Bike"); tap("Close"); expect(f"{name} at start", screen="play", near=True); shot(name)
        tap("Enter"); expect(f"{name} rides", driving=True); shot(f"ride_{name}"); touching(name, during("tap", *spot("Left"), *free, "--hold-ms", "1200")); tap("Exit"); expect(f"{name} gets off", driving=False)

def poses(group):
    """One picture of every character in the picker, after it has settled into its pose. Look at all of them."""
    looks = open(os.path.join(ROOT, "app/src/ui/looks.js")).read(); women = re.findall(r"'(\w+)'", re.search(r"women = \[(.*?)\]", looks)[1])
    names = [n for n in re.findall(r"(\w+):require", looks) if (n in women) == (group == "Women")]
    tap("Phone"); tap("Hero"); expect("hero picker", screen="creator"); tap(group)
    for i, name in enumerate(names):
        if i > 4 and i % 2 == 0:   # the list shows three rows
            run(DEVICE, "scroll", "down", "--until", f'label="{name}"')
            run(DEVICE, "scroll", "down", "0.12")   # the whole row, not only its upper edge
        tap(name); time.sleep(2.2); shot(f"pose_{name}")
    if group == "Men":   # the arrows change the hero, a finger on the hero turns it
        tap("Next hero"); time.sleep(2.2); shot("pose_next")   # after the last comes the first
        x, y = map(int, spot("Turn the hero")); run(DEVICE, "swipe", str(x - 150), str(y), str(x + 150), str(y)); time.sleep(.5); shot("pose_turned")
        turns = [float(v) for v in re.findall(r"JC command turn (-?[\d.]+)", log("godot:I"))]; check("a finger turns the hero", bool(turns) and turns[-1] > 1, str(turns[-3:]))
        tap("Next hero"); tap("Next hero"); tap("Previous hero"); time.sleep(.5); tap("Play as Bear"); expect("arrows choose the hero", hero="Bear", screen="play")
        return
    tap("Close"); tap("Close"); expect("picker closes", screen="play")

def powers():
    for name, title, *clip in (("Bear", "Slam", "slam"), ("Tigress", "Pounce", "pounce"), ("Doe", "Leap", "leap_high"), ("Stag", "Charge", "charge")):   # every animal has its own special move
        tap("Phone"); tap("Hero"); tap(name); tap(f"Play as {name}"); tap("Phone"); tap("Practice"); tap("Close"); expect("practice", screen="play", foe=True)
        before = state()["at"]; seen = watch(lambda: tap(title), 2.5)
        if clip[0] not in clips(seen) and clips(seen) & {"fall_back", "fall_front", "get_up", "hit_heavy"}:   # the practice bear was faster, once more
            tap("Phone"); tap("Practice"); tap("Close"); before = state()["at"]; seen = watch(lambda: tap(title), 2.5)
        check(f"{name} can {title}", clip[0] in clips(seen), str(sorted(clips(seen)))); shot(title)
        if title in ("Slam", "Pounce", "Charge"):
            check(f"{title} hits somebody", bool((clips(seen, 0) | clips(seen, 1)) & {"hit_front", "hit_back", "hit_heavy", "fall_back", "fall_front"}), str(clips(seen, 0) | clips(seen, 1)))
        if title == "Leap":
            check("Doe jumps high", max(q["at"][1] for q in seen) >= before[1] + 3, str([q["at"][1] for q in seen]))
        check(f"{title} needs a rest", min(q["charge"] for q in seen) < .7, str(seen[-1]["charge"]))
    tap("Phone"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")

def flight():
    """All inputs come from the HUD. The first three fingers hold stick, climb and free look."""
    on_foot()
    tap("Phone"); tap("Hero"); tap("Women"); tap("Peahen"); tap("Play as Peahen")
    expect("bird selected", hero="Peahen", power="Fly", screen="play")
    if state()["first"]:
        tap("Change view")
    tap("Phone"); tap("Start"); tap("Close"); time.sleep(.6)
    start = state()["at"]
    tap("Fly")
    wait_for("airborne", lambda q: q["at"][1] > start[1] + 1 and q["clip"].startswith("fly_"))
    during("tap", *stick, *spot("Climb"), *free, "--hold-ms", "8500")
    air = state()["fly"]; check("height, speed and wing strength shown", air["height"] > 30 and air["speed"] > 20 and air["strength"] < 1, str(air))
    check("held jump climbs", state()["at"][1] > start[1] + 38, str(state()["at"]))
    let_go("climb releases"); shot("flight_climb")
    yaw = state()["yaw"]
    pad = box("Move")
    right = [str(round(pad["x"] + pad["width"] * .9)), str(round(pad["y"] + pad["height"] / 2))]
    during("tap", *right, *free, "--hold-ms", "1250")
    check("banked turn", abs((state()["yaw"] - yaw + 180) % 360 - 180) > 25, str(state()["yaw"]))
    a = state()["at"]
    seen = during("tap", *stick, *free, "--hold-ms", "10000") + during("tap", *stick, *free, "--hold-ms", "10000")
    b = state()["at"]
    check("level glide for 20 s", "fly_glide" in clips(seen) and abs(a[1] - b[1]) <= 4 and
          (b[0]-a[0])**2 + (b[2]-a[2])**2 > 200**2, str((a, b, clips(seen))))
    shot("flight_glide")
    during("pan", *free, "0", "320", "400")
    seen = during("tap", *stick, *free, "--hold-ms", "1800")
    check("dive", state()["at"][1] < b[1] - 10, str(state()["at"]))
    wait_for("soft landing", lambda q: q["clip"] == "idle", 14)
    shot("flight_landing"); let_go("flight controls released")
    tap("Phone"); tap("Start"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")
    expect("back on foot", hero="Tiger", screen="play")

def toward(x, z, ms, *more):
    """Push the stick towards a place on the map for some time."""
    now, pad = state(), box("Move")
    turn = math.radians(now["yaw"]) - math.atan2(now["at"][0] - x, now["at"][2] - z)   # clockwise from the view direction
    finger = [str(round(pad["x"] + pad["width"] * (.5 + .4 * math.sin(turn)))), str(round(pad["y"] + pad["height"] * (.5 - .4 * math.cos(turn))))]
    return during("tap", *finger, *(more or free), "--hold-ms", str(ms))

def until(name, x, z, found, tries=14, ms=2500, fast=False):
    """Keep going towards a place until the game reports something."""
    seen, last = [], None
    for count in range(tries):
        at = state()["at"]
        if last and math.dist(at[::2], last[::2]) < 2:   # a tree or a wall in the way: some steps to one side
            side = 1 if count % 4 < 2 else -1
            seen += toward(at[0] - (z - at[2]) * side, at[2] + (x - at[0]) * side, 1200)
        last = at
        seen += toward(x, z, ms, *(spot("Sprint") if fast else free))
        if found(state()):
            break
    check(name, found(state()), str((state()["at"], state()["clip"])))
    return seen

def swim():
    """From dry land into the lake and the sea and out again, then a bird that lands in the water and flies off it."""
    on_foot()
    for place, deep, surface in (("Lake", (600, -690), 14), ("Beach island", (840, -90), -3)):
        tap("Phone"); tap("Map"); tap(place); time.sleep(3)
        if place == 'Beach island':
            at = state()['at']; check('travel to Beach island', 850 < at[0] < 1100 and -250 < at[2] < 0, str(at))
        shore = state()["at"]
        until(f"walks into the water at {place}", *deep, lambda q: q["swim"], fast=True)
        at = state()["at"]
        seen = toward(*deep, 5000, *spot("Sprint"))
        far = math.dist(at[::2], state()["at"][::2])
        check("swims ahead", far > 8 and bool(clips(seen) & {"swim", "swim_fast"}), f"{far:.0f} m, {clips(seen)}")
        check("stays at the surface", all(-2.6 < q["at"][1] - surface < .2 for q in seen if q["swim"]), str([q["at"][1] for q in seen]))
        name = f"tmp/test_swim_{place.split()[0].lower()}.png"
        look = threading.Timer(2.2, lambda: run(DEVICE, "screenshot", os.path.join(ROOT, name)))
        look.start(); toward(*deep, 4000); look.join()   # the picture is taken in the middle of a stroke
        look = threading.Timer(2.6, lambda: run(DEVICE, "screenshot", os.path.join(ROOT, name.replace(".png", "_fast.png"))))
        look.start(); seen = toward(*deep, 4000, *spot("Sprint")); look.join()
        time.sleep(2); check("treads water", state()["clip"] == "swim_idle", state()["clip"]); shot(f"swim_{place.split()[0].lower()}_still")
        until(f"comes out at {place}", shore[0], shore[2], lambda q: not q["swim"] and q["at"][1] >= surface, fast=True)
        shot(f"swim_{place.split()[0].lower()}_out"); let_go("swim controls released")
    for step in ("Phone", "Hero", "Women", "Peahen", "Play as Peahen", "Phone", "Map", "Beach island"):
        tap(step)
    time.sleep(3)
    at = state()['at']; check('bird at Beach island', 850 < at[0] < 1100 and -250 < at[2] < 0, str(at))
    time.sleep(3); tap("Fly"); wait_for("airborne", lambda q: q["clip"].startswith("fly_"))
    for _ in range(25):   # short pushes, the view turns with the bird
        toward(800, -90, 1200, *(spot("Climb") if (state().get("fly") or {"height": 0})["height"] < 14 else free))
        if state()["at"][0] < 880:
            break
    tap("Land"); wait_for("bird lands in the sea", lambda q: q["swim"], 15); time.sleep(1.5); shot("swim_bird")
    tap("Fly"); wait_for("bird takes off from the sea", lambda q: q["fly"] and q["at"][1] >= -2, 6); time.sleep(.6); shot("swim_bird_off")
    tap("Phone"); tap("Start"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")
    expect("back on land", hero="Tiger", screen="play", swim=False)

def climb():
    """Run the first line of the parkour course: over the box, over the wall, on to the beam. Sprinting climbs without a button."""
    on_foot()
    if visit("climb"):
        before = state()["at"]
        seen = during("tap", *stick, *spot("Sprint"), "--hold-ms", "6000")
        check("climbs over the box", max(q["at"][1] for q in seen) > before[1] + .7, str([q["at"] for q in seen]))
        check("climbing clip", bool(clips(seen) & {"vault", "climb_low", "climb_up"}), str(clips(seen)))
        check("gets past the wall", min(q["at"][2] for q in seen) < 3.5, str(seen[-1]["at"]))
        shot("climb"); let_go("climb controls released")

def loads():
    """Finish and cancel jobs with something in the hand, again and again. This once closed the game."""
    on_foot()
    tap("Phone"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")
    first = pid()
    if not visit("jobs"):
        return
    try:
        for turn in range(8):
            visit("start_neighbourhood_relay")
            if not mission_step("race", "Run the relay on foot"):
                break
            if turn % 2:
                visit("goal")
            tap("Phone"); tap("Missions"); tap("End mission"); tap("Close")
            expect("flag is gone", screen="play", held=False, mission=None)
            tap("Phone"); tap("Start"); tap("Close"); time.sleep(.5)   # a job starts again only after walking away
        time.sleep(2)
    finally:
        visit("restore")
    check("same process after every job", first and pid() == first, f"{first} {pid()}")

def outfits():
    for name, cloth, look in (("Tiger", "Kurta", "TigerKurta"), ("Tigress", "Zip jacket", "TigressJacket")):   # new clothes load, walk, ride and stay
        tap("Phone"); tap("Hero"); tap(name); tap(cloth); time.sleep(.6); shot(f"pick_{look}"); tap(f"Play as {name}")
        expect(f"wears {look}", hero=look, screen="play"); tap("Phone"); tap("Start"); tap("Close")
        seen = during("tap", *stick, *free, "--hold-ms", "900"); check(f"{look} runs", "run" in clips(seen)); shot(look)
        tap("Phone"); tap("Start"); tap("Close"); tap("Enter"); expect(f"{look} rides", driving=True); shot(f"ride_{look}"); tap("Exit"); expect(f"{look} gets off", driving=False)

def skins():
    book = json.load(open(os.path.join(ROOT, "assets/skins/skins.json"))); today = time.strftime("%Y-%m-%d")
    for hero in ("Tiger", "Doe"):   # every costume that is open today shows on the hero page
        tap("Phone"); tap("Hero"); tap(hero)
        for skin in book[hero] + [s for s in book["*"] if s["from"] <= today <= s["until"]]:
            tap(skin["title"]); time.sleep(.9); shot(f"skin_{hero}_{skin['id']}")
        tap(book[hero][0]["title"]); tap(f"Play as {hero}")
        expect(f"{hero} wears {book[hero][0]['id']}", hero=hero, skin=book[hero][0]["id"], screen="play"); time.sleep(.5); shot(f"skin_{hero}_play")
    launch("restart keeps the costume", hero="Doe", skin=book["Doe"][0]["id"])
    tap("Phone"); tap("Start"); tap("Close"); tap("Enter"); expect("rides in a costume", driving=True); shot("skin_ride"); tap("Exit"); expect("gets off", driving=False)
    tap("Phone"); tap("Hero"); tap("Tiger"); tap("First colours"); tap("Play as Tiger"); expect("first colours again", hero="Tiger", skin="", screen="play"); shot("skin_first")

def shared():
    """The shared material beside the first paint: pictures, FPS and memory of both, then rain, water and drying."""
    on_foot(); tap("Phone"); tap("Low"); tap("Sun")
    for title, id_ in (("First colours", ""), ("Shared test", "shared")):
        tap("Phone"); tap("Hero"); tap("Tiger"); tap(title); time.sleep(1.5); shot(f"shared_page_{id_ or 'first'}"); tap("Play as Tiger"); expect(f"Tiger wears {title}", hero="Tiger", skin=id_, screen="play"); time.sleep(3)
        shot(f"shared_play_{id_ or 'first'}"); seen = [q["fps"] for q in watch(lambda: None, 4)][-15:]; print("     FPS", title, min(seen), "to", max(seen), "MB", memory())
    for title, id_ in (("First colours", "first"), ("Shared test", "shared"), ("First colours", "first"), ("Shared test", "shared")):   # twice each, so that a warm phone does not decide
        tap("Phone"); tap("Hero"); tap("Tiger"); tap(title); tap("Play as Tiger"); tap("Phone"); tap("Rain"); tap("Close"); time.sleep(5)
        seen = sorted(q["fps"] for q in watch(lambda: None, 6)); print("     FPS in rain", title, seen[0], "middle", seen[len(seen) // 2], "to", seen[-1]); shot(f"shared_rain_{id_}")
    tap("Phone"); tap("Sun"); tap("Map"); tap("Beach island"); time.sleep(3); shore = state()["at"]; shot("shared_beach")
    until("walks into the sea", 840, -90, lambda q: q["swim"], fast=True); until("comes out wet", shore[0], shore[2], lambda q: not q["swim"] and q["at"][1] >= -2, fast=True); let_go("controls released"); shot("shared_wet"); time.sleep(50); shot("shared_dry")
    tap("Phone"); tap("Start"); tap("Hero"); tap("Tiger"); tap("First colours"); tap("Play as Tiger"); expect("first colours again", hero="Tiger", skin="", screen="play")

def menus():
    tap("Phone"); expect("phone opens", screen="phone"); shot("phone")
    tap("High"); expect("quality high", quality=2)
    tap("Close"); time.sleep(.5); layers = run(*ADB, "shell", "dumpsys", "SurfaceFlinger").stdout; shot("after_quality")
    drawn = re.search(r"Output Layer \S+\(com.multicodegenius.junglecity\S*MainActivity#\d+\).*?visibleNonTransparentRegion[^\n]*\n\s*\[\s*(-?\d+),\s*(-?\d+),\s*(\d+),\s*(\d+)", layers, re.S)
    size = sorted(map(int, re.search(r"(\d+)x(\d+)", run(*ADB, "shell", "wm", "size").stdout).groups()))
    check("no button is cut off after a quality change", drawn and sorted(map(int, drawn.groups()[2:])) == size and drawn[1] == drawn[2] == "0", drawn and str(drawn.groups()) or "not found")
    tap("Phone"); expect("phone opens on High", screen="phone")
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
    # A real engine crash. "am crash" keeps the process alive behind a dialog, and closing that counts as the user's wish.
    run(*ADB, "root"); time.sleep(2); run(*ADB, "wait-for-device")
    run(*ADB, "shell", "kill -SEGV $(pidof com.multicodegenius.junglecity)"); time.sleep(4)
    launch("opens after a crash"); time.sleep(1); check("says that it closed", "closed last time" in log("JungleCity")); shot("closed")
    note = run(*ADB, "shell", "dumpsys", "activity", "exit-info", "com.multicodegenius.junglecity").stdout
    check("notes what the game was doing", "state=empty" not in note.split("ApplicationExitInfo #1")[0], note[:600])
    tap("Phone"); tap("Report"); time.sleep(1.5); shot("report"); run(DEVICE, "back", "--system"); time.sleep(.5); expect("back from the share sheet", screen="phone"); tap("Close")

def wait_for(name, matches, seconds=5):
    end = time.monotonic() + seconds
    while True:
        now = state()
        if matches(now):
            check(name, True)
            return now
        if time.monotonic() >= end:
            check(name, False, str(now))
            return {}
        time.sleep(.2)

def visit(stop):
    """A new intent to the running singleTask activity. Never restart during a job."""
    ticket = f"test:{time.monotonic_ns()}:{stop}"
    args = ("--ez", "jc_probe", "true", "--es", "jc_view", ticket)
    out = run(DEVICE, "open", "com.multicodegenius.junglecity", "--no-snapshot",
              *(word for arg in args for word in ("--launch-args", arg)))
    if out.returncode:
        check("travel to " + stop, False, (out.stdout + out.stderr)[:180])
        return {}
    return wait_for("arrive " + stop, lambda q: q.get("stop") == ticket, 8)

def on_foot():
    if state().get("driving"):
        tap("Exit"); expect("on foot", driving=False)
    tap("Phone"); tap("Sun"); tap("Start"); tap("Close")
    expect("ready on foot", screen="play", driving=False, weather="sunny")

def mission_step(kind, words):
    now = wait_for(kind, lambda q: q.get("kind") == kind and (q.get("mission") or {}).get("text", "").startswith(words))
    if not now:
        return False
    job = now["mission"]
    # The accessibility label changes every second. Match the live instruction and both units.
    view = run(DEVICE, "snapshot").stdout
    pattern = re.escape(job["text"]) + r", (\d+) metres, (\d+) seconds"
    shown = re.search(pattern, view)
    check(kind + " instruction, distance and time", shown and job["metres"] >= 0 and job["seconds"] > 0
          and abs(int(shown[1]) - job["metres"]) <= 3 and abs(int(shown[2]) - job["seconds"]) <= 3, str(job))
    return True

def missions():
    """Real walk-in starts, objectives, pickup and award. Use a disposable progress record."""
    on_foot()
    tap("Phone"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")
    expect("Tiger jobs", hero="Tiger", screen="play")
    if not visit("jobs"):
        return
    try:
        before = state()["points"]
        if not visit("start_departures") or not mission_step("talk", "Meet the traveller"):
            return
        visit("goal")
        if not mission_step("collect", "Find the luggage tags"):
            return
        visit("goal")
        wait_for("first pickup in hand", lambda q: q.get("held") and q.get("held_name") == "MailBag" and q.get("point") == 1)
        visit("goal")
        if not mission_step("deliver", "Reach the desk"):
            return
        expect("still carrying at delivery", held=True, held_name="MailBag")
        shot("mission_carry")
        if not visit("approach"):
            return
        time.sleep(.6)  # camera settles behind the runner
        during("tap", *stick, *free, "--hold-ms", "1150")
        done = wait_for("delivery awards 160 points and frees load", lambda q:
                        q.get("points") == before + 160 and q.get("mission") is None and q.get("held") is False)
        if not done:
            return
        view = run(DEVICE, "snapshot").stdout
        health = [line for line in view.splitlines() if re.search(r"Health \d+\b", line)]
        check("health pill without points", health and not re.search(r"\bpoints?\b", health[0], re.I), str(health))
        shot("mission_award")
        visit("start_neighbourhood_relay")
        mission_step("race", "Run the relay on foot")
        visit("goal"); expect("race advances", kind="race", point=1)
        tap("Phone"); tap("Missions"); tap("End mission"); tap("Close")
        expect("cancelling releases the flag", screen="play", held=False, mission=None)
        visit("start_last_auto")
        mission_step("ride", "Call Auto")
        tap("Phone"); tap("Auto"); tap("Close"); tap("Enter")
        expect("correct ride advances to driving", driving=True, kind="deliver")
        tap("Exit"); expect("leave delivery", driving=False, mission=None)
        tap("Phone"); tap("Missions"); tap("Start One more round")
        expect("street ring", screen="play", kind="go")
        visit("goal")
        mission_step("fight", "Win the friendly bouts")
        visit("goal"); expect("opponent spawned", contact=True)
        tap("Punch"); shot("mission_fight")
        tap("Phone"); tap("Hero"); tap("Doe"); tap("Play as Doe")
        expect("change hero ends bout", screen="play", hero="Doe", mission=None)
        visit("start_crane_skyline")
        mission_step("follow", "Follow the dock guide")
        wait_for("guide starts walking", lambda q: q.get("contact") and q.get("point") == 1)
    finally:
        visit("restore")
        tap("Phone"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")

def shops():
    """Garage repair and petrol are separate services. Check both with a stationary bike."""
    on_foot()
    for kind, word, effect, rest in (("chai_tapri", "Drink", "grit_raw", 15),
                                     ("sweet_shop", "Eat", "grit_raw", 20),
                                     ("medical_store", "Heal", "grit_raw", 45),
                                     ("garage", "Repair", "service", 25),
                                     ("petrol_pump", "Fuel", "fuel", 30)):
        if not visit("shop_" + kind):
            return
        if effect != "grit_raw":
            tap("Phone"); tap("Bike"); tap("Close")
        prior = wait_for(kind + " offers " + word, lambda q: q.get("shop") == word and q.get("counter") == kind, 7)
        if not prior:
            continue
        tap(word)
        after = wait_for(kind + " changes " + effect, lambda q: q.get(effect, 0) > prior[effect] and
                         rest - 4 <= q.get("rest", 0) <= rest and q.get("shop") != word)
        if after:
            wait_for(kind + " counts down", lambda q: 0 < q.get("rest", 0) < after["rest"] - .4 and q.get("shop") != word)
            if word == "Heal":
                check("medical store restores full health", after["grit"] == 1)
            shot("shop_" + kind)

def signals():
    """Cross a live red stop line, then leave the patrol's sight and wait for natural decay."""
    if not state().get("patrol") or state().get("police"):
        launch("fresh patrol")
    on_foot()
    tap("Phone"); tap("Bike"); tap("Close"); tap("Enter")
    expect("ready to drive", driving=True)
    try:
        if not visit("light"):
            return
        start = wait_for("red light with patrol nearby", lambda q: q.get("red") and q.get("police") == 0
                         and (q.get("patrol_gap") or 100) < 30 and 0 < (q.get("stop_gap") or 0) < 10 and q.get("driving")
                         and not (abs(q["patrol"][0] - q["at"][0]) < 3 and 0 < q["at"][2] - q["patrol"][1] < 16))   # the patrol itself must not stand in the way
        if not start:
            return
        tap("Forward", 2100)
        caught = wait_for("witnessed red light raises level", lambda q:
                          q.get("crossed", 0) > start["crossed"] and (q.get("stop_gap") or 0) < 0 and q.get("police", 0) > start["police"])
        if not caught:
            return
        shot("signal_report")
        tap("Phone"); tap("Start"); tap("Close")
        hidden = wait_for("out of sight with level still active", lambda q:
                          q.get("police", 0) > 0 and q.get("lost", 0) >= 1 and (q.get("patrol_gap") or 0) > 65)
        if hidden:
            wait_for("police level fades while hidden", lambda q:
                     q.get("driving") and q.get("police", 3) < hidden["police"], 22)
            shot("signal_hidden")
    finally:
        if state().get("driving"):
            tap("Exit")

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
        during("tap", *spot("Punch"), *free, "--count", "8", "--hold-ms", "60", "--pause-ms", "300")
        during("tap", *stick, *free, "--hold-ms", "4000")
        tap("Phone"); tap("Start"); tap(("Bike", "Auto", "Car", "Jeep")[turn % 4]); tap("Close"); tap("Enter")
        tap("Forward", 5000); tap("Backward", 3000); tap("Exit")
        phone(bar=False)
        used.append(memory()); print(f"     round {turn + 1}, {state().get('fps')} FPS, {state().get('objects')} objects, MB {used[-1]}")
        check("same run of the game", pid() == first, f"{first} became {pid()}")
        if failed:
            return
    check("memory stays level", used[-1]["TOTAL PSS"] < used[4]["TOTAL PSS"] * 1.1, str(used))

def growth():
    """The same small action 20 times, to see which one keeps memory. The first 5 only warm up."""
    def home():
        run(*ADB, "shell", "input", "keyevent", "3"); time.sleep(.6)
        run(*ADB, "shell", "am", "start", "-n", "com.multicodegenius.junglecity/org.monsoon.host.MainActivity"); time.sleep(.9)
    def bold(on=[False]):
        on[0] = not on[0]; run(*ADB, "shell", "settings", "put", "system", "font_scale", "1.3" if on[0] else "1.0"); time.sleep(.7)
    def dark(on=[False]):
        on[0] = not on[0]; run(*ADB, "shell", "cmd", "uimode", "night", "yes" if on[0] else "no"); time.sleep(.7)
    def dense(on=[False]):
        on[0] = not on[0]; run(*ADB, "shell", "wm", "density", "400" if on[0] else "reset"); time.sleep(.9)
    def settle():
        time.sleep(2); run(*ADB, "shell", "am", "send-trim-memory", "com.multicodegenius.junglecity", "RUNNING_LOW"); time.sleep(2); return memory()
    acts = {"nothing": lambda: time.sleep(1), "phone menu": lambda: [tap("Phone"), tap("Close")], "hero picker": lambda: [tap("Phone"), tap("Hero"), tap("Play as Tiger")],
            "picture quality": lambda: [tap("Phone"), tap("High"), tap("Low"), tap("Close")], "home and back": home, "text size": bold, "dark mode": dark, "screen density": dense}
    try:
        for name, act in acts.items():
            for _ in range(5): act()
            before = settle()
            for _ in range(15): act()
            after = settle(); print(f"     {name}: " + ", ".join(f"{k} {before[k]} to {after[k]}" for k in before), flush=True)
    finally:
        run(*ADB, "shell", "settings", "put", "system", "font_scale", "1.0"); run(*ADB, "shell", "cmd", "uimode", "night", "no"); run(*ADB, "shell", "wm", "density", "reset")

AIR_ROUTE = (("Old City", 32, -21), ("Suryanagar", 528, -69), ("Stadium", 554, 95), ("Beach island south", 972, 171), ("Beach island", 972, -109), ("Dam", 438, -499), ("Lake", 458, -689),
             ("Fishing village", 702, -729), ("Waterfall", 330, -1009), ("Hill fort", 128, -1175), ("Pahadi Hills", -82, -1069), ("Jungle reserve", -342, -589), ("Port Bandar", -692, -229),
             ("Farmland", -442, -49), ("Wetlands", -522, 471), ("Airport", 28, 581), ("Industrial area", 598, 491), ("Lighthouse", 758, 1401), ("Southern islands east", 258, 1281), ("Southern islands", -22, 1141))

def air():
    """A peahen flies over the whole island by touch. A picture about every 150 m, numbers in tmp/air.json."""
    on_foot()
    for step in ("Phone", "Hero", "Women", "Peahen", "Play as Peahen"):
        tap(step)
    expect("bird selected for the long flight", hero="Peahen", power="Fly", screen="play")
    if failed:
        return
    if state()["first"]:
        tap("Change view")
    # AIR='["Lake", 12, 60, [["shore", 640, -640], ...]]' flies a short route instead: from a place on the map, at a height, a picture every so many metres
    start, floor, gap, route = json.loads(os.environ["AIR"]) if "AIR" in os.environ else ("", 38, 150, AIR_ROUTE)
    if start:
        tap("Phone"); tap("Map"); tap(start); time.sleep(3)
    tap("Fly"); wait_for("airborne", lambda q: q["clip"].startswith("fly_"))
    pad, climb = box("Move"), spot("Climb")
    trail, last, count = [], (1e9, 1e9), 0
    for name, x, z in route:
        began, best, stuck = time.time(), 1e9, 0
        while True:
            now = state(); at = now["at"]; far = math.dist((at[0], at[2]), (x, z))
            trail.append(dict(to=name, **{k: now.get(k) for k in ("place", "at", "fps", "draws", "tris", "clip", "fly", "yaw")}))
            if far < 70 or math.dist((at[0], at[2]), last) > gap:
                count += 1; last = (at[0], at[2]); trail[-1]["picture"] = count; shot(f"air_{count:02}")
            if far < 70:
                check(f"flew to {name}", True); break
            stuck = 0 if far < best - 5 else stuck + 1
            best = min(best, far)
            if stuck > 14 or time.time() - began > 200:
                check(f"flew to {name}", False, f"{far:.0f} m away at {at}, clip {now['clip']}"); break
            if not now.get("fly"):
                trail[-1]["down"] = True; tap("Fly"); time.sleep(.5)
            turn = math.radians(now["yaw"]) - math.atan2(at[0] - x, at[2] - z)   # clockwise from the view direction
            finger = [str(round(pad["x"] + pad["width"] * (.5 + .4 * math.sin(turn)))), str(round(pad["y"] + pad["height"] * (.5 - .4 * math.cos(turn))))]
            low = (now.get("fly") or {"height": 0})["height"] < floor or stuck > 2
            hold = "1200" if abs(math.sin(turn / 2)) > .3 else "3500" if gap > 100 else "1800"
            during("tap", *finger, *(climb if low else free), "--hold-ms", hold)
    json.dump(trail, open(os.path.join(ROOT, "tmp/air.json"), "w"))
    rates = sorted(q["fps"] for q in trail if q["fps"]); print(f"     {count} pictures, FPS lowest {rates[0]}, middle {rates[len(rates) // 2]}, most triangles {max(q['tris'] or 0 for q in trail)}")
    tap("Phone"); tap("Start"); tap("Hero"); tap("Tiger"); tap("Play as Tiger")

def freeze():
    """Where does the picture stand still? Every kind of weather, every place on the map, a run and a ride. host/frame_pacing.gd writes one FREEZE line for each frame over 120 ms."""
    def seen(what, act):
        found = lambda: [l[l.index("FREEZE"):] for l in log("godot").splitlines() if "FREEZE" in l]; before = len(found()); act(); time.sleep(1); lines = found()[before:]; worst = max([int(l.split()[1]) for l in lines], default=0)
        check(f"no freeze: {what}", worst < 250, f"{len(lines)} freezes, worst {worst} ms"); [print("       ", l[:230]) for l in lines]
    def pick(*steps):
        for step in steps: tap(step)
        time.sleep(3)
    ahead = lambda: during("tap", *stick, *free, "--hold-ms", "5000")
    def go(place):
        tap("Phone"); tap("Map"); time.sleep(.6)
        for _ in range(4):   # the last places are further down in the list, and a half hidden button does not count
            if f'"{place}"' in run(DEVICE, "snapshot", "-i").stdout and int(spot(place)[1]) < 640: break
            x = str(int(spot("Close")[0])); run(DEVICE, "swipe", x, "560", x, "330"); time.sleep(.8)
        tap(place); time.sleep(3)
    only = os.environ.get("PLACES", "").split(",") if os.environ.get("PLACES") else None
    on_foot(); time.sleep(3)
    for look in () if only else ("Rain", "Night", "Sun"): seen(look, lambda: pick("Phone", look, "Close"))
    if not only: seen("run", ahead); tap("Phone"); tap("Start"); tap("Close"); seen("get in", lambda: tap("Enter")); seen("drive", lambda: tap("Forward", 5000)); tap("Exit")
    for place in list(dict.fromkeys(q[0] for q in json.load(open(os.path.join(ROOT, "app/src/places.json")))["places"])):
        if only and place not in only: continue
        seen(f"{place}, arriving", lambda: go(place)); shot("at_" + place.replace(" ", "_")); seen(f"{place}, running", ahead)

parts = dict(freeze=freeze, shared=shared, air=air, swim=swim, growth=growth, move=move, fight=fight, ride=ride, garage=garage, ramp=ramp, heroes=heroes, poses_men=lambda: poses("Men"), poses_women=lambda: poses("Women"), powers=powers, flight=flight, climb=climb, loads=loads, outfits=outfits, skins=skins, menus=menus, phone=phone, rate=rate, closing=closing, missions=missions, shops=shops, signals=signals, police=police, soak=soak)
for _ in range(60):   # right after a start the device tool may still see an old screen
    if '"Change view"' in run(DEVICE, "snapshot").stdout:
        break
    time.sleep(1)
else:
    sys.exit("STOP: the play buttons never showed, nothing was tested")
for part in sys.argv[2:] or [p for p in parts if p not in ("soak", "growth", "air")]:
    print("--", part)
    if part not in ("missions", "shops", "signals", "climb", "loads"):
        try:
            parts[part]()
        except Exception as error:   # one broken part must not hide the parts after it
            check(part + " runs to its end", False, repr(error)[:200])
        continue
    def expired(*_):
        raise TimeoutError(part)
    previous = signal.signal(signal.SIGALRM, expired)
    signal.alarm(110)
    try:
        parts[part]()
    except (TimeoutError, subprocess.TimeoutExpired):
        check(part + " within two minutes", False)
    finally:
        signal.alarm(0)
        signal.signal(signal.SIGALRM, previous)
bad = [l for l in log("godot:E", "AndroidRuntime:E", "ReactNativeJS:E", "libc:F").splitlines()
       if re.search(r"ERROR|FATAL|Exception|Fatal signal", l) and "shell-induced" not in l]
check("no errors in log", not bad, "\n".join(bad[:5]))
check("room left after the test", machines("AFTER"))
print("ALL PASS" if not failed else f"{len(failed)} FAILED: {failed}")
sys.exit(bool(failed))
