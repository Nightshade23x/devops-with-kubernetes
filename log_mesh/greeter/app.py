import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = os.environ.get("GREETER_VERSION", "1")
PORT = int(os.environ.get("PORT", "3000"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":
            message = "OK"
        elif self.path == "/":
            message = f"Hello from version {VERSION}"
        else:
            self.send_error(404)
            return

        body = message.encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


print(f"Greeter version {VERSION} started on port {PORT}", flush=True)

ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()