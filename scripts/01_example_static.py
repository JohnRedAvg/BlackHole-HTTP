import os

def match(request):
    """
    Check if this script should handle the request.
    Returns True if URL starts with '/static/'.
    """
    return request.path.startswith("/static/")

def handle(request):
    """
    Serve a static response.
    """
    response_body = b"This is a static response from script 01."
    
    request.send_response(200)
    request.send_header("Content-Type", "text/plain")
    request.send_header("Content-Length", str(len(response_body)))
    request.end_headers()
    
    request.wfile.write(response_body)
