import json
import numpy as np
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

print("Loading embedding model...")
model = SentenceTransformer(MODEL_NAME)

with open("chunks.json", "r", encoding="utf-8") as file:
    chunks = json.load(file)

texts = [chunk["text"] for chunk in chunks]

print(f"Generating embeddings for {len(texts)} chunks...")

embeddings = model.encode(
    texts,
    show_progress_bar=True,
    normalize_embeddings=True
)

np.save("embeddings.npy", embeddings)

metadata = {
    "model": MODEL_NAME,
    "total_chunks": len(chunks),
    "embedding_dimensions": int(embeddings.shape[1])
}

with open("embedding_metadata.json", "w", encoding="utf-8") as file:
    json.dump(metadata, file, indent=4)

print("\nEmbedding generation completed!")
print("Total chunks:", len(chunks))
print("Embedding shape:", embeddings.shape)
print("Metadata saved successfully!")
