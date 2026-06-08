import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from config import Config


class EmbeddingEngine:
    def __init__(self, config=Config):
        self.config = config
        self.model = None

        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer(self.config.LOCAL_EMBEDDING_MODEL)
            print("✅ SentenceTransformer loaded successfully")
        except Exception as e:
            print("⚠️ SentenceTransformer not loaded. Using fallback embedding.", e)
            self.model = None

    def encode(self, text: str):
        text = text or ""

        if self.model:
            return self.model.encode([text], normalize_embeddings=True)[0]

        return self._fallback_vector(text)

    def similarity(self, text_a: str, text_b: str) -> float:
        vec_a = self.encode(text_a).reshape(1, -1)
        vec_b = self.encode(text_b).reshape(1, -1)

        sim = cosine_similarity(vec_a, vec_b)[0][0]
        sim = max(0, min(float(sim), 1))

        return round(sim * 100, 2)

    def _fallback_vector(self, text: str):
        tokens = text.lower().split()
        vec = np.zeros(384)

        for token in tokens:
            idx = abs(hash(token)) % 384
            vec[idx] += 1

        norm = np.linalg.norm(vec)
        return vec / norm if norm else vec