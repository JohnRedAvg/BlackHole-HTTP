import json
import datetime
import random

def match(request):
    """
    Match requests to /dynamic/ or /time
    """
    return request.path.startswith("/dynamic/") or request.path == "/time"

def handle(request):
    """
    Serve dynamic JSON content.
    """
    now = datetime.datetime.now()
    
    data = {
        "time": now.isoformat(),
        "random": random.randint(1, 100),
        "message": "Hello from dynamic script 02!",
        "url_was": request.path
    }
    
    body = json.dumps(data).encode('utf-8')
    
    request.send_response(200)
    request.send_header("Content-Type", "application/json")
    request.send_header("Content-Length", str(len(body)))
    request.end_headers()
    
    request.wfile.write(body)
