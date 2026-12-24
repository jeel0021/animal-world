"""The music of the game, written for it: seven places and moods, a chase, a fight and three short endings.

Melodies are written in sargam. S R G M P D N are the notes, small letters the low forms (M is the high fourth, m the plain one).
' is an octave up, , an octave down. - holds the note, . is a rest, / slides in from the note before. | only helps reading.
"""
import functools

import numpy as np

from kit import RATE, TAU, band, edge, noise, pan, put, ring, rng, room, save, shape, soft, time

NOTES = dict(S=0, r=1, R=2, g=3, G=4, m=5, M=6, P=7, d=8, D=9, n=10, N=11)
SA = 146.83  # D


def pitch(note, base=SA):
    return base * 2 ** ((NOTES[note[0]] + 12 * note.count("'") - 12 * note.count(",")) / 12)


def read(text):
    """Text to [start, length, note, slides], counted in units."""
    out, at = [], 0
    for word in text.replace("|", " ").split():
        if word == "-":
            out[-1][1] += 1
        elif word != ".":
            out.append([at, 1, word.lstrip("/"), word[0] == "/"])
        at += 1
    return out, at


# ---------- instruments

@functools.lru_cache(None)
def sitar(f, seconds, bright=1.0, start=0.0):
    """Every string partial flares up one after the other, as over the wide bridge."""
    t = time(seconds)
    bend = 1 if not start else 1 + (start / f - 1) * np.exp(-t / 0.035) * (1 - np.clip(t / 0.2, 0, 1))
    phase = np.cumsum(f * bend * np.ones(len(t))) / RATE
    out = np.zeros(len(t))
    for k in range(1, int(min(26, 9000 / f)) + 1):
        flare = 0.3 + 1.6 * np.exp(-((k - (15 * np.exp(-t * 2.4) + 2)) / 3.4) ** 2)
        out += k ** -0.85 * np.exp(-t * (1.1 + 0.16 * k) * (f / 220) ** 0.4) * flare * bright ** (k * 0.12) * np.sin(TAU * k * phase * (1 + 0.00005 * k * k) + k * k * 0.4)
    return edge(out / 2.6, 0.0015, 0.06)


@functools.lru_cache(None)
def tanpura(f, seconds=4.6):
    t = time(seconds)
    out = np.zeros(len(t))
    for k in range(1, int(min(30, 5200 / f)) + 1):
        flare = 0.12 + np.exp(-((k - (16 * np.exp(-t * 0.9) + 3)) / 3.2) ** 2)
        out += k ** -0.6 * np.exp(-t * (0.55 + 0.03 * k)) * flare * np.sin(TAU * f * k * t + k * 1.7)
    return edge(out * np.minimum(t / 0.03, 1) / 2.4, 0.004, 0.5)


@functools.lru_cache(None)
def santoor(f, seconds=1.6):
    k = np.arange(1, 9)
    stiff = f * k * (1 + 0.0005 * k * k)
    x = sum(ring(stiff * tune, seconds * 1.1 / k ** 0.7, 0.55 ** (k - 1), seconds) for tune in (0.9993, 1.0008))
    tap = noise(rng("santoor"), int(0.012 * RATE), 1500, 5000) * np.hanning(int(0.012 * RATE))
    x[:len(tap)] += 0.16 * tap
    return edge(x / 2.2, 0.001, 0.2)


@functools.lru_cache(None)
def bass(f, seconds, bite=0.0):
    t = time(seconds)
    x = np.sin(TAU * f * t) + 0.42 * np.sin(TAU * 2 * f * t) * np.exp(-t * 3) + (0.2 + bite) * np.sin(TAU * 3 * f * t) * np.exp(-t * (6 - 3 * bite)) + bite * 0.5 * np.sin(TAU * 5 * f * t) * np.exp(-t * 6)
    return edge(soft(x * 0.7, 1.4) * np.exp(-t * 0.9), 0.006, 0.05)


@functools.lru_cache(None)
def reeds(f, seconds):
    """Soft harmonium for long chords."""
    t = time(seconds)
    x = sum(np.sin(TAU * f * tune * k * t + k * j) * k ** -1.5 * np.exp(-(f * k / 2300) ** 2) for j, tune in enumerate((0.9985, 1.0, 1.0016)) for k in range(1, 11))
    return x / 4 * np.minimum(t / 0.4, 1) * np.clip((seconds - t) / 0.5, 0, 1) * (1 + 0.05 * np.sin(TAU * 4.6 * t))


def flute(notes, unit, name, air=0.018):
    """Bansuri. A breath carries the notes until the next rest, and the pitch glides between them."""
    r = rng("flute" + name)
    out, i = [], 0
    while i < len(notes):
        j = i
        while j + 1 < len(notes) and notes[j][0] + notes[j][1] == notes[j + 1][0]:
            j += 1
        first = notes[i][0]
        seconds = (notes[j][0] + notes[j][1] - first) * unit
        t = time(seconds + 0.16)
        line = np.zeros(len(t))
        wave_ = np.zeros(len(t))
        dip = np.ones(len(t))
        before = None
        for start, length, name_, slides in notes[i:j + 1]:
            a = int((start - first) * unit * RATE)
            goal = 12 * np.log2(pitch(name_, SA * 2))
            u = t[:len(t) - a]
            if before is None:
                line[a:] = goal - 0.9 * np.exp(-u / 0.03)
            else:
                line[a:] = goal + (before - goal) * np.exp(-(u / (0.10 if slides else 0.028)) ** 1.5)
                dip[a:] *= 1 - (0.10 if slides else 0.32) * np.exp(-((u - 0.012) / 0.022) ** 2)
            held = length * unit
            if held > 0.42:
                wave_[a:] = np.clip((u - 0.26) / 0.35, 0, 1) * (u < held) * 0.20 * np.sin(TAU * 5.1 * u)
            before = goal
        line += np.convolve(wave_, np.ones(441) / 441, "same")
        f = 2 ** (line / 12)
        p = TAU * np.cumsum(f) / RATE
        blow = np.minimum(t / 0.07, 1) ** 1.3 * np.clip((seconds + 0.12 - t) / 0.14, 0, 1) * dip
        blow *= 1 + 0.10 * np.sin(np.pi * np.clip(t / max(seconds, 0.1), 0, 1))
        x = blow * (np.sin(p) + 0.30 * blow * np.sin(2 * p + 0.5) + 0.13 * blow ** 2 * np.sin(3 * p) + 0.03 * np.sin(4 * p))
        x += air * blow * noise(r, len(t), 900, 3200)
        out.append((first * unit, edge(x * 0.6, 0.004, 0.02)))
        i = j + 1
    return out


@functools.lru_cache(None)
def drum(stroke, tune=SA * 2, take=0):
    """Tabla, dhol and small percussion. take: small differences between strokes."""
    r = rng("drum%s%d" % (stroke, take))
    k = 1 + 0.004 * r.normal()
    if stroke in ("na", "ta"):
        f = tune * k
        x = ring([f, 2 * f, 3 * f, 4 * f, 5 * f], [.18, .42, .34, .16, .09], [.25, .8, .7, .3, .15], 0.5, r)
        n = int(0.02 * RATE)
        x[:n] += 0.35 * noise(r, n, 1200, 4500) * np.hanning(n)
    elif stroke == "tin":
        f = tune * k
        x = 0.8 * ring([f, 2 * f, 3 * f], [.62, .3, .16], [1, .3, .12], 0.7, r)
    elif stroke in ("te", "re", "ti"):
        n = int(0.09 * RATE)
        x = 0.5 * noise(r, n, 420, 2300) * np.exp(-np.arange(n) / RATE * 75) + 0.4 * ring([tune * 1.35], [0.05], [1], 0.09)
    elif stroke == "ge":
        x = 1.15 * ring([1, 2.02], [.62, .2], [1, .22], 0.8, None, lambda t: 82 * k * (1 + 0.30 * np.exp(-t / 0.025) + 0.16 * np.exp(-((t - 0.17) / 0.09) ** 2)))
    elif stroke == "ke":
        n = int(0.08 * RATE)
        x = 0.55 * noise(r, n, 140, 900) * np.exp(-np.arange(n) / RATE * 70)
    elif stroke == "dha":
        return _join(drum("ge", tune, take), drum("na", tune, take))
    elif stroke == "dhin":
        return _join(drum("ge", tune, take), drum("tin", tune, take))
    elif stroke == "D":  # dhol, the bass side with the thick stick
        x = 1.25 * ring([1, 1.58, 2.3], [.42, .2, .12], [1, .42, .2], 0.6, r, lambda t: 68 * k * (1 + 0.75 * np.exp(-t / 0.02)))
        n = int(0.03 * RATE)
        x[:n] += 0.3 * noise(r, n, 300, 1800) * np.hanning(n)
        x = soft(x, 1.5)
    elif stroke == "T":  # dhol, the thin stick on the tight side
        n = int(0.2 * RATE)
        x = 0.7 * ring([345 * k, 560 * k, 830 * k, 1240 * k], [.13, .1, .07, .04], [1, .7, .5, .3], 0.2, r) + 0.28 * noise(r, n, 900, 4200) * np.exp(-np.arange(n) / RATE * 55)
    elif stroke == "k":  # soft modern kick
        x = 1.2 * ring([1], [.3], [1], 0.36, None, lambda t: 48 + 95 * np.exp(-t / 0.022))
    elif stroke == "c":  # hand clap
        x = np.zeros(int(0.26 * RATE))
        for at in (0, .011, .023):
            n = int(0.2 * RATE)
            put(x, noise(r, n, 800, 3400) * np.exp(-np.arange(n) / RATE * 48), at, 0.3)
    elif stroke == "h":  # shaker
        n = int(0.075 * RATE)
        x = 0.30 * noise(r, n, 3800, 8500, 2.5) * np.hanning(n) ** 1.3
    elif stroke == "j":  # ankle bells
        x = 0.16 * ring(r.uniform(3400, 7200, 9), r.uniform(.06, .2, 9), np.ones(9), 0.24, r)
    elif stroke == "m":  # manjira, two small brass cups
        x = 0.32 * ring([2093, 2101, 4310, 5630], [.9, .8, .4, .25], [1, .8, .35, .2], 1.0, r)
    elif stroke == "x":  # struck iron for the factory
        x = 0.5 * ring([412, 655, 1012, 1490, 2230], [.4, .3, .22, .14, .08], [1, .8, .6, .35, .2], 0.45, r)
    return edge(x, 0.0008, 0.02)


def _join(a, b):
    out = np.zeros(max(len(a), len(b)))
    out[:len(a)] += 0.9 * a
    out[:len(b)] += 0.8 * b
    return out


# ---------- a piece

class Piece:
    def __init__(self, name, bpm, bars, beats=4, sa=SA):
        self.name, self.beat, self.beats, self.sa = name, 60.0 / bpm, beats, sa
        self.n = int(round(bars * beats * self.beat * RATE))
        self.dry, self.wet = np.zeros((2, self.n)), np.zeros((2, self.n))
        self.r = rng(name)

    def add(self, x, at, gain, side=0.0, send=0.25):
        x = pan(x, side)
        put(self.dry, x, at, gain)
        put(self.wet, x, at, gain * send)

    def play(self, tool, text, bars, unit=0.5, gain=0.3, side=0.0, send=0.25, octave=1.0, hold=1.0, **more):
        """Plays the line at each bar of the list. unit: beats per word."""
        notes, _ = read(text)
        for bar in bars:
            for start, length, name, slides in notes:
                f = pitch(name, self.sa) * octave
                seconds = max(0.12, length * unit * self.beat * hold)
                late = self.r.normal(0, 0.005)
                strong = 1.0 if (start * unit) % self.beats == 0 else 0.88 if (start * unit) % 1 == 0 else 0.76
                x = tool(f) if tool in (santoor,) else tool(f, round(seconds, 4), **more)
                self.add(x, bar * self.beats * self.beat + start * unit * self.beat + late, gain * strong * self.r.uniform(0.92, 1.05), side, send)

    def sing(self, text, bars, unit=0.5, gain=0.22, side=0.1, send=0.5, octave=1.0):
        notes, _ = read(text)
        for start, x in flute(notes, unit * self.beat, self.name):
            for bar in bars:
                self.add(x, bar * self.beats * self.beat + start, gain, side, send)

    def hit(self, text, bars, unit=0.5, gain=0.3, side=0.0, send=0.12, swing=0.0):
        words = text.replace("|", " ").split()
        for bar in bars:
            for i, word in enumerate(words):
                if word in ".-":
                    continue
                at = (i + (swing if i % 2 else 0)) * unit
                strong = 1.0 if at % self.beats == 0 else 0.86 if at % 1 == 0 else 0.68
                self.add(drum(word, self.sa * 2, int(self.r.integers(4))), (bar * self.beats + at) * self.beat + self.r.normal(0, 0.003), gain * strong * self.r.uniform(0.88, 1.06), side, send)

    def drone(self, gain=0.10, every=1.0, notes=("P,", "S", "S", "S,")):
        count = int(round(self.n / RATE / self.beat / every))
        for i in range(count):
            self.add(tanpura(pitch(notes[i % len(notes)], self.sa)), i * every * self.beat, gain, (-0.4, 0.3, -0.2, 0.4)[i % 4], 0.35)

    def chords(self, rows, gain=0.10, length=1):
        """rows: one set of notes for each stretch of bars, repeated through the piece."""
        total = int(round(self.n / RATE / self.beat / self.beats))
        for bar in range(0, total, length):
            for k, name in enumerate(rows[(bar // length) % len(rows)].split()):
                self.add(reeds(pitch(name, self.sa), length * self.beats * self.beat + 0.45), bar * self.beats * self.beat, gain, (-0.5, 0.45, 0.0, 0.25)[k % 4], 0.4)

    def done(self, level=-19, seconds=1.8, bright=4800, kbps=80):
        x = self.dry + room(self.wet, seconds, bright, self.name)
        save("music/" + self.name, shape(x, band(32, 13000, 3.0)), level, loop=True, kbps=kbps)


def every(first, last, by=1):
    return range(first, last, by)


def jungle():
    """Calm morning, Bhupali: S R G P D."""
    p = Piece("jungle", 76, 20)
    p.drone(0.11)
    a = "G - R G | P - - - | D - P /G | R - - ."
    b = "P - D S' | - - D P | G P /D - | P - - ."
    c = "S' - - D | R' - S' - | D P G - | R - S -"
    p.sing(a, [2, 12], 1.0)
    p.sing(b, [6], 1.0)
    p.sing(c, [16], 1.0)
    p.play(santoor, "S G P D S' D P G", every(0, 20, 2), 0.5, 0.10, -0.45, 0.5, 2.0)
    p.play(santoor, "R P D S' R' S' D P", every(1, 20, 4), 0.5, 0.09, 0.45, 0.5, 2.0)
    p.play(santoor, "G P D S' G' - R' S'", every(3, 20, 4), 0.5, 0.09, 0.45, 0.5, 2.0)
    p.play(bass, "S, - - - - - P, -", every(4, 20), 0.5, 0.20, 0, 0.05)
    p.hit("dhin . na te dhin dhin na .", every(4, 20), 0.5, 0.16, 0.12, 0.25)
    p.hit("m . . .", every(4, 20, 2), 1.0, 0.07, -0.3, 0.4)
    p.done(-20, 2.4)


def city():
    """Bright and busy, Khamaj: both forms of N."""
    p = Piece("city", 104, 24)
    p.chords(["S G P", "m, D, S", "P, R N,", "S G n"], 0.055, 2)
    for row, bars in (("S, . S, S, . S, P, S,", (0, 1)), ("m, . m, m, . m, S m,", (2, 3)), ("P, . P, P, . P, R P,", (4, 5)), ("S, . S, S, . n, P, n,", (6, 7))):
        p.play(bass, row, [b + k for k in (0, 8, 16) for b in bars], 0.5, 0.26, 0, 0.03, hold=0.85)
    hook = "G m P . | P D n D | P - m G | m - - . | R G m . | P m G R | G - - - | . . P, S"
    p.play(sitar, hook, [4, 12], 0.5, 0.17, -0.25, 0.3, 2.0, 1.4)
    p.play(sitar, "S' - n D | P - D n | D - P m | G - - . | m P D P | m G R S | G - R - | S - - -", [16], 0.5, 0.17, -0.25, 0.3, 2.0, 1.4)
    p.sing("P - - D | S' - - - | n - D P | D - - . | m - P D | P - m G | R - G m | G - - .", [8, 16], 0.5, 0.14, 0.3)
    p.play(santoor, ". S' . P . S' . G'", every(0, 24, 2), 0.5, 0.075, 0.45, 0.4, 2.0)
    p.play(santoor, ". R' . P . N . R'", every(5, 24, 8), 0.5, 0.075, 0.45, 0.4, 2.0)
    p.hit("k . . k k . . .", every(0, 24), 0.5, 0.34)
    p.hit(". . c . . . c .", every(2, 24), 0.5, 0.20, 0.05, 0.25)
    p.hit("h h h h h h h h h h h h h h h h", every(0, 24), 0.25, 0.11, 0.35)
    p.hit("dha ge na ti na ke dhin na", every(4, 24), 0.5, 0.13, -0.15, 0.2)
    p.hit("te te ke te ge ge na na", [7, 15, 23], 0.5, 0.15, -0.15, 0.2)
    p.done(-19, 1.2)


def old_city():
    """Courtyards and lanes, Kafi in a rocking six."""
    p = Piece("old_city", 108, 28, beats=6)
    p.drone(0.09, 1.5)
    a = "S - R g - m | P - - m g R | g - m P - D | n - D P - - | S' - n D - P | m - P g - R | R g m R g S | R - - S - ."
    b = "P - D n - S' | R' - S' n - - | D - n S' n D | P - - - m g | m - P D - P | m - g R - g | m - g R - S | S - - - . ."
    p.play(sitar, a, [4, 20], 1.0, 0.20, -0.2, 0.35, 2.0, 1.7)
    p.play(sitar, b, [12], 1.0, 0.19, -0.2, 0.35, 2.0, 1.7)
    p.sing(b, [12, 20], 1.0, 0.13, 0.3)
    p.play(santoor, "S P g P S' P", every(0, 28, 4), 1.0, 0.08, 0.4, 0.5, 2.0)
    p.play(santoor, "m D S' D m D", every(2, 28, 4), 1.0, 0.08, 0.4, 0.5, 2.0)
    p.play(bass, "S, - - P, - .", every(0, 28, 2), 1.0, 0.22, 0, 0.04)
    p.play(bass, "m, - - S, - .", every(1, 28, 4), 1.0, 0.22, 0, 0.04)
    p.play(bass, "P, - - S, - .", every(3, 28, 4), 1.0, 0.22, 0, 0.04)
    p.hit("dha dhin na dha tin na", every(2, 28), 1.0, 0.20, 0.1, 0.22)
    p.hit(". . te . te te", every(5, 28, 2), 1.0, 0.10, 0.1, 0.2)
    p.hit("j . . j . j", every(4, 28), 1.0, 0.13, -0.35, 0.3)
    p.done(-20, 1.6)


def coast():
    """Warm and lazy, Pahadi: S R G P D with a light fourth."""
    p = Piece("coast", 88, 20)
    p.chords(["S G P", "D, S G", "m, D, S", "P, R P"], 0.06, 1)
    roots = ("S,", "D,", "m,", "P,")
    for i, root in enumerate(roots):
        p.play(bass, "%s . . %s . . %s ." % (root, root, root), every(i, 20, 4), 0.5, 0.25, 0, 0.04)
    p.play(santoor, "S . G . P G . S'", every(0, 20, 4), 0.5, 0.13, -0.3, 0.35, 2.0)
    p.play(santoor, "D, . S . G S . D", every(1, 20, 4), 0.5, 0.13, -0.3, 0.35, 2.0)
    p.play(santoor, "m, . D, . S m . D", every(2, 20, 4), 0.5, 0.13, -0.3, 0.35, 2.0)
    p.play(santoor, "P, . R . P R . N", every(3, 20, 4), 0.5, 0.13, -0.3, 0.35, 2.0)
    p.sing("G - P - D - S' - | D - - P G - . . | m - D - S' - D - | P - - - . . G R", [4, 16], 0.5, 0.18)
    p.sing("S' - - D P - G P | D - - - . . P D | S' - R' - S' - D P | P - - G R - - .", [8], 0.5, 0.18)
    p.play(sitar, "G - R S D, - S R | G - - - . . P, D, | S - G m G - R S | R - - - - - . .", [12], 0.5, 0.17, -0.1, 0.4, 2.0, 1.6)
    p.hit("k . . . k . . .", every(2, 20), 0.5, 0.26)
    p.hit("h . h h h . h h", every(0, 20), 0.5, 0.15, 0.35, 0.12, 0.12)
    p.hit("na . te na . te ge ge", every(4, 20), 0.5, 0.13, -0.2, 0.25, 0.12)
    p.done(-20, 1.8)


def factory():
    """Heavy and patient, Bhairav: flat r and d."""
    p = Piece("factory", 92, 20)
    p.drone(0.07, 2.0, ("S,", "S", "P,", "S,"))
    p.play(bass, "S, . S, . . S, r, S,", every(0, 20), 0.5, 0.27, 0, 0.04, bite=0.35, hold=0.8)
    p.hit("k . . . k . k .", every(0, 20), 0.5, 0.32)
    p.hit(". . x . . . x .", every(2, 20), 0.5, 0.12, 0.3, 0.45)
    p.hit(". x . . . . . x", every(5, 20, 2), 0.5, 0.06, -0.5, 0.6)
    p.hit("h . h h . h h .", every(4, 20), 0.5, 0.14, -0.3)
    p.hit("D . . T . T D .", every(8, 20), 0.5, 0.16, 0.05, 0.2)
    p.play(sitar, "S - - r | G - - - | m - G r | S - - .", [4, 12], 0.5, 0.17, -0.2, 0.4, 1.0, 1.7)
    p.play(sitar, "P - d P | m - G m | G - r - | S - - .", [6, 14], 0.5, 0.17, -0.2, 0.4, 1.0, 1.7)
    p.sing("P - - - d - P - | m - - G - - . . | m - P - m - G - | r - - S - - - .", [8, 16], 0.5, 0.13)
    p.done(-20, 2.2, 3800)


def night():
    """Late and wide, Malkauns: S g m d n."""
    p = Piece("night", 60, 16)
    p.drone(0.12, 1.0, ("m,", "S", "S", "S,"))
    p.sing("S - g - | m - - - | d - m /g | m - - . | n - d - | m - g m | g - - /S | S - - .", [2], 1.0, 0.18, 0.1, 0.7)
    p.sing("m - d n | S' - - - | n - S' d | n - d m | g m d - | m - g - | S - - - | - . . .", [9], 1.0, 0.16, 0.1, 0.7)
    p.play(santoor, "S . m . g . d .", every(0, 16, 2), 0.5, 0.085, -0.4, 0.7, 2.0)
    p.play(santoor, "S' . n . d . m .", every(1, 16, 2), 0.5, 0.075, 0.4, 0.7, 2.0)
    p.play(bass, "S, - - -", every(0, 16, 2), 1.0, 0.18, 0, 0.05)
    p.hit("dhin . . na . . tin .", every(4, 16), 0.5, 0.10, 0.1, 0.35)
    p.done(-21, 3.0, 4200)


def drive():
    """Open road, with a hook that can be hummed."""
    p = Piece("drive", 118, 28)
    p.chords(["S G P", "S G P", "m, D, S", "m, D, S", "D, S G", "D, S G", "P, R N,", "P, R N,"], 0.05, 1)
    for i, root in enumerate(("S,", "m,", "D,", "P,")):
        p.play(bass, ("%s " % root) * 7 + root[0], [b + k for b in range(0, 28, 8) for k in (2 * i, 2 * i + 1) if b + k < 28], 0.5, 0.25, 0, 0.02, hold=0.7, bite=0.2)
    hook = "S' - - P S' - R' - | G' - R' S' - - D P | D - - S' D - P m | P - - - - . P D"
    p.play(sitar, hook, [4, 12, 20], 0.5, 0.17, -0.2, 0.3, 1.0, 1.3)
    p.play(santoor, hook, [4, 12, 20], 0.5, 0.09, 0.35, 0.35, 2.0)
    p.play(sitar, "S' - - P S' - R' - | m' - G' R' - - S' D | S' - R' - S' - D P | S' - - - - - . .", [8, 16, 24], 0.5, 0.17, -0.2, 0.3, 1.0, 1.3)
    p.sing("G - - - P - - - | D - S' - D - P - | D - - - S' - R' - | S' - - - - - . .", [12, 16, 24], 0.5, 0.12, 0.3)
    p.hit("k . . . k . . .", every(0, 28), 0.5, 0.36)
    p.hit(". . c . . . c .", every(0, 28), 0.5, 0.22, 0.05, 0.22)
    p.hit("h h h h h h h h h h h h h h h h", every(0, 28), 0.25, 0.10, 0.35)
    p.hit("D . T T . T D T", every(4, 28), 0.5, 0.15, -0.1, 0.15)
    p.hit("T T T T D . D .", [11, 19, 27], 0.5, 0.17, -0.1, 0.15)
    p.done(-18, 1.1)


def chase():
    """The police are behind: fast dhol, Bhairavi, no rest for the bass."""
    p = Piece("chase", 144, 32)
    p.play(bass, "S, S, S, S, r, S, n, S,", every(0, 32), 0.5, 0.27, 0, 0.02, hold=0.7, bite=0.45)
    p.play(bass, "g, g, g, g, r, r, n, n,", every(7, 32, 8), 0.5, 0.12, 0, 0.02, 2.0, 0.7, bite=0.45)
    p.play(sitar, "S S r S g S r S | m g r S n, - S -", every(4, 32, 4), 0.5, 0.15, -0.3, 0.2, 2.0, 1.2)
    p.play(sitar, "P P d P n d P m | g m P m g r S -", [10, 14, 18, 26, 30], 0.5, 0.15, 0.3, 0.2, 2.0, 1.2)
    p.sing("S' - - - r' - S' - | n - - - d - P - | d - - - n - d P | m - g - r - S -", [16, 24], 0.5, 0.15, 0.1, 0.4)
    p.chords(["S g P", "S g P", "r m d", "S g P"], 0.05, 4)
    p.hit("D . T T D T . T", every(0, 32), 0.5, 0.25, -0.1, 0.12)
    p.hit("k . k . k . k .", every(4, 32), 0.5, 0.26)
    p.hit(". . c . . . c .", every(8, 32), 0.5, 0.20, 0.1, 0.18)
    p.hit("T T T T T T T T T T T T D D D D", every(7, 32, 8), 0.25, 0.16, 0.25, 0.15)
    p.hit("h h h h h h h h h h h h h h h h", every(0, 32), 0.25, 0.09, 0.4)
    p.done(-17, 1.0, 4200)


def fight():
    """Festival drums in a ring."""
    p = Piece("fight", 126, 20)
    p.play(bass, "S, . . S, . . S, n,", every(0, 20), 0.5, 0.28, 0, 0.03, bite=0.4, hold=0.8)
    p.hit("D . . D T . D .", every(0, 20), 0.5, 0.34, -0.15, 0.2)
    p.hit(". T T . T T . T", every(2, 20), 0.5, 0.17, 0.3, 0.2)
    p.hit("k . . . k . . .", every(0, 20), 0.5, 0.28)
    p.hit("T T T T T T T T T T T T T T T T", every(3, 20, 4), 0.25, 0.14, 0.35, 0.2)
    p.hit("m . . . m . . .", every(4, 20), 0.5, 0.05, -0.4, 0.3)
    p.play(sitar, "S - . S g - m - | g - S - n, - S -", every(4, 20, 4), 0.5, 0.18, -0.2, 0.25, 1.0, 1.4, bright=1.3)
    p.play(sitar, "m - . m P - d - | P - m - g - S -", every(6, 20, 4), 0.5, 0.18, 0.2, 0.25, 1.0, 1.4, bright=1.3)
    p.chords(["S P S'"], 0.045, 4)
    p.done(-17, 1.2)


def ending(name, bpm, beats, build, level):
    """A short piece that ends. Its echo is not folded round."""
    p = Piece(name, bpm, 1, beats)
    build(p)
    p.done_once = p.dry + room(p.wet, 1.6, 4800, name)
    save("music/" + name, p.done_once, level, kbps=80)


def endings():
    def start(p):
        p.play(santoor, "S P S' .", [0], 0.5, 0.2, -0.2, 0.4, 2.0)
        p.hit("dha . dhin .", [0], 0.5, 0.28, 0.1, 0.3)

    def won(p):
        p.play(sitar, "S G P S' - R' G' - - - - -", [0], 0.5, 0.2, -0.2, 0.35, 1.0, 1.8)
        p.play(santoor, "S G P S' - R' G' - S' - - -", [0], 0.5, 0.13, 0.3, 0.4, 2.0)
        p.play(bass, "S, - - S, - P, S, - - - - -", [0], 0.5, 0.26)
        p.hit("D . T D . T D . . . . .", [0], 0.5, 0.26, 0, 0.25)
        p.hit(". . . . . . m . . . . .", [0], 0.5, 0.12, 0.2, 0.4)

    def lost(p):
        p.sing("m - g - r - S - - - . .", [0], 0.5, 0.2, 0, 0.5)
        p.play(bass, "S, - - - - - S, - - - . .", [0], 0.5, 0.24)
        p.hit("ge . . . ge . . . . . . .", [0], 0.5, 0.25, 0, 0.3)

    ending("start", 110, 5, start, -20)
    ending("won", 116, 11, won, -18)
    ending("lost", 84, 9, lost, -20)


PIECES = dict(jungle=jungle, city=city, old_city=old_city, coast=coast, factory=factory, night=night, drive=drive, chase=chase, fight=fight, endings=endings)


def main(names=()):
    for name in names or PIECES:
        PIECES[name]()


if __name__ == "__main__":
    main()
