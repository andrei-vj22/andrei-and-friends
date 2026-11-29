
import socket
from unittest.mock import patch, Mock

import main


def test_get_domain_ip_success():
    """Test whether a domain resolves to an IPv4 address."""

    with patch(
        "main.socket.getaddrinfo",
        return_value=[
            (socket.AF_INET, socket.SOCK_STREAM, 6, "",
             ("172.217.27.110", 0))
        ]
    ):
        result = main.get_domain_ip("youtube.com")

    assert result == "172.217.27.110"


def test_get_domain_ip_invalid_domain():
    """Test whether an invalid domain is handled properly."""

    with patch(
        "main.socket.getaddrinfo",
        side_effect=socket.gaierror
    ):
        result = main.get_domain_ip("invalid-domain-example")

    assert result is None


def test_get_ip_success():
    """Test whether the application retrieves a public IP."""

    mock_response = Mock()
    mock_response.json.return_value = {
        "ip": "8.8.8.8"
    }

    with patch("main.requests.get", return_value=mock_response):
        result = main.get_ip("https://api.ipify.org?format=json")

    assert result == "8.8.8.8"


def test_get_ip_failure():
    """Test whether the application handles API connection errors."""

    with patch(
        "main.requests.get",
        side_effect=main.requests.RequestException
    ):
        result = main.get_ip("https://api.ipify.org?format=json")

    assert result is None
