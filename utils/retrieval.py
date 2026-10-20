
import numpy as np
from sentence_transformers import SentenceTransformer
from functools import lru_cache


@lru_cache(maxsize=1)
def get_embedding_model():
    return SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )


def build_index(chunks):
    model = get_embedding_model()

    embeddings = model.encode(
        chunks,
        normalize_embeddings=True
    )

    return np.asarray(embeddings)


def retrieve_chunks(
    question,
    chunks,
    embeddings,
    top_k=3,
    min_score=0.35,
):
    if not chunks or len(embeddings) == 0:
        return []

    model = get_embedding_model()

    query_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )[0]

    scores = embeddings @ query_embedding

    # Rank chunks from most to least similar
    indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for i in indices:
        score = float(scores[i])

        # Keep only chunks above the threshold
        if score >= min_score:
            results.append({
                "text": chunks[i],
                "score": score
            })

    return results
