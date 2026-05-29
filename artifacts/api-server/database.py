import os
import json
import asyncpg
from datetime import datetime

_pool = None


async def get_pool():
    global _pool
    if _pool is None:
        database_url = os.getenv("DATABASE_URL", "")
        if not database_url:
            raise RuntimeError("DATABASE_URL is not set")
        _pool = await asyncpg.create_pool(database_url, min_size=1, max_size=10)
        await init_db()
    return _pool


async def init_db():
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id TEXT PRIMARY KEY,
                youtube_url TEXT NOT NULL,
                instagram_url TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                video_a JSONB,
                video_b JSONB,
                error_message TEXT,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)


async def create_analysis(analysis_id: str, youtube_url: str, instagram_url: str) -> dict:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO analyses (id, youtube_url, instagram_url, status, created_at)
            VALUES ($1, $2, $3, 'processing', NOW())
            RETURNING *
            """,
            analysis_id, youtube_url, instagram_url
        )
        return dict(row)


async def update_analysis(analysis_id: str, status: str, video_a=None, video_b=None, error_message=None):
    pool = await get_pool()
    async with pool.acquire() as conn:
        await conn.execute(
            """
            UPDATE analyses
            SET status=$2,
                video_a=COALESCE($3::jsonb, video_a),
                video_b=COALESCE($4::jsonb, video_b),
                error_message=COALESCE($5, error_message)
            WHERE id=$1
            """,
            analysis_id,
            status,
            json.dumps(video_a) if video_a else None,
            json.dumps(video_b) if video_b else None,
            error_message
        )


async def get_analysis(analysis_id: str) -> dict | None:
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT * FROM analyses WHERE id=$1", analysis_id)
        return dict(row) if row else None


async def list_analyses(limit: int = 10) -> list[dict]:
    pool = await get_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch(
            "SELECT * FROM analyses ORDER BY created_at DESC LIMIT $1",
            limit
        )
        return [dict(r) for r in rows]
