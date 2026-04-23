#!/usr/bin/env python3
import http.server
import http.client
import os
import socketserver
import urllib.parse

PORT = int(os.environ.get("PORT", "8080"))
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
REMOTE_BASE = "https://www.trusterra.in"

HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
    "host",
    "content-length",
    "accept-encoding",
}


class LocalBackendHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT_DIR, **kwargs)

    def do_GET(self):
        self._handle_request()

    def do_HEAD(self):
        self._handle_request()

    def do_POST(self):
        self._handle_request()

    def do_OPTIONS(self):
        self._handle_request()

    def _read_request_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        return self.rfile.read(length) if length > 0 else b""

    def _copy_proxy_headers(self, response_headers):
        for key, value in response_headers.items():
            key_l = key.lower()
            if key_l in HOP_HEADERS:
                continue
            self.send_header(key, value)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET,HEAD,POST,PUT,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type,Authorization,X-Requested-With")

    def _proxy_graphql(self, body):
        target = urllib.parse.urljoin(REMOTE_BASE, "/graphql")
        parsed_target = urllib.parse.urlparse(target)
        req_headers = {}
        for key, value in self.headers.items():
            if key.lower() in HOP_HEADERS:
                continue
            req_headers[key] = value
        req_headers["Host"] = parsed_target.netloc

        try:
            conn = http.client.HTTPSConnection(parsed_target.netloc, timeout=30)
            conn.request(
                "POST",
                "/graphql",
                body=body if body else None,
                headers=req_headers,
            )
            response = conn.getresponse()
            payload = response.read()
            self.send_response(response.status)
            header_map = {key: value for key, value in response.getheaders()}
            self._copy_proxy_headers(header_map)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(payload)
            conn.close()
            return
        except Exception as exc:
            self.send_error(502, f"Proxy error: {exc}")

    def _handle_request(self):
        if self.command == "OPTIONS":
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET,HEAD,POST,PUT,DELETE,OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type,Authorization,X-Requested-With")
            self.end_headers()
            return

        raw_path = self.path.split("?", 1)[0]

        if raw_path == "/api/graphql":
            if self.command not in ("POST", "OPTIONS"):
                self.send_error(405, "Method not allowed")
                return
            body = self._read_request_body()
            self._proxy_graphql(body)
            return

        if self.command not in ("GET", "HEAD"):
            self.send_error(405, "Method not allowed")
            return

        # Clean URL routing: map pretty URLs to HTML files
        ROUTE_MAP = {
            "/about-us": "/about-us.html",
            "/how-tt-works": "/how-tt-works.html",
            "/faq": "/faq.html",
            "/contact-us": "/contact-us.html",
            "/join-the-revolution": "/join-the-revolution.html",
            "/news": "/news.html",
            "/disclaimer": "/disclaimer.html",
            "/privacy-policy": "/privacy-policy.html",
            "/terms-and-conditions": "/terms-and-conditions.html",
        }
        local_path = ROUTE_MAP.get(raw_path, "/index.html" if raw_path in ("/", "") else raw_path)
        translated = self.translate_path(local_path)
        if os.path.isfile(translated):
            self.path = local_path
            if self.command == "GET":
                return super().do_GET()
            return super().do_HEAD()

        self.send_error(404, "Not found")

    def end_headers(self):
        """Inject no-cache headers so browsers always load the latest version."""
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()



if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.ThreadingTCPServer(("", PORT), LocalBackendHandler) as httpd:
        print(f"Local server running: http://localhost:{PORT}")
        httpd.serve_forever()
