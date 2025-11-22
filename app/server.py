# app/server.py
import os
import json
import faiss
import numpy as np
from tempfile import NamedTemporaryFile
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.model import image_to_embedding  # your CLIP loader
from fastapi.responses import RedirectResponse

app = FastAPI(title="PeTrack")

# CORS - include Vite dev port and whatever host you use
origins = [
    "http://localhost:5173",   # Vite default
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Safe static mount (production)
dist_path = "frontend/dist"
if os.path.isdir(dist_path):
    app.mount("/", StaticFiles(directory=dist_path, html=True), name="frontend")
else:
    print(f"Warning: '{dist_path}' not found — frontend will not be served. Run 'cd frontend && npm run build'.")

# Make sure your pets folder is served for images
pets_dir = "data/pets"
if os.path.isdir(pets_dir):
    app.mount("/static", StaticFiles(directory=pets_dir), name="static")
else:
    print(f"Warning: '{pets_dir}' not found — static pet images will not be available.")

# Load faiss index + metadata (fail early with friendly error)
INDEX_PATH = "index/petrack.index"
META_PATH = "index/metadata.json"
if not os.path.isfile(INDEX_PATH) or not os.path.isfile(META_PATH):
    print("Warning: FAISS index or metadata missing. Make sure scripts/build_index.py was run.")
    index = None
    metadata = []
else:
    index = faiss.read_index(INDEX_PATH)
    metadata = json.load(open(META_PATH))

@app.get("/")
def root():
    # when frontend mounted, StaticFiles will serve index.html, but keep redirect for clarity
    if os.path.isdir(dist_path):
        return RedirectResponse(url="/index.html")
    return {"msg": "PeTrack API running. Frontend not built."}

@app.post("/search")
async def search_pet(file: UploadFile = File(...), k: int = 5):
    if index is None:
        return {"error": "Index not loaded. Build the index with scripts/build_index.py."}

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
