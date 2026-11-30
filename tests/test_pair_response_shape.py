import json
from unittest.mock import patch

import pytest

from bridge.client import _exchange_code


@pytest.mark.parametrize("body", [[], None, 42, "text", {"key": 123}, {"key": []}, {}])
def test_invalid_pair_response(body):
    with patch("urllib.request.urlopen") as opener:
        opener.return_value.__enter__.return_value.read.return_value = json.dumps(body).encode()
        with pytest.raises(SystemExit):
            _exchange_code("http://localhost", "1234")


def test_valid_pair_response():
    with patch("urllib.request.urlopen") as opener:
        opener.return_value.__enter__.return_value.read.return_value = b'{"key":"abc","server_id":"id"}'
        assert _exchange_code("http://localhost", "1234") == ("abc", "id")
