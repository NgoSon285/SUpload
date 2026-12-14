"""Điểm vào khi chạy như trang web trên máy chủ: `gunicorn -w 1 --threads 16 supload.wsgi:app`.

- Chạy đúng MỘT process (gunicorn -w 1): data.json và bộ lập lịch chỉ an toàn khi có một process.
  Lỡ chạy nhiều process thì chỉ process giữ được khoá file mới chạy bộ lập lịch (không đăng trùng bài).
- Chưa có tài khoản nào thì in "Mã thiết lập" ra log để tạo tài khoản quản trị đầu tiên trên giao diện.
"""
from __future__ import annotations

import logging
import os
import threading

from .api import auth
from .app import create_app
from .config import Config
from .domain import users
from .instance import AlreadyRunning, SingleInstance

log = logging.getLogger("supload")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

os.environ.setdefault("SUPLOAD_MODE", "server")
config = Config()
app = create_app(config)
_services = app.extensions["supload"]

try:
    _lock = SingleInstance(config.base_dir / "supload.lock", int(os.getenv("PORT", "8000"))).acquire()
except AlreadyRunning:
    _lock = None
    log.warning("Đã có process khác chạy bộ lập lịch (hãy chạy gunicorn với -w 1); process này chỉ phục vụ giao diện")
if _lock is not None and config.start_worker:
    _services.scheduler.recover_running()
    threading.Thread(target=_services.scheduler.run_forever, daemon=True, name="supload-worker").start()

if config.server and not users.users(_services.store.load()):
    log.warning("=" * 60)
    log.warning("Chưa có tài khoản nào. Mở trang web và tạo tài khoản quản trị.")
    log.warning("Mã thiết lập: %s", auth.setup_code(config))
    log.warning("=" * 60)
if config.server and not config.public_url:
    log.warning("Chưa đặt SUPLOAD_PUBLIC_URL (vd https://ten-mien-cua-ban): webhook và Instagram cần địa chỉ này")
