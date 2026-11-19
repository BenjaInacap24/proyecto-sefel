#!/usr/bin/env python3
"""Local allow-list proxy: expose only the authenticated SEFEL n8n webhook path."""

from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM_HOST = "127.0.0.1"
UPSTREAM_PORT = 5678
LISTEN_HOST = "127.0.0.1"
LISTEN_PORT = 5679
WEBHOOK_PATH = "/webhook/sefel"
MAX_BODY_BYTES = 1_000_000
HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
    "host",
}


class WebhookProxy(BaseHTTPRequestHandler):
    server_version = "SEFELWebhookProxy/1.0"

    def do_POST(self):
        if self.path != WEBHOOK_PATH:
            self.send_error(404)
            return

        try:
            size = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self.send_error(400)
            return
        if size < 1 or size > MAX_BODY_BYTES:
            self.send_error(413)
            return

        body = self.rfile.read(size)
        headers = {
            key: value
            for key, value in self.headers.items()
            if key.lower() not in HOP_BY_HOP_HEADERS
        }

        try:
            upstream = HTTPConnection(UPSTREAM_HOST, UPSTREAM_PORT, timeout=10)
            upstream.request("POST", WEBHOOK_PATH, body=body, headers=headers)
            response = upstream.getresponse()
            response_body = response.read(MAX_BODY_BYTES + 1)
            status = response.status
            content_type = response.getheader("Content-Type", "application/json")
            upstream.close()
        except OSError:
            self.send_error(502, "n8n local no está disponible")
            return

        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(response_body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(response_body)

    def do_GET(self):
        self.send_error(404)

    def do_HEAD(self):
        self.send_error(404)

    def log_message(self, _format, *_args):
        return


if __name__ == "__main__":
    print("Proxy limitado a POST /webhook/sefel en http://127.0.0.1:5679")
    print("El editor de n8n en el puerto 5678 no se reenvía.")
    ThreadingHTTPServer((LISTEN_HOST, LISTEN_PORT), WebhookProxy).serve_forever()
