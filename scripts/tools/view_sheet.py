"""One prompt, five views at true size.

An image model does not measure, so it gets dots instead of metres: a guide picture with every part of the object
as a plain block, drawn from front, right, back, left and top at one scale, and a prompt with the exact boxes.

  python -B scripts/tools/view_sheet.py make spec.json out/      guide.png, prompt.txt, layout.json
  python -B scripts/tools/view_sheet.py check out/ picture.ppm   how far every view is from its true size

spec.json: {"name", "look", "views": {"front": "...", ...}, "blocks": [[part, x0,x1, y0,y1, z0,z1, inset_x, inset_z]]}
Metres. x to the right, y up, z towards the front. inset_x and inset_z make the top smaller, for roofs.
Everything that sits on one side only (flowers, signs, tanks) needs its own block, or the model puts it on the wrong side. Needs numpy.
"""
import json, struct, sys, zlib
from pathlib import Path
import numpy as np

SIZE = (1536, 1024)
GAP = 28
VIEWS = ["front", "back", "right", "left", "top"]
GROUND = (255, 255, 255)
TONE = {"wall": (205, 200, 190), "roof": (196, 160, 110), "wood": (150, 112, 78), "door": (128, 84, 52), "counter": (170, 60, 52), "plants": (226, 84, 140), "window": (110, 140, 145), "base": (120, 112, 104), "step": (170, 135, 100)}
# across, up and towards the eye, as directions in the object
EYES = {"front": ((1, 0, 0), (0, 1, 0), (0, 0, 1)), "back": ((-1, 0, 0), (0, 1, 0), (0, 0, -1)), "right": ((0, 0, -1), (0, 1, 0), (1, 0, 0)),
        "left": ((0, 0, 1), (0, 1, 0), (-1, 0, 0)), "top": ((1, 0, 0), (0, 0, -1), (0, 1, 0))}


def png(path, a):
    h, w = a.shape[:2]
    raw = b"".join(b"\0" + a[y].tobytes() for y in range(h))
    part = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(raw, 9)) + part(b"IEND", b""))


def faces(b):
    _, x0, x1, y0, y1, z0, z1, *inset = b
    ix, iz = (list(inset) + [0, 0])[:2]
    low = [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]
    top = [(x0 + ix, y1, z0 + iz), (x1 - ix, y1, z0 + iz), (x1 - ix, y1, z1 - iz), (x0 + ix, y1, z1 - iz)]
    yield top
    for i in range(4):
        j = (i + 1) % 4
        yield [low[i], low[j], top[j], top[i]]


def bounds(blocks):
    p = np.array([q for b in blocks for f in faces(b) for q in f])
    return p.min(0), p.max(0)


def spans(lo, hi):
    out = {}
    for name, (r, u, _) in EYES.items():
        r, u = np.array(r), np.array(u)
        out[name] = (min(lo @ r, hi @ r), max(lo @ r, hi @ r), min(lo @ u, hi @ u), max(lo @ u, hi @ u))
    return out


def layout(span):
    """The arrangement in rows that gives the biggest scale."""
    wide = {k: v[1] - v[0] for k, v in span.items()}
    tall = {k: v[3] - v[2] for k, v in span.items()}
    best = None
    for rows in ([["front", "back"], ["right", "left", "top"]], [["front", "right"], ["back", "left"], ["top"]], [["front", "back", "top"], ["right", "left"]],
                 [["front", "right", "back", "left"], ["top"]], [["front", "right", "top"], ["back", "left"]]):
        k = min(min((SIZE[0] - GAP * (len(r) + 1)) / sum(wide[v] for v in r) for r in rows), (SIZE[1] - GAP * (len(rows) + 1)) / sum(max(tall[v] for v in r) for r in rows))
        if best is None or k > best[0]:
            best = (k, rows)
    k, rows = int(best[0]), best[1]
    boxes, y = {}, GAP
    for row in rows:
        x, high = GAP, max(tall[v] for v in row)
        for v in row:
            boxes[v] = [x, round(y + (high - tall[v]) * k), round(x + wide[v] * k), round(y + high * k)]
            x = boxes[v][2] + GAP
        y = round(y + high * k) + GAP
    return k, boxes


def draw(blocks, span, k, boxes):
    a = np.full((SIZE[1], SIZE[0], 3), 255, np.uint8)
    deep = np.full(a.shape[:2], -1e9)
    yy, xx = np.mgrid[0:SIZE[1], 0:SIZE[0]] + 0.5
    for v, (r, u, e) in EYES.items():
        r, u, e = map(np.array, (r, u, e))
        for b in blocks:
            for f in faces(b):
                f = np.array(f, float)
                n = np.cross(f[2] - f[0], f[3] - f[1])
                if np.linalg.norm(n) < 1e-9 or abs(n @ e) / np.linalg.norm(n) < 1e-6:
                    continue
                n /= np.linalg.norm(n)
                px, py = boxes[v][0] + (f @ r - span[v][0]) * k, boxes[v][3] - (f @ u - span[v][2]) * k
                x0, x1, y0, y1 = int(px.min()), int(px.max()) + 1, int(py.min()), int(py.max()) + 1
                X, Y = xx[y0:y1, x0:x1], yy[y0:y1, x0:x1]
                s = [(px[(i + 1) % 4] - px[i]) * (Y - py[i]) - (py[(i + 1) % 4] - py[i]) * (X - px[i]) for i in range(4)]
                inside = np.all([q >= -1e-6 for q in s], 0) | np.all([q <= 1e-6 for q in s], 0)
                R, U = (X - boxes[v][0]) / k + span[v][0], (boxes[v][3] - Y) / k + span[v][2]
                far = (n @ f[0] - R * (n @ r) - U * (n @ u)) / (n @ e)  # distance towards the eye
                take = inside & (far > deep[y0:y1, x0:x1] + 1e-6)
                shade = 0.72 + 0.28 * max(0.0, abs(n @ e))
                a[y0:y1, x0:x1][take] = (np.array(TONE[b[0]]) * shade).astype(np.uint8)
                deep[y0:y1, x0:x1][take] = far[take]
    edge = np.zeros(deep.shape, bool)
    for axis in (0, 1):
        edge |= (np.abs(a.astype(int) - np.roll(a, 1, axis)).sum(2) > 0) | (np.abs(deep - np.roll(deep, 1, axis)) > 0.12)
    a[edge] = (40, 36, 32)
    return a


def make(spec, out):
    s = json.loads(Path(spec).read_text())
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    lo, hi = bounds(s["blocks"])
    span = spans(lo, hi)
    k, boxes = layout(span)
    png(out / "guide.png", draw(s["blocks"], span, k, boxes))
    (out / "layout.json").write_text(json.dumps({"scale": k, "size": SIZE, "boxes": boxes}))
    size = hi - lo
    lines = [f"Edit the attached guide picture. It is an engineering drawing of one object, {s['name']}, seen from five sides. Paint the finished object over the plain blocks and keep every outline exactly where it is.", "",
             f"Canvas: {SIZE[0]} x {SIZE[1]} dots, same as the guide. Scale: {k} dots = 1 metre in every view. The object is {size[0]:.2f} m wide, {size[2]:.2f} m deep and {size[1]:.2f} m high.", "",
             "The five views and their boxes (left, top, right, bottom in dots). Each view touches all four sides of its box and never leaves it:"]
    for v in VIEWS:
        b = boxes[v]
        lines.append(f"- {v.upper()}: {b[0]}, {b[1]}, {b[2]}, {b[3]} ({b[2] - b[0]} x {b[3] - b[1]} dots). {s['views'][v]}")
    lines += ["", "Keep the scale right:",
              "- Flat orthographic drawing, no perspective, no vanishing point. You never see a second side in a view, and no underside.",
              "- Front, back, right and left stand on the ground line at the bottom of their box. Floor, window, door, eaves and ridge are at the same height in all four.",
              "- Do not move, resize, turn, add or leave out a block, door, window or post. Leaves, straw and flowers stay inside the outline.",
              "- BACK is seen from behind, so left and right are swapped against FRONT. In RIGHT the front of the object is on the left, in LEFT it is on the right. TOP is seen from straight above with the front at the bottom.",
              "- Pink blocks are flowering plants. A view without a pink block has no plants at all.",
              "- One object: the same colours, wear, flowers and materials in every view, at the place where they really are.",
              "", "Look: " + s["look"],
              "Even soft daylight without direction. No cast shadow, no ground, no people, no writing, no numbers, no arrows, no frames. Pure white between the views."]
    (out / "prompt.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


def ppm(path):
    f = open(path, "rb")
    assert f.readline().strip() == b"P6"
    w, h = map(int, f.readline().split())
    f.readline()
    return np.frombuffer(f.read(), np.uint8).reshape(h, w, 3)


def check(out, picture):
    want = json.loads((Path(out) / "layout.json").read_text())
    a = ppm(picture)
    fx, fy = a.shape[1] / want["size"][0], a.shape[0] / want["size"][1]
    full = a.astype(int).min(2) < 232
    print(f"picture {a.shape[1]} x {a.shape[0]}, {fx:.3f} and {fy:.3f} of the guide")
    worst = 0
    for v in VIEWS:
        x0, y0, x1, y1 = want["boxes"][v]
        m = GAP // 2
        part = full[max(0, int((y0 - m) * fy)):int((y1 + m) * fy), max(0, int((x0 - m) * fx)):int((x1 + m) * fx)]
        cols, rows = np.where(part.mean(0) > 0.01)[0], np.where(part.mean(1) > 0.01)[0]
        off = [cols[0] / fx - m, rows[0] / fy - m, cols[-1] / fx - m - (x1 - x0) + 1, rows[-1] / fy - m - (y1 - y0) + 1]
        cm = [o / want["scale"] * 100 for o in off]
        worst = max(worst, *map(abs, cm))
        print(f"{v:6} off by cm: left {cm[0]:+.0f}, top {cm[1]:+.0f}, right {cm[2]:+.0f}, bottom {cm[3]:+.0f}")
    print(f"worst {worst:.0f} cm")


if __name__ == "__main__":
    {"make": make, "check": check}[sys.argv[1]](*sys.argv[2:])
