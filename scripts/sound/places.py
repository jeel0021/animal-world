"""The sound of each kind of place: long stereo loops with nothing that is noticed twice. Quiet parts are really quiet."""
import numpy as np

from kit import RATE, TAU, band, edge, noise, pan, put, ring, rng, room, save, shape, slow, soft, time
from effects import bell, grains, metal

LONG = 24.0


def empty(seconds=LONG):
    return np.zeros((2, int(seconds * RATE)))


def wide(r, n, low, high, steep=1.6):
    """The same air at both ears, but not identical."""
    mid, side = noise(r, n, low, high, steep), noise(r, n, low, high, steep)
    return np.stack([mid + 0.6 * side, mid - 0.6 * side]) / 1.17


def whistle(r, path, seconds, second=0.12):
    """One bird note. path: pitches the note passes through."""
    t = time(seconds)
    f = np.interp(t / seconds, np.linspace(0, 1, len(path)), path)
    p = TAU * np.cumsum(f) / RATE
    return np.sin(np.pi * t / seconds) ** 0.8 * (np.sin(p) + second * np.sin(2 * p)) * r.uniform(0.7, 1.0)


def song(r, kind):
    """A short call: a list of (time, sound)."""
    if kind == "rising":  # two soft notes that climb, each time a little higher
        f = r.uniform(720, 820)
        return [(i * 0.62, np.concatenate([whistle(r, (f * u, f * u * 1.02), 0.13), whistle(r, (f * u * 1.05, f * u * 1.42, f * u * 1.36), 0.26)])) for i in range(r.integers(3, 6)) for u in [1 + 0.035 * i]]
    if kind == "chatter":
        f = r.uniform(2300, 3000)
        return [(i * r.uniform(0.11, 0.16), whistle(r, f * r.uniform(0.82, 1.22, 3), r.uniform(0.06, 0.11))) for i in range(r.integers(4, 9))]
    if kind == "chirp":
        f = r.uniform(3100, 3900)
        return [(i * r.uniform(0.2, 0.34), whistle(r, (f, f * 1.18, f * 0.86), 0.055)) for i in range(r.integers(2, 6))]
    f = r.uniform(1500, 2000)  # one long falling note and an answer
    return [(0, whistle(r, (f * 1.3, f * 1.25, f), 0.34)), (0.46, whistle(r, (f * 1.05, f * 1.2), 0.16)), (0.68, whistle(r, (f * 1.2, f * 0.95), 0.2))]


def birds(r, line, count, kinds, gain):
    seconds = line.shape[1] / RATE
    far = np.zeros_like(line)
    for i in range(count):
        at = (i + r.uniform(0.1, 0.9)) * seconds / count
        side, near = r.uniform(-0.9, 0.9), r.uniform(0.25, 1.0)
        for start, x in song(r, kinds[r.integers(len(kinds))]):
            put(line, pan(x, side), at + start, gain * near)
            put(far, pan(x, side), at + start, gain * (0.5 + 0.5 * near))
    return 0.45 * room(far, 1.5, 4200, "wood", 0.03)


def leaves(r, n, gain):
    move = slow(r, n, 9, 0.15, 1.0) ** 1.5
    return gain * wide(r, n, 260, 2400, 1.3) * move + gain * 0.5 * wide(r, n, 90, 300) * slow(r, n, 7, 0.4, 1)


def insects(r, n, tones, gain, pulses):
    """Crickets sing in short trains with clear rests, each at its own side."""
    out = np.zeros((2, n))
    seconds = n / RATE
    for f in tones:
        side = r.uniform(-0.8, 0.8)
        rate = r.uniform(15, 21)
        at = r.uniform(0, 1)
        while at < seconds - 1:
            k = int(r.integers(*pulses))
            for i in range(k):
                x = whistle(r, (f, f * 1.01, f * 0.995), 0.034, 0.05) * np.sin(np.pi * (i + 0.7) / (k + 0.4)) ** 0.5
                put(out, pan(x, side), at + i / rate, gain)
            at += k / rate + r.uniform(0.35, 1.5)
    return out


def drops(r, count, seconds, low, high, short=(0.015, 0.05)):
    """Water: small bubbles that close and rise in pitch."""
    out = empty(seconds)
    for _ in range(count):
        f, d = np.exp(r.uniform(np.log(low), np.log(high))), r.uniform(*short)
        x = ring([1.0], [d], [r.uniform(0.15, 1.0) ** 2], d * 1.4, None, lambda t: f * (1 + r.uniform(0.2, 0.8) * t / d))
        put(out, pan(edge(x, 0.002, 0.005), r.uniform(-0.9, 0.9)), r.uniform(0, seconds))
    return out


def jungle(r, n):
    out = leaves(r, n, 0.035)
    out += birds(r, out, 11, ("rising", "fall", "chatter", "fall"), 0.20)
    return out + insects(r, n, (4300,), 0.012, (6, 14))


def city(r, n):
    """Traffic two streets away: slow swells, a bell of a bicycle, a horn far off. Nothing close, the game adds that."""
    out = 0.05 * wide(r, n, 60, 420) * slow(r, n, 11, 0.55, 1)
    for i in range(9):  # vehicles that pass far away
        k = int(r.uniform(3, 5.5) * RATE)
        u = np.linspace(0, 1, k)
        x = noise(r, k, 90, 800, 1.5) * np.sin(np.pi * u) ** 3
        side = r.choice([-1, 1]) * np.cos(np.pi * u)
        put(out, np.stack([x * np.sqrt((1 - side * 0.8) / 2), x * np.sqrt((1 + side * 0.8) / 2)]), (i + r.uniform(0, 0.8)) * LONG / 9, 0.075)
    far = np.zeros_like(out)
    for i in range(5):
        f = r.choice([330.0, 370.0, 392.0, 440.0])
        t = time(r.uniform(0.14, 0.4))
        x = edge(sum(np.sin(TAU * f * m * k * t) * 0.6 ** k for m in (1, 1.26) for k in range(1, 6)), 0.02, 0.06)
        put(far, pan(x, r.uniform(-0.8, 0.8)), r.uniform(0, LONG), 0.05)
    out += room(far, 1.8, 2600, "street", 0.05)
    out += birds(r, out, 5, ("chirp", "chirp", "chatter"), 0.035)
    return out


def old_city(r, n):
    """Pots, a brass bell, a bicycle, a loom and a small hammer behind the walls of narrow lanes."""
    out = 0.018 * wide(r, n, 90, 700) * slow(r, n, 9, 0.5, 1)
    far = np.zeros_like(out)
    for i in range(16):
        at, side = r.uniform(0, LONG), r.uniform(-0.9, 0.9)
        x = metal(r, r.uniform(1100, 2100), 4, r.uniform(0.12, 0.35), 0.6)
        for k in range(r.integers(1, 4)):
            put(far, pan(x, side), at + k * r.uniform(0.16, 0.3), 0.035 * r.uniform(0.4, 1))
    for i in range(3):  # a coppersmith works for a while, then rests
        at, side = (i + r.uniform(0.1, 0.4)) * LONG / 3, r.uniform(-0.8, 0.8)
        x = metal(r, 640, 5, 0.22, 0.55)
        for k in range(r.integers(5, 9)):
            put(far, pan(x, side), at + k * 0.42 + r.normal(0, 0.012), 0.05 * (1 if k % 2 else 0.7))
    put(far, pan(bell(523.3, 2.6, r), -0.5), 5.2, 0.12)
    put(far, pan(bell(440.0, 3.0, r), 0.6), 16.4, 0.10)
    out += far * 0.35 + room(far, 1.3, 3800, "lane", 0.02)
    return out + birds(r, out, 7, ("chirp", "chatter"), 0.045)


def sea(r, n):
    out = 0.05 * wide(r, n, 50, 260) * slow(r, n, 8, 0.6, 1)
    for i in range(5):  # a wave builds, breaks and runs out over sand
        k = int(r.uniform(6.5, 8.5) * RATE)
        u = np.linspace(0, 1, k)
        rise = np.interp(u, (0, 0.34, 0.42, 0.62, 1), (0, 0.55, 1, 0.36, 0)) ** 1.6
        body, foam = wide(r, k, 90, 700), wide(r, k, 700, 3800)
        thin = np.interp(u, (0, 0.36, 0.5, 1), (0, 0.15, 1, 0.0)) ** 1.5
        x = 0.16 * body * rise + 0.055 * foam * thin
        lean = r.uniform(-0.35, 0.35)
        put(out, x * np.array([[1 - lean], [1 + lean]]), i * LONG / 5 + r.uniform(-0.5, 0.5))
    return out


def stream(r, n):
    return 0.030 * wide(r, n, 180, 1100) * slow(r, n, 17, 0.7, 1) + 0.16 * drops(r, 1500, n / RATE, 380, 1900)


def field(r, n):
    """Open farmland: wind in tall crops, a water pump far away, a few larks and grasshoppers."""
    out = leaves(r, n, 0.03)
    beat = np.zeros(n)
    count = int(LONG * 3.5)
    tuk = ring([96, 190, 410], [0.09, 0.05, 0.03], [1, .5, .2], 0.12, r)
    for i in range(count):
        put(beat, tuk, i / 3.5 + r.normal(0, 0.004), 0.030 * (1 + 0.15 * r.normal()))
    out += room(beat, 0.7, 1500, "pump", 0.04) + 0.3 * pan(beat, 0.6)
    out += insects(r, n, (4700,), 0.009, (5, 9))
    return out + birds(r, out, 7, ("chatter", "fall", "chirp"), 0.09)


def factory(r, n):
    """Transformers and fans in tune with the music, far hammers, steam."""
    t = np.arange(n) / RATE
    hum = sum(g * np.sin(TAU * round(f * LONG) / LONG * t + k) for k, (f, g) in enumerate(((49, 1), (98, .8), (147, .35), (196, .3), (294, .12), (392, .06))))
    out = np.stack([hum, np.roll(hum, 210)]) * 0.030 * slow(r, n, 6, 0.75, 1) + 0.030 * wide(r, n, 80, 520) * slow(r, n, 13, 0.7, 1)
    far = np.zeros_like(out)
    for i in range(12):
        x = 0.7 * metal(r, r.uniform(190, 420), 6, 0.7, 0.7)
        x[:int(0.2 * RATE)] += ring([70], [0.18], [1.0], 0.2)[:int(0.2 * RATE)]
        put(far, pan(x, r.uniform(-0.9, 0.9)), i * 2.0 + r.choice([0, 0, 0.5]), 0.05 * r.uniform(0.4, 1))
    out += 0.25 * far + room(far, 2.0, 2600, "hall", 0.05)
    for at in (6.3, 17.7):
        k = int(1.7 * RATE)
        u = np.linspace(0, 1, k)
        put(out, pan(noise(r, k, 900, 4200, 1.5) * np.minimum(u / 0.06, 1) * (1 - u) ** 2, r.uniform(-0.8, 0.8)), at, 0.035)
    return out


def night(r, n):
    out = 0.012 * wide(r, n, 100, 520) * slow(r, n, 7, 0.4, 1)
    song = insects(r, n, (3650, 4150, 4560, 4900), 0.035, (3, 9))
    out += song + 0.35 * room(song, 1.0, 5200, "dark", 0.03)
    return out


def rain(r, n):
    """Steady rain made of drops, not of plain hiss."""
    out = 0.05 * wide(r, n, 350, 3600, 1.0) * slow(r, n, 9, 0.8, 1) + 0.03 * wide(r, n, 90, 350)
    for low, high, count, gain in ((700, 2200, 5200, 0.055), (260, 700, 700, 0.10)):
        out += gain * drops(r, count, n / RATE, low, high, (0.006, 0.022))
    return out


def main():
    levels = dict(jungle=-29, city=-29, old_city=-30, sea=-26, stream=-28, field=-31, factory=-28, night=-31, rain=-25)
    for name, level in levels.items():
        save("place/" + name, globals()[name](rng(name), int(LONG * RATE)), level, loop=True, kbps=60)


if __name__ == "__main__":
    main()
