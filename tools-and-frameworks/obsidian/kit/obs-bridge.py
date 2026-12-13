#!/usr/bin/env python3
"""obs-bridge — turns a plain http link into "open this note in Obsidian" on this Mac.

Why: Terminal.app (where Claude Code runs) and the Remote Control web page won't click through an obsidian:// link
(tested by Matt, 2026-12-13: neither a markdown link nor a bare URI opened). Both make http links clickable, so a
chat reply carries http://127.0.0.1:8788/open?vault=…&path=… and this server, on the same Mac, runs `obs-open`,
which opens the note in Obsidian. No browser prompt is involved, because the browser never sees obsidian://.

  GET /open?vault=<name>&path=<vault-relative path>   → opens the note, returns a one-line page
  GET /health                                         → "ok"

Listens on 127.0.0.1 only. It opens only files inside a registered Obsidian vault (obs-open refuses anything else).
Runs under launchd as com.ricci.obs-bridge (KeepAlive). Check it: curl -s http://127.0.0.1:8788/health
Rules: https://github.com/ricci-os/ricci-context-public/tree/main/tools-and-frameworks/obsidian
"""
import html
import os
import subprocess
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 8788
OBS_OPEN = os.path.join(os.path.dirname(os.path.abspath(__file__)), "obs-open")

PAGE = """<!doctype html><meta charset="utf-8"><title>{title}</title>
<body style="font:15px -apple-system,sans-serif;margin:2em;color:#333">{body}
<script>setTimeout(function(){{window.close()}},400)</script>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, title="obs-bridge"):
        data = PAGE.format(title=html.escape(title), body=body).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlsplit(self.path)
        if u.path == "/health":
            data = b"ok\n"
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if u.path != "/open":
            self._send(404, "Not found.")
            return
        q = urllib.parse.parse_qs(u.query)
        path = (q.get("path") or [""])[0]
        vault = (q.get("vault") or [""])[0]
        if not path:
            self._send(400, "Missing <code>path</code>.")
            return
        cmd = [OBS_OPEN] + (["--vault", vault] if vault else []) + [path]
        r = subprocess.run(cmd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=20)
        name = os.path.splitext(os.path.basename(path))[0]
        if r.returncode == 0:
            self._send(200, f"Opened <b>{html.escape(name)}</b> in Obsidian. You can close this tab.", name)
        else:
            self._send(404 if r.returncode in (1, 2) else 500,
                       f"Couldn't open <b>{html.escape(path)}</b>: {html.escape(r.stderr.strip())}")

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.log_date_time_string(), fmt % args))


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
