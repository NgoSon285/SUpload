"""Webhook bình luận của Facebook và link ảnh public cho Instagram (chế độ máy chủ)."""
import hashlib
import hmac
import io
import json
from datetime import datetime, timedelta

import pytest

from conftest import PNG, mark_healthy
from supload.api import auth
from supload.app import create_app
from supload.config import Config
from supload.domain import users

H = {"X-SUpload": "1"}
SECRET = "app-secret-123"
JPG = b"\xff\xd8\xff\xe0" + b"\x00" * 64


@pytest.fixture
def srv(tmp_path, graph):
    auth.reset_limits()
    a = create_app(Config(base_dir=tmp_path, start_worker=False, server=True, cookie_secure=False,
                          public_url="https://sup.example.vn", secret_key="khoa-ky-test"))
    a.config["TESTING"] = True
    s = a.extensions["supload"]
    with s.store.transaction() as data:
        users.add(data, "admin", "matkhau-dai-123", "admin")
        data["settings"]["app_secret"] = SECRET
        data["settings"]["comments"] = {**data["settings"]["comments"], "inbox": True}
        data["maintenance"] = {"last_run": datetime.now().isoformat(timespec="seconds")}
    return a


@pytest.fixture
def c(srv):
    c = srv.test_client()
    assert c.post("/api/auth/login", json={"username": "admin", "password": "matkhau-dai-123"}, headers=H).status_code == 200
    r = c.post("/api/pages", json={"kind": "api", "fb_page_id": "111", "token": "T"}, headers=H)
    assert r.status_code == 200
    mark_healthy(srv.extensions["supload"])
    return c


def signed(body: dict, secret=SECRET):
    raw = json.dumps(body).encode()
    return raw, {"X-Hub-Signature-256": "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest(),
                 "Content-Type": "application/json"}


COMMENT_EVENT = {"object": "page", "entry": [{"id": "111", "time": 1, "changes": [
    {"field": "feed", "value": {"item": "comment", "verb": "add", "comment_id": "c1", "post_id": "111_p"}}]}]}


def test_verify_handshake(c):
    info = c.get("/api/webhook").get_json()
    assert info["available"] and info["callback_url"] == "https://sup.example.vn/webhooks/facebook" and info["verify_token"]
    anon = c.application.test_client()  # Facebook gọi, không đăng nhập
    r = anon.get("/webhooks/facebook", query_string={"hub.mode": "subscribe", "hub.verify_token": info["verify_token"], "hub.challenge": "12345"})
    assert r.status_code == 200 and r.data == b"12345"
    r = anon.get("/webhooks/facebook", query_string={"hub.mode": "subscribe", "hub.verify_token": "sai", "hub.challenge": "1"})
    assert r.status_code == 403


def test_signed_comment_event_triggers_immediate_sync(c, srv, graph):
    s = srv.extensions["supload"]
    graph.page_posts = [{"id": "111_p", "message": "Bài"}]
    graph.post_comments = {"111_p": []}
    assert s.scheduler.process_one() is True  # lần đồng bộ đầu
    assert s.scheduler.process_one() is False  # chưa tới lượt hỏi kế tiếp
    anon = srv.test_client()
    raw, hdr = signed(COMMENT_EVENT)
    r = anon.post("/webhooks/facebook", data=raw, headers=hdr)  # không cần cookie / header CSRF
    assert r.status_code == 200
    graph.calls.clear()
    assert s.scheduler.process_one() is True  # đồng bộ ngay nhờ webhook
    assert any(c_["path"] == "111_p/comments" for c_ in graph.calls)
    assert s.store.load()["webhook"]["events"] == 1


def test_bad_signature_and_unknown_page_are_ignored(c, srv):
    s = srv.extensions["supload"]
    s.scheduler.process_one()
    anon = srv.test_client()
    raw, hdr = signed(COMMENT_EVENT, secret="sai-secret")
    assert anon.post("/webhooks/facebook", data=raw, headers=hdr).status_code == 403
    assert anon.post("/webhooks/facebook", data=raw, headers={"Content-Type": "application/json"}).status_code == 403
    other = {**COMMENT_EVENT, "entry": [{**COMMENT_EVENT["entry"][0], "id": "999"}]}
    raw, hdr = signed(other)
    assert anon.post("/webhooks/facebook", data=raw, headers=hdr).status_code == 200
    assert s.scheduler.process_one() is False  # Page lạ: không đồng bộ


def test_subscribe_pages_and_relaxed_polling(c, srv, graph):
    s = srv.extensions["supload"]
    r = c.post("/api/webhook/subscribe", headers=H).get_json()
    assert r["subscribed"] == 1
    call = next(x for x in graph.calls if x["path"] == "111/subscribed_apps")
    assert call["data"]["subscribed_fields"] == "feed"
    assert c.get("/api/webhook").get_json()["pages"][0]["subscribed"] is True
    s.scheduler.process_one()  # đồng bộ đầu
    assert s.scheduler.process_one(now=datetime.now() + timedelta(minutes=10)) is False  # có webhook: chỉ hỏi dự phòng 30 phút
    assert s.scheduler.process_one(now=datetime.now() + timedelta(minutes=31)) is True


def test_webhook_settings_admin_only(c, srv):
    r = c.post("/api/auth/users", json={"username": "nhanvien", "password": "matkhau-nv-123"}, headers=H)
    assert r.status_code == 200, r.get_json()
    m = srv.test_client()
    r = m.post("/api/auth/login", json={"username": "nhanvien", "password": "matkhau-nv-123"}, headers=H)
    assert r.status_code == 200, r.get_json()
    assert m.post("/api/webhook/subscribe", headers=H).status_code == 403


def test_signed_media_link_and_instagram_uses_it_for_jpeg(c, srv, graph):
    graph.instagram = {"id": "ig1", "username": "tiembanh"}
    pid = srv.extensions["supload"].store.load()["pages"][0]["id"]
    c.post(f"/api/pages/{pid}/test", headers=H)
    up = lambda data, name: c.post("/api/upload", data={"files": (io.BytesIO(data), name)}, content_type="multipart/form-data", headers=H).get_json()["files"][0]  # noqa: E731
    jpg, png = up(JPG, "a.jpg"), up(PNG, "b.png")
    c.post("/api/posts", json={"message": "IG", "photos": [jpg, png], "channel": "instagram"}, headers=H)
    srv.extensions["supload"].scheduler.process_one()
    urls = [x["data"]["image_url"] for x in graph.calls if x["path"] == "ig1/media" and x["data"].get("image_url")]
    assert urls[0].startswith("https://sup.example.vn/media/") and urls[0].endswith(jpg)  # JPEG: link của SUpload
    assert urls[1].startswith("https://fbcdn.test/")  # PNG: qua Facebook (đổi sang JPEG)
    assert len([x for x in graph.calls if x["path"] == "111/photos"]) == 1  # chỉ tải tạm 1 ảnh lên Facebook

    anon = srv.test_client()
    path = urls[0].replace("https://sup.example.vn", "")
    r = anon.get(path)
    assert r.status_code == 200 and r.data == JPG  # Instagram tải được không cần đăng nhập
    assert anon.get(path.replace("/media/", "/media/0") ).status_code == 404  # sai chữ ký
    assert anon.get(f"/uploads/{jpg}").status_code == 401  # thư mục uploads vẫn cần đăng nhập
