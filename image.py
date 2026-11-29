import torch
from diffusers import StableDiffusionPipeline
from pathlib import Path

Path("output").mkdir(exist_ok=True)

print("Loading AI image model...")

pipe = StableDiffusionPipeline.from_pretrained(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    torch_dtype=torch.float32
)

pipe = pipe.to("cpu")
pipe.enable_attention_slicing()

prompt = """
Cute fluffy little squirrel,
wearing a tiny red scarf,
holding a glowing magical sunflower seed,
enchanted forest,
cinematic 3D cartoon illustration,
beautiful golden lighting,
expressive eyes,
detailed environment,
high quality animated movie aesthetic
"""

negative_prompt = """
blurry, ugly, low quality, distorted,
bad anatomy, extra limbs, text, watermark
"""

print("Generating 3D illustration...")

image = pipe(
    prompt=prompt,
    negative_prompt=negative_prompt,
    width=288,
    height=512,
    num_inference_steps=15,
    guidance_scale=7.5
).images[0]

image.save("output/scene_01.png")

print("Image generated successfully!")
