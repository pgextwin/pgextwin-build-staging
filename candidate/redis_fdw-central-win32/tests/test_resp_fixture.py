import socket
import threading
import unittest
from resp_fixture import Fixture, bulk, array


class Tests(unittest.TestCase):
    def setUp(self):
        self.server = Fixture()
        self.thread = threading.Thread(target=self.server.serve_forever)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.thread.join(10)
        self.server.server_close()
        self.assertFalse(self.thread.is_alive())

    def exchange(self, *pairs):
        with socket.create_connection(self.server.server_address, timeout=4) as sock:
            sock.sendall(b"".join(array(*(bulk(x) for x in args)) for args, _ in pairs))
            want = b"".join(response for _, response in pairs)
            actual = bytearray()
            while len(actual) < len(want):
                part = sock.recv(len(want) - len(actual))
                if not part:
                    break
                actual.extend(part)
            self.assertEqual(bytes(actual), want)

    def test_select_and_binary(self):
        self.exchange(([b"SELECT", b"0"], b"+OK\r\n"),
                      ([b"GET", b"single"], bulk(b"hello")),
                      ([b"GET", b"binary:one"], bulk(b"\x00\xffA\x00")),
                      ([b"GET", b"fixture:absent"], bulk(None)))

    def test_prefix_scan_pipelined(self):
        self.exchange(([b"DBSIZE"], b":4\r\n"),
                      ([b"SCAN", b"0", b"MATCH", b"fixture:*", b"COUNT", b"20000"],
                       array(bulk(b"0"), array(bulk(b"fixture:alpha"), bulk(b"fixture:beta")))),
                      ([b"GET", b"fixture:alpha"], bulk(b"A")),
                      ([b"GET", b"fixture:beta"], bulk(b"B")))

    def test_nx_and_delete(self):
        self.exchange(([b"SET", b"fixture:write", b"inserted", b"NX"], b"+OK\r\n"),
                      ([b"SET", b"fixture:write", b"not-written", b"NX"], bulk(None)),
                      ([b"GET", b"fixture:write"], bulk(b"inserted")),
                      ([b"DEL", b"fixture:write"], b":1\r\n"),
                      ([b"GET", b"fixture:write"], bulk(None)))
        self.assertFalse(self.server.observation()["writePresent"])

    def test_reject_external_scope(self):
        self.exchange(([b"AUTH", b"synthetic"], b"-ERR unsupported bounded fixture command\r\n"),
                      ([b"SET", b"outside", b"data", b"NX"], b"-ERR unsupported bounded fixture command\r\n"))
        self.assertEqual(self.server.observation()["rejected"], 2)


if __name__ == "__main__":
    unittest.main()
