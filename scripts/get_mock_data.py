from datasets import load_dataset
import os

dataset = load_dataset("cats_vs_dogs")

output_dir = "data/pets"
os.makedirs(output_dir, exist_ok=True)

LIMIT = 200

count = 0
for item in dataset["train"]:
    img = item["image"]   # already a PIL Image
    filename = f"pet_{count}.jpg"
    img.save(os.path.join(output_dir, filename))
    count += 1

    if count >= LIMIT:
        break

print(f"Saved {count} images to {output_dir}")
