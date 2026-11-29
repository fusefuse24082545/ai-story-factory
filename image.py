import torch
from pathlib import Path
from diffusers import StableDiffusionPipeline
from diffusers import DPMSolverMultistepScheduler

torch.set_num_threads(2)

Path("output").mkdir(exist_ok=True)

print("Loading DreamShaper 8...")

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
)

pipe = pipe.to("cpu")
pipe.enable_attention_slicing()

prompt = """
(masterpiece, best quality),
3D animated movie still,
wide shot, full body, centered composition,
one adorable baby squirrel,
fluffy brown fur, cream belly,
big expressive eyes, red scarf,
holding a small glowing golden seed,
standing in a magical enchanted forest,
beautiful flowers and mushrooms,
soft cinematic lighting,
warm golden sunlight,
volumetric lighting,
smooth 3D cartoon rendering,
beautiful fantasy environment,
heartwarming atmosphere
"""

negative_prompt = """
worst quality, low quality,
cropped, out of frame, close-up,
deformed, ugly, scary,
bad anatomy, extra limbs,
duplicate animals, mutated hands,
distorted face, realistic photograph,
oversaturated, blurry,
text, watermark, logo
"""

generator = torch.Generator(
    device="cpu"
).manual_seed(42)

print("Generating cinematic cartoon...")

image = pipe(
    prompt=prompt,
    negative_prompt=negative_prompt,
    width=504,
    height=896,
    num_inference_steps=28,
    guidance_scale=7.0,
    generator=generator
).images[0]

image.save("output/scene_01.png")

print("Image generated successfully!")
