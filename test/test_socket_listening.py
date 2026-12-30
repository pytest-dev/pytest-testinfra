import pytest

from testinfra.modules.socket import Socket


class _DummySocket(Socket):
    def __init__(self, socketspec, listening_sockets):
        self._listening_sockets = listening_sockets
        super().__init__(socketspec)

    def _iter_sockets(self, listening):
        yield from self._listening_sockets


@pytest.mark.parametrize(
    "socketspec,listening,expected",
    [
        # IPv6-only wildcard listener (IPV6_V6ONLY=1): explicit IPv4 must be False
        ("tcp://0.0.0.0:18201", [("tcp", "::", 18201)], False),
        ("tcp://127.0.0.1:18201", [("tcp", "::", 18201)], False),
        # Explicit IPv6 against IPv6-only wildcard listener must be True
        ("tcp://:::18201", [("tcp", "::", 18201)], True),
        ("tcp://::1:18201", [("tcp", "::", 18201)], True),
        # Explicit IPv4 against IPv4 wildcard or exact listener must be True
        ("tcp://0.0.0.0:18201", [("tcp", "0.0.0.0", 18201)], True),
        ("tcp://127.0.0.1:18201", [("tcp", "0.0.0.0", 18201)], True),
        ("tcp://127.0.0.1:18201", [("tcp", "127.0.0.1", 18201)], True),
        # Explicit IPv6 against IPv4-only wildcard listener must be False
        ("tcp://:::18201", [("tcp", "0.0.0.0", 18201)], False),
        # Host-less spec preserves existing dual-stack/wildcard behavior
        ("tcp://18201", [("tcp", "::", 18201)], True),
    ],
)
def test_socket_is_listening_host_family(socketspec, listening, expected):
    sock = _DummySocket(socketspec, listening)
    assert sock.is_listening is expected
