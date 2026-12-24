"""Steps, blows, menu sounds and other short sounds. Several takes of each, so nothing repeats exactly."""
import numpy as np

from kit import RATE, TAU, band, edge, noise, put, ring, rng, room, save, shape, slow, soft, time


def fall(n, seconds, rise=0.002):
    t = np.arange(n) / RATE
    return np.minimum(t / rise, 1.0) * np.exp(-6.9 * t / seconds)


def grains(r, seconds, count, low, high, size, spread):
    """Many tiny contacts: sand, leaves, gravel, broken wood."""
    n = int(seconds * RATE)
    out = np.zeros(n)
    for _ in range(count):
        k = int(r.uniform(0.4, 1.6) * size * RATE)
        at = int(min(r.exponential(spread), seconds * 0.8) * RATE)
        k = min(k, n - at)
        if k < 40:
            continue
        g = noise(r, max(k, 256), low, high)[:k] * np.hanning(k)
        out[at:at + k] += g * r.uniform(0.2, 1.0) ** 2
    return out


def step(kind, take):
    r = rng("step%s%d" % (kind, take))
    n = int(0.30 * RATE)
    heel = ring([r.uniform(78, 96), r.uniform(150, 185)], [0.09, 0.05], [1.0, 0.4], 0.30, r)
    toe = int(r.uniform(0.055, 0.075) * RATE)
    out = np.zeros(n)
    if kind == "hard":
        tap = noise(r, n, 500, 2600) * fall(n, 0.035) + 0.5 * ring([r.uniform(900, 1200), r.uniform(1900, 2300)], [0.03, 0.02], [1, 0.5], 0.30, r)
        out = 0.55 * heel + 0.55 * tap
        out[toe:] += 0.28 * (noise(r, n, 700, 3000) * fall(n, 0.04))[:n - toe]
    elif kind == "grass":
        out = 0.5 * heel + 0.5 * grains(r, 0.30, 34, 1400, 5200, 0.012, 0.05)
    elif kind == "soil":
        out = 0.7 * heel + 0.35 * noise(r, n, 160, 900) * fall(n, 0.07) + 0.40 * grains(r, 0.30, 16, 900, 3800, 0.007, 0.045)
    elif kind == "sand":
        push = np.hanning(int(0.17 * RATE))
        out[:len(push)] = 0.5 * noise(r, len(push), 500, 3000) * push
        out += 0.35 * heel + 0.2 * grains(r, 0.30, 24, 1500, 5000, 0.009, 0.07)
    else:
        out = 0.45 * heel + 0.4 * noise(r, n, 350, 2400) * fall(n, 0.06)
        for _ in range(7):
            f = r.uniform(500, 1500)
            d = r.uniform(0.02, 0.05)
            drop = ring([1.0], [d], [r.uniform(0.15, 0.5)], d * 1.4, r, lambda t, f=f, d=d: f * (1 + 0.7 * t / d))
            put(out, edge(drop, 0.002, 0.006), r.uniform(0.02, 0.16))
    return out


def whoosh(r, seconds, low, high, peak=0.45):
    """Air moved by an arm, a wing or a body. Rises, passes and is gone."""
    n = int(seconds * RATE)
    u = np.arange(n) / n
    bell = np.where(u < peak, np.sin(u / peak * np.pi / 2) ** 2, np.cos((u - peak) / (1 - peak) * np.pi / 2) ** 2)
    a = noise(r, n, low, high * 0.5, 1.5)
    b = noise(r, n, low * 2, high, 1.5)
    return bell * (a + 0.6 * b * bell ** 2)


def thump(r, start, end, seconds, bend=0.03):
    return ring([1.0], [seconds], [1.0], seconds * 1.3, None, lambda t: end + (start - end) * np.exp(-t / bend))


def mix(seconds, *parts):
    out = np.zeros(int(seconds * RATE))
    for x, gain, at in parts:
        i = int(at * RATE)
        k = min(len(x), len(out) - i)
        out[i:i + k] += gain * x[:k]
    return out


def punch(r, heavy):
    n = int(0.3 * RATE)
    body = thump(r, 210 if heavy else 240, 52 if heavy else 72, 0.26 if heavy else 0.17)
    skin = noise(r, n, 500, 3200) * fall(n, 0.03, 0.0008)
    cloth = noise(r, n, 200, 900) * fall(n, 0.09)
    return soft(mix(0.42, (body, 1.0, 0.002), (skin, 0.42, 0), (cloth, 0.25, 0.004)), 1.5)


def metal(r, base, count, seconds, bright=1.0):
    ratio = np.cumprod(r.uniform(1.18, 1.62, count)) * base
    return ring(ratio, seconds * r.uniform(0.4, 1.0, count) * (base / ratio) ** 0.35, bright ** np.arange(count) * r.uniform(0.4, 1.0, count), seconds, r)


def crash(r):
    n = int(0.9 * RATE)
    bang = thump(r, 170, 46, 0.32)
    crumple = noise(r, n, 250, 2600) * fall(n, 0.22, 0.001)
    bits = grains(r, 0.9, 30, 2200, 7000, 0.010, 0.17)
    return soft(mix(0.9, (bang, 1.0, 0), (crumple, 0.42, 0), (metal(r, 310, 7, 0.55, 0.85), 0.13, 0.004), (bits, 0.22, 0.03)), 1.6)


def bell(f, seconds, r):
    """Temple bell: a low hum, the note and slow beating pairs."""
    parts = [(0.5, 1.0, .5), (0.502, .95, .3), (1, .8, 1), (1.004, .7, .5), (1.19, .55, .55), (1.5, .4, .3), (2.0, .42, .5), (2.01, .4, .25), (2.52, .25, .25), (3.02, .2, .2), (4.1, .13, .14), (5.4, .08, .08)]
    p = np.array(parts)
    strike = noise(r, int(0.02 * RATE), 1500, 6000) * np.hanning(int(0.02 * RATE))
    return mix(seconds, (ring(p[:, 0] * f, p[:, 1] * seconds, p[:, 2], seconds, r), 0.4, 0), (strike, 0.12, 0))


def note(f, seconds, bright=0.5):
    """Soft santoor-like note for menu and reward sounds."""
    k = np.arange(1, 8)
    return ring(f * k * (1 + 0.0004 * k ** 2), seconds / k ** 0.8, bright ** (k - 1), seconds)


def echo(x, seconds=0.5, wet=0.25, name="small"):
    """One short sound with a little room behind it, mono."""
    n = len(x) + int(seconds * RATE)
    line = np.zeros(n)
    line[:len(x)] = x
    return line + wet * room(line, seconds, 4500, name)[0]


def main():
    for kind in ("hard", "grass", "soil", "sand", "wet"):
        for i in range(4):
            save("step/%s_%d" % (kind, i), step(kind, i), -25)
    for i in range(3):
        r = rng("swing%d" % i)
        save("act/swing_%d" % i, whoosh(r, r.uniform(0.17, 0.22), 350, 3600), -25)
        r = rng("punch%d" % i)
        save("act/punch_%d" % i, punch(r, False), -16)
        r = rng("block%d" % i)
        n = int(0.2 * RATE)
        save("act/block_%d" % i, soft(mix(0.24, (thump(r, 330, 130, 0.09, 0.015), 1, 0), (noise(r, n, 600, 2200) * fall(n, 0.035, 0.0008), 0.5, 0)), 1.3), -18)
        r = rng("land%d" % i)
        n = int(0.25 * RATE)
        save("act/land_%d" % i, mix(0.34, (thump(r, 125, 55, 0.16), 1, 0), (noise(r, n, 200, 1500) * fall(n, 0.09), 0.3, 0), (step("soil", 7 + i), 0.5, 0.02)), -20)
        r = rng("wing%d" % i)
        save("act/wing_%d" % i, mix(0.36, (whoosh(r, 0.3, 140, 1500, 0.35), 1, 0), (grains(r, 0.3, 14, 1500, 4200, 0.012, 0.08), 0.25, 0.03)), -23)
        save("act/crash_%d" % i, crash(rng("crash%d" % i)), -15)
    for i in range(2):
        r = rng("heavy%d" % i)
        save("act/heavy_%d" % i, punch(r, True), -14)
        r = rng("jump%d" % i)
        save("act/jump_%d" % i, mix(0.26, (whoosh(r, 0.22, 260, 2200, 0.3), 1, 0), (step("soil", 11 + i), 0.5, 0)), -25)
        r = rng("grab%d" % i)
        n = int(0.16 * RATE)
        save("act/grab_%d" % i, mix(0.2, (thump(r, 210, 110, 0.07), 0.8, 0), (noise(r, n, 500, 2600) * fall(n, 0.06), 0.4, 0)), -24)
        r = rng("crate%d" % i)
        wood = ring(r.uniform(240, 900, 6), r.uniform(0.05, 0.13, 6), r.uniform(.4, 1, 6), 0.3, r)
        save("act/crate_%d" % i, soft(mix(0.6, (wood, 0.4, 0), (thump(r, 150, 70, 0.14), 0.7, 0), (grains(r, 0.55, 26, 700, 4200, 0.011, 0.11), 0.5, 0.01)), 1.3), -18)
        r = rng("splash%d" % i)
        n = int(0.9 * RATE)
        water = noise(r, n, 300, 3800, 1.5) * fall(n, 0.42, 0.02)
        for _ in range(26):
            f, d = r.uniform(350, 1300), r.uniform(0.03, 0.08)
            put(water, edge(ring([1.0], [d], [r.uniform(0.2, 0.9)], d * 1.4, r, lambda t, f=f, d=d: f * (1 + 0.6 * t / d)), 0.003, 0.008), 0.05 + r.uniform(0, 0.55) ** 1.4)
        save("act/splash_%d" % i, mix(1.0, (water, 0.6, 0), (thump(r, 140, 60, 0.15), 0.6, 0)), -19)
    r = rng("power")
    save("act/power", soft(mix(0.9, (whoosh(r, 0.5, 90, 900, 0.3), 0.7, 0), (thump(r, 150, 38, 0.6, 0.08), 1, 0.05)), 1.4), -17)
    r = rng("wrench")
    save("act/wrench", echo(mix(0.4, (metal(r, 900, 5, 0.22, 0.75), 0.6, 0), (metal(r, 760, 5, 0.25, 0.7), 0.5, 0.13), (thump(r, 260, 140, 0.05), 0.3, 0)), 0.3, 0.2), -22)
    r = rng("door")
    n = int(0.2 * RATE)
    save("act/door", mix(0.4, (thump(r, 150, 72, 0.13), 1, 0.015), (noise(r, n, 250, 1700) * fall(n, 0.07), 0.45, 0.012), (metal(r, 1100, 4, 0.06, 0.7), 0.16, 0)), -20)

    # Menu and reward sounds share one key, D, with the music.
    d = 293.66
    save("ui/tap", mix(0.09, (note(d * 4, 0.07, 0.25), 0.7, 0), (thump(None, 420, 240, 0.03), 0.4, 0)), -29)
    save("ui/open", echo(mix(0.3, (note(d * 2, 0.22, 0.3), 0.6, 0), (note(d * 3, 0.24, 0.3), 0.6, 0.06)), 0.3, 0.2), -27)
    save("ui/close", echo(mix(0.3, (note(d * 3, 0.2, 0.3), 0.6, 0), (note(d * 2, 0.24, 0.3), 0.6, 0.06)), 0.3, 0.2), -27)
    save("ui/point", echo(mix(0.7, (note(d * 2.25, 0.5), 0.6, 0), (note(d * 3, 0.6), 0.7, 0.08)), 0.6, 0.3), -21)
    save("ui/stunt", echo(mix(1.0, *[(note(d * k, 0.8), 0.55, 0.075 * i) for i, k in enumerate((1.5, 2, 2.5, 3))]), 0.8, 0.35), -20)

    r = rng("temple")
    save("place/temple_bell", echo(bell(392.0, 3.6, r), 1.4, 0.35, "court"), -21)
    r = rng("cycle")
    ding = lambda at: (ring([2350, 2368, 4870, 7100], [0.5, 0.45, 0.2, 0.1], [1, .8, .3, .1], 0.6, r), 0.4, at)
    save("place/cycle_bell", echo(mix(0.8, ding(0), ding(0.09), ding(0.24)), 0.4, 0.15), -25)
    t = time(3.4)
    swell = np.minimum(t / 0.35, 1) * np.clip((3.4 - t) / 0.7, 0, 1)
    horn = sum(np.sin(TAU * f * k * t + 0.2 * k) * 0.62 ** k for f in (98.0, 123.5) for k in range(1, 9))
    save("place/ship_horn", echo(soft(horn * 0.35, 1.2) * swell, 2.2, 0.6, "harbour"), -20)
    for i in range(3):
        r = rng("thunder%d" % i)
        n = int(5.0 * RATE)
        u = np.arange(n) / RATE
        roll = np.zeros(n)
        for _ in range(9):
            at = r.uniform(0, 1.8) ** 1.3
            roll += r.uniform(0.3, 1) * np.where(u > at, np.minimum((u - at) / 0.06, 1) * np.exp(-np.maximum(u - at, 0) * r.uniform(1.4, 3.2)), 0)
        low = noise(r, n, 28, 170, 2.0) * roll
        crack = noise(r, n, 200, 2400, 1.5) * np.exp(-u * 7.0) * np.minimum(u / 0.01, 1) * (0.5 if i else 0.9)
        save("place/thunder_%d" % i, soft((low + 0.35 * crack) * 0.35 * np.clip((5.0 - u) / 1.6, 0, 1), 1.2), -18, kbps=64)


if __name__ == "__main__":
    main()
