import json
import numpy as np
import faiss
import os

metadata = json.load(open("embeddings/metadata.json"))
embeddings = [np.load(item["embedding"]) for item in metadata]
emb_matrix = np.vstack(embeddings).astype("float32")

index = faiss.IndexFlatIP(emb_matrix.shape[1])
index.add(emb_matrix)

os.makedirs("index", exist_ok=True)
faiss.write_index(index, "index/petrack.index")
json.dump(metadata, open("index/metadata.json", "w"), indent=2)

print("FAISS index created!")
