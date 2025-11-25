# Detailed Application Flow & Deployment Guide

## Application Flow

### Step 1: Application Startup (Lifespan Event)
When the FastAPI application starts, it automatically triggers the `lifespan` context manager:

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
```

**What happens:**
1. The application creates an HTTP client using `httpx.AsyncClient`
2. It makes a GET request to the external data source:
   - **URL**: `https://november7-730026606190.europe-west1.run.app/messages/`
   - **Parameters**: `{"limit": 10000}` to fetch up to 10,000 messages
3. The response is received and parsed as JSON

### Step 2: Sample Response Structure
The external API returns data in this format:
```json
{
  "total": 3500,
  "items": [
    {
      "id": 1,
      "message": "Some message text",
      "user_name": "username",
      "timestamp": "2024-01-01T00:00:00Z",
      // ... other fields
    },
    // ... more items
  ]
}
```

### Step 3: Data Storage
The fetched data is stored in a **global in-memory list**:
```python
messages_db: List[Dict[str, Any]] = []
```

**Process:**
- The response JSON is parsed: `data = response.json()`
- Only the `items` array is extracted: `messages_db = data.get("items", [])`
- All messages are stored in the `messages_db` list in memory
- Example: If the API returns 3,500 messages, `messages_db` will contain all 3,500 message dictionaries

**Why in-memory?**
- Fast access (< 1ms search time)
- No database overhead
- Simple implementation
- Suitable for small datasets (~3,500 records)

### Step 4: Search Endpoint Processing
When a user hits the `/search` endpoint:

**Request Example:**
```
GET /search?q=ticket&page=1&limit=10
```

**Processing Flow:**
1. **Query Parameter Extraction:**
   - `q`: Search query string (optional)
   - `page`: Page number (default: 1)
   - `limit`: Items per page (default: 10, max: 100)

2. **Filtering (if query provided):**
   - Converts query to lowercase: `query_lower = q.lower()`
   - Iterates through `messages_db` list
   - Checks if query matches:
     - `message` field (case-insensitive substring match)
     - `user_name` field (case-insensitive substring match)
   - Creates `filtered_results` list with matching messages

3. **Pagination:**
   - Calculates start index: `start_idx = (page - 1) * limit`
   - Calculates end index: `end_idx = start_idx + limit`
   - Slices the filtered results: `paginated_items = filtered_results[start_idx:end_idx]`

4. **Response:**
   ```json
   {
     "total": 150,
     "page": 1,
     "limit": 10,
     "items": [
       // ... 10 matching messages
     ]
   }
   ```

### Step 5: How It Matches Requirements

✅ **Requirement 1: API Service with Query & Pagination**
- Endpoint: `/search` accepts `q` (query), `page`, and `limit` parameters
- Returns paginated results with total count

✅ **Requirement 2: Deployed & Publicly Accessible**
- Service can be deployed to cloud platforms (see deployment steps below)

✅ **Requirement 3: Response Time < 100ms**
- In-memory search ensures fast response times
- No database queries or external API calls during search
- Linear search through ~3,500 items is very fast (< 10ms typically)

## Deployment Steps

### Option 1: Deploy to Google Cloud Run (Recommended)

1. **Install Google Cloud SDK:**
   ```bash
   # macOS
   brew install google-cloud-sdk
   
   # Or download from: https://cloud.google.com/sdk/docs/install
   ```

2. **Authenticate:**
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   ```

3. **Create a Dockerfile:**
   ```dockerfile
   FROM python:3.11-slim
   
   WORKDIR /app
   
   COPY requirements.txt .
   RUN pip install --no-cache-dir -r requirements.txt
   
   COPY main.py .
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
   ```

4. **Build and Deploy:**
   ```bash
   # Build the container
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/message-search
   
   # Deploy to Cloud Run
   gcloud run deploy message-search \
     --image gcr.io/YOUR_PROJECT_ID/message-search \
     --platform managed \
     --region europe-west1 \
     --allow-unauthenticated \
     --memory 512Mi \
     --timeout 300
   ```

5. **Get Your Public URL:**
   After deployment, Cloud Run will provide a URL like:
   ```
   https://message-search-xxxxx-ew.a.run.app
   ```

### Option 2: Deploy to Heroku

1. **Install Heroku CLI:**
   ```bash
   brew tap heroku/brew && brew install heroku
   ```

2. **Login:**
   ```bash
   heroku login
   ```

3. **Create Heroku App:**
   ```bash
   heroku create your-app-name
   ```

4. **Create Procfile:**
   ```
   web: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

5. **Deploy:**
   ```bash
   git add .
   git commit -m "Initial commit"
   git push heroku main
   ```

6. **Get Your Public URL:**
   ```bash
   heroku open
   ```

### Option 3: Deploy to Railway

1. **Install Railway CLI:**
   ```bash
   npm i -g @railway/cli
   ```

2. **Login:**
   ```bash
   railway login
   ```

3. **Initialize Project:**
   ```bash
   railway init
   ```

4. **Create railway.json:**
   ```json
   {
     "build": {
       "builder": "NIXPACKS"
     },
     "deploy": {
       "startCommand": "uvicorn main:app --host 0.0.0.0 --port $PORT",
       "restartPolicyType": "ON_FAILURE",
       "restartPolicyMaxRetries": 10
     }
   }
   ```

5. **Deploy:**
   ```bash
   railway up
   ```

### Option 4: Deploy to Render

1. **Create render.yaml:**
   ```yaml
   services:
     - type: web
       name: message-search
       env: python
       buildCommand: pip install -r requirements.txt
       startCommand: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

2. **Connect GitHub repository to Render**
3. **Deploy automatically on push**

### Option 5: Deploy to DigitalOcean App Platform

1. **Create app.yaml:**
   ```yaml
   name: message-search
   services:
     - name: api
       github:
         repo: YOUR_GITHUB_USERNAME/YOUR_REPO
         branch: main
       run_command: uvicorn main:app --host 0.0.0.0 --port $PORT
       environment_slug: python
       instance_count: 1
       instance_size_slug: basic-xxs
   ```

2. **Deploy via DigitalOcean dashboard**

## Post-Deployment Verification

1. **Test the Root Endpoint:**
   ```bash
   curl https://your-deployed-url.com/
   ```

2. **Test the Search Endpoint:**
   ```bash
   curl "https://your-deployed-url.com/search?q=ticket&limit=5"
   ```

3. **Check Response Time:**
   ```bash
   time curl "https://your-deployed-url.com/search?q=ticket"
   ```
   Should be well under 100ms (excluding network latency)

4. **View API Documentation:**
   Visit: `https://your-deployed-url.com/docs`

## Environment Variables (if needed)

If you need to configure the data source URL dynamically:
```bash
export DATA_SOURCE_URL="https://november7-730026606190.europe-west1.run.app/messages/"
```

Then update `main.py` to read from environment:
```python
import os
DATA_SOURCE_URL = os.getenv("DATA_SOURCE_URL", "https://november7-730026606190.europe-west1.run.app/messages/")
```

## Monitoring & Logs

- **Cloud Run**: View logs in Google Cloud Console
- **Heroku**: `heroku logs --tail`
- **Railway**: View logs in Railway dashboard
- **Render**: View logs in Render dashboard

## Troubleshooting

1. **Application fails to start:**
   - Check if external API is accessible
   - Verify all dependencies are installed
   - Check logs for error messages

2. **Slow response times:**
   - Verify data is loaded correctly on startup
   - Check server resources (CPU/Memory)
   - Consider implementing caching for frequent queries

3. **No results returned:**
   - Verify data was fetched on startup (check logs)
   - Test with different query strings
   - Check if `messages_db` is populated

