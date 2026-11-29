"""USB probe must ignore non-bridge and malformed-shaped JSON replies."""
import json
import unittest
from unittest.mock import patch

from bridge.client import _local_usb_bridge_url


class Response:
    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def read(self):
        return json.dumps(self.value).encode()


class UsbHealthShapeTests(unittest.TestCase):
    def test_non_object_responses_do_not_interrupt_port_fallback(self):
        healthy = {"ok": True, "service": "monico-bridge"}
        cases = [
            ([], healthy, "http://127.0.0.1:8765"),
            (None, healthy, "http://127.0.0.1:8765"),
            ("other", [], None),
            ({"ok": True, "service": "other"}, healthy, "http://127.0.0.1:8765"),
            (healthy, [], "http://127.0.0.1:8767"),
            ({"ok": False, "service": "monico-bridge"}, {}, None),
        ]
        for first, second, expected in cases:
            with self.subTest(first=first, second=second):
                class Opener:
                    def open(self, url, timeout):
                        return Response(first if ":8767/" in url else second)

                with patch("urllib.request.build_opener", return_value=Opener()):
                    self.assertEqual(_local_usb_bridge_url(), expected)


if __name__ == "__main__":
    unittest.main()
