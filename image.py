
import os
import json
import time
import math
import random

from pathlib import Path
from datetime import datetime, timezone

import torch

from PIL import Image, ImageDraw
from diffusers import (
    StableDiffusionPipeline,
    LCMScheduler
)

OUTPUT = Path("output")
IMAGES = OUTPUT / "images"

IMAGES.mkdir(
    parents=True,
    exist_ok=True
)

MODEL = "Lykon/dreamshaper-8"
LORA = "latent-consistency/lcm-lora-sdv1-5"

WIDTH = 432
HEIGHT = 768
STEPS = 4
GUIDANCE = 1.5

print("=" * 50)
print("STORY 60 IMAGE ENGINE V3")
print("LCM + SAFE FALLBACK")
print("=" * 50)

started = time.time()

torch.set_num_threads(
    min(4, os.cpu_count() or 2)
)

story = json.loads(
    (OUTPUT / "story.json").read_text(
        encoding="utf-8"
    )
)

scenes = story["scenes"]

if len(scenes) != 8:
    raise RuntimeError("Expected 8 scenes")

print("Loading DreamShaper model...")

pipe = StableDiffusionPipeline.from_pretrained(
    MODEL,
    torch_dtype=torch.float32
)

pipe.scheduler = LCMScheduler.from_config(
    pipe.scheduler.config
)

print("Loading LCM acceleration...")

pipe.load_lora_weights(LORA)
pipe.fuse_lora()
pipe.to("cpu")

if pipe.safety_checker is None:
    raise RuntimeError(
        "Safety checker is unavailable"
    )

print("Image engine ready")

NEGATIVE = (
    "low quality, blurry, distorted, "
    "bad anatomy, text, watermark, "
    "nudity, explicit content, "
    "graphic violence, gore"
)


def create_fallback(number):

    rng = random.Random(2026 + number)

    image = Image.new(
        "RGB",
        (WIDTH, HEIGHT),
        (8, 10, 18)
    )

    draw = ImageDraw.Draw(image)

    # Dark cinematic gradient

    for y in range(HEIGHT):

        ratio = y / HEIGHT

        color = (
            int(8 + ratio * 18),
            int(10 + ratio * 12),
            int(18 + ratio * 15)
        )

        draw.line(
            (0, y, WIDTH, y),
            fill=color
        )

    # Subtle documentary particles

    for _ in range(180):

        x = rng.randint(0, WIDTH - 1)
        y = rng.randint(0, HEIGHT - 1)

        brightness = rng.randint(35, 120)

        draw.ellipse(
            (x, y, x + 2, y + 2),
            fill=(
                brightness,
                brightness,
                brightness
            )
        )

    # Abstract cinematic rings

    cx = WIDTH // 2
    cy = HEIGHT // 2

    for radius in range(40, 210, 22):

        draw.ellipse(
            (
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius
            ),
            outline=(65, 25, 35),
            width=1
        )

    # Signal-red accent

    for radius in [110, 145, 180]:

        draw.arc(
            (
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius
            ),
            start=25 + number * 10,
            end=155 + number * 10,
            fill=(210, 35, 48),
            width=3
        )

    # Central abstract light

    for radius in range(55, 0, -1):

        strength = 1 - radius / 55

        draw.ellipse(
            (
                cx - radius,
                cy - radius,
                cx + radius,
                cy + radius
            ),
            fill=(
                int(30 + strength * 140),
                int(12 + strength * 25),
                int(20 + strength * 30)
            )
        )

    return image


reports = []

for scene in scenes:

    number = int(scene["scene"])

    scene_started = time.time()

    print("=" * 45)
    print(f"Generating scene {number}/8")

    prompt = (
        str(scene["image_prompt"])
        + ", cinematic documentary illustration, "
        "educational, non-graphic, "
        "professional composition, "
        "vertical 9:16, detailed lighting"
    )

    output_file = IMAGES / (
        f"scene_{number:02d}.png"
    )

    generator = torch.Generator(
        device="cpu"
    ).manual_seed(2026 + number)

    with torch.inference_mode():

        result = pipe(
            prompt=prompt,
            negative_prompt=NEGATIVE,
            width=WIDTH,
            height=HEIGHT,
            num_inference_steps=STEPS,
            guidance_scale=GUIDANCE,
            generator=generator
        )

    flags = result.nsfw_content_detected

    blocked = (
        flags is None
        or any(flags)
    )

    if blocked:

        print(
            f"WARNING: Scene {number} "
            "blocked by safety checker"
        )

        print(
            "Using safe abstract "
            "documentary graphic"
        )

        image = create_fallback(number)

        mode = "safe_fallback"
        visual_type = "abstract_graphic"

    else:

        image = result.images[0]

        mode = "lcm_generated"

        visual_type = scene.get(
            "visual_type",
            "ai_illustration"
        )

    image.save(output_file)

    elapsed = round(
        time.time() - scene_started,
        2
    )

    reports.append({
        "scene": number,
        "file": str(output_file),
        "width": WIDTH,
        "height": HEIGHT,
        "steps": STEPS,
        "generation_seconds": elapsed,
        "mode": mode,
        "safety_blocked": blocked,
        "visual_type": visual_type
    })

    print(f"Saved: {output_file}")
    print(f"Mode: {mode}")
    print(f"Generation time: {elapsed}s")

fallback_count = sum(
    item["mode"] == "safe_fallback"
    for item in reports
)

report = {
    "engine": "STORY60 Image Engine V3",
    "model": MODEL,
    "acceleration": "LCM LoRA",
    "safety_checker_enabled": True,
    "total_images": len(reports),
    "generated_images": (
        len(reports) - fallback_count
    ),
    "fallback_images": fallback_count,
    "total_seconds": round(
        time.time() - started, 2
    ),
    "human_review_required": True,
    "created_at": datetime.now(
        timezone.utc
    ).isoformat(),
    "images": reports
}

(OUTPUT / "image_report.json").write_text(
    json.dumps(
        report,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("=" * 50)
print("IMAGE PRODUCTION COMPLETED")
print("=" * 50)

print(f"Total images: {len(reports)}")
print(f"AI images: {len(reports) - fallback_count}")
print(f"Fallback images: {fallback_count}")
print(f"Total time: {report['total_seconds']}s")
