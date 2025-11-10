from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List


class LocalEmbedder:
    def __init__(self, model_name: str = 'all-MiniLM-L6-v2'):
        """
        Initialize local embedding model.

        Popular models:
        - 'all-MiniLM-L6-v2' (384 dimensions, fast)
        - 'all-mpnet-base-v2' (768 dimensions, better quality)
        - 'multi-qa-MiniLM-L6-cos-v1' (384 dimensions, good for Q&A)
        """
        print("Loading local embedding model...")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        print(f"✅ Loaded local embedding model: {model_name}")
        print(f"   Embedding dimension: {self.dimension}")

    def get_embedding(self, text: str) -> List[float]:
        """Generate embedding using local model."""
        text = text.replace("\n", " ").strip()
        embedding = self.model.encode([text])[0]
        return embedding.tolist()

    def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        cleaned_texts = [text.replace("\n", " ").strip() for text in texts]
        embeddings = self.model.encode(cleaned_texts)
        return [embedding.tolist() for embedding in embeddings]


# Usage
embedder = LocalEmbedder()
embedding = embedder.get_embedding("What is machine learning?")
print(f"Embedding length: {len(embedding)}")
