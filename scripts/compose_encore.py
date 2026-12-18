# /// script
# dependencies = ["numpy", "soundfile"]
# ///
"""Synthesize Kit-Pop's Encore from the score below. Run with uv run scripts/compose_encore.py."""

from pathlib import Path

import numpy as np
import soundfile as sf

RATE = 44100
BEAT = 0.5
TAU = 2 * np.pi
rng = np.random.default_rng(12)
mix = np.zeros(48 * RATE)
melody = np.zeros_like(mix)


def add(track, beat, samples):
    start = round(beat * BEAT * RATE)
    end = min(len(track), start + len(samples))
    track[start:end] += samples[: end - start]


def note(beat, midi, length, amp, voice):
    hold = length * BEAT
    tail = {"bell": 0.65, "pad": 0.24, "lead": 0.09, "bass": 0.03}[voice]
    t = np.arange(int(RATE * (hold + tail))) / RATE
    phase = TAU * 440 * 2 ** ((midi - 69) / 12) * t
    envelope = np.minimum(1, t / (0.05 if voice == "pad" else 0.006)) * np.exp(
        -5 * np.maximum(0, t - hold) / tail
    )
    if voice == "bell":
        wave = np.sin(phase + 2.1 * np.sin(phase * 3.005) * np.exp(-14 * t)) * np.exp(-4 * t)
    elif voice == "bass":
        wave = np.tanh(1.6 * np.sin(phase) + 0.42 * np.sin(2 * phase) + 0.25 * np.sin(3 * phase))
    else:
        if voice == "lead":
            phase += 0.07 * np.sin(35 * t) - 0.7 * np.exp(-80 * t)
        wave = (
            sum(
                np.sin(phase * tune * h) / h**1.25
                for tune in (0.996, 1, 1.005)
                for h in range(1, 8 if voice == "lead" else 4)
            )
            / 3
        )
        wave *= 0.66 + 0.34 * np.exp(-9 * t)
    add(melody if voice in ("lead", "bell") else mix, beat, amp * wave * envelope)


def drum(beat, kind, amp=1):
    t = np.arange(int(0.44 * RATE)) / RATE
    noise = rng.standard_normal(len(t))
    if kind == "kick":
        wave = np.sin(TAU * (47 * t + 2.6 * (1 - np.exp(-55 * t)))) * np.exp(-10 * t)
        wave += 0.12 * noise * np.exp(-180 * t)
    elif kind == "snare":
        wave = 0.28 * np.sin(TAU * 192 * t) * np.exp(-24 * t)
        for delay in (0, 0.011, 0.024):
            wave += 0.2 * noise * np.exp(-np.maximum(0, t - delay) * 33) * (t >= delay)
    else:
        wave = 0.07 * np.diff(noise, prepend=0) * np.exp((-18 if kind == "open" else -75) * t)
    add(mix, beat, amp * wave)


# Root, keyboard voicing, then syncopated lead in sixteenth notes.
score = [
    (38, [57, 61, 66, 69], [(0, 78, 3), (3, 76, 1), (4, 73, 2), (7, 69, 2), (10, 73, 2), (12, 76, 3)]),
    (40, [59, 64, 68, 73], [(0, 76, 2), (3, 73, 2), (6, 71, 5), (12, 68, 2), (14, 71, 2)]),
    (37, [56, 59, 64, 68], [(0, 73, 3), (3, 76, 1), (4, 80, 2), (7, 80, 2), (10, 76, 2), (12, 73, 3)]),
    (42, [57, 61, 64, 69], [(0, 69, 2), (2, 71, 2), (4, 73, 5), (10, 69, 2), (12, 68, 2), (14, 66, 2)]),
]
for bar in range(24):
    root, chord, hook = score[bar % 4]
    b = 4 * bar
    chorus = 4 <= bar < 12 or bar >= 16
    ending = bar == 23
    for pitch in chord:
        note(b, pitch, 2.3 if ending else 3.85, 0.067, "pad")
    for i, index in enumerate([0, 2, 3, 1, 2, 3, 0, 1]):
        if not ending or i < 4:
            note(b + i / 2, chord[index] + 12, 0.24, 0.055 if chorus else 0.12, "bell")
    if chorus:
        for pos, pitch, duration in hook if not ending else [(0, 73, 2), (2, 76, 2), (4, 78, 6)]:
            note(b + pos / 4, pitch, duration / 4 - 0.04, 0.215, "lead")
            note(b + pos / 4, pitch - 12, duration / 4 - 0.04, 0.085, "lead")
            if bar >= 20:
                note(b + pos / 4, pitch + 12, 0.25, 0.048, "bell")
    if bar >= 2:
        for pos, octave, length in (
            [(0, 0, 2)]
            if ending
            else [(0, 0, 0.7), (0.75, 0, 0.22), (1.5, 12, 0.4), (2, 0, 0.65), (2.75, 0, 0.4), (3.5, 12, 0.35)]
        ):
            note(b + pos, root + octave, length, 0.32 if chorus else 0.22, "bass")
    if ending:
        drum(b, "kick")
        drum(b, "open")
        continue
    for i in range(8):
        if chorus or bar % 4 in (2, 3):
            drum(b + i / 2, "open" if i % 4 == 1 else "hat", 0.8 if i % 2 else 0.5)
    if chorus:
        for i in (0, 1, 2, 3):
            drum(b + i, "kick", 0.9)
        for i in (1, 3):
            drum(b + i, "snare")
    elif 12 <= bar < 15:
        for i in (0, 1.75, 3.5):
            drum(b + i, "kick", 0.8)
        drum(b + 2, "snare")
    if bar in (3, 11, 15):
        for i in range(8):
            drum(b + 2 + i / 4, "snare", 0.18 + i * 0.075)

for delay, gain in ((0, 1), (0.75, 0.21), (1.5, 0.1), (2.25, 0.045)):
    add(mix, delay, gain * melody)
mix[-RATE:] *= np.linspace(1, 0, RATE)
audio = 0.68 * np.tanh(mix * 1.45)
path = Path(__file__).resolve().parents[1] / "kit_pop_rp/sounds/kitpop/encore.ogg"
with sf.SoundFile(path, "w", RATE, 1, subtype="VORBIS") as output:
    for offset in range(0, len(audio), 4096):
        output.write(audio[offset : offset + 4096])
decoded, rate = sf.read(path)
assert rate == RATE and len(decoded) == len(audio)
assert all(np.std(bar) > 0.03 for bar in np.split(decoded, 24))
assert np.max(np.abs(decoded)) < 1, "Vorbis overshoot would clip"
preview = path.parents[3] / "dist/Kit-Pop-Encore.wav"
preview.parent.mkdir(exist_ok=True)
sf.write(preview, decoded, RATE)
print(sf.info(path), "Peak", np.max(np.abs(decoded)))

# Each demon goes out on a different note. The boss signals a summon with
# a rising arpeggio and answers its last hit with a descending bass line.
for name, pitches in {
    "feedback": [81, 76],
    "static": [90, 78],
    "bass_drop": [54, 42],
    "summon": [54, 57, 61, 66, 69, 73],
    "finale": [57, 54, 49, 45, 42, 30],
}.items():
    spacing = 0.14 if len(pitches) > 2 else 0.065
    effect = np.zeros(round((len(pitches) * spacing + 0.28) * RATE))
    for i, pitch in enumerate(pitches):
        start = round(i * spacing * RATE)
        t = np.arange(len(effect) - start) / RATE
        phase = TAU * 440 * 2 ** ((pitch - 69) / 12) * t
        effect[start:] += (
            0.3 * np.sin(phase + 0.6 * np.sin(phase * 2)) * np.minimum(1, t / 0.006) * np.exp(-13 * t)
        )
    sf.write(path.with_name(name + ".ogg"), effect, RATE, subtype="VORBIS")
