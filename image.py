
import os
import json
import time
import torch
from pathlib import Path
from diffusers import StableDiffusionPipeline
from diffusers import LCMScheduler

torch.set_num_threads(
    min(4, os.cpu_count() or 2)
)

MODEL = "Lykon/dreamshaper-8"
LORA = "latent-consistency/lcm-lora-sdv1-5"

WIDTH = 432
HEIGHT = 768
STEPS = 4
GUIDANCE = 1.5

output = Path("output/images")
output.mkdir(parents=True, exist_ok=True)

with open(
    "output/story.json",
    encoding="utf-8"
) as file:
    story = json.load(file)

print("=" * 45)
print("STORY 60 IMAGE ENGINE V2")
print("=" * 45)

started = time.time()

print("Loading DreamShaper 8...")

pipe = StableDiffusionPipeline.from_pretrained(
    MODEL,
    torch_dtype=torch.float32
)

print("Loading LCM acceleration...")

pipe.scheduler = LCMScheduler.from_config(
    pipe.scheduler.config
)

pipe.load_lora_weights(LORA)
pipe.fuse_lora()

pipe = pipe.to("cpu")

negative_prompt = """
cartoon, anime, childish illustration,
low quality, blurry, distorted anatomy,
oversaturated colors, bad composition,
extra limbs, malformed hands,
text, letters, watermark, logo,
artificial plastic textures
"""

scenes = story["scenes"]

report = []

for scene in scenes:

    number = scene["scene"]

    scene_started = time.time()

    prompt = (
        scene["image_prompt"]
        + ", cinematic documentary photography"
        + ", photorealistic environment"
        + ", realistic materials and textures"
        + ", atmospheric depth"
        + ", dramatic natural lighting"
        + ", professional film composition"
        + ", vertical composition"
        + ", high visual impact"
    )

    print(
        f"Generating scene "
        f"{number}/{len(scenes)}"
    )

    generator = torch.Generator(
        device="cpu"
    ).manual_seed(2026 + number)

    with torch.inference_mode():

        result = pipe(
            prompt=prompt,
            negative_prompt=negative_prompt,
            width=WIDTH,
            height=HEIGHT,
            num_inference_steps=STEPS,
            guidance_scale=GUIDANCE,
            generator=generator
        )

    if (
        result.nsfw_content_detected
        and result.nsfw_content_detected[0]
    ):
        raise RuntimeError(
            f"Scene {number} blocked"
        )

    image = result.images[0]

    filename = output / (
        f"scene_{number:02d}.png"
    )

    image.save(filename)

    elapsed = time.time() - scene_started

    report.append({
        "scene": number,
        "file": str(filename),
        "width": WIDTH,
        "height": HEIGHT,
        "steps": STEPS,
        "generation_seconds": round(
            elapsed, 2
        ),
        "visual_type": "AI illustration"
    })

    print(f"Saved: {filename}")
    print(f"Generation time: {elapsed:.2f}s")

total_time = time.time() - started

report_path = Path(
    "output/image_report.json"
)

report_path.write_text(
    json.dumps(
        {
            "model": MODEL,
            "acceleration": LORA,
            "total_images": len(report),
            "total_seconds": round(
                total_time, 2
            ),
            "images": report
        },
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("=" * 45)
print("STORY 60 IMAGES COMPLETED")
print("=" * 45)

print(f"Images: {len(report)}")
print(f"Total time: {total_time / 60:.2f} minutes")
print(f"Report: {report_path}")
