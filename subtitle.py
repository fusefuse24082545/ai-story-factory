import json
import subprocess
import unicodedata
from pathlib import Path

OUTPUT = Path("output")
AUDIO = OUTPUT / "audio"

story = json.loads(
    (OUTPUT / "story.json").read_text(encoding="utf-8")
)

def duration(path):
    result = subprocess.check_output([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path)
    ])
    return float(result.strip())

def timestamp(seconds):
    total = round(seconds * 100)
    h, rem = divmod(total, 360000)
    m, rem = divmod(rem, 6000)
    s, cs = divmod(rem, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

def split_text(text, limit=32):
    parts = []
    while len(text) > limit:
        cut = text.rfind(" ", 0, limit + 1)
        if cut < limit // 2:
            cut = limit
            while cut < len(text) and (
                unicodedata.category(text[cut]).startswith("M")
                or text[cut] in "ะาำๅ"
            ):
                cut += 1
        parts.append(text[:cut].strip())
        text = text[cut:].strip()
    if text:
        parts.append(text)
    return parts

header = """[Script Info]
Title: STORY 60 Documentary
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: White,Kanit,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,340,1
Style: Red,Kanit,64,&H003333FF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,80,80,340,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

events = []
offset = 0.0

for index, scene in enumerate(story["scenes"]):
    number = scene["scene"]
    narration = scene["narration"].strip()

    if index == 0:
        hook = story.get("hook", "").strip()
        if hook and hook not in narration:
            narration = hook + " " + narration

    audio = AUDIO / f"scene_{number:02d}.mp3"
    length = duration(audio)

    chunks = split_text(narration)
    weights = [len(chunk) for chunk in chunks]
    total = sum(weights)
    elapsed = 0

    for i, chunk in enumerate(chunks):
        start = offset + length * elapsed / total
        elapsed += weights[i]
        end = offset + length * elapsed / total

        style = "Red" if index == 0 and i == 0 else "White"
        chunk = chunk.replace("{", "(").replace("}", ")")
        chunk = chunk.replace("\\", "/")
        chunk = chunk.replace("\n", " ")

        events.append(
            f"Dialogue: 0,{timestamp(start)},"
            f"{timestamp(end)},{style},,0,0,0,,{chunk}"
        )

    offset += length
    print(f"Subtitle scene {number}: {length:.2f}s")

path = OUTPUT / "subtitles.ass"
path.write_text(
    header + "\n".join(events) + "\n",
    encoding="utf-8"
)

print("STORY 60 subtitles completed!")
print(f"Total duration: {offset:.2f} seconds")
print(f"Saved: {path}")
