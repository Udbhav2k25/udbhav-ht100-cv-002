from fastapi import FastAPI, UploadFile, File
import faiss, json, numpy as np
from app.model import image_to_embedding
from tempfile import NamedTemporaryFile

app = FastAPI()

index = faiss.read_index("index/petrack.index")
metadata = json.load(open("index/metadata.json"))

@app.post("/search")
async def search_pet(file: UploadFile = File(...), k: int = 5):
    tmp = NamedTemporaryFile(delete=False)
    tmp.write(await file.read())
    tmp.flush()

    emb = image_to_embedding(tmp.name).astype("float32").reshape(1, -1)
    scores, ids = index.search(emb, k)

    results = []
    for score, idx in zip(scores[0], ids[0]):
        results.append({
            "file": metadata[idx]["file"],
            "score": float(score)
        })

    return {"results": results}
