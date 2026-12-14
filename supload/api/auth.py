"""Đăng nhập và bảo vệ request khi chạy trên máy chủ (Config.server).

Chạy trên máy tính (mặc định) thì không có đăng nhập, mọi thứ như cũ.
Chạy trên máy chủ:
- Mọi /api/* (trừ vài đường dẫn công khai) cần phiên đăng nhập (cookie ký bằng SECRET_KEY, HttpOnly, SameSite=Lax).
- Request thay đổi dữ liệu phải có header X-SUpload (trình duyệt không gửi được từ trang web khác nếu không qua
  CORS) và Origin (nếu có) phải trùng tên miền: chống CSRF.
- Tài khoản "member" không đổi được cài đặt, Page, người dùng.
- Tắt các tính năng chỉ dùng trên máy tính: hộp chọn thư mục, mở Finder/Explorer, trình duyệt tự động, tự khởi động.
"""
from __future__ import annotations

import secrets
import threading
import time
from collections import defaultdict, deque
from datetime import timedelta

from flask import Blueprint, Flask, g, jsonify, request, session

from ..domain import users as users_domain
from ..storage import add_log
from . import error, services

bp = Blueprint("auth", __name__, url_prefix="/api/auth")

PUBLIC = ("/api/auth/me", "/api/auth/login", "/api/auth/setup", "/api/auth/logout", "/healthz", "/webhooks/", "/media/")
SAFE_METHODS = ("GET", "HEAD", "OPTIONS")
CSRF_HEADER = "X-SUpload"
# chỉ quản trị viên mới được gọi (trừ GET): cài đặt, Page, người dùng, hệ thống
ADMIN_ONLY = ("/api/settings", "/api/pages", "/api/system", "/api/auth/users", "/api/fb/", "/api/test-connection",
              "/api/browser", "/api/review/dir", "/api/webhook", "/api/maintenance", "/api/comments/config", "/api/recycle/config")
# không dùng được trên máy chủ (cần màn hình / máy tính của người dùng)
LOCAL_ONLY = ("/api/system/autostart", "/api/system/shutdown", "/api/review/pick", "/api/review/open", "/api/review/dir",
              "/api/browser/", "/api/donut")
LOCAL_ONLY_MSG = "Tính năng này chỉ dùng được khi chạy SUpload trên máy tính, không dùng được trên máy chủ"

# chống dò mật khẩu: tối đa 5 lần sai mỗi 15 phút cho mỗi IP và mỗi tài khoản
MAX_FAILS, WINDOW = 5, 15 * 60
_fails: dict[str, deque] = defaultdict(deque)
_fails_lock = threading.Lock()


def _blocked(*keys: str) -> int:
    """Số giây còn phải chờ (0 = được thử)."""
    now = time.time()
    wait = 0
    with _fails_lock:
        for k in keys:
            q = _fails[k]
            while q and now - q[0] > WINDOW:
                q.popleft()
            if len(q) >= MAX_FAILS:
                wait = max(wait, int(WINDOW - (now - q[0])) + 1)
    return wait


def _fail(*keys: str) -> None:
    with _fails_lock:
        for k in keys:
            _fails[k].append(time.time())


def _clear(*keys: str) -> None:
    with _fails_lock:
        for k in keys:
            _fails.pop(k, None)


def reset_limits() -> None:  # cho test
    with _fails_lock:
        _fails.clear()


def current_user() -> dict | None:
    return getattr(g, "user", None)


def _load_user() -> dict | None:
    name, sv = session.get("u"), session.get("sv")
    if not name:
        return None
    user = users_domain.find(services().store.load(), name)
    if not user or user.get("sv") != sv:  # đổi mật khẩu / bị xoá: phiên cũ hết hiệu lực
        session.clear()
        return None
    return user


def _starts(path: str, prefixes) -> bool:
    """path là một trong các tiền tố (hoặc nằm dưới nó): "/api/settings" khớp "/api/settings" và "/api/settings/reveal"."""
    return any(path == p.rstrip("/") or path.startswith(p.rstrip("/") + "/") for p in prefixes)


def guard():
    """Chạy trước mọi request khi ở chế độ máy chủ."""
    path, method = request.path, request.method
    if _starts(path, LOCAL_ONLY) and method not in SAFE_METHODS:
        return error(LOCAL_ONLY_MSG, 403, local_only=True)
    if method not in SAFE_METHODS and (path.startswith("/api/")):
        origin = request.headers.get("Origin")
        if request.headers.get(CSRF_HEADER) != "1" or (origin and origin.split("://", 1)[-1] != request.host):
            return error("Yêu cầu bị chặn (CSRF)", 403)
    if not path.startswith("/api/") and not path.startswith("/uploads/"):
        return None  # trang giao diện, /assets, /healthz, /webhooks, /media: tự kiểm tra riêng
    if any(path.startswith(p) for p in PUBLIC):
        return None
    g.user = _load_user()
    if not g.user:
        return error("Cần đăng nhập", 401, need_login=True)
    if g.user["role"] != "admin" and method not in SAFE_METHODS and _starts(path, ADMIN_ONLY):
        return error("Chỉ quản trị viên mới làm được việc này", 403)
    return None


def security_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("X-Frame-Options", "DENY")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    return resp


def install(app: Flask) -> None:
    """Gắn đăng nhập + bảo vệ request vào ứng dụng (chỉ khi chạy trên máy chủ)."""
    config = app.extensions["supload"].config
    app.after_request(security_headers)
    if not config.server:
        return
    app.secret_key = config.secret_key
    app.config.update(SESSION_COOKIE_NAME="supload_session", SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax",
                      SESSION_COOKIE_SECURE=config.cookie_secure, PERMANENT_SESSION_LIFETIME=timedelta(days=30))
    if config.trust_proxy:  # sau Caddy/Nginx: lấy đúng https, tên miền, IP người dùng
        from werkzeug.middleware.proxy_fix import ProxyFix

        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)  # type: ignore[method-assign]
    app.before_request(guard)


def setup_code(config) -> str:
    """Mã tạo tài khoản quản trị đầu tiên (in ra log khi khởi động nếu chưa có tài khoản nào)."""
    if not config.setup_code:
        config.setup_code = secrets.token_hex(4).upper()
    return config.setup_code


# ---------------------------------------------------------------- API
@bp.get("/me")
def me():
    s = services()
    if not s.config.server:
        return jsonify(server=False, user=None, needs_setup=False)
    user = _load_user()
    needs_setup = not users_domain.users(s.store.load())
    return jsonify(server=True, user=user and users_domain.public(user), needs_setup=needs_setup)


@bp.post("/setup")
def setup():
    """Tạo tài khoản quản trị đầu tiên. Cần mã thiết lập in trong log máy chủ (người lạ không tạo được)."""
    s = services()
    body = request.get_json(force=True)
    ip = request.remote_addr or "?"
    if wait := _blocked("ip:" + ip):
        return error(f"Thử sai quá nhiều lần, thử lại sau {wait // 60 + 1} phút", 429)
    if not secrets.compare_digest(str(body.get("code") or "").strip().upper(), setup_code(s.config)):
        _fail("ip:" + ip)
        return error("Mã thiết lập không đúng (xem trong log máy chủ)", 403)
    try:
        with s.store.transaction() as data:
            if users_domain.users(data):
                raise ValueError("Đã có tài khoản quản trị, hãy đăng nhập")
            user = users_domain.add(data, body.get("username"), body.get("password"), "admin")
            add_log(data, "info", f"Đã tạo tài khoản quản trị “{user['username']}”")
    except ValueError as e:
        return error(str(e))
    _start_session(user, remember=True)
    return jsonify(user=users_domain.public(user))


def _start_session(user: dict, remember: bool) -> None:
    session.clear()
    session.permanent = remember
    session["u"], session["sv"] = user["username"], user["sv"]


@bp.post("/login")
def login():
    s = services()
    body = request.get_json(force=True)
    name = str(body.get("username") or "").strip().lower()
    keys = ("ip:" + (request.remote_addr or "?"), "user:" + name)
    if wait := _blocked(*keys):
        return error(f"Đăng nhập sai quá nhiều lần, thử lại sau {wait // 60 + 1} phút", 429)
    user = users_domain.verify(s.store.load(), name, body.get("password"))
    if not user:
        _fail(*keys)
        return error("Sai tên đăng nhập hoặc mật khẩu", 401)
    _clear(*keys)
    _start_session(user, bool(body.get("remember", True)))
    s.store.log("info", f"“{user['username']}” đăng nhập từ {request.remote_addr}")
    return jsonify(user=users_domain.public(user))


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify(ok=True)


@bp.post("/password")
def change_password():
    body = request.get_json(force=True)
    me_ = current_user()
    if not me_:
        return error("Cần đăng nhập", 401)
    try:
        with services().store.transaction() as data:
            user = users_domain.find(data, me_["username"])
            if not users_domain.verify(data, user["username"], body.get("current")):
                raise ValueError("Mật khẩu hiện tại không đúng")
            users_domain.set_password(user, body.get("new"))
    except ValueError as e:
        return error(str(e))
    _start_session(user, session.permanent)  # giữ phiên hiện tại, các phiên khác hết hiệu lực
    return jsonify(ok=True)


@bp.get("/users")
def list_users():
    if (current_user() or {}).get("role") != "admin":
        return error("Chỉ quản trị viên mới xem được", 403)
    return jsonify(users=[users_domain.public(u) for u in users_domain.users(services().store.load())])


@bp.post("/users")
def add_user():
    body = request.get_json(force=True)
    try:
        with services().store.transaction() as data:
            user = users_domain.add(data, body.get("username"), body.get("password"), body.get("role") or "member")
            add_log(data, "info", f"Đã thêm tài khoản “{user['username']}” ({user['role']})")
    except ValueError as e:
        return error(str(e))
    return jsonify(user=users_domain.public(user))


@bp.delete("/users/<name>")
def delete_user(name):
    if name == (current_user() or {}).get("username"):
        return error("Không tự xoá tài khoản đang đăng nhập")
    try:
        with services().store.transaction() as data:
            users_domain.remove(data, name)
            add_log(data, "info", f"Đã xoá tài khoản “{name}”")
    except ValueError as e:
        return error(str(e))
    return jsonify(ok=True)


@bp.post("/users/<name>/password")
def reset_password(name):
    """Quản trị viên đặt lại mật khẩu cho tài khoản khác."""
    try:
        with services().store.transaction() as data:
            user = users_domain.find(data, name)
            if not user:
                raise ValueError("Không tìm thấy tài khoản")
            users_domain.set_password(user, request.get_json(force=True).get("password"))
    except ValueError as e:
        return error(str(e))
    return jsonify(ok=True)
