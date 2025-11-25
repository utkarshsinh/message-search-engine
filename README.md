# Message Search Engine

A high-performance search engine API built with FastAPI.

## 🚀 Live Deployment

**Deployed URL**: https://message-search-engine-production.up.railway.app

- **API Endpoint**: https://message-search-engine-production.up.railway.app/search
- **API Documentation**: https://message-search-engine-production.up.railway.app/docs
- **Status**: ✅ Live and operational

### Quick Test
```bash
curl "https://message-search-engine-production.up.railway.app/search?q=ticket&limit=5"
```

## Setup & Running

1.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

2.  **Run the Server**:
    ```bash
    uvicorn main:app --reload
    ```
    Or simply:
    ```bash
    python main.py
    ```

3.  **Access the API**:
    - Search: `http://localhost:8000/search?q=your_query`
    - Docs: `http://localhost:8000/docs`

## Design Notes (Bonus 1)

### Alternative Approaches

1.  **In-Memory (Selected Approach)**
    -   **Pros**: Extremely fast (< 1ms search time), simple to implement, no external dependencies (databases).
    -   **Cons**: Limited by server RAM, data loss on restart (unless persisted), startup time increases with dataset size.
    -   **Why chosen**: The dataset is small (~3500 records), easily fitting in memory. This guarantees the <100ms latency requirement with minimal complexity.

2.  **Relational Database (PostgreSQL/SQLite)**
    -   **Pros**: Persistent storage, powerful query capabilities, ACID compliance.
    -   **Cons**: Network/disk I/O latency.
    -   **Implementation**: Load data into a SQLite DB on startup or connect to a Postgres instance. Use SQL `LIKE` or Full-Text Search features.

3.  **Dedicated Search Engine (Elasticsearch/Meilisearch)**
    -   **Pros**: Advanced features (fuzzy search, ranking, faceting), highly scalable.
    -   **Cons**: High operational complexity, resource heavy.
    -   **Implementation**: Run an ES container, index data there, and query it from the API.

## Data Insights (Bonus 2)

### Reducing Latency to 30ms

The current in-memory implementation likely already achieves <30ms processing time (excluding network RTT). However, to consistently ensure ultra-low latency:

1.  **Optimize Serialization**: Use `orjson` instead of Python's standard `json` library for faster JSON serialization/deserialization.
2.  **Caching**: Implement a cache (e.g., Redis or in-memory LRU cache) for frequent search queries.
3.  **Code Optimization**:
    -   Pre-compute lowercase strings for search fields during the loading phase to avoid doing `.lower()` on every request.
    -   Use a more efficient data structure for lookups if exact matches were needed (hash map), though for substring search, a suffix tree or simply iterating (as done) is fine for small N.
4.  **Infrastructure**:
    -   Deploy the service geographically close to the user (Edge computing).
    -   Use a high-performance ASGI server configuration (e.g., `uvicorn` with `uvloop`).
5.  **Concurrency**: Ensure the server can handle concurrent requests efficiently without blocking the event loop (FastAPI handles this well with `async`).

## API Usage

**Endpoint**: `GET /search`

**Parameters**:
-   `q` (optional): The search query string.
-   `page` (optional, default 1): Page number.
-   `limit` (optional, default 10): Number of items per page.

**Example**:
```bash
# Local
curl "http://localhost:8000/search?q=ticket&limit=5"

# Production
curl "https://message-search-engine-production.up.railway.app/search?q=ticket&limit=5"
```

## Deployment

This application is deployed on Railway. See `DEPLOYMENT_EXPLANATION.md` for details on how it was deployed.
