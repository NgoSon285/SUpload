"""Tài khoản đăng nhập (chỉ dùng khi chạy trên máy chủ): data["users"].

Mật khẩu lưu dạng băm (werkzeug: scrypt). Mỗi tài khoản có `sv` (session version): đổi mật khẩu / xoá tài khoản
thì tăng sv để mọi phiên đăng nhập cũ hết hiệu lực.
"""
from __future__ import annotations

import re

from werkzeug.security import check_password_hash, generate_password_hash

from ..utils import now_iso

ROLES = ("admin", "member")
USERNAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,31}$")
MIN_PASSWORD = 8
# để so sánh mất cùng thời gian khi tài khoản không tồn tại (không lộ tên tài khoản nào có thật)
_DUMMY_HASH = generate_password_hash("supload-dummy-password")


def users(data: dict) -> list[dict]:
    return data.setdefault("users", [])


def find(data: dict, username: str) -> dict | None:
    username = (username or "").strip().lower()
    return next((u for u in users(data) if u["username"] == username), None)


def check_password_rules(password: str) -> None:
    if not isinstance(password, str) or len(password) < MIN_PASSWORD:
        raise ValueError(f"Mật khẩu cần ít nhất {MIN_PASSWORD} ký tự")
    if len(password) > 200:
        raise ValueError("Mật khẩu quá dài")


def add(data: dict, username: str, password: str, role: str = "member") -> dict:
    username = (username or "").strip().lower()
    if not USERNAME_RE.match(username):
        raise ValueError("Tên đăng nhập 3–32 ký tự: chữ thường không dấu, số, dấu . _ -")
    if role not in ROLES:
        raise ValueError("Vai trò không hợp lệ")
    if find(data, username):
        raise ValueError("Tên đăng nhập đã tồn tại")
    check_password_rules(password)
    user = {"username": username, "role": role, "password": generate_password_hash(password), "sv": 1, "created_at": now_iso()}
    users(data).append(user)
    return user


def verify(data: dict, username: str, password: str) -> dict | None:
    user = find(data, username)
    if not user:
        check_password_hash(_DUMMY_HASH, password or "")
        return None
    return user if check_password_hash(user["password"], password or "") else None


def set_password(user: dict, password: str) -> None:
    check_password_rules(password)
    user["password"] = generate_password_hash(password)
    user["sv"] = int(user.get("sv", 1)) + 1


def remove(data: dict, username: str) -> None:
    user = find(data, username)
    if not user:
        raise ValueError("Không tìm thấy tài khoản")
    if user["role"] == "admin" and sum(1 for u in users(data) if u["role"] == "admin") <= 1:
        raise ValueError("Phải còn ít nhất một tài khoản quản trị")
    data["users"] = [u for u in users(data) if u["username"] != user["username"]]


def public(user: dict) -> dict:
    return {"username": user["username"], "role": user["role"], "created_at": user.get("created_at")}
