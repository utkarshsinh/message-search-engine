# Message Search Engine

Search messages by text or sender with a small FastAPI service. Try the five fictional messages in [demo.json](demo.json) to see how matching, pagination and errors work without contacting an external API.

![Search for ticket returning two messages on the first page alongside the JSON response](docs/search-demo.png)

For a quick tour, download [search-demo.html](docs/search-demo.html) and open it in a browser. It shows six recorded API responses, including a simulated outage. It runs offline without scripts.

## Run the demo

From the repository root, use Python 3.11 or newer. The initial package installation requires access to a package index.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
MESSAGE_DEMO=1 python -m uvicorn main:app --host 127.0.0.1 --port 8765
```

In PowerShell, activate with `.venv\Scripts\Activate.ps1`, set `$env:MESSAGE_DEMO = "1"` and run the same `python -m uvicorn` command without the environment prefix.

Open [the interactive API docs](http://127.0.0.1:8765/docs) or try the second page of a search in another terminal.

```sh
curl 'http://127.0.0.1:8765/search?q=ticket&limit=2&page=2'
```

Three messages mention a ticket. Two fit on the first page, so the second page contains just one.

```json
{
  "total": 3,
  "page": 2,
  "limit": 2,
  "items": [
    {
      "id": "m5",
      "user_id": "u2",
      "user_name": "Kai",
      "timestamp": "2025-06-12T09:30:00Z",
      "message": "Closing the ticket after the rollout."
    }
  ]
}
```

## Search behavior

`GET /search` matches a case-insensitive substring in either `message` or `user_name`. Omit `q` to browse all messages in source order. Pages start at 1, and `limit` accepts 1–100 items per page with a default of 10. The total counts all matches before pagination.

| Try it locally | Expected response in demo mode |
| --- | --- |
| [Search by sender](http://127.0.0.1:8765/search?q=MIRA) | Both messages from Mira |
| [Go past the last page](http://127.0.0.1:8765/search?q=ticket&limit=2&page=3) | Three matches overall and an empty page |
| [Search for a missing term](http://127.0.0.1:8765/search?q=unicorn) | HTTP 200 with zero matches |
| [Exceed the page size](http://127.0.0.1:8765/search?limit=101) | HTTP 422 with validation details |

## Data and failure handling

Without `MESSAGE_DEMO=1`, [the application](main.py) requests up to 10,000 messages from the configured remote source once per worker at startup. Each worker stores its own snapshot in memory and scans it on each search. Restart to refresh the snapshot. For larger datasets, consider a database with a substring index.

A successful load can return an empty dataset. If the source is unreachable or returns invalid data, searches return HTTP 503 with `{"detail":"Message data unavailable"}`. The service never silently substitutes the demo messages. Check the startup logs, restore the source and restart the service.

The default mode exposes the loaded messages to anyone who can reach the endpoint. Use demo mode for public examples and keep real data behind appropriate access controls.

## Tests

```sh
python -m unittest -v
```

The tests exercise the API in process. They use the bundled fixture and simulated upstream responses, so no live data, credentials or running server are needed.

## Deployment notes

The [Dockerfile](Dockerfile) includes the fixture and serves on port 8080. [Railway](railway.json) and [Render](render.yaml) use the port assigned by the host. Set `MESSAGE_DEMO=1` explicitly for a demonstration. Verify the deployed service with a known search result before sharing its URL.
