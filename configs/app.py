import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

import psycopg
from psycopg.rows import dict_row

DB_HOST = "192.168.20.10"

HTML = b"""<!doctype html>
<html>
  <head><meta charset="utf-8"><title>Hello</title></head>
  <body>
    <h1>Hello Mates!</h1>
    <p>This page is served by a tiny Python app for cloud project...</p>
    <p><a href="/clients">View test clients</a></p>
  </body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def send_body(self, content_type, body):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlsplit(self.path).path

        if path == "/":
            self.send_body("text/html; charset=utf-8", HTML)
            return

        if path != "/clients":
            self.send_error(404)
            return

        try:
            with psycopg.connect(
                host=DB_HOST,
                port=5432,
                dbname=os.getenv("PGDATABASE", "cloud_project"),
                user=os.getenv("PGUSER", "cloud_app"),
                password=os.environ["PGPASSWORD"],
                sslmode=os.getenv("PGSSLMODE", "prefer"),
                connect_timeout=300,
                row_factory=dict_row,
            ) as conn:
                clients = conn.execute(
                    "SELECT id, nom, ville, email FROM clients ORDER BY id"
                ).fetchall()
        except (KeyError, psycopg.Error) as exc:
            self.log_error("Database request failed: %s", type(exc).__name__)
            self.send_error(503, "Database unavailable")
            return

        body = json.dumps(clients, ensure_ascii=False).encode("utf-8")
        self.send_body("application/json; charset=utf-8", body)


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 5000), Handler) as server:
        server.serve_forever()
