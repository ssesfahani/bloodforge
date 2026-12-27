#!/usr/bin/env python3
"""Generate a beat-synced dark-forge synth soundtrack for the 26.0s seamless-zoom BloodForge teaser."""
import math
import random
import struct
import wave
from pathlib import Path

SR = 48000
DURATION = 26.0
N = int(SR * DURATION)

# Scene timing (60 fps):
# f0 (0.0s): Logo splash
# f180 (3.0s): Side-by-side cold start
# f500 (8.333s): Slow dramatic camera zoom begins (2.83s push-in!)
# f695 (11.583s): DEMOLISH / SHATTER impact!
# f930 (15.5s): Metrics slide landing
# f1290 (21.5s): Final logo outro
BEAT_HITS = [
    (0.0, 0.44, 1.3),      # Logo splash
    (3.0, 0.30, 0.8),      # Side-by-side cut
    (15.5, 0.34, 0.9),     # Metrics slide landing
    (21.5, 0.48, 1.6),     # Final logo outro
]

SNAP_HITS = [
    (197 / 60.0, 0.85),    # BloodForge instant boot!
    (960 / 60.0, 0.65),    # Metric 1: File Size
    (1020 / 60.0, 0.65),   # Metric 2: Memory
    (1080 / 60.0, 0.65),   # Metric 3: Cold Start
    (1140 / 60.0, 0.70),   # Metric 4: Network / Local
]

ZOOM_START_T = 500 / 60.0   # 8.333s
SHATTER_T = 695 / 60.0      # 11.583s


def main() -> None:
    out_path = Path(__file__).resolve().parent / "soundtrack.wav"
    left = [0.0] * N
    right = [0.0] * N
    rng = random.Random(2026)

    # 1. Deep dark forge drone pad
    for i in range(N):
        t = i / SR
        env = min(1.0, t / 0.8) * min(1.0, max(0.0, (DURATION - t) / 1.5))
        build = 0.78 + 0.22 * min(1.0, t / 21.5)
        pulse = 0.84 + 0.16 * math.sin(2 * math.pi * 2.0 * t - math.pi / 2)

        sub = 0.23 * math.sin(2 * math.pi * 36.71 * t)
        fifth = 0.11 * math.sin(2 * math.pi * 55.0 * t + 0.3 * math.sin(2 * math.pi * 0.25 * t))
        octv = 0.075 * math.sin(2 * math.pi * 73.42 * t + 0.4 * math.sin(2 * math.pi * 0.33 * t))
        minor_l = 0.04 * math.sin(2 * math.pi * 110.0 * t)
        minor_r = 0.04 * math.sin(2 * math.pi * 110.4 * t)

        shimmer = 0.0
        if t >= 21.4:
            st = t - 21.4
            s_env = min(1.0, st / 0.35) * math.exp(-st * 0.45)
            shimmer = 0.065 * s_env * (
                math.sin(2 * math.pi * 293.66 * t) + 0.5 * math.sin(2 * math.pi * 440.0 * t)
            )

        base = (sub + fifth + octv) * env * build * pulse
        left[i] += base + minor_l * env * build + shimmer
        right[i] += base + minor_r * env * build + shimmer

    # 2. Forge sub-drops & anvil hits
    for hit_t, amp, dur in BEAT_HITS:
        start = int(hit_t * SR)
        length = min(N - start, int(dur * SR))
        for j in range(length):
            dt = j / SR
            phase = 2 * math.pi * (42.0 * dt + (95.0 / 18.0) * (1.0 - math.exp(-dt * 18.0)))
            sub_hit = math.sin(phase) * math.exp(-dt * (2.6 if dur > 1.2 else 4.2))
            ring_env = math.exp(-dt * (6.5 if dur > 1.2 else 11.0))
            ring_l = (
                0.13 * math.sin(2 * math.pi * 587.3 * dt)
                + 0.08 * math.sin(2 * math.pi * 932.3 * dt)
            ) * ring_env
            ring_r = (
                0.13 * math.sin(2 * math.pi * 590.2 * dt)
                + 0.08 * math.sin(2 * math.pi * 928.5 * dt)
            ) * ring_env
            left[start + j] += amp * (sub_hit + ring_l)
            right[start + j] += amp * (sub_hit + ring_r)

    # 3. Long, dramatic Shepard-like tension riser throughout the slow zoom (8.33s -> 11.58s)
    r1_start = int(ZOOM_START_T * SR)
    r1_len = int((SHATTER_T - ZOOM_START_T) * SR)
    phase = 0.0
    for j in range(r1_len):
        if r1_start + j >= N:
            break
        u = j / max(1, r1_len)
        freq = 72.0 * (2.0 ** (2.6 * u))
        phase += 2 * math.pi * freq / SR
        env = (u ** 1.65) * (1.0 - max(0.0, (u - 0.97) / 0.03))
        sig = 0.20 * env * (math.sin(phase) + 0.45 * math.sin(2 * phase) + 0.2 * math.sin(3 * phase))
        # Subtle stereo widening as zoom nears impact
        left[r1_start + j] += sig * (0.9 + 0.1 * u)
        right[r1_start + j] += sig * (1.0 - 0.1 * u)

    # 4. MASSIVE DEMOLITION / SHATTER IMPACT at 11.583s (f695)
    sh_start = int(SHATTER_T * SR)
    sh_len = min(N - sh_start, int(1.9 * SR))
    lp_l = 0.0
    lp_r = 0.0
    for j in range(sh_len):
        dt = j / SR
        phase = 2 * math.pi * (34.0 * dt + (120.0 / 14.0) * (1.0 - math.exp(-dt * 14.0)))
        boom = 0.56 * math.sin(phase) * math.exp(-dt * 2.4)
        n_l = rng.uniform(-1.0, 1.0)
        n_r = rng.uniform(-1.0, 1.0)
        lp_l = 0.72 * lp_l + 0.28 * n_l
        lp_r = 0.72 * lp_r + 0.28 * n_r
        crackle_env = math.exp(-dt * 4.6)
        tinkle = (
            0.14 * math.sin(2 * math.pi * 2410.0 * dt) * math.exp(-dt * 7.0)
            + 0.11 * math.sin(2 * math.pi * 3870.0 * dt) * math.exp(-dt * 9.5)
            + 0.08 * math.sin(2 * math.pi * 5120.0 * dt) * math.exp(-dt * 11.0)
        )
        left[sh_start + j] += boom + 0.36 * (n_l - 0.4 * lp_l) * crackle_env + tinkle
        right[sh_start + j] += boom + 0.36 * (n_r - 0.4 * lp_r) * crackle_env + tinkle * 0.9

    # 5. Crisp UI/metric snaps
    for hit_t, amp in SNAP_HITS:
        start = int(hit_t * SR)
        length = min(N - start, int(0.18 * SR))
        for j in range(length):
            dt = j / SR
            env = math.exp(-dt * 36.0)
            click = (
                0.55 * math.sin(2 * math.pi * (240.0 + 620.0 * math.exp(-dt * 55.0)) * dt)
                + 0.35 * math.sin(2 * math.pi * 1380.0 * dt)
            ) * env * amp * 0.38
            left[start + j] += click
            right[start + j] += click

    # 6. Pre-outro riser (20.0s -> 21.5s)
    r2_start = int(20.0 * SR)
    r2_len = int(1.5 * SR)
    phase = 0.0
    for j in range(r2_len):
        if r2_start + j >= N:
            break
        u = j / max(1, r2_len)
        freq = 110.0 * (2.0 ** (2.0 * u))
        phase += 2 * math.pi * freq / SR
        env = (u ** 2.2) * (1.0 - max(0.0, (u - 0.96) / 0.04))
        sig = 0.15 * env * (math.sin(phase) + 0.35 * math.sin(2 * phase))
        left[r2_start + j] += sig
        right[r2_start + j] += sig

    peak = max(max(abs(x) for x in left), max(abs(x) for x in right), 1e-6)
    gain = min(1.0, 0.88 / peak)

    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for l_val, r_val in zip(left, right):
            sl = int(max(-1.0, min(1.0, math.tanh(l_val * gain))) * 32767)
            sr = int(max(-1.0, min(1.0, math.tanh(r_val * gain))) * 32767)
            frames += struct.pack("<hh", sl, sr)
        wf.writeframes(frames)

    print(f"Wrote {out_path} ({DURATION}s, 48kHz stereo)")


if __name__ == "__main__":
    main()
