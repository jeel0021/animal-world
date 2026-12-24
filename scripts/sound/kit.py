"""Shared sound tools. Every sound in the game is original and is calculated here, so there is no recorded hiss and no licence.

Loops are made on a circle: filters, echoes and late notes wrap from the end to the start, so the join cannot be heard.
"""
import os
import wave
import zlib

import numpy as np

RATE = 44100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "assets", "sound")
TAU = 2.0 * np.pi
LEAD = 4410  # 0.1 s of extra sound before and after a packed loop
BLEND = 256  # when the engine jumps back it lets this many samples of the old end fade out over the new start


def rng(name):
    """The same name always gives the same sound."""
    return np.random.default_rng(zlib.crc32(name.encode()))


def time(seconds):
    return np.arange(int(round(seconds * RATE))) / RATE


def db(x):
    return 10.0 ** (x / 20.0)


def shape(x, curve):
    """Filter on a circle. curve(f) gives the gain at every frequency."""
    f = np.fft.rfftfreq(x.shape[-1], 1.0 / RATE)
    return np.fft.irfft(np.fft.rfft(x) * curve(f), x.shape[-1])


def band(low, high, steep=2.0):
    """Soft band: full between low and high, falling smoothly outside."""
    def curve(f):
        f = np.maximum(f, 1e-3)
        a = 1.0 / np.sqrt(1.0 + (low / f) ** (2 * steep)) if low else 1.0
        b = 1.0 / np.sqrt(1.0 + (f / high) ** (2 * steep)) if high else 1.0
        return a * b
    return curve


def noise(r, n, low, high, steep=2.0):
    x = shape(r.standard_normal(n), band(low, high, steep))
    return x / (np.std(x) + 1e-12)


def slow(r, n, points, low=0.0, high=1.0):
    """A smooth random line that ends where it starts."""
    v = r.uniform(low, high, points)
    k = np.arange(n) * points / n
    i = k.astype(int)
    u = k - i
    u = u * u * (3 - 2 * u)
    return v[i % points] * (1 - u) + v[(i + 1) % points] * u


def soft(x, drive=1.0):
    return np.tanh(x * drive) / np.tanh(drive)


def ring(freqs, falls, amps, seconds, r=None, bend=None):
    """Struck body: every mode falls away on its own. falls: seconds until 60 dB lower."""
    t = time(seconds)
    phase = t if bend is None else np.cumsum(bend(t)) / RATE
    out = np.zeros(len(t))
    for f, d, a in zip(freqs, falls, amps):
        if f < RATE * 0.45:
            out += a * np.sin(TAU * f * phase + (r.uniform(0, 0.6) if r else 0.0)) * np.exp(-6.9 * t / d)
    return out


def edge(x, start=0.0015, end=0.02):
    """No click at either end of a single sound."""
    x = x.copy()
    a, b = max(1, int(start * RATE)), max(1, int(end * RATE))
    x[..., :a] *= np.linspace(0, 1, a)
    x[..., -b:] *= 0.5 + 0.5 * np.cos(np.linspace(0, np.pi, b))
    return x


def put(line, x, at, gain=1.0):
    """Add x to a circular line. at: seconds."""
    n = line.shape[-1]
    i = int(round(at * RATE)) % n
    while x.shape[-1]:
        k = min(n - i, x.shape[-1])
        line[..., i:i + k] += gain * x[..., :k]
        x = x[..., k:]
        i = 0


def pan(x, side):
    """side: -1 left, 1 right, always equally loud."""
    a = (side + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)]) * 1.2


def room(x, seconds, bright=5000.0, name="room", gap=0.012):
    """Clean echo of a room on a circle, stereo. Works on a line at least as long as the echo, or folds the rest round."""
    n = x.shape[-1]
    r = rng(name)
    m = int((seconds * 1.1 + gap) * RATE)
    t = np.arange(m) / RATE
    out = []
    for side in range(2):
        tail = np.zeros(m)
        for low, high, fall in ((120, 500, 1.0), (500, 1800, 0.85), (1800, bright, 0.55)):
            tail += noise(r, m, low, high, 3.0) * np.exp(-6.9 * t / (seconds * fall))
        tail *= np.clip((t - gap) / 0.015, 0, 1)
        tail /= np.sqrt(np.sum(tail ** 2))
        folded = np.zeros(n)
        put(folded, tail, 0.0)
        source = x[side] if x.ndim == 2 else x
        out.append(np.fft.irfft(np.fft.rfft(source) * np.fft.rfft(folded), n))
    return np.stack(out)


def _weigh(f):
    """How loud the ear finds each frequency, close to the K curve used for broadcast."""
    f = np.maximum(f, 1.0)
    return (f ** 2 / (f ** 2 + 60.0 ** 2)) * (1.0 + 0.58 * f ** 2 / (f ** 2 + 1700.0 ** 2))


def loudness(x):
    """Loudness in dB of the parts that can be heard, in pieces of 0.4 s, or of the whole of a short sound."""
    x = np.atleast_2d(x)
    pad = np.pad(x, ((0, 0), (0, 2048)))
    y = np.sum(np.stack([shape(c, _weigh) for c in pad]) ** 2, 0)
    k = int(0.4 * RATE)
    if len(y) < 2 * k:
        k = min(len(y), int(0.1 * RATE))
    parts = np.array([y[i:i + k].mean() for i in range(0, len(y) - k + 1, k // 2)])
    heard = parts[parts > parts.max() * 0.01]
    return 10 * np.log10(heard.mean() + 1e-12) - 0.7


def limit(x, top):
    """Turns down only around peaks, smoothly, on a circle. Never cuts a wave flat."""
    x = np.atleast_2d(x)
    need = np.minimum(1.0, top / np.maximum(np.abs(x).max(0), 1e-9))
    if need.min() >= 1.0:
        return x
    k = int(0.004 * RATE)
    held = np.concatenate([need[-k:], need, need[:k]])
    held = np.lib.stride_tricks.sliding_window_view(held, 2 * k + 1).min(-1)
    w = np.hanning(2 * k + 1)
    w = w / w.sum()
    n = len(held)
    curve = np.fft.rfft(held) * np.fft.rfft(np.roll(np.pad(w, (0, n - len(w))), -k))
    return x * np.minimum(np.fft.irfft(curve, n), 1.0)


def finish(x, level, top=0.84):
    """Bring to a loudness without going over the top."""
    x = np.atleast_2d(x)
    x = x - x.mean(-1, keepdims=True)
    for _ in range(3):
        x = limit(x * db(level - loudness(x)), top)
    return x


def turn(x):
    """Start a loop at its calmest moment, so packing cannot leave a mark at the join."""
    k = int(0.003 * RATE)
    busy = np.abs(np.diff(x, axis=-1, append=x[..., :1])).sum(0) + 0.05 * np.abs(x).sum(0)
    busy = np.convolve(np.concatenate([busy[-k:], busy, busy[:k]]), np.ones(2 * k + 1), "valid")
    return np.roll(x, -int(np.argmin(busy)), -1)


def clean(x):
    """Nothing above what these sounds need: that part is only heard as hiss."""
    return shape(x, lambda f: 1.0 / np.sqrt(1.0 + (f / 5200.0) ** 14))


def lengthen(x):
    """Packing spoils the first and last moments of a file, so a loop is written longer on both sides.
    Its first samples fade in just as the engine fades the old end out, and together they are the exact sound."""
    head = x.copy()
    head[:, :BLEND] *= np.arange(BLEND) / BLEND
    before = x[:, -LEAD:] * (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, LEAD)))  # never heard, only lets the packing settle
    return np.concatenate([before, head, x[:, :LEAD]], 1)


def shorten(y):
    """What the player hears of such a file."""
    x = y[:, LEAD:-LEAD].copy()
    x[:, :BLEND] += y[:, -LEAD:][:, :BLEND] * (1 - np.arange(BLEND) / BLEND)
    return x


def save(name, x, level, loop=False, kbps=0):
    """kbps 0: a short sound as WAV, packed by Godot. Otherwise long OGG, which needs Blender to write it."""
    x = np.atleast_2d(x)
    if not loop:
        x = edge(x, end=min(0.08, x.shape[1] / RATE * 0.25))
    elif name.startswith("music/"):
        x = np.roll(x, int(0.03 * RATE), -1)  # the join lies just before the first beat
    else:
        x = turn(clean(x))
    x = finish(x, level)
    path = os.path.join(OUT, name + (".ogg" if kbps else ".wav"))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if kbps:
        import aud
        y = lengthen(x) if loop else x
        sound = aud.Sound.buffer(np.ascontiguousarray(y.T.astype(np.float32)), RATE)
        sound.write(path, RATE, y.shape[0], aud.FORMAT_FLOAT32, aud.CONTAINER_OGG, aud.CODEC_VORBIS, kbps * 1000)
    else:
        r = rng(name + "dither")
        fine = x * 32767.0 + (r.random(x.shape) - r.random(x.shape)) * 0.5
        with wave.open(path, "wb") as f:
            f.setnchannels(x.shape[0])
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes(np.clip(np.round(fine), -32767, 32767).astype("<i2").T.tobytes())
    print("%-28s %6.2f s %5.0f KB" % (name, x.shape[1] / RATE, os.path.getsize(path) / 1024), flush=True)
