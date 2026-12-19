from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
UPSTREAM = "https://3d-api.si.edu"


class AccessibleSmithsonianHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".html": "text/html; charset=utf-8",
        ".js": "text/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8",
        ".json": "application/json; charset=utf-8",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path.startswith("/smithsonian/"):
            self.proxy_smithsonian()
            return
        super().do_GET()

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def proxy_smithsonian(self):
        url = f"{UPSTREAM}{self.path.removeprefix('/smithsonian')}"
        try:
            response = None
            for attempt in range(3):
                request = Request(
                    url,
                    headers={
                        "User-Agent": "curl/8.0.1",
                        "Accept": self.headers.get("Accept", "*/*"),
                    },
                )
                try:
                    candidate = urlopen(request, timeout=60)
                    if candidate.status != 404 or attempt == 2:
                        response = candidate
                        break
                    candidate.close()
                except HTTPError as error:
                    if error.code != 404 or attempt == 2:
                        raise
            if response is None:
                self.send_error(404, "Upstream resource not found")
                return
            with response:
                self.send_response(response.status)
                for name in (
                    "Content-Type",
                    "Content-Length",
                    "Last-Modified",
                    "ETag",
                    "Accept-Ranges",
                ):
                    value = response.headers.get(name)
                    if value:
                        self.send_header(name, value)
                self.end_headers()
                while chunk := response.read(64 * 1024):
                    self.wfile.write(chunk)
        except HTTPError as error:
            self.send_error(error.code, error.reason)
        except (URLError, TimeoutError) as error:
            self.send_error(502, f"Smithsonian proxy error: {error}")


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 5173), AccessibleSmithsonianHandler)
    print("Accessible Smithsonian: http://127.0.0.1:5173/")
    server.serve_forever()
