import http.client
import threading
import unittest
from http.server import HTTPServer

from server import DemoHandler


class TestDemoServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = HTTPServer(("127.0.0.1", 0), DemoHandler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.thread.join()

    def request(self, method, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request(method, path)
        resp = conn.getresponse()
        body = resp.read()
        conn.close()
        return resp, body

    def test_css_served(self):
        resp, body = self.request("GET", "/assets/main.css")
        self.assertEqual(resp.status, 200)
        self.assertIn("text/css", resp.getheader("Content-Type"))
        self.assertTrue(body)

    def test_js_served(self):
        resp, _ = self.request("GET", "/assets/index.js")
        self.assertEqual(resp.status, 200)

    def test_security_headers(self):
        resp, _ = self.request("GET", "/assets/main.css")
        self.assertEqual(resp.getheader("X-Content-Type-Options"), "nosniff")
        self.assertIn("default-src 'self'", resp.getheader("Content-Security-Policy"))

    def test_unknown_path_404(self):
        resp, _ = self.request("GET", "/nope")
        self.assertEqual(resp.status, 404)

    def test_post_rejected(self):
        resp, _ = self.request("POST", "/")
        self.assertEqual(resp.status, 404)


if __name__ == "__main__":
    unittest.main()
