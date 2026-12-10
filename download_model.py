"""Runs once during the Render build so the model is already on disk at runtime."""
from pathlib import Path

from fastembed import TextEmbedding

cache = Path(__file__).resolve().parent / "model_cache"
model = TextEmbedding(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    cache_dir=str(cache),
)
vec = list(model.embed(["warm up"]))[0]
print("Model ready, embedding size:", len(vec))
