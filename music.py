import json
import wave
import numpy as np
from pathlib import Path

OUTPUT = Path("output")
OUTPUT.mkdir(exist_ok=True)

SAMPLE_RATE = 44100

timeline = json.loads(
    (OUTPUT / "timeline.json").read_text(
        encoding="utf-8"
    )
)

duration = float(timeline["final_duration"])

if not 0 < duration <= 60:
    raise ValueError("Invalid duration")

print("=" * 45)
print("STORY 60 MUSIC ENGINE V1")
print("=" * 45)

rng = np.random.default_rng(2026)

t = np.arange(
    int(duration * SAMPLE_RATE)
) / SAMPLE_RATE

music = np.zeros_like(t)

# Deep cinematic drone

for frequency in [55, 82.41, 110]:

    modulation = (
        0.7 + 0.3 *
        np.sin(2 * np.pi * 0.12 * t)
    )

    music += (
        np.sin(
            2 * np.pi * frequency * t
        )
        * modulation
        * 0.08
    )

# Atmospheric harmonic layers

for frequency in [
    130.81,
    164.81,
    196.00,
    220.00
]:

    movement = (
        0.5 + 0.5 *
        np.sin(
            2 * np.pi * 0.08 * t
            + rng.uniform(0, 6.28)
        )
    )

    music += (
        np.sin(
            2 * np.pi * frequency * t
        )
        * movement
        * 0.025
    )

# Cinematic rhythmic pulse

beat_interval = 60 / 72

for start in np.arange(
    0, duration, beat_interval
):

    position = t - start

    mask = (
        (position >= 0)
        & (position < 0.45)
    )

    p = position[mask]

    music[mask] += (
        np.sin(2 * np.pi * 48 * p)
        * np.exp(-p * 12)
        * 0.18
    )

# Opening cinematic impact

impact_mask = t < 1.5

impact_t = t[impact_mask]

music[impact_mask] += (
    np.sin(
        2 * np.pi *
        (75 * impact_t - 15 * impact_t**2)
    )
    * np.exp(-impact_t * 3)
    * 0.35
)

# Subtle scene transition effects

for scene in timeline["scenes"][1:]:

    start = float(scene["start"])

    position = t - start

    mask = (
        (position >= 0)
        & (position < 0.6)
    )

    p = position[mask]

    music[mask] += (
        np.sin(
            2 * np.pi *
            (90 * p + 25 * p**2)
        )
        * np.exp(-p * 8)
        * 0.08
    )

# Fade in and fade out

fade_in = np.clip(t / 0.15, 0, 1)

fade_out = np.clip(
    (duration - t) / 1.5,
    0,
    1
)

music *= fade_in * fade_out

# Normalize audio

peak = np.max(np.abs(music))

if peak > 0:
    music = music / peak * 0.65

# Export stereo WAV

stereo = np.column_stack(
    (music, music)
)

pcm = (
    stereo * 32767
).astype(np.int16)

music_file = OUTPUT / "music.wav"

with wave.open(str(music_file), "wb") as wav:

    wav.setnchannels(2)
    wav.setsampwidth(2)
    wav.setframerate(SAMPLE_RATE)
    wav.writeframes(pcm.tobytes())

report = {
    "engine": "STORY60 Music Engine V1",
    "style": "Dark Cinematic Ambient",
    "duration": round(duration, 3),
    "sample_rate": SAMPLE_RATE,
    "channels": 2,
    "bpm": 72,
    "file": str(music_file),
    "source": "Procedural audio synthesis"
}

(OUTPUT / "music_report.json").write_text(
    json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("=" * 45)
print("MUSIC GENERATED SUCCESSFULLY")
print(f"Duration: {duration:.2f}s")
print(f"Output: {music_file}")
print("=" * 45)
