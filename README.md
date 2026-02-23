# BlackHole-HTTP

A Python-based HTTP(S) request sink/logger with a plugin system for custom responses.

## Features

- **Request Logging:** Every request (URL, headers, body) is logged to a timestamped JSON file in `logs/`.
- **Plugin System:** Place Python scripts in `scripts/` to customize request handling.
- **Default:** Responds with HTTP 200 (OK) if no script handles the request.
- **Sanitized Filenames:** Logs use `YYYYMMDD-HHMMSS-ms-URL` format.

## Usage

1.  **Clone the repo:**
    ```bash
    git clone https://github.com/JohnRedAvg/BlackHole-HTTP.git
    cd BlackHole-HTTP
    ```

2.  **Run the server:**
    ```bash
    python3 server.py
    ```

3.  **Send requests:**
    ```bash
    curl http://localhost:8000/test
    curl http://localhost:8000/time
    ```

4.  **Check logs:**
    ```bash
    cat logs/*.json
    ```

## Writing Plugins

Create a Python script in `scripts/` (e.g., `03_my_custom_handler.py`).
It must define `match(request)` and `handle(request)` functions.

```python
def match(request):
    """
    Return True if this script should handle the request.
    """
    return request.path == "/hello"

def handle(request):
    """
    Handle the request.
    """
    request.send_response(200)
    request.end_headers()
    request.wfile.write(b"Hello World!")
```

Scripts are loaded dynamically on each request (or cached depending on implementation). The server reloads them if modified (in this version, they are re-imported each request for hot-reloading).

## License

MIT License.
