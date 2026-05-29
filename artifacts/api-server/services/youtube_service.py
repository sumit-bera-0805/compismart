import httpx
import re
import asyncio
from typing import Optional
from models import VideoMetadata


def _parse_count(value) -> int:
    """Parse a view/like count that might be a string like '1.2M'."""
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    s = str(value).upper().replace(",", "")
    if "K" in s:
        return int(float(s.replace("K", "")) * 1_000)
    if "M" in s:
        return int(float(s.replace("M", "")) * 1_000_000)
    if "B" in s:
        return int(float(s.replace("B", "")) * 1_000_000_000)
    try:
        return int(float(s))
    except Exception:
        return 0


def extract_video_id(url: str) -> Optional[str]:
    """Extract video ID from various YouTube URL formats."""
    patterns = [
        r"youtu\.be/([^?&/]+)",
        r"youtube\.com/shorts/([^?&/]+)",
        r"youtube\.com/watch\?v=([^&]+)",
        r"youtube\.com/embed/([^?&/]+)",
        r"v=([^&]+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return None


async def fetch_youtube_metadata(url: str) -> VideoMetadata:
    """Fetch YouTube video metadata using yt-dlp in a subprocess."""
    import subprocess
    import json as json_lib

    video_id = extract_video_id(url)
    if not video_id:
        raise ValueError(f"Could not extract video ID from URL: {url}")

    canonical_url = f"https://www.youtube.com/watch?v={video_id}"

    try:
        result = await asyncio.get_event_loop().run_in_executor(
            None,
            lambda: subprocess.run(
                [
                    "yt-dlp",
                    "--dump-json",
                    "--no-playlist",
                    "--no-warnings",
                    canonical_url,
                ],
                capture_output=True,
                text=True,
                timeout=30,
            ),
        )

        if result.returncode != 0:
            raise RuntimeError(f"yt-dlp failed: {result.stderr[:300]}")

        info = json_lib.loads(result.stdout)

        views = _parse_count(info.get("view_count", 0))
        likes = _parse_count(info.get("like_count", 0))
        comments = _parse_count(info.get("comment_count", 0))
        subscribers = _parse_count(info.get("channel_follower_count"))

        engagement_rate = (likes + comments) / views * 100 if views > 0 else 0.0

        tags = info.get("tags", []) or []
        hashtags = [f"#{t}" for t in tags[:10]]

        thumbnail_url = None
        thumbs = info.get("thumbnails", [])
        if thumbs:
            thumbnail_url = thumbs[-1].get("url")

        upload_date = info.get("upload_date")
        if upload_date and len(upload_date) == 8:
            upload_date = f"{upload_date[:4]}-{upload_date[4:6]}-{upload_date[6:]}"

        return VideoMetadata(
            platform="youtube",
            url=url,
            title=info.get("title"),
            creator=info.get("uploader") or info.get("channel") or "Unknown",
            subscribers=subscribers if subscribers else None,
            follower_count=None,
            views=views,
            likes=likes,
            comments=comments,
            duration=int(info.get("duration", 0)) or None,
            hashtags=hashtags,
            upload_date=upload_date,
            thumbnail_url=thumbnail_url,
            engagement_rate=round(engagement_rate, 4),
            transcript_available=False,
        )

    except Exception as e:
        raise RuntimeError(f"Failed to fetch YouTube metadata: {e}")
