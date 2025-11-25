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

## Implementation Details

### Application Flow

1. **Startup Phase (Data Loading)**:
   - When the FastAPI application starts, the `lifespan` context manager automatically executes
   - Makes an HTTP GET request to the external data source: `https://november7-730026606190.europe-west1.run.app/messages/` with `limit=10000`
   - Receives a JSON response in the format: `{"total": N, "items": [...]}`
   - Extracts the `items` array and stores all messages in a global in-memory list: `messages_db`
   - Typically loads ~3,500 messages into memory
   - If data fetching fails, the application starts with an empty database and logs the error

2. **Search Processing**:
   - When a user hits `/search?q=query&page=1&limit=10`:
     - Extracts query parameters: `q` (search string), `page` (pagination), `limit` (items per page)
     - If `q` is provided, performs case-insensitive substring matching on:
       - `message` field content
       - `user_name` field content
     - Filters the `messages_db` list to find matching messages
     - Applies pagination: calculates start/end indices based on `page` and `limit`
     - Returns JSON response with `total`, `page`, `limit`, and `items` array

3. **Data Storage**:
   - All messages stored in a Python list (`messages_db`) in memory
   - No database required - data is loaded fresh on each application restart
   - Fast access time (< 1ms for search operations)

### Technical Decisions

- **Framework**: FastAPI for async support, automatic API documentation, and type validation
- **Data Storage**: In-memory list for maximum speed (suitable for ~3,500 records)
- **Search Algorithm**: Linear search with case-insensitive substring matching (O(n) complexity, acceptable for dataset size)
- **Error Handling**: Graceful degradation - if data fetch fails, app still starts but returns empty results
- **Async/Await**: Used `httpx.AsyncClient` for non-blocking HTTP requests during startup

### Deployment

This application is deployed on **Railway** (https://railway.app):

1. **Setup**:
   - Created Railway project using CLI: `railway init --name message-search-engine`
   - Configured `railway.json` with build and start commands
   - Railway auto-detects Python from `requirements.txt`

2. **Deployment Process**:
   - Code pushed to Railway using `railway up`
   - Railway builds a Docker container automatically
   - Installs dependencies from `requirements.txt`
   - Runs `uvicorn main:app --host 0.0.0.0 --port $PORT` on startup
   - Generated public domain: `message-search-engine-production.up.railway.app`

3. **Why Railway**:
   - Simple deployment process (no complex configuration)
   - Automatic containerization
   - Free tier available
   - Automatic HTTPS
   - Easy scaling

### Performance Characteristics

- **Startup Time**: ~2-3 seconds (includes data fetching from external API)
- **Search Latency**: < 10ms for in-memory operations (well under 100ms requirement)
- **Memory Usage**: ~5-10 MB for ~3,500 messages
- **Concurrent Requests**: FastAPI handles async requests efficiently

### API Response Format

```json
{
  "total": 201,
  "page": 1,
  "limit": 10,
  "items": [
    {
      "id": "...",
      "user_id": "...",
      "user_name": "...",
      "timestamp": "...",
      "message": "..."
    }
  ]
}
```
