import json
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from models import ChatInput, ChatResponse, ChatSource
import database
from services.rag_service import answer_question, stream_answer

router = APIRouter()


@router.post("/chat", response_model=ChatResponse)
async def send_chat(body: ChatInput):
    row = await database.get_analysis(body.analysis_id)
    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found")

    video_a_title = "Video A (YouTube)"
    video_b_title = "Video B (Instagram)"

    if row.get("video_a"):
        va = row["video_a"]
        if isinstance(va, str):
            va = json.loads(va)
        video_a_title = f"Video A: {va.get('title') or va.get('creator', 'YouTube Video')}"

    if row.get("video_b"):
        vb = row["video_b"]
        if isinstance(vb, str):
            vb = json.loads(vb)
        video_b_title = f"Video B: {vb.get('creator', 'Instagram Reel')}"

    response_text, sources = await answer_question(
        analysis_id=body.analysis_id,
        question=body.message,
        history=body.history or [],
        video_a_title=video_a_title,
        video_b_title=video_b_title,
    )

    return ChatResponse(response=response_text, sources=sources)


@router.post("/chat/stream")
async def stream_chat(body: ChatInput):
    row = await database.get_analysis(body.analysis_id)
    if not row:
        raise HTTPException(status_code=404, detail="Analysis not found")

    video_a_title = "Video A (YouTube)"
    video_b_title = "Video B (Instagram)"

    if row.get("video_a"):
        va = row["video_a"]
        if isinstance(va, str):
            va = json.loads(va)
        video_a_title = f"Video A: {va.get('title') or va.get('creator', 'YouTube Video')}"

    if row.get("video_b"):
        vb = row["video_b"]
        if isinstance(vb, str):
            vb = json.loads(vb)
        video_b_title = f"Video B: {vb.get('creator', 'Instagram Reel')}"

    async def event_generator():
        try:
            async for chunk in stream_answer(
                analysis_id=body.analysis_id,
                question=body.message,
                history=body.history or [],
                video_a_title=video_a_title,
                video_b_title=video_b_title,
            ):
                if chunk.startswith("__SOURCES__:"):
                    # Send sources as a special SSE event
                    sources_json = chunk[len("__SOURCES__:"):]
                    yield f"event: sources\ndata: {sources_json}\n\n"
                else:
                    # Stream text tokens
                    yield f"data: {chunk}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"event: error\ndata: {str(e)}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
