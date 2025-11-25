from fastapi import FastAPI, Query, HTTPException
from contextlib import asynccontextmanager
import httpx
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global storage for messages
messages_db: List[Dict[str, Any]] = []
DATA_SOURCE_URL = "https://november7-730026606190.europe-west1.run.app/messages/"

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan context manager to load data on startup.
    """
    global messages_db
    logger.info("Fetching data from external source...")
    try:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            response = await client.get(DATA_SOURCE_URL, params={"limit": 10000})
            response.raise_for_status()
            data = response.json()
            # The API returns {"total": ..., "items": [...]}
            messages_db = data.get("items", [])
            logger.info(f"Successfully loaded {len(messages_db)} messages.")
    except Exception as e:
        logger.error(f"Failed to fetch data: {e}")
        # In a real app, we might want to retry or fail startup, 
        # but for now we'll start with empty db or handle gracefully
    
    yield
    
    # Cleanup if needed
    messages_db.clear()

app = FastAPI(title="Message Search Engine", lifespan=lifespan)

@app.get("/")
async def root():
    return {"message": "Welcome to the Message Search Engine. Use /search to find messages."}

@app.get("/search")
async def search_messages(
    q: Optional[str] = Query(None, min_length=1, description="Search query string"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page")
):
    """
    Search messages by query string.
    Returns paginated results.
    """
    if not messages_db:
         return {
            "total": 0,
            "page": page,
            "limit": limit,
            "items": []
        }

    # Filter results
    # If q is provided, filter by message content or user_name
    # If q is not provided, return all (or maybe we should require q? Requirement says "accepts a query")
    # Let's assume if q is missing, we return everything (or empty? usually search returns everything if empty query)
    # But "accepts a query" implies it's a search. Let's support empty query as "list all".
    
    filtered_results = messages_db
    if q:
        query_lower = q.lower()
        filtered_results = [
            msg for msg in messages_db
            if query_lower in msg.get("message", "").lower() or query_lower in msg.get("user_name", "").lower()
        ]
    
    # Pagination
    total_matches = len(filtered_results)
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    
    paginated_items = filtered_results[start_idx:end_idx]
    
    return {
        "total": total_matches,
        "page": page,
        "limit": limit,
        "items": paginated_items
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
