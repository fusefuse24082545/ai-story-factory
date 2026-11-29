import json
import urllib.request
import urllib.parse
from pathlib import Path

# First documentary topic
topic = "Black hole"

print("Researching:", topic)

params = urllib.parse.urlencode({
    "action": "query",
    "prop": "extracts|info",
    "explaintext": 1,
    "inprop": "url",
    "redirects": 1,
    "titles": topic,
    "format": "json"
})

url = (
    "https://en.wikipedia.org/w/api.php?"
    + params
)

request = urllib.request.Request(
    url,
    headers={
        "User-Agent": "Story60Factory/1.0"
    }
)

with urllib.request.urlopen(
    request, timeout=60
) as response:
    data = json.load(response)

page = next(
    iter(data["query"]["pages"].values())
)

if "missing" in page or not page.get("extract"):
    raise RuntimeError("Research source not found")

research = {
    "brand": "Story 60",
    "category": "Science and Space",
    "topic": page["title"],
    "source": "Wikipedia",
    "source_url": page["fullurl"],
    "content": page["extract"][:15000]
}

Path("output").mkdir(exist_ok=True)

with open(
    "output/research.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        research,
        file,
        ensure_ascii=False,
        indent=2
    )

print("Research completed!")
print("Source:", research["source_url"])
