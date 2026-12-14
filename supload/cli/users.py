"""Quản lý tài khoản đăng nhập từ dòng lệnh trên máy chủ (vd khi quên mật khẩu quản trị).

  docker compose exec app python -m supload.cli.users list
  docker compose exec app python -m supload.cli.users reset admin       # hỏi mật khẩu mới
  docker compose exec app python -m supload.cli.users add ten --admin   # thêm tài khoản
"""
from __future__ import annotations

import argparse
import getpass
import sys

from ..config import Config
from ..domain import users
from ..storage import Store


def _password(args) -> str:
    if args.password:
        return args.password
    p1 = getpass.getpass("Mật khẩu mới: ")
    if p1 != getpass.getpass("Nhập lại: "):
        raise ValueError("Hai mật khẩu chưa khớp")
    return p1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Tài khoản đăng nhập SUpload (chế độ máy chủ)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list", help="Liệt kê tài khoản")
    r = sub.add_parser("reset", help="Đặt lại mật khẩu (đăng xuất mọi phiên của tài khoản đó)")
    r.add_argument("username")
    r.add_argument("--password", help="Mật khẩu mới (bỏ trống để nhập ẩn)")
    a = sub.add_parser("add", help="Thêm tài khoản")
    a.add_argument("username")
    a.add_argument("--admin", action="store_true", help="Quyền quản trị")
    a.add_argument("--password", help="Mật khẩu (bỏ trống để nhập ẩn)")
    args = ap.parse_args(argv)

    store = Store(Config().data_file)
    try:
        if args.cmd == "list":
            for u in users.users(store.load()):
                print(f"{u['username']:<24} {u['role']}")
            return 0
        pw = _password(args)
        with store.transaction() as data:
            if args.cmd == "reset":
                u = users.find(data, args.username)
                if not u:
                    raise ValueError(f"Không có tài khoản {args.username}")
                users.set_password(u, pw)
            else:
                users.add(data, args.username, pw, "admin" if args.admin else "member")
        print("Xong.")
        return 0
    except ValueError as e:
        print(f"Lỗi: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
