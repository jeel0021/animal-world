#!/usr/bin/env python3
"""Generate lightweight, original mono procedural SFX/ambience as compact 16 kHz WAV."""
import math
import os
import random
import struct
import wave

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SR = 16000


def write_wav(rel_path: str, samples: list[float]) -> None:
    out_path = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    peak = max((abs(s) for s in samples), default=1.0)
    scale = 0.85 / peak if peak > 0.85 else 1.0
    pcm = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s * scale))
        pcm += struct.pack("<h", int(v * 32767.0))
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm)
    print(f"  {rel_path}: {os.path.getsize(out_path)/1024:.1f} KiB ({len(samples)/SR:.2f}s)")


def lowpass(data: list[float], alpha: float) -> list[float]:
    y = 0.0
    out = []
    for x in data:
        y += alpha * (x - y)
        out.append(y)
    return out


def env_loop_fade(data: list[float], fade_n: int = 800) -> list[float]:
    n = len(data)
    out = list(data)
    for i in range(min(fade_n, n // 2)):
        t = i / fade_n
        out[i] = out[i] * t + out[n - fade_n + i] * (1.0 - t)
    return out[: max(1, n - fade_n)]


def make_engine(freq_hz: float, thump: float, sputter: float, dur: float = 1.6) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(int(freq_hz * 100))
    out = []
    for i in range(n):
        t = i / SR
        mod = 1.0 + 0.08 * math.sin(2.0 * math.pi * (freq_hz * 0.25) * t)
        ph = 2.0 * math.pi * freq_hz * t * mod
        wave_s = (
            0.55 * math.sin(ph)
            + 0.30 * math.sin(2.0 * ph + 0.4)
            + 0.15 * math.sin(3.0 * ph)
            + thump * math.tanh(2.5 * math.sin(ph * 0.5))
        )
        noise = (rng.random() * 2.0 - 1.0) * sputter * (0.5 + 0.5 * max(0.0, math.sin(ph)))
        out.append(0.45 * (wave_s + noise))
    return env_loop_fade(lowpass(out, 0.35), 900)


def make_horn(f1: float, f2: float, dur: float = 0.38) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        env = min(1.0, t / 0.02) * min(1.0, (dur - t) / 0.05)
        s = (
            0.5 * math.sin(2.0 * math.pi * f1 * t)
            + 0.25 * math.sin(2.0 * math.pi * f1 * 2.0 * t)
            + 0.45 * math.sin(2.0 * math.pi * f2 * t)
            + 0.18 * math.sin(2.0 * math.pi * f2 * 3.0 * t)
        )
        out.append(0.6 * env * math.tanh(1.6 * s))
    return out


def make_rocket(dur: float = 1.4) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(42)
    raw = [rng.random() * 2.0 - 1.0 for _ in range(n)]
    low = lowpass(raw, 0.08)
    mid = lowpass(raw, 0.35)
    out = []
    for i in range(n):
        t = i / SR
        rumble = 0.35 * math.sin(2.0 * math.pi * 62.0 * t) + 0.2 * math.sin(2.0 * math.pi * 95.0 * t)
        out.append(0.55 * low[i] + 0.35 * mid[i] + 0.3 * rumble)
    return env_loop_fade(out, 1200)


def make_skid(dur: float = 0.7) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(99)
    raw = [rng.random() * 2.0 - 1.0 for _ in range(n)]
    lp = lowpass(raw, 0.28)
    out = []
    for i in range(n):
        t = i / SR
        screech = 0.25 * math.sin(2.0 * math.pi * (880.0 + 40.0 * math.sin(11.0 * t)) * t)
        out.append(0.5 * (lp[i] * 0.8 + screech))
    return env_loop_fade(out, 600)


def make_thud(dur: float = 0.35, start_hz: float = 130.0, noise_amt: float = 0.45) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(7)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        f = start_hz * math.exp(-t * 9.0) + 28.0
        ph += 2.0 * math.pi * f / SR
        env = math.exp(-t * 11.0)
        out.append(env * (0.7 * math.sin(ph) + noise_amt * (rng.random() * 2.0 - 1.0)))
    return lowpass(out, 0.4)


def make_sunny(dur: float = 4.0) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(101)
    breeze = lowpass([rng.random() * 2.0 - 1.0 for _ in range(n)], 0.03)
    out = [b * 0.35 for b in breeze]
    for start in (0.4, 1.35, 2.25, 3.1):
        base = rng.uniform(2100.0, 3400.0)
        length = int(SR * 0.14)
        s0 = int(start * SR)
        for j in range(length):
            idx = s0 + j
            if idx >= n:
                break
            u = j / length
            f = base * (1.0 + 0.28 * math.sin(u * math.pi * 2.0))
            env = math.sin(u * math.pi)
            out[idx] += 0.18 * env * math.sin(2.0 * math.pi * f * (j / SR))
    return env_loop_fade(out, 1500)


def make_rain(dur: float = 3.2) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(202)
    raw = [rng.random() * 2.0 - 1.0 for _ in range(n)]
    low = lowpass(raw, 0.09)
    hi = lowpass(raw, 0.52)
    out = []
    for i in range(n):
        drop = 0.0
        if rng.random() < 0.0025:
            drop = rng.uniform(-0.35, 0.35)
        out.append(0.38 * low[i] + 0.22 * (hi[i] - low[i]) + drop * 0.3)
    return env_loop_fade(out, 1600)


def make_thunder(dur: float = 2.4) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(303)
    raw = [rng.random() * 2.0 - 1.0 for _ in range(n)]
    rumble = lowpass(raw, 0.04)
    crack = lowpass(raw, 0.32)
    out = []
    for i in range(n):
        t = i / SR
        e_crack = math.exp(-t * 9.0)
        e_rumb = min(1.0, t / 0.12) * math.exp(-t * 1.45) * (0.7 + 0.3 * math.sin(t * 7.0))
        out.append(0.9 * e_rumb * rumble[i] * 2.5 + 0.5 * e_crack * crack[i])
    return out


def make_crickets(dur: float = 3.2) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        gate = 1.0 if ((t * 2.3) % 1.0) < 0.55 else 0.0
        pulse = 0.5 + 0.5 * math.sin(2.0 * math.pi * 24.0 * t)
        s = math.sin(2.0 * math.pi * 4150.0 * t) + 0.4 * math.sin(2.0 * math.pi * 4420.0 * t)
        out.append(0.14 * gate * pulse * s)
    return env_loop_fade(out, 1000)


def make_step(wet: bool) -> list[float]:
    n = int(SR * (0.14 if wet else 0.11))
    rng = random.Random(55 if wet else 54)
    raw = [rng.random() * 2.0 - 1.0 for _ in range(n)]
    lp = lowpass(raw, 0.48 if wet else 0.18)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * (22.0 if wet else 34.0))
        out.append(env * (0.7 * lp[i] + 0.25 * math.sin(2.0 * math.pi * (95.0 if not wet else 180.0) * t)))
    return out


def make_chirp(f0: float, f1: float, dur: float, amp: float = 0.45) -> list[float]:
    n = int(SR * dur)
    out = []
    ph = 0.0
    for i in range(n):
        u = i / max(1, n - 1)
        f = f0 + (f1 - f0) * u
        ph += 2.0 * math.pi * f / SR
        env = math.sin(u * math.pi) ** 0.7
        out.append(amp * env * math.sin(ph))
    return out


def make_ding(dur: float = 0.55) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 5.2)
        s = (
            0.6 * math.sin(2.0 * math.pi * 660.0 * t)
            + 0.45 * math.sin(2.0 * math.pi * 990.0 * t)
            + 0.35 * math.sin(2.0 * math.pi * 1320.0 * t)
        )
        out.append(0.45 * env * s)
    return out


def make_roar(dur: float = 0.95) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(88)
    raw = [rng.random() * 2.0 - 1.0 for _ in range(n)]
    growl = lowpass(raw, 0.14)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / SR
        u = t / dur
        env = min(1.0, u / 0.12) * math.exp(-max(0.0, u - 0.25) * 3.1)
        f = 135.0 - 52.0 * u + 8.0 * math.sin(t * 28.0)
        ph += 2.0 * math.pi * f / SR
        out.append(env * (0.55 * math.tanh(2.2 * math.sin(ph)) + 0.65 * growl[i]))
    return out


def make_swing(dur: float = 0.2) -> list[float]:
    n = int(SR * dur)
    rng = random.Random(91)
    air = lowpass([rng.random() * 2.0 - 1.0 for _ in range(n)], 0.32)
    return [0.8 * math.sin(math.pi * i / n) ** 2 * air[i] for i in range(n)]


def main() -> None:
    print("Generating original procedural audio...")
    write_wav("assets/audio_vehicles/bike_engine.wav", make_engine(58.0, 0.35, 0.18, 1.4))
    write_wav("assets/audio_vehicles/auto_engine.wav", make_engine(39.0, 0.50, 0.28, 1.4))
    write_wav("assets/audio_vehicles/bike_horn.wav", make_horn(490.0, 610.0, 0.28))
    write_wav("assets/audio_vehicles/auto_horn.wav", make_horn(370.0, 465.0, 0.42))
    write_wav("assets/audio_vehicles/rocket_loop.wav", make_rocket(1.2))
    write_wav("assets/audio_vehicles/skid.wav", make_skid(0.6))
    write_wav("assets/audio_vehicles/crash.wav", make_thud(0.42, 140.0, 0.65))

    write_wav("assets/audio_ambience/sunny_ambience.wav", make_sunny(3.0))
    write_wav("assets/audio_ambience/monsoon_rain.wav", make_rain(2.4))
    write_wav("assets/audio_ambience/thunder.wav", make_thunder(2.2))
    write_wav("assets/audio_ambience/night_crickets.wav", make_crickets(2.4))

    write_wav("assets/audio_ui_sfx/footstep_dry.wav", make_step(False))
    write_wav("assets/audio_ui_sfx/footstep_wet.wav", make_step(True))
    write_wav("assets/audio_ui_sfx/jump.wav", make_chirp(220.0, 480.0, 0.18))
    write_wav("assets/audio_ui_sfx/land.wav", make_thud(0.18, 120.0, 0.25))
    write_wav("assets/audio_ui_sfx/ui_tap.wav", make_chirp(620.0, 880.0, 0.06, 0.35))
    write_wav("assets/audio_ui_sfx/wrench_clank.wav", make_chirp(920.0, 620.0, 0.16, 0.5))
    write_wav("assets/audio_ui_sfx/stunt_ding.wav", make_ding())
    write_wav("assets/audio_ui_sfx/crate_break.wav", make_thud(0.28, 200.0, 0.85))
    write_wav("assets/audio_ui_sfx/swing.wav", make_swing())
    write_wav("assets/audio_ui_sfx/punch.wav", make_thud(0.18, 165.0, 0.8))
    write_wav("assets/audio_ui_sfx/block.wav", make_thud(0.12, 260.0, 0.35))
    write_wav("assets/audio_ui_sfx/roar.wav", make_roar())


if __name__ == "__main__":
    main()
