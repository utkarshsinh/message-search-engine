import json
import logging
import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import httpx
from fastapi import FastAPI, HTTPException, Query, Request

logger = logging.getLogger(__name__)
DATA_SOURCE_URL = "https://november7-730026606190.europe-west1.run.app/messages/"


async def load_messages():
    if os.getenv("MESSAGE_DEMO") == "1":
        data = json.loads(Path(__file__).with_name("demo.json").read_text(encoding="utf-8"))
    else:
        async with httpx.AsyncClient(follow_redirects=True) as client:
            response = await client.get(DATA_SOURCE_URL, params={"limit": 10000})
            response.raise_for_status()
            data = response.json()

    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("Expected an object with an items array")
    for item in data["items"]:
        if not isinstance(item, dict) or any(
            not isinstance(item.get(field, ""), str) for field in ("message", "user_name")
        ):
            raise ValueError("Invalid message or sender")
    return data["items"]


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        app.state.messages = await load_messages()
    except (httpx.HTTPError, OSError, ValueError) as error:
        logger.error("Could not load messages: %s", error)
        app.state.messages = None

    try:
        yield
    finally:
        app.state.messages = None


app = FastAPI(title="Message Search Engine", lifespan=lifespan)


@app.get("/")
async def root():
    return {"message": "Welcome to the Message Search Engine. Use /search to find messages."}


@app.get("/search", responses={503: {"description": "Message data unavailable"}})
async def search_messages(
    request: Request,
    q: Optional[str] = Query(None, min_length=1, description="Search query string"),
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=100, description="Items per page"),
):
    """Search message text and sender names, preserving source order."""
    matches = request.app.state.messages
    if matches is None:
        raise HTTPException(status_code=503, detail="Message data unavailable")

    if q:
        query = q.lower()
        matches = [
            item for item in matches
            if query in item.get("message", "").lower()
            or query in item.get("user_name", "").lower()
        ]

    start = (page - 1) * limit
    return {
        "total": len(matches),
        "page": page,
        "limit": limit,
        "items": matches[start:start + limit],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
