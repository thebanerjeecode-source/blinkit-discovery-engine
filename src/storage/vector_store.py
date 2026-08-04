import math
import logging
from typing import List, Dict, Any, Tuple
from collections import Counter
from src.preprocessing.normalizer import ProcessedFeedbackItem

logger = logging.getLogger(__name__)

class SimpleVectorStore:
    """Lightweight in-memory Vector Store & Hybrid Retriever using TF-IDF vector embeddings & cosine similarity."""
    def __init__(self):
        self.documents: List[ProcessedFeedbackItem] = []
        self.doc_vectors: List[Dict[str, float]] = []
        self.idf: Dict[str, float] = {}

    def _tokenize(self, text: str) -> List[str]:
        return [w.lower() for w in text.split() if len(w) > 2]

    def build_index(self, items: List[ProcessedFeedbackItem]):
        self.documents = items
        self.doc_vectors = []
        df = Counter()
        N = len(items)

        if N == 0:
            logger.warning("Empty candidate item list passed to VectorStore.")
            return

        # Tokenize and calculate Document Frequencies
        doc_tokens = []
        for item in items:
            tokens = self._tokenize(item.cleaned_text)
            doc_tokens.append(tokens)
            unique_terms = set(tokens)
            for term in unique_terms:
                df[term] += 1

        # Calculate Inverse Document Frequency (IDF)
        self.idf = {term: math.log((N + 1) / (freq + 1)) + 1.0 for term, freq in df.items()}

        # Build TF-IDF vectors
        for tokens in doc_tokens:
            tf = Counter(tokens)
            vec = {term: count * self.idf.get(term, 1.0) for term, count in tf.items()}
            # Normalize vector
            norm = math.sqrt(sum(v ** 2 for v in vec.values())) or 1.0
            norm_vec = {term: v / norm for term, v in vec.items()}
            self.doc_vectors.append(norm_vec)

        logger.info(f"Successfully built vector index for {N} documents.")

    def search(self, query: str, top_k: int = 10) -> List[Tuple[ProcessedFeedbackItem, float]]:
        q_tokens = self._tokenize(query)
        if not q_tokens or not self.documents:
            return []

        q_tf = Counter(q_tokens)
        q_vec = {term: count * self.idf.get(term, 1.0) for term, count in q_tf.items()}
        q_norm = math.sqrt(sum(v ** 2 for v in q_vec.values())) or 1.0
        q_norm_vec = {term: v / q_norm for term, v in q_vec.items()}

        scores = []
        for idx, doc_vec in enumerate(self.doc_vectors):
            score = sum(q_norm_vec.get(term, 0.0) * val for term, val in doc_vec.items())
            if score > 0.0:
                scores.append((self.documents[idx], score))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_k]
