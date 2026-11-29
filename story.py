
import os
import json
import time
import urllib.request
import urllib.error
from pathlib import Path

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = "gemini-3.5-flash-lite"

MAX_ATTEMPTS = 4

print("STORY 60 Documentary Engine V2")
print("Loading research data...")

with open(
    "output/research.json",
    encoding="utf-8"
) as file:
    research = json.load(file)

prompt = """
You are a senior documentary scriptwriter
for the Thai digital media brand STORY 60
(เรื่องเล่า 60 วิ).

Your mission is to create a fascinating,
fact-based short documentary for Facebook
Reels and YouTube Shorts.

EDITORIAL DIRECTION:

Premium cinematic documentary.
Mystery, science, history, technology,
space, fascinating facts and world stories.

Never create fictional fairy tales.

SCRIPT RULES:

- Write in natural spoken Thai.
- Use only facts supported by the research.
- Never invent statistics, dates or evidence.
- Clearly distinguish facts from theories.
- Avoid academic and complicated language.
- Avoid unnecessary introductions.
- Avoid repetitive sentences.
- Make every sentence interesting.
- Start with a powerful 3-second hook.
- Maintain curiosity until the ending.
- End with a memorable conclusion.

NARRATION LENGTH:

- Target spoken duration: 55-58 seconds.
- Exactly 8 scenes.
- Aim for 110-130 Thai words in total.
- Keep every sentence short.
- Avoid long scientific terminology.
- Do not repeat the opening hook.
- Scene 1 narration MUST start with the
  exact hook text.
- The hook is included in the total
  narration length.

SCENE TIMELINE:

Scene 1: 3 seconds - Powerful hook
Scene 2: 7 seconds - Introduce the topic
Scene 3: 8 seconds - Important context
Scene 4: 8 seconds - Interesting fact
Scene 5: 8 seconds - Deeper explanation
Scene 6: 8 seconds - Surprising discovery
Scene 7: 8 seconds - Main revelation
Scene 8: 8 seconds - Memorable conclusion

Total planned duration: 58 seconds.

VISUAL DIRECTION:

- Premium cinematic documentary photography
- Photorealistic environments
- Realistic materials and textures
- Dramatic cinematic lighting
- Atmospheric depth
- Professional camera composition
- High visual impact
- Vertical 9:16 composition
- Scientifically plausible imagery
- Historically appropriate details
- No text
- No watermark
- No cartoon characters
- No fictional evidence

Create a different detailed English
image prompt for every scene.

AI illustrations must not be presented
as authentic historical photographs
or genuine scientific evidence.

SOCIAL MEDIA:

- Create an intriguing Thai title.
- Write an engaging Thai caption.
- Include 5 relevant hashtags.
- Avoid misleading clickbait.

Return ONLY valid JSON.

Use exactly this structure:

{
  "title": "Thai documentary title",
  "category": "Documentary category",
  "hook": "Opening hook in Thai",
  "duration": 58,
  "scenes": [
    {
      "scene": 1,
      "duration": 3,
      "narration": "Thai narration",
      "image_prompt": "English visual prompt",
      "visual_type": "AI illustration"
    }
  ],
  "caption": "Thai social media caption",
  "hashtags": [
    "#เรื่องเล่า60วิ"
  ]
}

All 8 scene durations must total
exactly 58 seconds.

RESEARCH DATA:

""" + json.dumps(
    research,
    ensure_ascii=False
)

payload = {
    "contents": [
        {
            "parts": [
                {"text": prompt}
            ]
        }
    ],
    "generationConfig": {
        "temperature": 0.4,
        "responseMimeType": "application/json"
    }
}

url = (
    "https://generativelanguage.googleapis.com"
    f"/v1beta/models/{MODEL}:generateContent"
)

request = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    },
    method="POST"
)

print("Writing documentary script...")

for attempt in range(MAX_ATTEMPTS):

    try:
        with urllib.request.urlopen(
            request,
            timeout=120
        ) as response:
            result = json.load(response)

        break

    except urllib.error.HTTPError as error:

        if (
            error.code in [429, 500, 502, 503, 504]
            and attempt < MAX_ATTEMPTS - 1
        ):
            wait = 15 * (2 ** attempt)

            print(
                f"HTTP {error.code}. "
                f"Retrying in {wait} seconds..."
            )

            time.sleep(wait)

        else:
            raise

text = "".join(
    part.get("text", "")
    for part in result["candidates"][0]
    ["content"]["parts"]
    if not part.get("thought", False)
)

story = json.loads(text)

scenes = story["scenes"]

if len(scenes) != 8:
    raise ValueError("Expected exactly 8 scenes")

timeline = [3, 7, 8, 8, 8, 8, 8, 8]

for index, scene in enumerate(scenes):

    scene["scene"] = index + 1
    scene["duration"] = timeline[index]

    narration = scene["narration"].strip()

    if not narration:
        raise ValueError(
            f"Empty narration in scene {index + 1}"
        )

    scene["narration"] = narration

    if not scene["image_prompt"].strip():
        raise ValueError(
            f"Empty image prompt in scene {index + 1}"
        )

    scene["visual_type"] = "AI illustration"

hook = story.get("hook", "").strip()

if hook and hook not in scenes[0]["narration"]:
    scenes[0]["narration"] = (
        hook + " " + scenes[0]["narration"]
    )

story["duration"] = sum(
    scene["duration"]
    for scene in scenes
)

story["source"] = research["source"]
story["source_url"] = research["source_url"]
story["review_status"] = "pending"

Path("output").mkdir(exist_ok=True)

with open(
    "output/story.json",
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        story,
        file,
        ensure_ascii=False,
        indent=2
    )

print("=" * 45)
print("STORY 60 SCRIPT COMPLETED")
print("=" * 45)
print("Title:", story["title"])
print("Total scenes:", len(scenes))
print("Planned duration:", story["duration"])
print("Source:", story["source_url"])
print("Review status:", story["review_status"])
print("Output: output/story.json")
