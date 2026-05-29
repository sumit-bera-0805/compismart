import uuid
import asyncio
from datetime import datetime
from fastapi import APIRouter, HTTPException, BackgroundTasks
from models import AnalysisInput, VideoAnalysis, AnalysisStatus
import database
from services.youtube_service import fetch_youtube_metadata
from services.instagram_service import fetch_instagram_metadata
from services.transcript_service import (
    get_youtube_transcript,
    transcript_to_text,
    chunk_transcript,
)
from services.embedding_service import embed_texts
from services.qdrant_service import store_chunks
from config import QDRANT_COLLECTION

router = APIRouter()


def _row_to_analysis(row: dict) -> VideoAnalysis:
    import json
    video_a = None
    video_b = None
    if row.get("video_a"):
        from models import VideoMetadata
        raw_a = row["video_a"]
        if isinstance(raw_a, str):
            raw_a = json.loads(raw_a)
        video_a = VideoMetadata(**raw_a)
    if row.get("video_b"):
        from models import VideoMetadata
        raw_b = row["video_b"]
        if isinstance(raw_b, str):
            raw_b = json.loads(raw_b)
        video_b = VideoMetadata(**raw_b)

    created_at = row.get("created_at")
    if hasattr(created_at, "isoformat"):
        created_at = created_at.isoformat()
    else:
        created_at = str(created_at)

    return VideoAnalysis(
        id=str(row["id"]),
        youtube_url=row["youtube_url"],
        instagram_url=row["instagram_url"],
        video_a=video_a,
        video_b=video_b,
        status=row["status"],
        error_message=row.get("error_message"),
        created_at=created_at,
    )


async def _process_analysis(analysis_id: str, youtube_url: str, instagram_url: str):
    """Background task: extract metadata, transcripts, embeddings."""
    try:
        # Fetch metadata in parallel
        yt_task = fetch_youtube_metadata(youtube_url)
        ig_task = fetch_instagram_metadata(instagram_url)
        video_a, video_b = await asyncio.gather(yt_task, ig_task, return_exceptions=True)

        errors = []
        if isinstance(video_a, Exception):
            errors.append(f"YouTube error: {video_a}")
            video_a = None
        if isinstance(video_b, Exception):
            errors.append(f"Instagram error: {video_b}")
            video_b = None

        if video_a is None and video_b is None:
            await database.update_analysis(
                analysis_id,
                status="error",
                error_message="; ".join(errors) or "Failed to fetch both videos",
            )
            return

        # Get YouTube transcript and store embeddings
        if video_a is not None:
            try:
                transcript = await get_youtube_transcript(youtube_url)
                if transcript:
                    text = transcript_to_text(transcript)
                    chunks = chunk_transcript(text)
                    if chunks:
                        texts = [c["text"] for c in chunks]
                        embeddings = await embed_texts(texts)
                        store_chunks(
                            QDRANT_COLLECTION,
                            chunks,
                            embeddings,
                            analysis_id,
                            "A",
                            "youtube",
                        )
                        video_a.transcript_available = True
            except Exception:
                pass  # Transcript is optional

        # Store Instagram caption as transcript if available
        if video_b is not None:
            try:
                caption = video_b.title or ""
                if caption:
                    chunks = chunk_transcript(caption)
                    if chunks:
                        texts = [c["text"] for c in chunks]
                        embeddings = await embed_texts(texts)
                        store_chunks(
                            QDRANT_COLLECTION,
                            chunks,
                            embeddings,
                            analysis_id,
                            "B",
                            "instagram",
                        )
                        video_b.transcript_available = True
            except Exception:
                pass

        await database.update_analysis(
            analysis_id,
            status="complete",
            video_a=video_a.model_dump() if video_a else None,
            video_b=video_b.model_dump() if video_b else None,
            error_message="; ".join(errors) if errors else None,
        )

    except Exception as e:
        await database.update_analysis(
            analysis_id,
            status="error",
            error_message=str(e),
        )


@router.post("/analyze", response_model=VideoAnalysis)
async def start_analysis(body: AnalysisInput, background_tasks: BackgroundTasks):
    analysis_id = str(uuid.uuid4())
    row = await database.create_analysis(analysis_id, body.youtube_url, body.instagram_url)
    background_tasks.add_task(
        _process_analysis, analysis_id, body.youtube_url, body.instagram_url
    )
    return _row_to_analysis(row)


@router.get("/analyses", response_model=list[VideoAnalysis])
async def list_analyses(limit: int = 10):
    rows = await database.list_analyses(limit=limit)
    return [_row_to_analysis(r) for r in rows]


@router.get("/analyses/{analysis_id}", response_model=VideoAnalysis)
async def get_analysis(analysis_id: str):
    row = await database.get_analysis(analysis_id)
    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return _row_to_analysis(row)
