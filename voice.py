import json
import asyncio
import edge_tts
from pathlib import Path

VOICE = "th-TH-NiwatNeural"
RATE = "+5%"
PITCH = "-5Hz"

output = Path("output/audio")
output.mkdir(parents=True, exist_ok=True)

with open("output/story.json", encoding="utf-8") as file:
    story = json.load(file)

async def generate_voice():

    scenes = story["scenes"]

    for index, scene in enumerate(scenes):

        number = scene["scene"]
        narration = scene["narration"].strip()

        if index == 0:
            hook = story.get("hook", "").strip()

            if hook and hook not in narration:
                narration = hook + " " + narration

        if not narration:
            raise ValueError(f"Empty narration: {number}")

        filename = output / f"scene_{number:02d}.mp3"

        print(f"Generating voice {number}/{len(scenes)}")

        for attempt in range(3):
            try:
                communicate = edge_tts.Communicate(
                    narration,
                    VOICE,
                    rate=RATE,
                    pitch=PITCH
                )

                await communicate.save(str(filename))
                break

            except Exception:
                if attempt == 2:
                    raise

                await asyncio.sleep(5)

        print(f"Saved: {filename}")

    print("All documentary voices completed!")

asyncio.run(generate_voice())
