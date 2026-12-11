"""Donut Browser (REST API trên máy, mặc định http://127.0.0.1:10108): liệt kê profile, mở profile và lấy cổng CDP.

Page qua trình duyệt có thể gắn một profile Donut: mỗi Page một proxy + fingerprint riêng, đăng nhập Facebook
ngay trong profile đó (mở profile trong Donut và đăng nhập một lần). Token lấy ở Donut → Cài đặt → API.
"""
from __future__ import annotations

import re

import requests

DEFAULT_URL = "http://127.0.0.1:10108"
PROFILE_ID_RE = re.compile(r"^[A-Za-z0-9-]{1,64}$")
URL_RE = re.compile(r"^https?://\S+$")


class DonutError(RuntimeError):
    pass


def clean_url(v) -> str:
    v = str(v or "").strip().rstrip("/")
    return v if URL_RE.match(v) else DEFAULT_URL


def message_for(status: int, body: str = "") -> str:
    """Mã lỗi của Donut thành câu người dùng làm theo được."""
    text = (body or "").strip()[:200]
    return {
        401: "Token Donut sai hoặc chưa nhập (Cài đặt → Donut Browser)",
        402: "Donut từ chối điều khiển trình duyệt (402: cần quyền browser automation)",
        404: "Không tìm thấy profile trong Donut (đã xoá?). Chọn lại profile cho Page",
        409: f"Profile Donut đang bận{': ' + text if text else ''}",
        429: "Donut báo gọi API quá nhiều, thử lại sau ít phút",
    }.get(status, f"Donut lỗi {status}{': ' + text if text else ''}")


class Donut:
    def __init__(self, url: str, token: str, timeout: float = 120):
        self.url = clean_url(url)
        self.token = (token or "").strip()
        self.timeout = timeout  # lần mở đầu có thể phải chờ trình duyệt khởi động

    def _call(self, method: str, path: str, json=None):
        if not self.token:
            raise DonutError(message_for(401))
        try:
            r = requests.request(method, self.url + path, json=json, timeout=self.timeout,
                                 headers={"Authorization": f"Bearer {self.token}"})
        except requests.RequestException as e:
            raise DonutError(f"Không kết nối được Donut ở {self.url}. Mở Donut Browser và bật API (Cài đặt → API).") from e
        if not r.ok:
            raise DonutError(message_for(r.status_code, r.text))
        return r.json() if r.content else None

    def profiles(self) -> list[dict]:
        data = self._call("GET", "/v1/profiles") or {}
        return [{"id": p["id"], "name": p.get("name", ""), "browser": p.get("browser", ""), "running": bool(p.get("is_running"))}
                for p in data.get("profiles", [])]

    def run(self, profile_id: str, headless: bool = False) -> tuple[int, bool]:
        """Mở (hoặc dùng lại nếu đang mở) profile -> (cổng CDP, attached)."""
        r = self._call("POST", f"/v1/profiles/{profile_id}/run", {"headless": bool(headless)}) or {}
        port = r.get("remote_debugging_port")
        if not isinstance(port, int):
            raise DonutError("Donut không trả về cổng CDP")
        return port, bool(r.get("attached"))

    def kill(self, profile_id: str) -> None:
        self._call("POST", f"/v1/profiles/{profile_id}/kill")


def status(url: str, token: str) -> dict:
    """Cho giao diện: không bao giờ ném lỗi."""
    d = Donut(url, token, timeout=15)
    if not d.token:
        return {"url": d.url, "has_token": False, "ok": False, "error": None, "profiles": []}
    try:
        return {"url": d.url, "has_token": True, "ok": True, "error": None, "profiles": d.profiles()}
    except DonutError as e:
        return {"url": d.url, "has_token": True, "ok": False, "error": str(e), "profiles": []}
