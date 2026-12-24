"""The sound check. Nothing with hiss, clicks, cut waves or a wrong level gets into the game.

Reads the finished files, OGG after unpacking, so it judges what the player hears.
"""
import glob
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import OUT, RATE, loudness, shape, shorten

LOOPS = ("vehicle/", "music/", "place/")
ONCE = ("vehicle/horn", "music/start", "music/won", "music/lost", "place/temple", "place/cycle", "place/ship", "place/thunder")
LEVEL = {"step": (-34, -20), "act": (-30, -12), "ui": (-34, -17), "vehicle": (-29, -14), "place": (-34, -16), "music": (-24, -15)}
SIZE = 8.0  # MB, all files


def read(path):
    info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels,sample_rate", "-of", "csv=p=0", path], capture_output=True, text=True).stdout.split(",")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, "<f4").reshape(-1, int(info[1])).T.astype(float), int(info[0])


def bad(name, x, rate):
    out = []
    loop = name.startswith(LOOPS) and not name.startswith(ONCE)
    if rate != RATE:
        out.append("rate %d" % rate)
    peak = np.abs(x).max()
    if peak > 0.97:
        out.append("peak %.2f" % peak)
    if abs(x.mean()) > 0.003:
        out.append("not centred")
    flat = np.abs(x) > peak * 0.999
    if (flat[:, 1:] & flat[:, :-1]).sum() > 12:
        out.append("cut waves")
    low, high = LEVEL[name.split("/")[0]]
    level = loudness(x)
    if not low <= level <= high:
        out.append("level %.1f" % level)
    k = int(0.01 * RATE)
    if loop:
        # The step over the join must be an ordinary step of this sound, also in its second difference
        join = np.concatenate([x[:, -400:], x[:, :400]], 1)
        for d in (1, 2):
            inside = np.abs(np.diff(x, d))
            near = np.abs(np.diff(join, d))[:, 398:402].max()
            if near > np.percentile(inside, 99.9) * 1.6 + 1e-4:
                out.append("click at the join")
                break
    else:
        first, last = np.abs(x[:, :8]).max(), np.sqrt((x[:, -k // 4:] ** 2).mean())
        if first > 0.12 or last > 0.006:
            out.append("starts or ends with a click")
    # Hiss: what is left above 7 kHz in the quietest moments, compared with the sound itself.
    # Sounds under half a second have no quiet moment, they are over before one comes.
    high_part = shape(x, lambda f: 1.0 / (1.0 + (7000.0 / np.maximum(f, 1)) ** 12))
    m = x.shape[1] // (5 * k) * 5 * k
    if x.shape[1] >= RATE // 2:
        quiet = np.percentile(np.sqrt((high_part[:, :m].reshape(x.shape[0], -1, 5 * k) ** 2).mean((0, 2))), 10)
        hiss = 20 * np.log10(quiet + 1e-9)
        if hiss > level - 34:
            out.append("hiss %.0f dB" % hiss)
    else:
        hiss = -99
    return out, level, peak, hiss


def main():
    paths = sorted(glob.glob(os.path.join(OUT, "*", "*.wav")) + glob.glob(os.path.join(OUT, "*", "*.ogg")))
    wrong, total = 0, 0
    for path in paths:
        name = os.path.relpath(path, OUT).rsplit(".", 1)[0]
        x, rate = read(path)
        if path.endswith("ogg") and not name.startswith(ONCE):
            x = shorten(x)
        faults, level, peak, hiss = bad(name, x, rate)
        # A WAV is packed to a fifth by Godot
        total += os.path.getsize(path) / (5 if path.endswith("wav") else 1)
        wrong += bool(faults)
        if faults or "-v" in sys.argv:
            print("%-24s %6.2f s  %6.1f dB  peak %.2f  hiss %4.0f  %s" % (name, x.shape[1] / rate, level, peak, hiss, ", ".join(faults) or "ok"))
    total /= 1048576
    print("%d sounds, %.1f MB in the game, %d with a fault" % (len(paths), total, wrong))
    if wrong or total > SIZE or not paths:
        sys.exit(1)
    print("SOUND OK")


if __name__ == "__main__":
    main()
