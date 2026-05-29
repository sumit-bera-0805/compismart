"""Transcript extraction for YouTube and Instagram videos."""
import asyncio
from typing import Optional, List, Dict
from services.youtube_service import extract_video_id


async def get_youtube_transcript(url: str) -> Optional[List[Dict]]:
    """Try multiple methods to get YouTube transcript."""
    video_id = extract_video_id(url)
    if not video_id:
        return None

    # Method 1: youtube-transcript-api
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        transcript = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: YouTubeTranscriptApi.get_transcript(video_id, languages=["en", "en-US", "en-GB"])
        )
        return transcript
    except Exception:
        pass

    # Method 2: yt-dlp subtitles
    try:
        import subprocess
        import json as json_lib
        import tempfile
        import os

        with tempfile.TemporaryDirectory() as tmpdir:
            result = await asyncio.get_event_loop().run_in_executor(
                None,
                lambda: subprocess.run(
                    [
                        "yt-dlp",
                        "--write-auto-sub",
                        "--skip-download",
                        "--sub-format", "vtt",
                        "--output", os.path.join(tmpdir, "%(id)s"),
                        f"https://www.youtube.com/watch?v={video_id}",
                    ],
                    capture_output=True,
                    text=True,
                    timeout=30,
                ),
            )

            vtt_files = [f for f in os.listdir(tmpdir) if f.endswith(".vtt")]
            if vtt_files:
                with open(os.path.join(tmpdir, vtt_files[0])) as f:
                    return _parse_vtt(f.read())
    except Exception:
        pass

    return None


async def get_instagram_caption(item_data: dict) -> Optional[str]:
    """Extract Instagram caption as transcript fallback."""
    caption = item_data.get("caption", "")
    if caption:
        return caption
    return None


def _parse_vtt(vtt_content: str) -> List[Dict]:
    """Parse VTT subtitle file into transcript segments."""
    lines = vtt_content.split("\n")
    segments = []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if "-->" in line:
            time_parts = line.split("-->")
            start = _vtt_time_to_seconds(time_parts[0].strip().split()[0])
            end = _vtt_time_to_seconds(time_parts[1].strip().split()[0])
            i += 1
            text_lines = []
            while i < len(lines) and lines[i].strip():
                text_lines.append(lines[i].strip())
                i += 1
            text = " ".join(text_lines)
            # Remove VTT tags
            import re
            text = re.sub(r"<[^>]+>", "", text)
            if text:
                segments.append({
                    "text": text,
                    "start": start,
                    "duration": end - start
                })
        i += 1
    return segments


def _vtt_time_to_seconds(time_str: str) -> float:
    """Convert VTT timestamp (HH:MM:SS.mmm or MM:SS.mmm) to seconds."""
    parts = time_str.replace(",", ".").split(":")
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    if len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    return float(parts[0])


def transcript_to_text(transcript: List[Dict]) -> str:
    """Convert transcript segments to plain text."""
    return " ".join(seg.get("text", "") for seg in transcript)


def chunk_transcript(transcript_text: str, chunk_size: int = 500, overlap: int = 100) -> List[Dict]:
    """Chunk transcript text into overlapping segments."""
    words = transcript_text.split()
    chunks = []
    i = 0
    chunk_id = 0
    while i < len(words):
        chunk_words = words[i:i + chunk_size]
        chunk_text = " ".join(chunk_words)
        chunks.append({
            "chunk_id": chunk_id,
            "text": chunk_text,
            "start_word": i,
            "end_word": i + len(chunk_words),
        })
        chunk_id += 1
        i += chunk_size - overlap
    return chunks


def format_timestamp(seconds: float) -> str:
    """Format seconds as MM:SS."""
    minutes = int(seconds) // 60
    secs = int(seconds) % 60
    return f"{minutes:02d}:{secs:02d}"
