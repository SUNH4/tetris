import json
import threading
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer

from tetris.server import Handler


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.port = cls.server.server_address[1]

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, method, path, body=None):
        conn = HTTPConnection("127.0.0.1", self.port, timeout=3)
        payload = json.dumps(body) if body is not None else None
        conn.request(method, path, payload, {"Content-Type": "application/json"} if payload else {})
        response = conn.getresponse()
        result = response.read()
        status = response.status
        conn.close()
        return status, result

    def test_spa_root_and_health(self):
        status, html = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"FALL", html)
        status, body = self.request("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["python"], "3.12")

    def test_pause_and_resume_actions(self):
        self.request("POST", "/api/action", {"action": "start"})
        _, paused = self.request("POST", "/api/action", {"action": "pause"})
        self.assertEqual(json.loads(paused)["state"], "paused")
        _, resumed = self.request("POST", "/api/action", {"action": "pause"})
        self.assertEqual(json.loads(resumed)["state"], "playing")

    def test_client_script_and_state_route(self):
        status, script = self.request("GET", "/app.js")
        self.assertEqual(status, 200)
        self.assertIn(b"requestAnimationFrame", script)
        status, body = self.request("GET", "/api/state")
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(body)["board"]), 20)


if __name__ == "__main__":
    unittest.main()
