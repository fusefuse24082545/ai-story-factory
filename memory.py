import json
import re
import sys
import hashlib
import unicodedata

from pathlib import Path
from datetime import datetime, timezone
from difflib import SequenceMatcher
from urllib.parse import urlsplit, unquote

HISTORY = Path("history.json")
OUTPUT = Path("output")

OUTPUT.mkdir(exist_ok=True)

SIMILARITY_THRESHOLD = 0.82


def normalize(text):

    text = unicodedata.normalize(
        "NFKC", str(text)
    ).casefold()

    return re.sub(
        r"[\W_]+", "", text
    )


def normalize_url(url):

    parsed = urlsplit(str(url))

    host = parsed.netloc.lower()

    host = re.sub(
        r"^[a-z-]+\.m\.wikipedia\.org$",
        lambda m: m.group().replace(
            ".m.wikipedia.org",
            ".wikipedia.org"
        ),
        host
    )

    path = unquote(
        parsed.path
    ).replace(" ", "_")

    return host + path.rstrip("/")


def load_json(path):

    return json.loads(
        path.read_text(encoding="utf-8")
    )


def load_history():

    if not HISTORY.exists():

        return {
            "version": 1,
            "brand": "STORY 60",
            "stories": []
        }

    data = load_json(HISTORY)

    if not isinstance(
        data.get("stories"), list
    ):
        raise ValueError(
            "Invalid history database"
        )

    return data


def find_duplicate(title, source_url):

    history = load_history()

    new_title = normalize(title)

    new_url = normalize_url(
        source_url
    )

    for old in history["stories"]:

        old_title = normalize(
            old.get("title", "")
        )

        old_url = normalize_url(
            old.get("source_url", "")
        )

        if new_url and new_url == old_url:

            return {
                "duplicate": True,
                "reason": "Same research source",
                "matched_title": old["title"],
                "similarity": 1.0
            }

        similarity = SequenceMatcher(
            None,
            new_title,
            old_title
        ).ratio()

        if similarity >= SIMILARITY_THRESHOLD:

            return {
                "duplicate": True,
                "reason": "Similar story title",
                "matched_title": old["title"],
                "similarity": round(
                    similarity, 3
                )
            }

    return {
        "duplicate": False,
        "reason": "New story",
        "similarity": 0
    }


def check_story():

    story = load_json(
        OUTPUT / "story.json"
    )

    result = find_duplicate(
        story["title"],
        story["source_url"]
    )

    report = {
        "title": story["title"],
        **result
    }

    (OUTPUT / "duplicate_report.json").write_text(
        json.dumps(
            report,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print(json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    ))

    if result["duplicate"]:

        print("DUPLICATE STORY DETECTED")
        sys.exit(2)

    print("NEW STORY APPROVED")


def save_story():

    story = load_json(
        OUTPUT / "story.json"
    )

    quality = load_json(
        OUTPUT / "quality_report.json"
    )

    if quality.get(
        "technical_approved"
    ) is not True:

        raise RuntimeError(
            "Cannot save: QC not passed"
        )

    result = find_duplicate(
        story["title"],
        story["source_url"]
    )

    if result["duplicate"]:

        print("Story already recorded")
        return

    history = load_history()

    identity = (
        normalize(story["title"])
        + "|"
        + normalize_url(
            story["source_url"]
        )
    )

    story_id = hashlib.sha256(
        identity.encode("utf-8")
    ).hexdigest()[:16]

    record = {
        "id": story_id,
        "title": story["title"],
        "category": story.get(
            "category", ""
        ),
        "source": story.get(
            "source", ""
        ),
        "source_url": story["source_url"],
        "created_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "status": "produced",
        "facebook_published": False,
        "youtube_published": False
    }

    history["stories"].append(record)

    temporary = HISTORY.with_suffix(
        ".tmp"
    )

    temporary.write_text(
        json.dumps(
            history,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    temporary.replace(HISTORY)

    print("STORY SAVED TO MEMORY")
    print(
        "Total stories:",
        len(history["stories"])
    )


if __name__ == "__main__":

    print("=" * 45)
    print("STORY 60 MEMORY ENGINE V1")
    print("=" * 45)

    if len(sys.argv) != 2:

        raise SystemExit(
            "Usage: python memory.py check|save"
        )

    if sys.argv[1] == "check":

        check_story()

    elif sys.argv[1] == "save":

        save_story()

    else:

        raise SystemExit(
            "Unknown command"
        )
