import json
import math
import subprocess
from pathlib import Path

OUTPUT = Path("output")
CLIPS = OUTPUT / "clips"
CLIPS.mkdir(parents=True, exist_ok=True)

WIDTH = 1080
HEIGHT = 1920
FPS = 30

print("=" * 45)
print("STORY 60 VIDEO ENGINE V1")
print("=" * 45)

story = json.loads(
    (OUTPUT / "story.json").read_text(
        encoding="utf-8"
    )
)

timeline = json.loads(
    (OUTPUT / "timeline.json").read_text(
        encoding="utf-8"
    )
)

if not timeline["within_target"]:
    raise RuntimeError(
        "Narration exceeds target duration"
    )


def run(command):

    subprocess.run(
        command,
        check=True
    )


def get_duration(path):

    result = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])

    return float(result.decode().strip())


clips = []

for scene in timeline["scenes"]:

    number = scene["scene"]

    image = OUTPUT / "images" / (
        f"scene_{number:02d}.png"
    )

    audio = OUTPUT / "audio" / (
        f"scene_{number:02d}.mp3"
    )

    if not image.is_file():
        raise FileNotFoundError(image)

    if not audio.is_file():
        raise FileNotFoundError(audio)

    duration = float(scene["duration"])

    frames = math.ceil(duration * FPS)

    clip = CLIPS / (
        f"clip_{number:02d}.mp4"
    )

    if number % 2 == 1:

        zoom = (
            "min(1.0+on*0.0007,1.12)"
        )

    else:

        zoom = (
            "max(1.12-on*0.0007,1.0)"
        )

    video_filter = (
        "scale=2160:3840:"
        "force_original_aspect_ratio=increase,"
        "crop=2160:3840,"
        f"zoompan=z='{zoom}':"
        "x='iw/2-iw/zoom/2':"
        "y='ih/2-ih/zoom/2':"
        f"d={frames}:"
        f"s={WIDTH}x{HEIGHT}:"
        f"fps={FPS},"
        "setsar=1,"
        "format=yuv420p"
    )

    print(
        f"Rendering scene "
        f"{number}/8 | {duration:.2f}s"
    )

    run([
        "ffmpeg",
        "-y",
        "-loglevel", "error",
        "-i", str(image),
        "-i", str(audio),
        "-vf", video_filter,
        "-t", str(duration),
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", "48000",
        "-ac", "2",
        "-movflags", "+faststart",
        str(clip)
    ])

    clips.append(clip)

    print(f"Saved: {clip}")


concat_file = OUTPUT / "concat.txt"

concat_file.write_text(
    "\n".join(
        f"file '{clip.resolve()}'"
        for clip in clips
    ) + "\n",
    encoding="utf-8"
)

combined = OUTPUT / "combined.mp4"

print("Combining documentary scenes...")

run([
    "ffmpeg",
    "-y",
    "-loglevel", "error",
    "-f", "concat",
    "-safe", "0",
    "-i", str(concat_file),
    "-c", "copy",
    str(combined)
])

subtitles = OUTPUT / "subtitles.ass"

if not subtitles.is_file():
    raise FileNotFoundError(subtitles)

final_video = OUTPUT / "STORY60.mp4"

print("Adding Thai subtitles and branding...")

final_filter = (
    "ass=output/subtitles.ass,"
    "drawtext="
    "font='Kanit':"
    "text='STORY 60':"
    "fontsize=44:"
    "fontcolor=white:"
    "borderw=3:"
    "bordercolor=black:"
    "x=60:y=130,"
    "drawtext="
    "font='Kanit':"
    "text='ภาพประกอบ AI':"
    "fontsize=30:"
    "fontcolor=white:"
    "borderw=2:"
    "bordercolor=black:"
    "x=60:y=190"
)

run([
    "ffmpeg",
    "-y",
    "-loglevel", "error",
    "-i", str(combined),
    "-vf", final_filter,
    "-c:v", "libx264",
    "-preset", "fast",
    "-crf", "19",
    "-pix_fmt", "yuv420p",
    "-c:a", "aac",
    "-b:a", "192k",
    "-movflags", "+faststart",
    str(final_video)
])

final_duration = get_duration(
    final_video
)

report = {
    "title": story["title"],
    "resolution": f"{WIDTH}x{HEIGHT}",
    "fps": FPS,
    "scenes": len(clips),
    "duration": round(final_duration, 3),
    "size_mb": round(
        final_video.stat().st_size
        / 1024 / 1024,
        2
    ),
    "file": str(final_video),
    "review_status": "pending"
}

(OUTPUT / "video_report.json").write_text(
    json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("=" * 45)
print("STORY 60 VIDEO COMPLETED")
print("=" * 45)

print("Title:", story["title"])
print(f"Duration: {final_duration:.2f}s")
print(f"Size: {report['size_mb']} MB")
print(f"Output: {final_video}")

if final_duration > 60:

    raise RuntimeError(
        "Final video exceeds 60 seconds"
    )
