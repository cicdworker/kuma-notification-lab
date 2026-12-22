"""Local test target for Uptime Kuma. No outbound calls, web controls or file serving."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

PAGES = {
    "ok": (200, b'<main data-check="catalog-ready">Desk lamp</main>'),
    "maintenance": (200, b"<main>Under maintenance</main>"),
    "outage": (503, b"<main>Temporarily unavailable</main>"),
}


class LocalCatalog(BaseHTTPRequestHandler):
    def setup(self):
        self.request.settimeout(5)
        super().setup()

    def do_GET(self):
        status, body = (PAGES[self.server.mode] if self.path == "/catalog"
                        else (404, b"Not found"))
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass


def make_server(port=8766):
    server = ThreadingHTTPServer(("127.0.0.1", port), LocalCatalog)
    server.mode = "ok"
    return server


def main():
    with make_server() as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        print("GET http://127.0.0.1:8766/catalog   mode=ok")
        print("Pause test monitors before using quit.")
        try:
            while True:
                cmd = input("ok / maintenance / outage / quit > ").strip()
                if cmd == "quit":
                    break
                if cmd in PAGES:
                    server.mode = cmd
                    print(cmd, "HTTP", PAGES[cmd][0])
                else:
                    print("No change.")
        except (KeyboardInterrupt, EOFError):
            pass
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    main()
