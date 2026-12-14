"""Webhook của Facebook (chỉ khi chạy trên máy chủ có địa chỉ public) và link ảnh public cho Instagram.

Webhook: Facebook gọi /webhooks/facebook mỗi khi Page có bình luận mới -> đồng bộ bình luận của Page đó ngay
(thay vì chờ lượt hỏi định kỳ). Mọi request được kiểm tra chữ ký X-Hub-Signature-256 bằng App Secret.
Cấu hình phía Meta: App -> Webhooks -> Page -> Callback URL + Verify token -> đăng ký trường "feed".
"""
from __future__ import annotations

import hashlib
import hmac
import secrets
from datetime import datetime

from flask import Blueprint, abort, jsonify, request, send_from_directory

from ..integrations.facebook import FBError
from ..services import comments as comment_sync
from ..services.media import media_signature
from ..storage import add_log
from . import error, services

bp = Blueprint("webhooks", __name__)
CALLBACK_PATH = "/webhooks/facebook"
SUBSCRIBE_HELP = ("Token chưa có quyền pages_manage_metadata (cần để Facebook gửi bình luận mới về SUpload). "
                  "Tạo lại User Token với thêm quyền này rồi thêm lại Page.")


def webhook_state(data: dict) -> dict:
    return data.setdefault("webhook", {})


def verify_token(data: dict) -> str:
    """Chuỗi xác minh webhook: SUPLOAD_WEBHOOK_VERIFY_TOKEN nếu có, không thì tự tạo một lần và lưu lại."""
    import os

    env = os.getenv("SUPLOAD_WEBHOOK_VERIFY_TOKEN", "").strip()
    if env:
        return env
    st = webhook_state(data)
    if not st.get("verify_token"):
        st["verify_token"] = secrets.token_urlsafe(24)
    return st["verify_token"]


def _app_secret(data: dict) -> str:
    return data["settings"].get("app_secret") or ""


@bp.get(CALLBACK_PATH)
def verify():
    """Facebook kiểm tra địa chỉ webhook khi bạn bấm "Verify and save" trên trang Meta App."""
    with services().store.transaction() as data:
        token = verify_token(data)
    if request.args.get("hub.mode") == "subscribe" and secrets.compare_digest(request.args.get("hub.verify_token", ""), token):
        return request.args.get("hub.challenge", ""), 200, {"Content-Type": "text/plain"}
    return "Verify token không đúng", 403


@bp.post(CALLBACK_PATH)
def receive():
    s = services()
    data = s.store.load()
    secret = _app_secret(data)
    raw = request.get_data()
    sig = request.headers.get("X-Hub-Signature-256", "")
    expected = "sha256=" + hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest() if secret else ""
    if not secret or not hmac.compare_digest(sig, expected):
        return "Chữ ký không hợp lệ", 403
    body = request.get_json(silent=True) or {}
    by_fb_id = {p.get("fb_page_id"): p for p in data["pages"] if p.get("kind") == "api"}
    pages, n = set(), 0
    for entry in body.get("entry") or []:
        page = by_fb_id.get(str(entry.get("id")))
        if not page:
            continue
        for ch in entry.get("changes") or []:
            v = ch.get("value") or {}
            if ch.get("field") == "feed" and v.get("item") == "comment" and v.get("verb") in ("add", "edited"):
                pages.add(page["id"])
                n += 1
    with s.store.transaction() as data:
        wh = webhook_state(data)
        wh["last_event_at"] = datetime.now().isoformat(timespec="seconds")
        wh["events"] = int(wh.get("events", 0)) + n
        for pid in pages:  # đồng bộ ngay ở lượt kế tiếp của luồng nền
            comment_sync.state(data, pid)["last_at"] = None
    if pages:
        s.runtime.notify()
    return "EVENT_RECEIVED", 200


# ---------------------------------------------------------------- cấu hình (quản trị viên)
@bp.get("/api/webhook")
def info():
    s = services()
    with s.store.transaction() as data:
        token = verify_token(data)
        wh = dict(webhook_state(data))
    return jsonify(available=bool(s.config.server and s.config.public_url),
                   callback_url=(s.config.public_url + CALLBACK_PATH) if s.config.public_url else "",
                   verify_token=token, app_secret_set=bool(_app_secret(data)),
                   last_event_at=wh.get("last_event_at"), events=wh.get("events", 0),
                   pages=[{"id": p["id"], "name": p["name"], "subscribed": bool(p.get("webhook"))}
                          for p in data["pages"] if p.get("kind") == "api"])


@bp.post("/api/webhook/subscribe")
def subscribe():
    """Đăng ký nhận sự kiện "feed" (bình luận) cho các Page qua API."""
    s = services()
    data = s.store.load()
    ok, failed = [], []
    for p in [p for p in data["pages"] if p.get("kind") == "api"]:
        try:
            s.publisher.poster(p).subscribe_app(["feed"])
            ok.append(p["id"])
        except FBError as e:
            failed.append({"page": p["name"], "error": SUBSCRIBE_HELP if e.code in comment_sync.PERMISSION_CODES else str(e)})
    with s.store.transaction() as data:
        for p in data["pages"]:
            if p["id"] in ok:
                p["webhook"] = True
        if ok:
            add_log(data, "ok", f"Đã bật nhận bình luận tức thì cho {len(ok)} Page")
    if failed and not ok:
        return error(failed[0]["error"], 400, failed=failed)
    return jsonify(subscribed=len(ok), failed=failed)


# ---------------------------------------------------------------- link ảnh public (Instagram)
@bp.get("/media/<sig>/<path:name>")
def media(sig, name):
    config = services().config
    if not (config.server and config.secret_key) or not hmac.compare_digest(sig, media_signature(config.secret_key, name)):
        abort(404)
    return send_from_directory(config.upload_dir, name, max_age=3600)
