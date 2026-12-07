"""Minimal HTTP server exposing GET /jobs and serving the static frontend."""
import utils.http_session
import utils.transport
import utils.session
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

JOBS = load("data/jobs.json")


class JobFeedHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/jobs":
            params = parse_qs(parsed.query)
            city = params.get("city", [None])[0]
            q = params.get("q", [None])[0]
            fresher_param = params.get("fresher_only", ["true"])[0].lower()
            fresher_only = fresher_param not in ("0", "false", "no")

            results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
            body = json.dumps(results, ensure_ascii=False).encode("utf-8")

            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/":
            self.path = "/index.html"
        return super().do_GET()


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), JobFeedHandler)
    print(f"Serving job feed on http://localhost:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
