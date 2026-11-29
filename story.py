import os
import json
import urllib.request
from pathlib import Path

API_KEY = os.environ["GEMINI_API_KEY"]
MODEL = "gemini-3.5-flash-lite"

print("Loading research data...")

with open(
    "output/research.json",
    encoding="utf-8"
) as file:
    research = json.load(file)

prompt = """
You are a professional documentary writer
for the Thai media brand STORY 60.

Create an engaging 60-second Thai documentary
based only on the supplied research.

CONTENT RULES:
- Use verified facts from the supplied source.
- Do not invent facts, dates or statistics.
- Clearly distinguish facts from theories.
- Use natural spoken Thai.
- Start with a powerful hook.
- Maintain curiosity throughout the video.
- End with a memorable conclusion.
- Create exactly 8 scenes.
- Target total duration: 60 seconds.
- No fictional fairy tales.
- No cartoon animals.

VISUAL DIRECTION:
- Cinematic documentary photography
- Photorealistic environments
- Dramatic natural lighting
- Professional composition
- Vertical 9:16
- No text or watermark
- No cartoon style
- No fake evidence

For each scene, create an English image prompt.

Return only valid JSON using this structure:

{
  "title": "Thai documentary title",
  "category": "Documentary category",
  "hook": "Opening hook in Thai",
  "duration": 60,
  "scenes": [
    {
      "scene": 1,
      "duration": 5,
      "narration": "Thai narration",
      "image_prompt": "English visual prompt",
      "visual_type": "AI illustration"
    }
  ],
  "caption": "Thai social media caption",
  "hashtags": ["#เรื่องเล่า60วิ"]
}

All scene durations must total 60 seconds.
Keep narration concise enough for 60 seconds.

RESEARCH DATA:
""" + json.dumps(research, ensure_ascii=False)

payload = {
    "contents": [
        {
            "parts": [
                {"text": prompt}
            ]
        }
    ],
    "generationConfig": {
        "temperature": 0.5,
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

with urllib.request.urlopen(
    request, timeout=120
) as response:
    result = json.load(response)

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

if sum(s["duration"] for s in scenes) != 60:
    raise ValueError("Duration must total 60 seconds")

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

print("Documentary script completed!")
print("Title:", story["title"])
print("Total scenes:", len(scenes))
print("Source:", story["source_url"])
