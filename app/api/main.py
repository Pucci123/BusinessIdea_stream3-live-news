from typing import Optional, Dict, Any
from datetime import datetime, timezone
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware

from app.services.google_news_rss import fetch_google_news

app = FastAPI(title="Stream 3 Live News Retrieval", version="0.1")

# If you call from a web UI later, CORS helps.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health() -> Dict[str, Any]:
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}

@app.get("/news")
def news(
    query: str = Query(..., min_length=2, description="Search query for live news"),
    limit: int = Query(10, ge=1, le=20, description="Number of results to return (1..20)"),
    lang: str = Query("en-CA", description="Google News language (hl)"),
    geo: str = Query("CA", description="Google News country (gl)"),
    ceid: str = Query("CA:en", description="Google News edition (ceid)")
) -> Dict[str, Any]:
    results = fetch_google_news(query=query, limit=limit, lang=lang, geo=geo, ceid=ceid)
    return {
        "query": query,
        "run_time": datetime.now(timezone.utc).isoformat(),
        "count": len(results),
        "results": results
    }
