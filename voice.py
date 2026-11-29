
import json
import asyncio
import subprocess
import edge_tts
from pathlib import Path

VOICE = "th-TH-NiwatNeural"
RATE = "+5%"
PITCH = "-5Hz"

TARGET_DURATION = 58.0
MAX_SPEED = 1.15

output = Path("output/audio")
output.mkdir(parents=True, exist_ok=True)

with open("output/story.json", encoding="utf-8") as file:
    story = json.load(file)


def get_duration(path):

    result = subprocess.check_output([
        "ffprobe",
        "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])

    return float(result.decode().strip())


def adjust_speed(path, speed):

    temp = path.with_name(
        path.stem + "_temp.mp3"
    )

    subprocess.run([
        "ffmpeg",
        "-y",
        "-loglevel", "error",
        "-i", str(path),
        "-af", f"atempo={speed:.6f}",
        "-codec:a", "libmp3lame",
        "-b:a", "128k",
        str(temp)
    ], check=True)

    temp.replace(path)


async def generate_voice():

    print("STORY 60 Voice Engine V2")

    scenes = story["scenes"]
    files = []

    for index, scene in enumerate(scenes):

        number = scene["scene"]
        narration = scene["narration"].strip()

        if index == 0:

            hook = story.get("hook", "").strip()

            if hook and hook not in narration:
                narration = hook + " " + narration

        if not narration:
            raise ValueError(
                f"Empty narration: {number}"
            )

        filename = output / f"scene_{number:02d}.mp3"

        print(
            f"Generating voice "
            f"{number}/{len(scenes)}"
        )

        for attempt in range(3):

            try:

                communicate = edge_tts.Communicate(
                    narration,
                    VOICE,
                    rate=RATE,
                    pitch=PITCH
                )

                await communicate.save(
                    str(filename)
                )

                break

            except Exception:

                if attempt == 2:
                    raise

                await asyncio.sleep(
                    5 * (attempt + 1)
                )

        length = get_duration(filename)

        files.append({
            "scene": number,
            "path": filename,
            "duration": length
        })

        print(
            f"Scene {number}: "
            f"{length:.2f} seconds"
        )

    original_duration = sum(
        item["duration"] for item in files
    )

    print(
        f"Original duration: "
        f"{original_duration:.2f}s"
    )

    speed = 1.0

    if original_duration > TARGET_DURATION:

        required_speed = (
            original_duration / 57.5
        )

        if required_speed <= MAX_SPEED:

            speed = required_speed

            print(
                f"Adjusting speed: "
                f"{speed:.3f}x"
            )

            for item in files:

                adjust_speed(
                    item["path"],
                    speed
                )

                item["duration"] = get_duration(
                    item["path"]
                )

        else:

            print(
                "WARNING: Narration too long. "
                "Shorter script required."
            )

    timeline = []
    offset = 0.0

    for item in files:

        length = item["duration"]

        timeline.append({
            "scene": item["scene"],
            "audio": str(item["path"]),
            "start": round(offset, 3),
            "end": round(offset + length, 3),
            "duration": round(length, 3)
        })

        offset += length

    report = {
        "voice": VOICE,
        "rate": RATE,
        "pitch": PITCH,
        "target_duration": TARGET_DURATION,
        "original_duration": round(
            original_duration, 3
        ),
        "final_duration": round(offset, 3),
        "speed_multiplier": round(speed, 4),
        "within_target": offset <= TARGET_DURATION,
        "scenes": timeline
    }

    report_path = Path("output/timeline.json")

    report_path.write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("=" * 40)
    print("STORY 60 VOICE COMPLETED")
    print("=" * 40)
    print(f"Original: {original_duration:.2f}s")
    print(f"Final: {offset:.2f}s")
    print(f"Speed: {speed:.3f}x")
    print(f"Timeline: {report_path}")

    if offset > TARGET_DURATION:
        raise RuntimeError(
            "Narration exceeds target duration. "
            "Please shorten the script."
        )


asyncio.run(generate_voice())
