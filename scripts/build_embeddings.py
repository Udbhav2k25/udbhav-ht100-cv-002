import os, json
import numpy as np
from app.model import image_to_embedding

PET_DIR = "data/pets"
EMB_DIR = "embeddings"

os.makedirs(EMB_DIR, exist_ok=True)

metadata = []

for filename in os.listdir(PET_DIR):
    if not filename.lower().endswith((".jpg", ".png", ".jpeg", ".webp")):
        continue

    path = os.path.join(PET_DIR, filename)
    emb = image_to_embedding(path)

    emb_path = os.path.join(EMB_DIR, filename + ".npy")
    np.save(emb_path, emb)

    metadata.append({"file": filename, "embedding": emb_path})

json.dump(metadata, open("embeddings/metadata.json", "w"), indent=2)
print("Done generating embeddings!")
