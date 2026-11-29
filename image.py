import torch
from diffusers import StableDiffusionPipeline
from diffusers import DPMSolverMultistepScheduler
from pathlib import Path

torch.set_num_threads(2)

Path("output").mkdir(exist_ok=True)

print("Loading AI model...")

pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    torch_dtype=torch.float32
)

pipe.scheduler = DPMSolverMultistepScheduler.from_config(
    pipe.scheduler.config
)

pipe = pipe.to("cpu")
pipe.enable_attention_slicing()

prompt = """
A beautiful cinematic 3D animated movie still,
one adorable baby squirrel,
soft fluffy warm brown fur,
large expressive round eyes,
small rounded ears,
wearing a simple red scarf,
holding a glowing golden seed,
standing in an enchanted forest,
full body visible,
centered composition,
soft golden sunlight,
beautiful green plants,
soft shadows,
smooth 3D cartoon rendering,
warm natural colors,
heartwarming atmosphere,
professional animated film quality
"""

negative_prompt = """
ugly, scary, horror, realistic photograph,
deformed face, distorted eyes,
bad anatomy, extra limbs,
duplicate character, cropped body,
oversaturated colors, harsh lighting,
blurry, noise, low quality,
text, watermark, logo
"""

generator = torch.Generator(
    device="cpu"
).manual_seed(2026)

print("Generating high quality image...")

image = pipe(
    prompt=prompt,
    negative_prompt=negative_prompt,
    width=432,
    height=768,
    num_inference_steps=30,
    guidance_scale=7.0,
    generator=generator
).images[0]

image.save("output/scene_01.png")

print("Image generated successfully!")
