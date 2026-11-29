import json
import subprocess
from pathlib import Path
from fractions import Fraction
from datetime import datetime, timezone
from urllib.parse import urlparse

OUTPUT = Path("output")
VIDEO = OUTPUT / "STORY60.mp4"

OUTPUT.mkdir(exist_ok=True)

checks = []

print("=" * 50)
print("STORY 60 QUALITY CONTROL ENGINE V1")
print("=" * 50)


def check(name, passed, detail=""):

    passed = bool(passed)

    checks.append({
        "name": name,
        "passed": passed,
        "detail": str(detail)
    })

    status = "PASS" if passed else "FAIL"

    print(f"[{status}] {name}: {detail}")


def valid_file(path):

    return (
        path.is_file()
        and path.stat().st_size > 0
    )


def load_json(path):

    try:
        return json.loads(
            path.read_text(encoding="utf-8")
        )
    except Exception:
        return {}


# 1. Verify production files

check(
    "Final video exists",
    valid_file(VIDEO),
    str(VIDEO)
)

check(
    "Official logo exists",
    valid_file(Path("logo.png"))
)

check(
    "Background music exists",
    valid_file(OUTPUT / "music.wav")
)

subtitle_file = OUTPUT / "subtitles.ass"

subtitle_text = (
    subtitle_file.read_text(encoding="utf-8")
    if valid_file(subtitle_file)
    else ""
)

check(
    "Subtitle dialogue exists",
    "Dialogue:" in subtitle_text
)

# 2. Verify documentary scenes

for number in range(1, 9):

    image = OUTPUT / "images" / (
        f"scene_{number:02d}.png"
    )

    audio = OUTPUT / "audio" / (
        f"scene_{number:02d}.mp3"
    )

    check(
        f"Scene {number} image",
        valid_file(image)
    )

    check(
        f"Scene {number} narration",
        valid_file(audio)
    )

# 3. Verify documentary metadata

story = load_json(
    OUTPUT / "story.json"
)

timeline = load_json(
    OUTPUT / "timeline.json"
)

check(
    "Documentary title",
    bool(story.get("title"))
)

check(
    "Story contains 8 scenes",
    len(story.get("scenes", [])) == 8
)

check(
    "Research source",
    bool(story.get("source"))
)

source_url = str(
    story.get("source_url", "")
)

parsed_url = urlparse(source_url)

check(
    "Research source URL",
    parsed_url.scheme in ("http", "https")
    and bool(parsed_url.netloc),
    source_url
)

check(
    "Narration duration approved",
    timeline.get("within_target") is True
)

# 4. Inspect final video

if valid_file(VIDEO):

    probe = subprocess.run([
        "ffprobe",
        "-v", "error",
        "-show_streams",
        "-show_format",
        "-of", "json",
        str(VIDEO)
    ], capture_output=True, text=True)

    check(
        "Video metadata readable",
        probe.returncode == 0
    )

    if probe.returncode == 0:

        data = json.loads(probe.stdout)

        streams = data.get("streams", [])

        video = next(
            (
                s for s in streams
                if s.get("codec_type") == "video"
            ),
            {}
        )

        audio = next(
            (
                s for s in streams
                if s.get("codec_type") == "audio"
            ),
            {}
        )

        duration = float(
            data.get("format", {})
            .get("duration", 0)
        )

        width = video.get("width", 0)
        height = video.get("height", 0)

        try:
            fps = float(Fraction(
                video.get("avg_frame_rate", "0")
            ))
        except Exception:
            fps = 0

        check(
            "Video resolution",
            width == 1080 and height == 1920,
            f"{width}x{height}"
        )

        check(
            "Video frame rate",
            abs(fps - 30) < 0.1,
            f"{fps:.2f} FPS"
        )

        check(
            "Video duration",
            45 <= duration <= 60,
            f"{duration:.3f} seconds"
        )

        check(
            "Video codec",
            video.get("codec_name") == "h264",
            video.get("codec_name")
        )

        check(
            "Audio codec",
            audio.get("codec_name") == "aac",
            audio.get("codec_name")
        )

        check(
            "Audio stream exists",
            bool(audio)
        )

        # 5. Decode entire video

        decode = subprocess.run([
            "ffmpeg",
            "-v", "error",
            "-xerror",
            "-i", str(VIDEO),
            "-map", "0:v:0",
            "-map", "0:a:0",
            "-f", "null",
            "-"
        ], capture_output=True, text=True)

        check(
            "Video integrity",
            decode.returncode == 0,
            decode.stderr[-500:]
            if decode.stderr
            else "Decode completed"
        )

# 6. Generate QC report

passed = sum(
    item["passed"] for item in checks
)

failed = len(checks) - passed

score = round(
    passed / len(checks) * 100,
    2
)

approved = failed == 0

report = {
    "engine": "STORY60 QC Engine V1",
    "title": story.get("title", ""),
    "checked_at": datetime.now(
        timezone.utc
    ).isoformat(),
    "total_checks": len(checks),
    "passed_checks": passed,
    "failed_checks": failed,
    "technical_score": score,
    "technical_approved": approved,
    "human_review_required": True,
    "publish_ready": False,
    "status": (
        "QC_PASSED"
        if approved
        else "QC_FAILED"
    ),
    "checks": checks
}

(OUTPUT / "quality_report.json").write_text(
    json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("=" * 50)
print("QUALITY CONTROL RESULT")
print("=" * 50)

print(f"Passed: {passed}/{len(checks)}")
print(f"Failed: {failed}")
print(f"Technical score: {score}%")
print(f"Status: {report['status']}")

if not approved:
    raise RuntimeError(
        "QC FAILED - Publishing blocked"
    )

print("QC PASSED - Awaiting human review")
