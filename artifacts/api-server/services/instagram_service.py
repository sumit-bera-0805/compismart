import httpx
import re
from typing import Optional
from config import APIFY_API_TOKEN, APIFY_ACTOR_ID
from models import VideoMetadata


def _parse_count(value) -> int:
    if value is None:
        return 0
    if isinstance(value, (int, float)):
        return int(value)
    s = str(value).upper().replace(",", "")
    if "K" in s:
        return int(float(s.replace("K", "")) * 1_000)
    if "M" in s:
        return int(float(s.replace("M", "")) * 1_000_000)
    try:
        return int(float(s))
    except Exception:
        return 0


async def fetch_instagram_metadata(url: str) -> VideoMetadata:
    """Fetch Instagram Reel metadata using Apify Instagram Scraper."""
    if not APIFY_API_TOKEN:
        raise RuntimeError("APIFY_API_TOKEN is not configured")

    async with httpx.AsyncClient(timeout=60.0) as client:
        # Start Apify actor run
        run_resp = await client.post(
            f"https://api.apify.com/v2/acts/{APIFY_ACTOR_ID}/runs",
            headers={"Authorization": f"Bearer {APIFY_API_TOKEN}"},
            json={
                "directUrls": [url],
                "resultsType": "posts",
                "resultsLimit": 1,
                "scrapePostsUntilDate": None,
            },
        )
        run_resp.raise_for_status()
        run_data = run_resp.json()
        run_id = run_data["data"]["id"]

        # Poll for run completion
        import asyncio
        for _ in range(30):
            await asyncio.sleep(3)
            status_resp = await client.get(
                f"https://api.apify.com/v2/actor-runs/{run_id}",
                headers={"Authorization": f"Bearer {APIFY_API_TOKEN}"},
            )
            status_resp.raise_for_status()
            status = status_resp.json()["data"]["status"]
            if status == "SUCCEEDED":
                break
            if status in ("FAILED", "ABORTED", "TIMED-OUT"):
                raise RuntimeError(f"Apify run failed with status: {status}")

        # Fetch results
        dataset_id = run_data["data"]["defaultDatasetId"]
        items_resp = await client.get(
            f"https://api.apify.com/v2/datasets/{dataset_id}/items",
            headers={"Authorization": f"Bearer {APIFY_API_TOKEN}"},
            params={"limit": 1, "format": "json"},
        )
        items_resp.raise_for_status()
        items = items_resp.json()

        if not items:
            raise RuntimeError("Apify returned no results for this Instagram URL")

        item = items[0]

        views = _parse_count(item.get("videoViewCount") or item.get("playCount", 0))
        likes = _parse_count(item.get("likesCount", 0))
        comments = _parse_count(item.get("commentsCount", 0))
        follower_count = _parse_count(item.get("ownerFollowerCount") or item.get("followersCount"))

        engagement_rate = (likes + comments) / views * 100 if views > 0 else 0.0

        caption = item.get("caption", "") or ""
        hashtags = re.findall(r"#\w+", caption)

        owner = item.get("ownerUsername") or item.get("username") or "Unknown"
        upload_date = item.get("timestamp") or item.get("takenAt")
        if upload_date:
            upload_date = str(upload_date)[:10]

        duration_sec = item.get("videoDuration")
        if duration_sec:
            try:
                duration_sec = int(float(duration_sec))
            except Exception:
                duration_sec = None

        thumbnail = (
            item.get("displayUrl")
            or item.get("thumbnailUrl")
            or item.get("imageUrl")
        )

        return VideoMetadata(
            platform="instagram",
            url=url,
            title=caption[:100] if caption else None,
            creator=owner,
            subscribers=None,
            follower_count=follower_count if follower_count else None,
            views=views,
            likes=likes,
            comments=comments,
            duration=duration_sec,
            hashtags=hashtags[:10],
            upload_date=upload_date,
            thumbnail_url=thumbnail,
            engagement_rate=round(engagement_rate, 4),
            transcript_available=False,
        )
