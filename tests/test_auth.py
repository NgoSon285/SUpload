"""Chế độ máy chủ: đăng nhập, phân quyền, chống CSRF, khoá tính năng chỉ dùng trên máy tính."""
import pytest

from supload.api import auth
from supload.app import create_app
from supload.config import Config

H = {"X-SUpload": "1"}  # header chống CSRF mà giao diện luôn gửi


@pytest.fixture
def srv(tmp_path, graph):
    auth.reset_limits()
    a = create_app(Config(base_dir=tmp_path, start_worker=False, server=True, cookie_secure=False, setup_code="ABCD1234"))
    a.config["TESTING"] = True
    return a


@pytest.fixture
def c(srv):
    return srv.test_client()


def setup_admin(c, name="admin", pw="matkhau-dai-123"):
    r = c.post("/api/auth/setup", json={"code": "abcd1234", "username": name, "password": pw}, headers=H)
    assert r.status_code == 200, r.get_json()
    return r


def test_everything_locked_before_login(c):
    assert c.get("/api/auth/me").get_json() == {"server": True, "user": None, "needs_setup": True}
    for path in ("/api/state", "/api/flows", "/uploads/x.png"):
        r = c.get(path)
        assert r.status_code == 401 and r.get_json()["need_login"]
    assert c.get("/").status_code in (200, 500)  # trang giao diện (màn hình đăng nhập) vẫn mở được
    assert c.get("/").headers["X-Frame-Options"] == "DENY"


def test_setup_needs_code_and_only_once(c, srv):
    r = c.post("/api/auth/setup", json={"code": "sai", "username": "admin", "password": "matkhau-dai-123"}, headers=H)
    assert r.status_code == 403 and "Mã thiết lập" in r.get_json()["error"]
    r = c.post("/api/auth/setup", json={"code": "ABCD1234", "username": "admin", "password": "ngan"}, headers=H)
    assert r.status_code == 400 and "ít nhất 8" in r.get_json()["error"]
    setup_admin(c)
    assert c.get("/api/auth/me").get_json()["user"]["role"] == "admin"
    assert c.get("/api/state").status_code == 200  # đã đăng nhập luôn sau khi tạo
    other = srv.test_client()
    r = other.post("/api/auth/setup", json={"code": "ABCD1234", "username": "hacker", "password": "matkhau-dai-123"}, headers=H)
    assert r.status_code == 400 and "Đã có tài khoản" in r.get_json()["error"]


def test_login_logout_and_password_is_hashed(c, srv):
    setup_admin(c)
    c.post("/api/auth/logout", headers=H)
    assert c.get("/api/state").status_code == 401
    assert c.post("/api/auth/login", json={"username": "admin", "password": "sai-mat-khau"}, headers=H).status_code == 401
    r = c.post("/api/auth/login", json={"username": "ADMIN", "password": "matkhau-dai-123"}, headers=H)
    assert r.status_code == 200 and c.get("/api/state").get_json()["user"]["username"] == "admin"
    raw = (srv.extensions["supload"].config.data_file).read_text()
    assert "matkhau-dai-123" not in raw and "scrypt:" in raw


def test_login_rate_limit(c):
    setup_admin(c)
    c.post("/api/auth/logout", headers=H)
    for _ in range(5):
        c.post("/api/auth/login", json={"username": "admin", "password": "sai"}, headers=H)
    r = c.post("/api/auth/login", json={"username": "admin", "password": "matkhau-dai-123"}, headers=H)
    assert r.status_code == 429 and "thử lại sau" in r.get_json()["error"]


def test_csrf_header_and_origin_required(c):
    setup_admin(c)
    r = c.post("/api/posts", json={"message": "x"})  # thiếu header
    assert r.status_code == 403 and "CSRF" in r.get_json()["error"]
    r = c.post("/api/posts", json={"message": "x"}, headers={**H, "Origin": "https://trang-xau.com"})
    assert r.status_code == 403
    r = c.post("/api/posts", json={"message": "x"}, headers={**H, "Origin": "http://localhost"})
    assert r.status_code != 403


def test_member_cannot_change_settings_pages_or_users(c, srv):
    setup_admin(c)
    assert c.post("/api/auth/users", json={"username": "nhanvien", "password": "matkhau-nv-123"}, headers=H).status_code == 200
    m = srv.test_client()
    assert m.post("/api/auth/login", json={"username": "nhanvien", "password": "matkhau-nv-123"}, headers=H).status_code == 200
    assert m.get("/api/state").status_code == 200
    for method, path, body in (("post", "/api/settings", {"min_gap": 0}), ("post", "/api/pages", {"kind": "api"}),
                               ("post", "/api/auth/users", {"username": "x"}), ("post", "/api/settings/reveal", {"key": "openai_api_key"}),
                               ("put", "/api/comments/config", {})):
        r = getattr(m, method)(path, json=body, headers=H)
        assert r.status_code == 403 and "quản trị" in r.get_json()["error"], path
    assert m.get("/api/auth/users").status_code == 403
    assert m.post("/api/posts", json={"message": "bài của nhân viên"}, headers=H).status_code == 400  # (chưa có Page) nhưng không bị chặn quyền


def test_password_change_kills_other_sessions(c, srv):
    setup_admin(c)
    other = srv.test_client()
    other.post("/api/auth/login", json={"username": "admin", "password": "matkhau-dai-123"}, headers=H)
    assert other.get("/api/state").status_code == 200
    r = c.post("/api/auth/password", json={"current": "matkhau-dai-123", "new": "mat-khau-moi-456"}, headers=H)
    assert r.status_code == 200
    assert c.get("/api/state").status_code == 200  # phiên hiện tại vẫn giữ
    assert other.get("/api/state").status_code == 401  # phiên khác bị đăng xuất
    r = c.post("/api/auth/password", json={"current": "sai", "new": "mat-khau-moi-789"}, headers=H)
    assert r.status_code == 400


def test_user_admin_rules(c):
    setup_admin(c)
    assert c.post("/api/auth/users", json={"username": "Ab", "password": "matkhau-123"}, headers=H).status_code == 400
    assert c.post("/api/auth/users", json={"username": "admin", "password": "matkhau-123"}, headers=H).status_code == 400
    c.post("/api/auth/users", json={"username": "nv1", "password": "matkhau-123"}, headers=H)
    assert [u["username"] for u in c.get("/api/auth/users").get_json()["users"]] == ["admin", "nv1"]
    assert c.delete("/api/auth/users/admin", headers=H).status_code == 400  # không tự xoá
    assert c.post("/api/auth/users/nv1/password", json={"password": "dat-lai-12345"}, headers=H).status_code == 200
    assert c.delete("/api/auth/users/nv1", headers=H).status_code == 200


def test_local_only_features_blocked_on_server(c):
    setup_admin(c)
    for path in ("/api/system/shutdown", "/api/system/autostart", "/api/review/pick", "/api/review/open", "/api/browser/login"):
        r = c.post(path, json={}, headers=H)
        assert r.status_code == 403 and r.get_json()["local_only"], path
    r = c.post("/api/pages", json={"kind": "browser", "url": "https://www.facebook.com/p"}, headers=H)
    assert r.status_code == 400 and "Graph API" in r.get_json()["error"]
    assert c.get("/api/state").get_json()["settings"]["review_dir"].endswith("review")


def test_local_mode_has_no_login(client):
    assert client.get("/api/auth/me").get_json() == {"server": False, "user": None, "needs_setup": False}
    assert client.get("/api/state").status_code == 200
    assert client.post("/api/posts", json={"message": "x"}).status_code != 403


def test_healthz_is_public(c):
    r = c.get("/healthz")
    assert r.status_code == 200 and r.get_json() == {"ok": True}


def test_cli_users_add_reset_list(tmp_path, monkeypatch, capsys):
    from supload.cli import users as cli
    from supload.domain import users as dom
    from supload.storage import Store
    monkeypatch.setenv("SUPLOAD_HOME", str(tmp_path))
    assert cli.main(["add", "admin", "--admin", "--password", "matkhau-dai-123"]) == 0
    assert cli.main(["reset", "admin", "--password", "mat-khau-moi-456"]) == 0
    assert cli.main(["reset", "khongco", "--password", "mat-khau-moi-456"]) == 1
    assert cli.main(["list"]) == 0
    assert "admin" in capsys.readouterr().out
    data = Store(tmp_path / "data.json").load()
    assert dom.verify(data, "admin", "mat-khau-moi-456") and dom.find(data, "admin")["sv"] == 2
