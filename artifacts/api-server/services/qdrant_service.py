"""Qdrant vector store service.

Uses in-memory Qdrant client for development.
Set QDRANT_URL + QDRANT_API_KEY env vars to use Qdrant Cloud for persistence.
"""
from typing import List, Dict, Optional
from config import QDRANT_URL, QDRANT_API_KEY, QDRANT_COLLECTION

_client = None
_vector_size = 768  # Google text-embedding-004 dimension


def get_client():
    global _client
    if _client is None:
        from qdrant_client import QdrantClient
        if QDRANT_URL:
            _client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY or None)
        else:
            # In-memory mode for development
            _client = QdrantClient(":memory:")
    return _client


def ensure_collection(collection_name: str):
    """Create collection if it doesn't exist."""
    from qdrant_client.models import Distance, VectorParams
    client = get_client()
    existing = [c.name for c in client.get_collections().collections]
    if collection_name not in existing:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(size=_vector_size, distance=Distance.COSINE),
        )


def store_chunks(
    collection_name: str,
    chunks: List[Dict],
    embeddings: List[List[float]],
    analysis_id: str,
    video_label: str,  # "A" or "B"
    platform: str,
):
    """Store transcript chunks with embeddings in Qdrant."""
    from qdrant_client.models import PointStruct
    client = get_client()
    ensure_collection(collection_name)

    points = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        point_id = abs(hash(f"{analysis_id}_{video_label}_{chunk['chunk_id']}")) % (10**15)
        points.append(
            PointStruct(
                id=point_id,
                vector=embedding,
                payload={
                    "analysis_id": analysis_id,
                    "video": video_label,
                    "platform": platform,
                    "chunk_id": f"{video_label}_{chunk['chunk_id']}",
                    "text": chunk["text"],
                    "start_word": chunk.get("start_word", 0),
                    "timestamp": _words_to_timestamp(chunk.get("start_word", 0)),
                },
            )
        )

    if points:
        client.upsert(collection_name=collection_name, points=points)


def search_similar(
    collection_name: str,
    query_embedding: List[float],
    analysis_id: str,
    top_k: int = 5,
) -> List[Dict]:
    """Search for similar chunks in Qdrant."""
    client = get_client()
    try:
        ensure_collection(collection_name)
        from qdrant_client.models import Filter, FieldCondition, MatchValue
        results = client.search(
            collection_name=collection_name,
            query_vector=query_embedding,
            query_filter=Filter(
                must=[FieldCondition(key="analysis_id", match=MatchValue(value=analysis_id))]
            ),
            limit=top_k,
        )
        return [
            {
                "score": r.score,
                "video": r.payload.get("video"),
                "chunk_id": r.payload.get("chunk_id"),
                "text": r.payload.get("text"),
                "timestamp": r.payload.get("timestamp"),
            }
            for r in results
        ]
    except Exception:
        return []


def _words_to_timestamp(word_index: int, words_per_second: float = 2.5) -> str:
    """Rough timestamp estimate based on word position."""
    seconds = int(word_index / words_per_second)
    minutes = seconds // 60
    secs = seconds % 60
    end_seconds = seconds + 12
    end_minutes = end_seconds // 60
    end_secs = end_seconds % 60
    return f"{minutes:02d}:{secs:02d}-{end_minutes:02d}:{end_secs:02d}"
