"""LangChain RAG service using Gemini 2.5 Flash with memory and source citations."""
import asyncio
from typing import List, AsyncIterator
from models import ChatMessage, ChatSource
from services.embedding_service import embed_query
from services.qdrant_service import search_similar
from config import GEMINI_API_KEY, QDRANT_COLLECTION, GEMINI_MODEL


def _build_context(similar_chunks: List[dict]) -> tuple[str, List[ChatSource]]:
    """Build context string and source list from retrieved chunks."""
    sources = []
    context_parts = []

    for chunk in similar_chunks:
        video = chunk.get("video", "A")
        chunk_id = chunk.get("chunk_id", "")
        timestamp = chunk.get("timestamp", "00:00-00:12")
        text = chunk.get("text", "")

        source = ChatSource(
            video=video,
            chunk_id=chunk_id,
            timestamp=timestamp,
            content=text[:200] if text else None,
        )
        sources.append(source)
        context_parts.append(
            f"[Video {video} | {chunk_id} | {timestamp}]\n{text}"
        )

    context = "\n\n---\n\n".join(context_parts)
    return context, sources


def _build_messages(
    question: str,
    context: str,
    history: List[ChatMessage],
    video_a_info: str,
    video_b_info: str,
) -> List[dict]:
    """Build the message list for the Gemini model."""
    system_prompt = f"""You are CompiSMART, an expert AI analyst comparing two short-form videos.

Video A (YouTube): {video_a_info}
Video B (Instagram): {video_b_info}

You have access to transcript excerpts from both videos. Use them to give specific, evidence-based answers.
Always cite your sources using the format: [Video A/B | chunk_id | timestamp].
Be concise but insightful. Focus on actionable insights for content creators."""

    messages = [{"role": "user", "parts": [system_prompt]}]
    messages.append({"role": "model", "parts": ["Understood. I'm ready to analyze both videos with specific evidence-based insights."]})

    # Add conversation history
    for msg in history[-6:]:  # Keep last 6 messages for context
        role = "user" if msg.role == "user" else "model"
        messages.append({"role": role, "parts": [msg.content]})

    # Add current question with retrieved context
    user_message = f"""Retrieved context from video transcripts:
{context}

---

Question: {question}

Please answer based on the transcript evidence above. Cite sources where applicable."""

    messages.append({"role": "user", "parts": [user_message]})
    return messages


async def answer_question(
    analysis_id: str,
    question: str,
    history: List[ChatMessage],
    video_a_title: str = "Video A (YouTube)",
    video_b_title: str = "Video B (Instagram)",
) -> tuple[str, List[ChatSource]]:
    """Answer a question using RAG, returning response text and sources."""
    # Get query embedding
    query_embedding = await embed_query(question)

    # Retrieve similar chunks from Qdrant
    similar_chunks = search_similar(
        collection_name=QDRANT_COLLECTION,
        query_embedding=query_embedding,
        analysis_id=analysis_id,
        top_k=6,
    )

    context, sources = _build_context(similar_chunks)

    if not context:
        context = "No transcript data available for these videos."

    messages = _build_messages(question, context, history, video_a_title, video_b_title)

    # Call Gemini
    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL)

    response = await asyncio.get_event_loop().run_in_executor(
        None,
        lambda: model.generate_content(messages)
    )

    return response.text, sources


async def stream_answer(
    analysis_id: str,
    question: str,
    history: List[ChatMessage],
    video_a_title: str = "Video A (YouTube)",
    video_b_title: str = "Video B (Instagram)",
) -> AsyncIterator[str]:
    """Stream an answer using Gemini SSE, yielding text chunks."""
    # Get query embedding
    query_embedding = await embed_query(question)

    # Retrieve similar chunks
    similar_chunks = search_similar(
        collection_name=QDRANT_COLLECTION,
        query_embedding=query_embedding,
        analysis_id=analysis_id,
        top_k=6,
    )

    context, sources = _build_context(similar_chunks)
    if not context:
        context = "No transcript data available for these videos."

    messages = _build_messages(question, context, history, video_a_title, video_b_title)

    import google.generativeai as genai
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel(GEMINI_MODEL)

    # Yield sources metadata first as a special event
    import json
    sources_data = [s.model_dump() for s in sources]
    yield f"__SOURCES__:{json.dumps(sources_data)}"

    # Stream tokens
    response = await asyncio.get_event_loop().run_in_executor(
        None,
        lambda: model.generate_content(messages, stream=True)
    )

    for chunk in response:
        if chunk.text:
            yield chunk.text
