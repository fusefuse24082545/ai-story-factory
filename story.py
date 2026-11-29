import os
import json
import urllib.request
from pathlib import Path

key = os.environ["GEMINI_API_KEY"]

model = "gemini-3.5-flash-lite"

prompt = """
คุณคือนักเขียนนิทานของ AI STORY FACTORY
สร้างนิทานภาษาไทยต้นฉบับ 1 เรื่อง
สำหรับ Facebook Reels และ YouTube Shorts

เงื่อนไข:
- ความยาว 45-60 วินาที
- การ์ตูน 3D แบบภาพยนตร์
- ตัวละครสัตว์น่ารัก
- แบ่งเป็น 6 ฉาก
- ตัวละครเหมือนกันทุกฉาก
- มีข้อคิดท้ายเรื่อง
- ภาพแนวตั้ง 9:16

ตอบเป็น JSON เท่านั้น
{
  "title": "ชื่อเรื่อง",
  "character": "รายละเอียดตัวละคร",
  "scenes": [
    {
      "scene": 1,
      "duration": 8,
      "narration": "บทพากย์ภาษาไทย",
      "image_prompt": "English 3D image prompt",
      "motion_prompt": "English motion prompt"
    }
  ],
  "moral": "ข้อคิด",
  "facebook_caption": "แคปชัน",
  "youtube_title": "ชื่อคลิป",
  "youtube_description": "รายละเอียด",
  "hashtags": ["#นิทาน", "#นิทานAI"]
}
สร้าง scenes ให้ครบ 6 ฉาก
"""

url = (
    "https://generativelanguage.googleapis.com"
    f"/v1beta/models/{model}:generateContent"
)

data = {
    "contents": [
        {"parts": [{"text": prompt}]}
    ],
    "generationConfig": {
        "responseMimeType": "application/json"
    }
}

request = urllib.request.Request(
    url,
    data=json.dumps(data).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": key
    },
    method="POST"
)

with urllib.request.urlopen(request, timeout=120) as response:
    result = json.load(response)

parts = result["candidates"][0]["content"]["parts"]
raw = "".join(p.get("text", "") for p in parts if not p.get("thought"))
story = json.loads(raw)

assert len(story["scenes"]) == 6

Path("output").mkdir(exist_ok=True)

Path("output/story.json").write_text(
    json.dumps(story, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("AI STORY FACTORY SUCCESS")
print(json.dumps(story, ensure_ascii=False, indent=2))
