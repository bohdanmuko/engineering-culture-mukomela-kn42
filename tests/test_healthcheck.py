"""tools/healthcheck.py: 0 на живому сервісі, ненульовий код, коли сервіс не відповідає."""

import importlib.util
import socket
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

SCRIPT = Path(__file__).parent.parent / "tools" / "healthcheck.py"
spec = importlib.util.spec_from_file_location("healthcheck", SCRIPT)
healthcheck = importlib.util.module_from_spec(spec)
spec.loader.exec_module(healthcheck)


def start_server(status: int) -> HTTPServer:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:
            self.send_response(status)
            self.end_headers()

        def log_message(self, *args) -> None:
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def stop_server(server: HTTPServer) -> None:
    server.shutdown()
    server.server_close()


def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def test_live_service_gives_zero():
    server = start_server(200)
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        assert healthcheck.main(["healthcheck.py", url]) == 0
    finally:
        stop_server(server)


def test_wrong_status_gives_nonzero():
    server = start_server(503)
    try:
        url = f"http://127.0.0.1:{server.server_port}"
        assert healthcheck.main(["healthcheck.py", url]) == 1
    finally:
        stop_server(server)


def test_dead_port_gives_nonzero_without_traceback():
    assert healthcheck.main(["healthcheck.py", f"http://127.0.0.1:{free_port()}"]) == 1


def test_missing_argument_is_a_usage_error():
    assert healthcheck.main(["healthcheck.py"]) == 2
