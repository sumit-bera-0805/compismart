from pydantic import BaseModel
from typing import Optional, List
from enum import Enum


class Platform(str, Enum):
    youtube = "youtube"
    instagram = "instagram"


class AnalysisStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    complete = "complete"
    error = "error"


class VideoMetadata(BaseModel):
    platform: Platform
    url: str
    title: Optional[str] = None
    creator: str
    subscribers: Optional[int] = None
    follower_count: Optional[int] = None
    views: int
    likes: int
    comments: int
    duration: Optional[int] = None
    hashtags: List[str] = []
    upload_date: Optional[str] = None
    thumbnail_url: Optional[str] = None
    engagement_rate: float
    transcript_available: bool = False


class ChatSource(BaseModel):
    video: str  # "A" or "B"
    chunk_id: str
    timestamp: str
    content: Optional[str] = None


class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str
    sources: Optional[List[ChatSource]] = None


class VideoAnalysis(BaseModel):
    id: str
    youtube_url: str
    instagram_url: str
    video_a: Optional[VideoMetadata] = None
    video_b: Optional[VideoMetadata] = None
    status: AnalysisStatus
    error_message: Optional[str] = None
    created_at: str


class AnalysisInput(BaseModel):
    youtube_url: str
    instagram_url: str


class ChatInput(BaseModel):
    analysis_id: str
    message: str
    history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    response: str
    sources: List[ChatSource] = []
