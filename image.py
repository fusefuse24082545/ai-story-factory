import os
import json
import base64
import urllib.request
import urllib.error
from pathlib import Path

key = os.environ["GEMINI_API_KEY"]
model = "gemini-3.1-flash-lite-image"

prompt = """
Create a vertical 9:16 cinematic 3D
animated story illustration.

A cute fluffy little squirrel with
large bright eyes and a tiny red scarf,
discovering a glowing magical sunflower
seed in an enchanted forest.

Original character design, beautiful
golden lighting, detailed environment,
high quality 3D animation aesthetic.
No text, no watermark.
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
        "responseModalities": ["TEXT", "IMAGE"]
    }
}

req = urllib.request.Request(
    url,
    data=json.dumps(data).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": key
    },
    method="POST"
)

try:
    with urllib.request.urlopen(req, timeout=180) as r:
        result = json.load(r)
except urllib.error.HTTPError as e:
    print("HTTP ERROR:", e.code)
    print(e.read().decode().replace(key, "***"))
    raise SystemExit(1)

Path("output").mkdir(exist_ok=True)

for candidate in result.get("candidates", []):
    for part in candidate.get("content", {}).get("parts", []):
        if "inlineData" in part:
            item = part["inlineData"]
            mime = item.get("mimeType", "")
            if not mime.startswith("image/"):
                continue
            ext = {
                "image/png": "png",
                "image/jpeg": "jpg",
                "image/webp": "webp"
            }.get(mime, "img")
            path = Path(f"output/test_image.{ext}")
            path.write_bytes(
                base64.b64decode(item["data"])
            )
            print("IMAGE GENERATED SUCCESSFULLY")
            raise SystemExit(0)

raise SystemExit("No image returned")
