import json
import torch
from pathlib import Path
from diffusers import StableDiffusionPipeline
from diffusers import DPMSolverMultistepScheduler

torch.set_num_threads(2)

output = Path("output/images")
output.mkdir(parents=True, exist_ok=True)

with open("output/story.json", encoding="utf-8") as file:
    story = json.load(file)

print("Loading documentary image model...")

pipe = StableDiffusionPipeline.from_pretrained(
    "Lykon/dreamshaper-8",
    torch_dtype=torch.float32
)

pipe.scheduler = DPMSolverMultistepScheduler.from_config(
    pipe.scheduler.config,
    algorithm_type="dpmsolver++",
    solver_order=2,
    final_sigmas_type="zero",
    use_karras_sigmas=True
)

pipe = pipe.to("cpu")
pipe.enable_attention_slicing()

negative_prompt = """
cartoon, anime, childish illustration,
low quality, blurry, distorted,
oversaturated colors, bad composition,
cropped subject, text, letters,
watermark, logo
"""

scenes = story["scenes"]

for scene in scenes:
    number = scene["scene"]

    prompt = (
        scene["image_prompt"]
        + ", cinematic documentary, photorealistic,"
        + " realistic textures, dramatic lighting,"
        + " wide composition, high detail,"
        + " professional film still"
    )

    print(f"Generating scene {number}/{len(scenes)}")

    generator = torch.Generator(
        device="cpu"
    ).manual_seed(2026 + number)

    result = pipe(
        prompt=prompt,
        negative_prompt=negative_prompt,
        width=432,
        height=768,
        num_inference_steps=25,
        guidance_scale=7.0,
        generator=generator
    )

    if result.nsfw_content_detected and result.nsfw_content_detected[0]:
        raise RuntimeError(f"Scene {number} blocked")

    image = result.images[0]

    filename = output / f"scene_{number:02d}.png"

    image.save(filename)

    print(f"Saved: {filename}")

print("All documentary images completed!")

