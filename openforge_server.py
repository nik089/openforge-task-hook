#!/usr/bin/env python3
"""
Runs openforge.html locally and forwards its API calls to OpenForge
(the browser can't call openforge.gov.in directly because of CORS).

Run:  python openforge_server.py   -> opens http://localhost:8765
Keep openforge.html in the same folder. Python 3.8+, no extra packages.

Auto login: put your OpenForge USERNAME and PASSWORD below.
Leave them empty to use the login page instead. Never commit real credentials.
"""
import http.server, json, os, urllib.request, urllib.error, webbrowser

BASE = "https://openforge.gov.in"
PORT = 8765
USERNAME = ""
PASSWORD = "@"
HERE = os.path.dirname(os.path.abspath(__file__))
FWD_HEADERS = ("Content-Type", "X-Auth-Token", "X-Auth-UserId")


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Auth-Token, X-Auth-UserId")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def _send(self, code, body, ctype="application/json"):
        try:
            self.send_response(code)
            self._cors()
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (ConnectionAbortedError, ConnectionResetError, BrokenPipeError):
            pass  # browser closed the request (page reload / logout) - nothing to send

    def _proxy(self):
        n = int(self.headers.get("Content-Length") or 0)
        data = self.rfile.read(n) if n else None
        headers = {h: self.headers[h] for h in FWD_HEADERS if self.headers.get(h)}
        req = urllib.request.Request(BASE + self.path, data=data, method=self.command, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                self._send(r.status, r.read())
        except urllib.error.HTTPError as e:
            self._send(e.code, e.read())
        except Exception as e:
            self._send(502, ('{"error":"%s"}' % str(e).replace('"', "'")).encode())

    def _auto_login(self):
        # no credentials in this file -> 404, the page shows the login form
        if not USERNAME.strip() or not PASSWORD:
            return self._send(404, json.dumps({"error": "No USERNAME/PASSWORD in openforge_server.py"}).encode())
        body = json.dumps({"username": USERNAME.strip(), "password": PASSWORD}).encode()
        req = urllib.request.Request(BASE + "/api/tokens", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return self._send(r.status, r.read())
        except urllib.error.HTTPError as e:
            return self._send(e.code, e.read())
        except Exception as e:
            return self._send(502, json.dumps({"error": str(e)}).encode())

    def do_GET(self):
        if self.path == "/auto-login":
            return self._auto_login()
        if self.path.startswith("/api/"):
            return self._proxy()
        if self.path in ("/", "/openforge.html"):
            with open(os.path.join(HERE, "openforge.html"), "rb") as f:
                return self._send(200, f.read(), "text/html; charset=utf-8")
        self._send(404, b"{}")

    do_POST = do_PUT = do_DELETE = _proxy


class Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def handle_error(self, request, client_address):
        # ignore "browser closed the connection" noise (page reload / logout)
        import sys
        if isinstance(sys.exc_info()[1], (ConnectionAbortedError, ConnectionResetError, BrokenPipeError)):
            return
        super().handle_error(request, client_address)


if __name__ == "__main__":
    url = f"http://localhost:{PORT}"
    print(f"OpenForge Task Hook running at {url}  (Ctrl+C to stop)")
    print("Auto login: " + ("ON (" + USERNAME.strip() + ")" if USERNAME.strip() and PASSWORD else "OFF - login page will show"))
    webbrowser.open(url)
    try:
        Server(("127.0.0.1", PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
