import json
import unicodedata
from pathlib import Path
from pythainlp.tokenize import word_tokenize

OUTPUT = Path("output")

MAX_LINE_LENGTH = 24
MAX_LINES = 2

print("STORY 60 Subtitle Engine V2")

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
    raise ValueError(
        "Audio exceeds target duration"
    )

timing = {
    item["scene"]: item
    for item in timeline["scenes"]
}


def visual_length(text):

    return sum(
        1 for char in text
        if not unicodedata.category(
            char
        ).startswith("M")
    )


def timestamp(seconds):

    total = round(seconds * 100)

    h, rem = divmod(total, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)

    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def split_text(text):

    words = word_tokenize(
        text,
        engine="newmm",
        keep_whitespace=True
    )

    lines = []
    current = ""

    for word in words:

        candidate = current + word

        if (
            visual_length(candidate.strip())
            > MAX_LINE_LENGTH
            and current.strip()
        ):

            lines.append(current.strip())
            current = word.lstrip()

        else:

            current = candidate

    if current.strip():
        lines.append(current.strip())

    chunks = []

    for index in range(
        0, len(lines), MAX_LINES
    ):

        chunks.append(
            lines[index:index + MAX_LINES]
        )

    return chunks


def escape_ass(text):

    return (
        text.replace("{", "(")
        .replace("}", ")")
        .replace("\\", "/")
        .replace("\n", " ")
        .replace("\r", " ")
    )


header = """[Script Info]
Title: STORY 60 Documentary V2
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: White,Kanit,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,100,140,420,1
Style: Red,Kanit,64,&H003535FF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,100,140,420,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

events = []

for index, scene in enumerate(
    story["scenes"]
):

    number = scene["scene"]

    narration = scene["narration"].strip()

    if index == 0:

        hook = story.get("hook", "").strip()

        if hook and hook not in narration:
            narration = hook + " " + narration

    narration = " ".join(narration.split())

    if not narration:
        raise ValueError(
            f"Empty narration: {number}"
        )

    scene_timing = timing[number]

    scene_start = scene_timing["start"]
    scene_end = scene_timing["end"]

    length = scene_end - scene_start

    chunks = split_text(narration)

    weights = [
        max(
            1,
            visual_length("".join(chunk))
        )
        for chunk in chunks
    ]

    total_weight = sum(weights)

    elapsed = 0

    for i, chunk in enumerate(chunks):

        start = (
            scene_start
            + length * elapsed / total_weight
        )

        elapsed += weights[i]

        end = (
            scene_start
            + length * elapsed / total_weight
        )

        if i == len(chunks) - 1:
            end = scene_end

        style = (
            "Red"
            if index == 0 and i == 0
            else "White"
        )

        subtitle = r"\N".join(
            escape_ass(line)
            for line in chunk
        )

        events.append(
            f"Dialogue: 0,"
            f"{timestamp(start)},"
            f"{timestamp(end)},"
            f"{style},,0,0,0,,"
            f"{subtitle}"
        )

    print(
        f"Scene {number}: "
        f"{length:.2f}s | "
        f"{len(chunks)} subtitles"
    )

path = OUTPUT / "subtitles.ass"

path.write_text(
    header + "\n".join(events) + "\n",
    encoding="utf-8"
)

print("=" * 40)
print("STORY 60 SUBTITLES COMPLETED")
print("=" * 40)
print(f"Total subtitles: {len(events)}")
print(
    f"Total duration: "
    f"{timeline['final_duration']:.2f}s"
)
print(f"Saved: {path}")

