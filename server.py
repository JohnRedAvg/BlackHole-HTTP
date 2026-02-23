#!/usr/bin/env python3
import http.server
import socketserver
import json
import datetime
import os
import importlib.util
import urllib.parse
import sys
import threading

# Configuration
PORT = 8080
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")
LOGS_DIR = os.path.join(BASE_DIR, "logs")

# Ensure directories exist
os.makedirs(SCRIPTS_DIR, exist_ok=True)
os.makedirs(LOGS_DIR, exist_ok=True)

class RequestHandler(http.server.BaseHTTPRequestHandler):
    def log_request_to_file(self, body):
        now = datetime.datetime.now()
        timestamp = now.strftime("%Y%m%d-%H%M%S-%f")
        
        # Sanitize URL for filename
        url_path = urllib.parse.urlparse(self.path).path
        safe_url = "".join([c if c.isalnum() or c in ".-_" else "_" for c in url_path])
        filename = f"{timestamp}-{safe_url}.json"
        filepath = os.path.join(LOGS_DIR, filename)
        
        headers_dict = dict(self.headers)
        
        log_data = {
            "timestamp": now.isoformat(),
            "method": self.command,
            "url": self.path,
            "headers": headers_dict,
            "body": body.decode('utf-8', errors='replace') if body else None,
            "client_address": self.client_address
        }
        
        with open(filepath, "w") as f:
            json.dump(log_data, f, indent=2)
        
        print(f"Logged request to {filepath}")

    def handle_request(self):
        # Read body
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length) if content_length > 0 else b""
        
        # Log request
        self.log_request_to_file(body)
        
        # Check for matching script
        matched_script = None
        
        # Load scripts dynamically
        for script_file in sorted(os.listdir(SCRIPTS_DIR)):
            if script_file.endswith(".py") and not script_file.startswith("_"):
                try:
                    script_path = os.path.join(SCRIPTS_DIR, script_file)
                    spec = importlib.util.spec_from_file_location("script_module", script_path)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    if hasattr(module, "match") and module.match(self):
                        matched_script = module
                        print(f"Matched script: {script_file}")
                        break
                except Exception as e:
                    print(f"Error loading script {script_file}: {e}")
        
        if matched_script and hasattr(matched_script, "handle"):
            try:
                matched_script.handle(self)
            except Exception as e:
                print(f"Error executing script handler: {e}")
                self.send_error(500, f"Script Error: {e}")
        else:
            # Default response
            self.send_response(200)
            self.end_headers()

    def do_GET(self):
        self.handle_request()

    def do_POST(self):
        self.handle_request()

    def do_PUT(self):
        self.handle_request()

    def do_DELETE(self):
        self.handle_request()

    def do_HEAD(self):
        self.handle_request()

    def do_OPTIONS(self):
        self.handle_request()
        
    def log_message(self, format, *args):
        # Override to suppress default logging or customize
        sys.stderr.write("%s - - [%s] %s\n" %
                         (self.client_address[0],
                          self.log_date_time_string(),
                          format%args))

if __name__ == "__main__":
    print(f"Starting BlackHole HTTP Server on port {PORT}...")
    print(f"Scripts directory: {SCRIPTS_DIR}")
    print(f"Logs directory: {LOGS_DIR}")
    
    with socketserver.ThreadingTCPServer(("", PORT), RequestHandler) as httpd:
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")
