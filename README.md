# CompiSMART

CompiSMART is a content intelligence platform that helps creators compare YouTube Shorts and Instagram Reels using AI-powered transcript analysis and engagement insights.

The platform extracts content data from both videos, analyzes transcripts, stores semantic embeddings, and allows users to ask questions about content performance through an AI chat interface.

## Features

- Compare YouTube Shorts and Instagram Reels
- Extract video metadata and engagement statistics
- Generate transcript-based insights
- AI-powered chat for content analysis
- Semantic search using vector embeddings
- Source-based response citations
- Analysis history tracking
- Real-time streaming responses

## Problem Statement

Content creators often publish similar content across multiple platforms but struggle to understand why one performs better than another.

CompiSMART solves this by analyzing video content, engagement metrics, and transcript data to provide actionable insights.

## Tech Stack

### Frontend
- React
- TypeScript
- Vite
- Tailwind CSS

### Backend
- FastAPI
- Python

### AI & Data
- Gemini 2.5 Flash
- Qdrant Vector Database
- PostgreSQL
- Google Embeddings

### Integrations
- YouTube Data Extraction
- Instagram Reel Scraping
- Transcript Processing

## Workflow

1. User submits a YouTube Short and Instagram Reel URL.
2. Metadata and transcript information are collected.
3. Transcript chunks are converted into vector embeddings.
4. Data is stored in Qdrant and PostgreSQL.
5. Users interact with the AI assistant to analyze content performance.
6. Relevant transcript segments are retrieved and used to generate responses.

## Installation

### Frontend

```bash
pnpm install
pnpm dev

Backend
pip install -r requirements.txt
python main.py
Environment Variables

Create a .env file:

GEMINI_API_KEY=
APIFY_API_TOKEN=
DATABASE_URL=
QDRANT_URL=
QDRANT_API_KEY=
Future Improvements
Creator performance dashboards
Trend prediction models
Multi-platform analytics
Team collaboration features
Automated content recommendations
Author

Sumit Bera

Built as a full-stack AI application focused on content intelligence and creator analytics.

rm -rf .git
git init
git add .
git commit -m "Initial Commit"