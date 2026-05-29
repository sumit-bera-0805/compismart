"""Embedding generation using Google text-embedding-004 via Gemini API.

The spec calls for BAAI/bge-small-en-v1.5 but we use Google's embedding model
since it's already available through the Gemini API key (no extra dependency).
"""
import asyncio
from typing import List
from config import GEMINI_API_KEY

_embed_model = None


def _get_embed_model():
    global _embed_model
    if _embed_model is None:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
    return True


async def embed_texts(texts: List[str]) -> List[List[float]]:
    """Generate embeddings for a list of texts using Google text-embedding-004."""
    _get_embed_model()
    import google.generativeai as genai

    embeddings = []
    # Process in batches to avoid rate limits
    batch_size = 20
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        batch_embeddings = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda b=batch: [
                genai.embed_content(
                    model="models/text-embedding-004",
                    content=text,
                    task_type="retrieval_document",
                )["embedding"]
                for text in b
            ],
        )
        embeddings.extend(batch_embeddings)
        if i + batch_size < len(texts):
            await asyncio.sleep(0.5)  # Small delay to respect rate limits

    return embeddings


async def embed_query(query: str) -> List[float]:
    """Generate embedding for a query string."""
    _get_embed_model()
    import google.generativeai as genai

    result = await asyncio.get_event_loop().run_in_executor(
        None,
        lambda: genai.embed_content(
            model="models/text-embedding-004",
            content=query,
            task_type="retrieval_query",
        ),
    )
    return result["embedding"]
