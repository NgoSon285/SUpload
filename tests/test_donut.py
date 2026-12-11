"""Donut Browser client: lỗi dễ hiểu, token, cổng CDP; giao diện lấy trạng thái không bao giờ ném lỗi."""
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from supload.domain import pages as pages_domain
from supload.integrations import donut


@pytest.fixture
def fake_donut():
    seen = []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, status, body):
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            self.send_response(status)
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self):
            seen.append(("GET", self.path, self.headers.get("Authorization"), None))
            if self.path == "/v1/profiles":
                return self._send(200, {"profiles": [{"id": "p1", "name": "FB 1", "browser": "wayfern", "is_running": False}], "total": 1})
            self._send(404, b"")

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"null")
            seen.append(("POST", self.path, self.headers.get("Authorization"), body))
            if self.path == "/v1/profiles/p1/run":
                return self._send(200, {"profile_id": "p1", "remote_debugging_port": 9444, "headless": True, "attached": True})
            if self.path == "/v1/profiles/paid/run":
                return self._send(402, b"")
            if self.path == "/v1/profiles/busy/run":
                return self._send(409, b"locked by teammate")
            if self.path == "/v1/profiles/p1/kill":
                return self._send(204, b"")
            self._send(404, b"profile not found")

    srv = HTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_port}/", seen
    srv.shutdown()


def test_messages_and_url():
    assert "402" in donut.message_for(402)
    assert donut.message_for(409, "x") == "Profile Donut đang bận: x"
    assert donut.clean_url("127.0.0.1") == donut.DEFAULT_URL
    assert donut.clean_url("http://h:1/") == "http://h:1"


def test_client_profiles_run_kill(fake_donut):
    url, seen = fake_donut
    d = donut.Donut(url, "tok")
    assert d.profiles() == [{"id": "p1", "name": "FB 1", "browser": "wayfern", "running": False}]
    assert seen[0][2] == "Bearer tok"
    assert d.run("p1", headless=True) == (9444, True)
    assert seen[1][3] == {"headless": True}
    d.kill("p1")
    with pytest.raises(donut.DonutError, match="402"):
        d.run("paid")
    with pytest.raises(donut.DonutError, match="đang bận: locked"):
        d.run("busy")
    with pytest.raises(donut.DonutError, match="Không tìm thấy profile"):
        d.run("gone")


def test_no_token_and_unreachable():
    with pytest.raises(donut.DonutError, match="Token Donut"):
        donut.Donut("http://127.0.0.1:9", "").profiles()
    st = donut.status("http://127.0.0.1:9", "tok")
    assert st["ok"] is False and "Không kết nối được Donut" in st["error"]
    assert donut.status("http://127.0.0.1:9", "")["has_token"] is False


def test_donut_status_endpoint(client, fake_donut):
    url, _ = fake_donut
    client.post("/api/settings", json={"donut_url": url, "donut_token": "tok"})
    st = client.get("/api/donut").get_json()
    assert st["ok"] is True and st["profiles"][0]["id"] == "p1"


def test_page_donut_profile_only_for_browser_pages():
    p = pages_domain.new_page("browser", url="https://www.facebook.com/x", donut_profile_id="p1")
    assert p["donut_profile_id"] == "p1"
    api = pages_domain.new_page("api", fb_page_id="1", token="t", donut_profile_id="p1")
    assert "donut_profile_id" not in api
    with pytest.raises(ValueError, match="không hợp lệ"):
        pages_domain.new_page("browser", url="https://www.facebook.com/x", donut_profile_id="a b")
