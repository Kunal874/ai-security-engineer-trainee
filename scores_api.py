import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SCORES = [
    {"student": "S01", "score": 72},
    {"student": "S02", "score": 88},
    {"student": "S03", "score": 91},
    {"student": "S04", "score": 79},
    {"student": "S05", "score": 80},
]

class ScoresHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/scores":
            self.send_error(404)
            return
        body = json.dumps(SCORES).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

parser = argparse.ArgumentParser(description="Serve synthetic student scores over HTTP.")
parser.add_argument("--port", type=int, default=8000)
args = parser.parse_args()

with ThreadingHTTPServer(("127.0.0.1", args.port), ScoresHandler) as server:
    print(f"http://127.0.0.1:{server.server_port}/scores", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
