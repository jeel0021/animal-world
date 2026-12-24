"""Engines, horns, tyres and the siren.

An engine is fired like a real one: every stroke is its own small burst in the exhaust pipe. A slow and a fast loop
of each kind are mixed in the game by engine speed, so the pitch is never pushed far.
"""
import numpy as np

from kit import RATE, TAU, band, noise, rng, save, shape, slow, soft, time

# kind: turns per second of the slow and fast loop, firings within two turns, pipe tones, roughness, valve ticks
ENGINES = {
    "bike": ((17, 58), (0.0,), ((92, 1.0, 26), (188, .7, 40), (410, .42, 90), (930, .22, 200), (2100, .08, 500)), 0.14, 0.05),
    "auto": ((21, 60), (0.0, 0.5), ((150, .8, 45), (330, 1.0, 70), (760, .5, 140), (1500, .22, 300), (2700, .08, 600)), 0.20, 0.07),
    "car": ((15, 52), (0.0, .25, .5, .75), ((74, 1.0, 26), (150, .8, 40), (320, .42, 90), (640, .16, 180), (1300, .05, 400)), 0.07, 0.03),
    "diesel": ((10, 32), (0.0, 1 / 6, 1 / 3, .5, 2 / 3, 5 / 6), ((58, 1.0, 20), (118, .8, 34), (260, .5, 80), (700, .26, 200), (1700, .10, 420)), 0.12, 0.13),
}


def engine(kind, fast):
    turns, fires, tones, rough, ticks = ENGINES[kind]
    speed = turns[fast]
    r = rng("engine%s%d" % (kind, fast))
    pairs = max(12, round(1.8 * speed / 2))  # whole cycles only, so the loop closes
    n = int(round(pairs * 2 / speed * RATE))
    push = np.zeros(n)
    valve = np.zeros(n)
    of_cylinder = 1 + r.normal(0, rough * 0.8, len(fires))
    for c in range(pairs):
        for k, f in enumerate(fires):
            at = ((c + f + r.normal(0, 0.0015)) / pairs * n) % n
            i, u = int(at), at % 1
            size = of_cylinder[k] * (1 + r.normal(0, rough))
            push[i % n] += size * (1 - u)
            push[(i + 1) % n] += size * u
            valve[int(at + 0.5 * n / pairs / len(fires)) % n] += r.uniform(0.6, 1.0)
    f = np.fft.rfftfreq(n, 1 / RATE)
    # The pipe: a few broad tones, and high tones fade
    pipe = sum(g * (w / 2) / (1j * (f - c) + w / 2) * np.exp(1j * c * 0.01) for c, g, w in tones)
    burst = 1 / (1 + 1j * f / (900 if fast else 520))
    sound = np.fft.irfft(np.fft.rfft(push) * pipe * burst, n)
    sound /= np.std(sound)
    puff = np.fft.irfft(np.fft.rfft(push) / (1 + 1j * f / 45), n)
    puff = np.clip(puff / (np.abs(puff).max() + 1e-9), 0, 1)
    air = noise(r, n, 180, 1300 if fast else 850, 2.0) * (0.25 + puff)
    click = np.fft.irfft(np.fft.rfft(valve) * np.exp(-((f - 2600) / 700) ** 2), n)
    click /= np.std(click) + 1e-9
    out = soft(0.42 * sound, 1.3 if fast else 1.0) + 0.07 * air * (1.5 if fast else 1.0) + ticks * 0.5 * click
    return shape(out, band(34, 6500, 3.0))


def horn(notes, seconds, reed, attack=0.018):
    """Reeds and discs: a stack of tones with one strong region, like the metal trumpet in front of them."""
    t = time(seconds)
    out = np.zeros(len(t))
    for f in notes:
        for k in range(1, 24):
            if f * k < 9000:
                g = np.exp(-((f * k - reed) / (reed * 0.55)) ** 2) + 0.20 / k
                out += g * np.sin(TAU * f * k * t + 0.7 * k * k)
    out *= np.minimum(t / attack, 1) * np.clip((seconds - t) / 0.05, 0, 1)
    return shape(soft(out / np.std(out) * 0.4, 1.2), band(150, 7000, 2.0))


def main():
    for kind in ENGINES:
        for fast in (0, 1):
            save("vehicle/%s_%s" % (kind, ("slow", "fast")[fast]), engine(kind, fast), -19, loop=True)
    save("vehicle/horn_bike", horn((415, 523), 0.34, 2100), -19)
    save("vehicle/horn_auto", horn((370, 392), 0.42, 1500, 0.03), -19)
    save("vehicle/horn_car", horn((349, 440), 0.45, 1700), -19)
    # Trucks play a small tune, as on Indian highways
    tune = np.concatenate([horn((f, f * 1.25), 0.17, 1200, 0.012) for f in (233.1, 293.7, 349.2, 293.7, 349.2)])
    save("vehicle/horn_truck", tune, -19)

    n = int(4.0 * RATE)
    r = rng("tyre")
    save("vehicle/road", noise(r, n, 90, 650, 1.6) * slow(r, n, 24, 0.85, 1.0) + 0.12 * noise(r, n, 900, 2600), -26, loop=True)
    r = rng("skid")
    n = int(2.4 * RATE)
    t = np.arange(n) / RATE
    wob = TAU * np.cumsum(860 + 55 * (slow(r, n, 30) - 0.5)) / RATE
    wob *= np.round(wob[-1] / TAU) * TAU / wob[-1]
    squeal = sum(g * np.sin(k * wob) for k, g in ((1, 1), (2, .45), (3, .16)))
    save("vehicle/skid", 0.45 * squeal * slow(r, n, 40, 0.5, 1) + 0.5 * noise(r, n, 500, 2400) * slow(r, n, 60, 0.7, 1), -22, loop=True)
    r = rng("rocket")
    n = int(3.0 * RATE)
    save("vehicle/rocket", soft(0.5 * noise(r, n, 45, 300) * slow(r, n, 50, 0.7, 1) + 0.3 * noise(r, n, 300, 1900) + 0.08 * noise(r, n, 1900, 5000), 1.2), -18, loop=True)
    r = rng("wind")
    n = int(6.0 * RATE)
    save("vehicle/wind", noise(r, n, 110, 700, 1.6) * slow(r, n, 13, 0.55, 1) + 0.25 * noise(r, n, 700, 1900) * slow(r, n, 17, 0.2, 1), -24, loop=True)
    # Siren: rises and falls once in four seconds
    n = int(4.0 * RATE)
    f = 620 + 330 * (0.5 - 0.5 * np.cos(TAU * np.arange(n) / n))
    p = TAU * np.cumsum(f) / RATE
    p *= np.round(p[-1] / TAU) * TAU / p[-1]
    save("vehicle/siren", soft(sum(g * np.sin(k * p + 0.3 * k) for k, g in ((1, 1), (2, .5), (3, .34), (4, .14), (5, .08))) * 0.5, 1.2), -20, loop=True)


if __name__ == "__main__":
    main()
