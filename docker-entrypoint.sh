#!/bin/sh
# Khởi động trong Docker: sửa quyền thư mục dữ liệu (thư mục ./data trên VPS thường do root tạo),
# rồi chạy ứng dụng bằng tài khoản thường "supload" (không chạy bằng root).
set -e
if [ "$(id -u)" = "0" ]; then
  mkdir -p /data
  if [ "$(stat -c %u /data)" != "10001" ]; then
    chown -R 10001:10001 /data
  fi
  exec setpriv --reuid=10001 --regid=10001 --init-groups "$@"
fi
exec "$@"
