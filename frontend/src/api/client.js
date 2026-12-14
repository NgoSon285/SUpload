/** Gọi API của máy chủ SUpload. Ném Error(thông báo) nếu máy chủ trả lỗi.
 *  Luôn gửi header X-SUpload (máy chủ dùng để chống CSRF khi chạy như trang web). Hết phiên đăng nhập (401)
 *  thì phát sự kiện "supload:unauthorized" để App hiện màn hình đăng nhập. */
export async function api(url, { method = "GET", body } = {}) {
  const isForm = body instanceof FormData;
  const headers = { "X-SUpload": "1", ...(body && !isForm ? { "Content-Type": "application/json" } : {}) };
  const res = await fetch(url, {
    method,
    headers,
    credentials: "same-origin",
    body: body && !isForm ? JSON.stringify(body) : body,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    if (res.status === 401 && data.need_login) window.dispatchEvent(new Event("supload:unauthorized"));
    const err = new Error(data.error || res.statusText || "Lỗi không xác định");
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

export const imgUrl = (name) => `/uploads/${encodeURIComponent(name)}`;
