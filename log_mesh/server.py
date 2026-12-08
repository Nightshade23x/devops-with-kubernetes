import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen


status_file = Path("/shared/status.txt")
info_file = Path("/config/information.txt")

ping_url = os.environ.get(
    "PING_URL", "http://ping-pong:3000/pings"
)

greeter_url = os.environ.get(
    "GREETER_URL", "http://greeter-svc:3000/"
)


class Handler(BaseHTTPRequestHandler):
    def send_text(self, status, text):
        body = text.encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/health":
            if status_file.exists() and info_file.exists():
                self.send_text(200, "OK")
            else:
                self.send_text(503, "Not ready")
            return

        if self.path not in ("/", "/status"):
            self.send_error(404)
            return

        try:
            with urlopen(ping_url, timeout=5) as response:
                count = response.read().decode().strip()

            with urlopen(greeter_url, timeout=5) as response:
                greeting = response.read().decode().strip()

            file_content = info_file.read_text().strip()
            message = os.environ["MESSAGE"]
            status = status_file.read_text().strip()

        except Exception as error:
            print(f"Data unavailable: {error}", flush=True)
            self.send_error(503, "Data unavailable")
            return

        content = (
            f"{status}\n"
            f"Ping / Pongs: {count}\n"
            f"env-variable: MESSAGE={message}\n"
            f"file contents: {file_content}\n"
            f"greetings: {greeting}\n"
        )

        self.send_text(200, content)


print("Log mesh server started on port 3000", flush=True)

ThreadingHTTPServer(("0.0.0.0", 3000), Handler).serve_forever()