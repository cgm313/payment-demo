import unittest
from server import make_server

class TestServer(unittest.TestCase):
    def test_server_binds(self):
        s = make_server(0)  # port 0 picks a free port
        self.assertGreater(s.server_address[1], 0)
        s.server_close()

if __name__ == "__main__":
    unittest.main()
