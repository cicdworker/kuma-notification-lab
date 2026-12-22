"""Test synthetic responses only on this computer's loopback interface."""
from http.client import HTTPConnection
from threading import Thread
import unittest

from catalog import make_server


class CatalogTest(unittest.TestCase):
    def setUp(self):
        self.server = make_server(0)
        self.assertEqual(self.server.server_address[0], "127.0.0.1")
        self.worker = Thread(target=self.server.serve_forever, args=(0.02,), daemon=True)
        self.worker.start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.worker.join)
        self.addCleanup(self.server.shutdown)

    def read(self, path="/catalog", method="GET"):
        c = HTTPConnection(*self.server.server_address, timeout=3)
        try:
            c.request(method, path)
            response = c.getresponse()
            body = response.read()
            if response.status in (200, 503):
                self.assertEqual(response.getheader("Cache-Control"), "no-store")
                self.assertEqual(len(body), int(response.getheader("Content-Length")))
            return response.status, b"catalog-ready" in body
        finally:
            c.close()

    def test_keyword_changes_on_http_200(self):
        self.assertEqual(self.read(), (200, True))
        self.server.mode = "maintenance"
        self.assertEqual(self.read(), (200, False))
        self.server.mode = "ok"
        self.assertEqual(self.read(), (200, True))

    def test_outage_and_recovery(self):
        self.server.mode = "outage"
        self.assertEqual(self.read(), (503, False))
        self.server.mode = "ok"
        self.assertEqual(self.read(), (200, True))

    def test_read_only_target(self):
        for path in ("/", "/outage", "/catalog?mode=outage"):
            self.assertEqual(self.read(path), (404, False))
        self.assertEqual(self.read("/catalog", "POST"), (501, False))
        self.assertEqual(self.read(), (200, True))


if __name__ == "__main__":
    unittest.main()
