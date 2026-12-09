import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen


status_file = Path("/shared/status.txt")
info_file = Path("/config/information.txt")

ping_url = os.environ.get(
    "PING_URL",
    "http://ping-pong.log-serverless.svc.cluster.local",
).rstrip("/")


class Handler(BaseHTTPRequestHandler):
    def send_text(self, status, text):
        body = text.encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def fetch_ping_pong(self, path):
        with urlopen(f"{ping_url}{path}", timeout=60) as response:
            return response.read().decode().strip()

    def do_GET(self):
        path = urlsplit(self.path).path

        if path == "/health":
            if status_file.exists() and info_file.exists():
                self.send_text(200, "OK")
            else:
                self.send_text(503, "Not ready")
            return

        if path == "/pingpong":
            try:
                result = self.fetch_ping_pong("/")
                self.send_text(200, result)
            except Exception as error:
                print(f"Ping-pong unavailable: {error}", flush=True)
                self.send_text(503, "Ping-pong unavailable")
            return

        if path not in ("/", "/status"):
            self.send_error(404)
            return

        try:
            count = self.fetch_ping_pong("/pings")

            file_content = info_file.read_text().strip()
            message = os.environ["MESSAGE"]
            status = status_file.read_text().strip()

        except Exception as error:
            print(f"Data unavailable: {error}", flush=True)
            self.send_text(503, "Data unavailable")
            return

        content = (
            f"{status}\n"
            f"Ping / Pongs: {count}\n"
            f"env-variable: MESSAGE={message}\n"
            f"file contents: {file_content}\n"
        )

        self.send_text(200, content)


print("Serverless Log Output started on port 3000", flush=True)

ThreadingHTTPServer(("0.0.0.0", 3000), Handler).serve_forever()