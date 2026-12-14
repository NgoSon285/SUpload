# SUpload: Đăng bài tự động lên Facebook Page

Ứng dụng chạy trên máy tính của bạn, có giao diện web để **soạn bài, hẹn giờ, xếp lịch hàng loạt bằng Flow kéo thả**
và tự đăng lên **Facebook Page** mà bạn quản lý.

> Muốn dùng như **trang web trên máy chủ** (mở từ điện thoại, máy khác, có đăng nhập, không cần để máy tính bật)?
> Xem [mục 15: Đưa lên máy chủ (VPS)](#15-đưa-lên-máy-chủ-vps-để-dùng-như-trang-web).

Có 2 cách đăng:

|                | **Graph API** (khuyên dùng)               | **Trình duyệt**                                      |
| -------------- | ----------------------------------------- | ---------------------------------------------------- |
| Cách hoạt động | Kênh chính thức Facebook cấp cho chủ Page | Tự thao tác trên facebook.com như người dùng         |
| Độ ổn định     | Cao                                       | Có thể hỏng khi Facebook đổi giao diện               |
| Cần chuẩn bị   | Tạo một Facebook App (miễn phí, ~10 phút) | Đăng nhập Facebook một lần                           |
| Mật khẩu       | Không cần                                 | Không lưu, bạn tự đăng nhập trong cửa sổ trình duyệt |

---

## 1. Chuẩn bị

- **Python 3.10 trở lên**: tải tại <https://www.python.org/downloads/>.
  Trên Windows, khi cài nhớ tích **“Add python.exe to PATH”**.
- Tài khoản Facebook là **quản trị viên (admin) của Page** muốn đăng.
- _(Khuyên)_ Tạo một **Page thử nghiệm** để chạy thử trước, vì bài đăng lên Page là công khai.
- Không cần Node.js: giao diện đã được build sẵn trong thư mục `web/`.

Kiểm tra Python đã cài:

```bash
python --version
```

> Trên macOS/Linux nếu lệnh trên không chạy, dùng `python3` thay cho `python` trong toàn bộ hướng dẫn.
> Trên Windows có thể dùng `py`.

## 2. Tải mã nguồn

Cách 1, dùng git:

```bash
git clone https://github.com/NgoSon285/SUpload.git
cd SUpload
```

Cách 2, không dùng git: vào trang GitHub của dự án → **Code → Download ZIP**, giải nén rồi mở cửa sổ dòng lệnh
(Terminal / Command Prompt) trong thư mục vừa giải nén.

## 3. Cài đặt (làm 1 lần)

Tạo môi trường ảo để không ảnh hưởng tới Python của máy:

**Windows (Command Prompt / PowerShell)**

```bat
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Nếu định dùng cách đăng **Trình duyệt**, cài thêm Chromium cho Playwright (~150 MB):

```bash
playwright install chromium
```

## 4. Chạy ứng dụng

```bash
python app.py
```

Trình duyệt sẽ tự mở <http://127.0.0.1:5050>. Nếu không tự mở, bạn copy địa chỉ đó dán vào trình duyệt.

- **Windows**: lần sau chỉ cần bấm đúp `start.bat` (tự dùng môi trường ảo `.venv` nếu có).
- **macOS / Linux**: lần sau chạy `source .venv/bin/activate` rồi `python app.py`.
- **Khi nào phải để ứng dụng chạy?**
  - Cách **Graph API** + bật _Hẹn giờ trên Facebook_ (mặc định): bài hẹn từ 12 phút tới 30 ngày được gửi lên Facebook
    ngay, **Facebook tự đăng kể cả khi bạn tắt máy**. Chỉ cần mở ứng dụng lúc tạo/sửa lịch (và thỉnh thoảng để
    ứng dụng đối soát trạng thái _Đã đăng_).
  - Bài _Đăng ngay_, bài còn dưới 12 phút, bài xa hơn 30 ngày, hoặc cách **Trình duyệt**: ứng dụng tự đăng khi tới giờ,
    nên cần đang chạy lúc đó. Tắt ứng dụng thì bài chưa tới giờ vẫn được giữ và đăng khi bạn mở lại.
- Dừng ứng dụng: nhấn `Ctrl + C` trong cửa sổ dòng lệnh.

### Cách không cần cài Python: SUpload.exe (Windows)

1. Tải file `SUpload-windows.zip` (mục _Actions → Build Windows → Artifacts_ trên GitHub của dự án, hoặc tự build
   bằng `packaging\build_windows.bat`), giải nén vào một thư mục cố định, ví dụ `D:\SUpload`.
2. Bấm đúp `SUpload.exe`. Lần đầu Windows có thể hiện _“Windows protected your PC”_ vì file chưa được ký số:
   bấm **More info → Run anyway**.
3. Dữ liệu (`data.json`, `uploads/`, `backups/`) nằm ngay trong thư mục đó; chép cả thư mục là mang được sang máy khác.
4. **Khởi động cùng Windows:** _Cài đặt → Ứng dụng → Khởi động cùng Windows_. Mỗi lần đăng nhập Windows, SUpload tự
   chạy ẩn (không cửa sổ, không mở trình duyệt); mở giao diện bằng <http://127.0.0.1:5050>, tắt bằng nút **Tắt ứng dụng**.

Bản `.exe` không có cách đăng **Trình duyệt** (cần Playwright + Chromium, rất nặng); dùng Page qua Graph API, hoặc chạy
từ mã nguồn bằng Python nếu cần cách Trình duyệt.

**Tự build `.exe`** trên máy Windows có Python 3.10+: bấm đúp `packaging\build_windows.bat`
→ kết quả ở `dist\SUpload\SUpload.exe` và `dist\SUpload-windows.zip`. Trên GitHub, workflow
_Build Windows_ (`.github/workflows/build-windows.yml`) chạy test, build, chạy thử bản đóng gói và xuất file zip
mỗi khi bấm _Run workflow_ hoặc đẩy một tag `v*`.

## 5. Kết nối Page

Lần đầu mở, ứng dụng tự chuyển tới trang **Cài đặt**. Bạn kết nối được **nhiều Page** (mục _Thêm Page_), mỗi Page
đăng theo cách riêng (Graph API hoặc Trình duyệt). Page đầu tiên là **Page mặc định**: bài và flow không chọn Page
riêng sẽ đăng lên Page này.

### Cách A: Graph API (khuyên dùng)

**Bước 1: Tạo Facebook App**

1. Vào <https://developers.facebook.com/apps>, đăng nhập bằng tài khoản quản trị Page.
   Nếu được hỏi, đăng ký làm nhà phát triển (miễn phí).
2. Bấm **Create App / Tạo ứng dụng**. Khi được hỏi trường hợp sử dụng, chọn **Other / Khác**, sau đó loại ứng dụng **Business**.
   (Giao diện của Facebook có thể đổi tên nút theo thời gian; mục tiêu là có một App loại Business.)
3. Vào **App settings → Basic**, chép **App ID** và **App Secret** (bấm _Show_).

> Để App ở chế độ **Development** là đủ: bạn là admin của App nên dùng được với Page của chính bạn,
> không cần gửi Facebook duyệt.

**Bước 2: Lấy User Token**

1. Mở **Graph API Explorer**: <https://developers.facebook.com/tools/explorer>.
2. Ở ô **Meta App**, chọn App vừa tạo. Ở ô **User or Page**, chọn **User Token**.
3. Ở **Permissions**, thêm 3 quyền: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`
   (thêm `read_insights` nếu muốn xem lượt tiếp cận trong trang Thống kê; thêm `pages_read_user_content`,
   `pages_manage_engagement`, `pages_messaging` để dùng trang Bình luận; `pages_manage_engagement` để tự bình luận đầu tiên / link affiliate; `instagram_basic`, `instagram_content_publish`
   để đăng chéo Instagram).
4. Bấm **Generate Access Token**, đăng nhập và **chọn mọi Page muốn quản lý** trong hộp thoại cấp quyền.
5. Chép chuỗi token vừa tạo.

**Bước 3: Kết nối trong SUpload**

1. Trang **Cài đặt → Thêm Page → Qua Graph API**.
2. Dán **App ID**, **App Secret**, **User Access Token**.
3. Bấm **Lấy danh sách Page** → bấm **Thêm** ở từng Page muốn dùng.
4. Ở mục _Page đã kết nối_, bấm **Kiểm tra** trên từng Page: thấy “Kết nối tốt tới Page …” là xong.

Ứng dụng tự đổi sang **Page Token dài hạn** (thường không hết hạn, trừ khi bạn đổi mật khẩu Facebook
hoặc gỡ quyền của App). User Token bạn dán vào không được lưu lại.

### Cách B: Trình duyệt

1. Trang **Cài đặt → Thêm Page → Qua trình duyệt**.
2. Bấm **Mở trình duyệt để đăng nhập**. Một cửa sổ Chromium mở ra, bạn tự đăng nhập Facebook (kể cả mã 2FA).
   Ứng dụng tự nhận biết khi đăng nhập xong và đóng cửa sổ. Mọi Page cách này dùng chung lần đăng nhập đó.
3. Nhập địa chỉ Page, ví dụ `https://www.facebook.com/TenPageCuaBan`, rồi bấm **Thêm Page**. Lặp lại cho Page khác.
4. Để tắt “Chạy ẩn trình duyệt” (mục _Cách đăng_) trong vài lần đầu để quan sát.

**Mỗi Page một profile Donut Browser (tuỳ chọn).** Thay vì mọi Page dùng chung một lần đăng nhập, mỗi Page có thể đăng
qua một profile riêng của [Donut Browser](https://github.com/NgoSon285/donutbrowser) với proxy và fingerprint riêng:

1. Trong Donut: tạo profile cho Page, bật API (Cài đặt → API) và chép token.
2. Trong SUpload: **Cài đặt → Cách đăng → Donut Browser**, dán token, bấm Lưu.
3. Ở Page: nút **⋯ → Profile Donut Browser…**, chọn profile, Lưu, rồi bấm **Mở để đăng nhập** và đăng nhập Facebook trong cửa sổ đó (một lần).
4. Bấm **Kiểm tra** ở Page để xác nhận đã đăng nhập.

SUpload mở profile qua API của Donut (`POST /v1/profiles/{id}/run`) và điều khiển qua CDP; xong thì tắt profile nếu chính SUpload đã mở nó.
Donut chỉ cho điều khiển khi tài khoản Donut có quyền browser automation; nếu không, bài báo lỗi “402” và bạn có thể bỏ profile Donut để quay về phiên chung.

### Quản lý các Page

Mục **Page đã kết nối** liệt kê mọi Page kèm số bài đã đăng hôm nay. Nút **Kiểm tra** thử kết nối; menu **⋯** để
_Đặt làm mặc định_, _Đổi tên hiển thị_ hoặc _Xoá Page_ (chỉ xoá được khi Page không còn bài chưa đăng).
Page qua Graph API có thêm _Đổi Access Token_: dán **User Access Token** (ứng dụng tự lấy Page token của đúng Page đó,
token dài hạn nếu đã nhập App ID/App Secret) hoặc **Page Access Token**, rồi bấm **Lưu & kiểm tra**.
Khi có từ 2 Page trở lên:

- **Soạn bài** có ô _Đăng lên Page_; **Flow** có ô chọn Page đích ở thanh trên cùng của trình dựng.
- **Lịch đăng** ghi tên Page trên từng bài và lọc được theo Page.
- **Giới hạn an toàn tính riêng cho từng Page** (Facebook giới hạn theo từng Page).

**Kiểm tra kết nối tự động:** ứng dụng thử kết nối từng Page qua API mỗi 6 giờ, và cập nhật ngay mỗi lần đăng
thành công/thất bại. Nếu một Page mất kết nối (token hết hạn, thiếu quyền, bị Facebook chặn tạm…), mọi trang hiện
**dải cảnh báo đỏ** kèm cách xử lý, và mục _Page đã kết nối_ ghi rõ lỗi. Sửa xong (vd thêm lại Page với token mới)
thì bấm **Kiểm tra** để xác nhận. Page qua trình duyệt chỉ được kiểm tra khi bạn bấm (vì phải mở trình duyệt).

> Nâng cấp từ bản cũ (một Page): Page đang kết nối tự trở thành Page đầu tiên và là Page mặc định; bài đang chờ
> được gán vào Page đó. Bạn không cần làm gì.

> Nếu đăng lỗi, ảnh chụp màn hình lúc lỗi nằm trong thư mục `screenshots/`. Nếu Facebook đổi chữ trên nút,
> sửa các biểu thức `RE_*` ở đầu file `supload/integrations/browser.py`.

### Giới hạn an toàn (cả hai cách, tính riêng từng Page)

Trang **Cài đặt → Giới hạn an toàn** giúp Page không bị Facebook hạn chế vì đăng quá dày:

| Tuỳ chọn                       | Mặc định | Ý nghĩa                                                                          |
| ------------------------------ | -------- | -------------------------------------------------------------------------------- |
| Số bài tối đa mỗi ngày         | 20       | Tính cả bài đã đăng và bài đã hẹn trên Facebook trong ngày. `0` = không giới hạn |
| Giãn cách tối thiểu giữa 2 bài | 5 phút   | Áp cho mọi bài, kể cả bài hẹn trên Facebook                                      |

Bài vượt giới hạn **không bị bỏ**, mà được tự dời sang thời điểm hợp lệ kế tiếp (giãn cách → lùi vài phút;
đủ bài trong ngày → sang ngày hôm sau cùng giờ). Lịch đăng ghi rõ _“Dời sang … vì …”_; khi soạn bài hoặc chạy flow,
ứng dụng báo trước nếu có bài bị dời.

## 6. Đăng bài đầu tiên

1. Trang **Soạn bài** → viết nội dung, kéo thả ảnh (hoặc dán bằng `Ctrl + V`), thêm link nếu muốn.
2. Chọn **Đăng ngay** hoặc **Hẹn giờ** (có sẵn các mốc: Sau 1 giờ, 20:00 tối nay, 8:00 sáng mai…).
3. Bấm **Đăng ngay / Lên lịch** (hoặc `Ctrl + Enter`).
4. Xem trạng thái ở trang **Lịch đăng**:
   - _Đang chờ → Đang đăng → Đã đăng_, hoặc _Lỗi_ (kèm lý do, có nút **Đăng lại**).
   - _Đang chờ → **Đã hẹn trên Facebook** → Đã đăng_: bài hẹn giờ đã được giao cho Facebook. Ứng dụng tự hỏi lại
     Facebook sau giờ hẹn để chuyển sang _Đã đăng_ (hoặc báo _Lỗi_ nếu quá 1 giờ mà Facebook chưa đăng).
   - **Sửa / Xoá** bài _Đã hẹn trên Facebook_ sẽ **huỷ bài hẹn trên Facebook** trước. Nếu không huỷ được (mất mạng…),
     ứng dụng không xoá để tránh đăng trùng và hỏi bạn có muốn tự xoá trên Facebook không.
5. Mở Page trên Facebook để kiểm tra bài (bài hẹn giờ nằm trong mục _Bài viết đã lên lịch_ của Page).

**Video & Reels:** bấm mục **Đăng Reels** ở menu bên trái, hoặc chọn **Bài viết / Video / Reels** ở đầu trang Soạn bài,
rồi kéo thả một file MP4/MOV/WEBM (tối đa 1 GB).
Reels cần video dọc 9:16, dài 3–90 giây. Cả hai hẹn giờ trên Facebook được như bài thường. Một bài chỉ có ảnh _hoặc_ video.
Reels chỉ đăng qua Graph API (chưa hỗ trợ cách Trình duyệt). Facebook giới hạn 30 Reels đăng qua API mỗi Page trong 24 giờ.

**Thử thật trên một Page phụ trước khi dùng cho Page chính:** dùng lệnh `kiemtra`. Lệnh đăng thử 1 video hoặc Reel,
chờ Facebook xử lý xong, lấy số liệu (cả của bài mới nhất trên Page) rồi in kết quả từng bước:

```bash
python fb_poster.py kiemtra --video clip.mp4 --page "Tên Page phụ" --xoa
```

```bash
python fb_poster.py kiemtra --video reel_doc.mp4 --reel --page "Tên Page phụ" --xoa
```

- `--page`: tên hoặc Page ID đã thêm trong ứng dụng; bỏ trống thì dùng `FB_PAGE_ID`/`FB_PAGE_TOKEN` trong `.env`.
- `--xoa`: xoá video thử sau khi kiểm tra. Bỏ cờ này nếu muốn giữ lại để xem trên Page.
- Số liệu của video vừa đăng sẽ là 0 (chưa ai xem), miễn là bước đó báo **[OK]** là API hoạt động.
- Kết quả cũng được ghi vào `post_log.jsonl`. Nếu bước nào báo **[LỖI]**, gửi nguyên dòng lỗi đó để sửa.

**Xem dạng Lịch:** ở trang **Lịch đăng**, chuyển _Danh sách → Lịch_ để xem theo **Tháng** hoặc **Tuần**.

- **Kéo một bài sang ngày khác** để dời lịch (giữ nguyên giờ). Bài _Đã hẹn trên Facebook_ được huỷ và hẹn lại tự động.
  Không kéo được về ngày đã qua.
- Bấm **+** (hoặc nhấp đúp) vào một ô ngày để soạn bài cho ngày đó; bấm vào bài để sửa.
- Màu theo trạng thái: xanh tím = đang chờ, xanh lơ = đã hẹn trên Facebook, xanh lá = đã đăng, đỏ = lỗi.

## 7. Nhập bài hàng loạt từ Excel / CSV

Trang **Lịch đăng → Nhập từ file**:

1. Tải **File mẫu Excel** (hoặc CSV), mỗi dòng là một bài:

   | Cột       | Bắt buộc | Ghi chú                                                                                                                |
   | --------- | -------- | ---------------------------------------------------------------------------------------------------------------------- |
   | Nội dung  | ✔        | Có thể viết nhiều đoạn trong một ô (Alt+Enter trong Excel)                                                             |
   | Link      |          | `https://…`                                                                                                            |
   | Ảnh       |          | Link ảnh `https://…` (ứng dụng tự tải về) hoặc tên ảnh đã có trong thư viện; nhiều ảnh cách nhau bởi dấu phẩy          |
   | Thời gian |          | `01/12/2026 20:00` (hoặc `2026-12-01 20:00`, hoặc ô ngày giờ của Excel). Để trống = đăng ngay; chỉ có ngày = 9:00 sáng |
   | Page      |          | Tên Page (hoặc Page ID). Để trống = Page mặc định                                                                      |

   Tên cột viết có dấu hay không dấu, tiếng Việt hay tiếng Anh đều được (`noi dung`, `message`…). CSV dùng dấu phẩy hoặc chấm phẩy.

2. Kéo thả file vào hộp thoại → xem trước từng dòng; dòng lỗi tô đỏ kèm lý do (sai thời gian, Page không tồn tại…).
3. Bấm **Nhập N bài**. Có dòng lỗi thì sửa file rồi chọn lại, hoặc **Nhập các dòng hợp lệ, bỏ qua dòng lỗi**.

Bài nhập vào vẫn tuân theo **giới hạn an toàn** của từng Page. Tối đa 500 bài mỗi lần.

**Video / Reels từ file:** thêm cột **Video** (link `.mp4` hoặc tên video đã có trong Thư viện) và cột **Loại**
(`Bài viết`, `Video` hoặc `Reels`). Video dạng link được tải về khi bấm Nhập. Một dòng chỉ có ảnh _hoặc_ video.

### Trợ lý AI (OpenAI)

Trong **Soạn bài**, nút **✨ Trợ lý AI** có 4 việc: _Viết lại hay hơn_, _Tạo phiên bản khác_ (có thể dùng tất cả làm
“nhiều phiên bản” cho khối Bài viết trong Flow), _Gợi ý hashtag_, _Viết bài từ ý tưởng_. Mỗi lần cho 3 phương án, chọn
giọng văn (thân thiện, chuyên nghiệp, vui nhộn, ngắn gọn) rồi bấm **Dùng bản này**.

Cần **API key OpenAI của riêng bạn**: tạo tại <https://platform.openai.com/api-keys>, dán vào **Cài đặt → Trợ lý AI**
(hoặc đặt biến môi trường `OPENAI_API_KEY`). Tài khoản OpenAI phải có nạp tiền (credit). Mỗi lần gợi ý tính một khoản
phí nhỏ vào tài khoản đó. Model mặc định `gpt-5.4-mini` (nhanh, rẻ); ô **Model** cho chọn gợi ý hoặc gõ tên model bất kỳ.
Nếu báo "Không tìm thấy model", hãy đổi sang model mà tài khoản của bạn dùng được (xem tại <https://platform.openai.com/docs/models>).

**Dịch vụ tương thích OpenAI** (Ollama, LM Studio, OpenRouter, Groq…): điền **Địa chỉ API** (vd `http://localhost:11434/v1`
cho Ollama), tên model của dịch vụ đó, và key của dịch vụ (Ollama nhận key bất kỳ). Model phải hỗ trợ trả JSON theo
schema (structured outputs).
AI được dặn không bịa giá, ngày, địa chỉ hay khuyến mãi, nhưng **hãy đọc lại trước khi đăng**.

### Bình luận đầu tiên và bài affiliate

Trong **Soạn bài** (bài viết, video, Reels) có thể tích:

- **Tự bình luận đầu tiên bằng AI**: bài lên Facebook xong, AI (nhà cung cấp chọn trong Cài đặt → Trợ lý AI) viết 1 câu
  khơi gợi tương tác và ứng dụng bình luận ngay dưới bài, bằng tên Page.
- **Bài đăng affiliate** + **Link sản phẩm affiliate**: bình luận link sản phẩm dưới bài. Bật cả hai thì bình luận là câu
  AI viết (mời bấm link) và link ở dòng dưới; AI lỗi thì vẫn bình luận link (`👉 Link sản phẩm: …`).

Bài hẹn giờ trên Facebook được bình luận khi ứng dụng thấy bài đã lên. Lỗi thì thử lại tối đa 3 lần, cách nhau 10 phút;
trạng thái hiện dưới bài trong **Lịch đăng** (rê chuột để xem nội dung bình luận). Chỉ áp dụng cho Page kết nối qua
Graph API (không cho Instagram và Page đăng qua Trình duyệt). Token cần thêm quyền **`pages_manage_engagement`** (khác `pages_manage_posts` dùng để đăng bài);
đổi token xong, các bài chưa bình luận được sẽ tự thử lại.

**Bình luận vào bài đã đăng**: trong **Lịch đăng** → tab **Đã đăng**, bấm 💬 _Bình luận vào bài_ trên bài (bài viết,
video, Reels), tự viết hoặc bấm **AI gợi ý** để chọn 1 trong 3 câu rồi sửa → **Bình luận**. Bình luận đăng bằng tên Page
(cần quyền `pages_manage_engagement`); số lần Page đã bình luận hiện dưới bài.

### Ảnh sản phẩm (Shopee, TikTok Shop)

Trang **Ảnh sản phẩm** dùng để lấy ảnh sản phẩm về máy làm bài review, mỗi sản phẩm một thư mục.

1. **Thư mục lưu ảnh**: bấm **Chọn thư mục…** (hộp chọn của hệ điều hành) hoặc dán đường dẫn đầy đủ (vd
   `/Users/ten/Pictures/Review` hoặc `D:\Review`) rồi **Lưu**. Bắt buộc làm trước; chưa có thư mục thì ứng dụng tự tạo.
2. Dán link sản phẩm, **mỗi dòng một link** → **Lấy ảnh**.

Phần lấy ảnh đang phát triển: hiện nút **Lấy ảnh** chỉ báo "Đang phát triển".

### Bình luận: hộp bình luận và tự động xử lý

Trang **Bình luận** gom bình luận trên các bài trong 7 ngày gần đây của mọi Page (qua Graph API). Ứng dụng tự đọc bình luận mới
mỗi 3 phút (bấm **Đồng bộ ngay** để đọc liền). Với mỗi bình luận bạn có thể:

- **Trả lời** công khai, hoặc tick **Nhắn riêng qua Messenger** (Facebook chỉ cho nhắn riêng **1 lần** mỗi bình luận, trong **7 ngày**).
- **AI gợi ý**: 3 câu trả lời mẫu dựa trên bình luận và nội dung bài (cần API key OpenAI).
- **Ẩn / Hiện lại** bình luận; **Mở trên Facebook**.

Bấm **Tự động** để đặt quy tắc cho bình luận mới:

- **Ẩn bình luận có số điện thoại** (0912…, +84…, có dấu cách/chấm ở giữa vẫn nhận ra), ẩn luôn hoặc tự hiện lại sau 1 giờ – 7 ngày.
- **Ẩn bình luận chứa từ** (vd tên đối thủ, từ thô tục).
- **Trả lời theo từ khoá**: bình luận có “giá”, “ib”… → trả lời công khai và/hoặc nhắn riêng. Dùng `{ten}` để gọi tên khách,
  `{a|b}` để chọn ngẫu nhiên cho đỡ trùng lặp. Không phân biệt hoa thường, có dấu hay không dấu.
- Chỉ bình luận đến **sau khi bật** mới được xử lý; lần đồng bộ đầu tiên chỉ ghi nhận bình luận cũ.

**Quyền cần thêm** khi tạo User Token (ngoài 3 quyền đăng bài): `pages_read_user_content` (đọc bình luận),
`pages_manage_engagement` (trả lời, ẩn), `pages_messaging` (nhắn riêng). Thiếu quyền, trang Bình luận sẽ báo rõ.

### Đăng chéo Instagram (thử nghiệm)

Nếu Page đã liên kết **tài khoản Instagram doanh nghiệp/nhà sáng tạo**, bấm **Kiểm tra** ở Cài đặt → Page sẽ hiện nhãn
_Instagram @tên_. Khi đó trang Soạn bài có ô **Đăng cả lên Instagram**: ứng dụng tạo thêm một bài riêng cho Instagram
(nhãn _Instagram_ trong Lịch đăng, giới hạn an toàn tính riêng).

- Ảnh → bài ảnh (nhiều ảnh = album, tối đa 10). Video/Reels → Reels. Instagram **bắt buộc có ảnh hoặc video**; link không bấm được.
- API Instagram chỉ nhận ảnh qua link public, nên ảnh được tải lên Facebook ở chế độ ẩn để lấy link rồi xoá sau khi đăng.
  Video được tải thẳng lên. Instagram **không có hẹn giờ qua API**: bài hẹn giờ do ứng dụng tự đăng khi tới giờ (cần để máy chạy).
- **Quyền cần thêm** khi tạo User Token: `instagram_basic`, `instagram_content_publish`.
- Đây là tính năng **thử nghiệm** (mới chạy với Graph API giả lập). Thử trước bằng:
  `python fb_poster.py kiemtra --video reel.mp4 --reel --instagram --page "Tên Page"`.

### Thư viện nội dung

Trang **Thư viện** lưu những thứ dùng lại nhiều lần:

- **Đoạn nội dung**: _Bộ hashtag_, _Chữ ký_ (địa chỉ, hotline…), _Mẫu bài_. Khi soạn bài bấm **Chèn từ thư viện**:
  hashtag/chữ ký được thêm vào cuối bài; mẫu bài điền vào khung trống. Mục hay dùng hiện lên đầu.
- **Ảnh & video**: mọi file đã tải lên, kèm số bài/flow đang dùng. Xoá được file không còn dùng.
  Khi soạn bài, bấm **Chọn ảnh đã tải** để dùng lại ảnh cũ thay vì tải lên lần nữa.

## 8. Lên lịch hàng loạt bằng Flow

Trang **Flow chiến dịch** thay cho việc soạn từng bài: kéo thả các khối và nối chúng lại.
Bạn tạo được **nhiều flow**, mỗi flow là một kịch bản dùng lại được (vd “Khuyến mãi cuối tuần”, “Tuyển dụng”).

### Quản lý flow

Mở trang **Flow chiến dịch** sẽ thấy danh sách flow dạng thẻ. Mỗi thẻ cho biết số khối, số bài dự kiến,
số bài đang chờ / đã đăng / lỗi, lần sửa và lần chạy gần nhất.

| Việc cần làm      | Cách làm                                                                                                   |
| ----------------- | ---------------------------------------------------------------------------------------------------------- |
| Tạo flow          | **Tạo flow** → đặt tên, mô tả → chọn _Flow trống_ hoặc _Mẫu chiến dịch_ → **Tạo và mở**                    |
| Sửa nội dung flow | Bấm **Mở** trên thẻ (tự lưu khi sửa, nút **← Tất cả flow** để quay lại)                                    |
| Đổi tên / mô tả   | Menu **⋯** trên thẻ → _Đổi tên & mô tả_ (hoặc menu **Flow** trong trình dựng)                              |
| Nhân bản          | Menu **⋯** → _Nhân bản_: tạo bản sao để biến tấu mà không ảnh hưởng bản gốc                                |
| Xoá               | Menu **⋯** → _Xoá_. Nếu flow còn bài chưa đăng trong Lịch đăng, bạn chọn được có xoá luôn các bài đó không |
| Sao lưu / chia sẻ | Menu **⋯** → _Xuất file_ (`.supload-flow.json`); **Nhập file** để thêm lại                                 |
| Tìm nhanh         | Ô tìm theo tên/mô tả; sắp xếp _Mới sửa_, _Tên A–Z_, _Mới chạy_                                             |

> File xuất chỉ chứa tên ảnh, không chứa ảnh. Nhập trên máy khác thì cần copy cả thư mục `uploads/`.

### Dựng flow

| Nhóm      | Khối          | Dùng để                                                                                                                                                   |
| --------- | ------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Khởi đầu  | **Bắt đầu**   | Chạy ngay khi bấm _Chạy flow_, hoặc từ một thời điểm cụ thể.                                                                                              |
| Nội dung  | **Bài viết**  | Một bài: chọn _Loại bài_ là Bài viết (ảnh), **Video** hoặc **Reels**. Bật _Nhiều phiên bản_ (cách nhau bằng dòng `---`) để mỗi lần chọn ngẫu nhiên 1 bản. |
|           | **Nhiều bài** | Dán nhiều bài (tách theo dòng trống / dòng `---` / mỗi dòng), thả nhiều ảnh, chọn khoảng cách giữa các bài, xáo trộn, giới hạn số bài.                    |
|           | **Định dạng** | Thêm phần đầu/cuối (hashtag, chữ ký, hotline) cho mọi bài phía sau.                                                                                       |
| Thời gian | **Chờ**       | Chờ cố định, ngẫu nhiên trong khoảng, tới giờ cố định hằng ngày, hoặc tới thứ trong tuần.                                                                 |
|           | **Khung giờ** | Chỉ đăng vào ngày/giờ cho phép (vd T2–T6, 08:00–21:00); bài ngoài khung tự lùi sang khung kế.                                                             |
|           | **Lặp lại**   | Chạy các khối phía sau N lần, mỗi lần cách nhau X.                                                                                                        |

Cách dùng:

1. Kéo khối từ cột trái vào bảng vẽ, hoặc **bấm** vào khối để thêm nối tiếp khối đang chọn.
2. Nối khối: kéo từ chấm dưới khối này sang khối khác. Xoá: chọn khối/đường nối rồi nhấn `Delete`.
3. Bấm vào khối để cấu hình ở cột phải. Mục **Tuỳ chỉnh khối** cho phép đặt tên, ghi chú hoặc **tắt khối**.
4. Xem thẻ **Lịch dự kiến** để biết chính xác bài nào đăng lúc nào. Khối viền cam là khối cần kiểm tra.
5. Bấm **Chạy flow**: toàn bộ bài được đưa vào **Lịch đăng**, ở đó bạn vẫn sửa/xoá từng bài được.

Mẹo:

- Viết `{Chào|Xin chào} {bạn|mọi người}` để chọn ngẫu nhiên một phương án.
- Lựa chọn ngẫu nhiên được cố định theo flow, nên **Lịch dự kiến chính là lịch sẽ chạy**. Bấm nút 🎲 để xáo lại.
- Bài nối ngay sau bài khác mà không có khối **Chờ** ở giữa sẽ đăng cùng lúc; hãy chèn khối Chờ để giãn ra.
- Flow tự lưu, chọn lại ở ô danh sách flow phía trên.

### Thống kê tương tác

Trang **Thống kê** cho biết các bài đăng qua **Graph API** đang được tương tác thế nào (bài qua Trình duyệt không có số liệu):

- Ứng dụng tự lấy **cảm xúc, bình luận, chia sẻ, tiếp cận** của bài khoảng 10 phút sau khi đăng, rồi cập nhật mỗi 6 giờ trong 14 ngày.
  Bấm **Cập nhật số liệu** để lấy lại ngay.
- **Giờ hiệu quả nhất**: khung giờ có từ 2 bài trở lên và tương tác trung bình cao hơn mức chung. Dùng nó để đặt khối
  **Khung giờ** trong Flow.
- Biểu đồ theo giờ và theo thứ (rê chuột để xem số liệu, hoặc bật _Xem dạng bảng số liệu_), danh sách bài nổi bật.
- **Tiếp cận / lượt xem** cần thêm quyền `read_insights` khi tạo User Token; thiếu quyền này các số liệu khác vẫn hiện đủ.
  Với bài thường là số người xem (`post_total_media_view_unique`), với video/Reels là lượt xem (`total_video_views`).
  Từ 06/2026 Meta đã khai tử `post_impressions_unique` và `total_video_impressions*`; ứng dụng đã chuyển sang chỉ số mới.
  Nếu Meta đổi chỉ số lần nữa, trang Thống kê sẽ báo "Facebook không còn hỗ trợ chỉ số tiếp cận này" (các số khác vẫn đủ).
- **Reels**: Facebook giới hạn **30 Reels đăng qua API mỗi Page trong 24 giờ**. Video nên dọc 9:16, dài 3–90 giây.

**Xuất báo cáo Excel:** bấm **Xuất Excel** ở trang Thống kê để tải file `.xlsx` theo khoảng ngày và Page đang xem, gồm các
trang _Tổng quan_, _Bài viết_ (từng bài kèm số liệu và link), _Theo giờ_, _Theo thứ_, _Bình luận_. Tiện gửi sếp hoặc khách hàng.

**Tự đăng lại bài hiệu quả** (thẻ cuối trang Thống kê): bật lên thì mỗi tuần ứng dụng chọn 1–7 bài (tuỳ chọn) có tương tác từ
mức trung bình của Page trở lên, đã đăng lâu hơn 14/30/60/90 ngày, rồi đưa lại vào lịch vào **giờ hiệu quả nhất** của Page
(ngày hôm sau). Một bài không bị đăng lại quá thường xuyên. Bật **Nhờ AI viết lại** để mỗi lần đăng lại có câu chữ khác
(cần API key OpenAI; AI lỗi thì đăng nguyên văn). Nút **Đăng lại ngay** đưa bài kế tiếp vào lịch luôn; nút **Đăng lại**
cạnh từng bài nổi bật mở bài đó trong Soạn bài để chỉnh trước khi đăng.

## 9. Dữ liệu được lưu ở đâu

| File / thư mục | Nội dung                                                  |
| -------------- | --------------------------------------------------------- |
| `data.json`    | Cài đặt, **token**, lịch đăng, flow, nhật ký              |
| `uploads/`     | Ảnh bạn đã tải lên                                        |
| `backups/`     | Bản sao lưu tự động của `data.json` (giữ 14 bản gần nhất) |
| `fb_profile/`  | Phiên đăng nhập Facebook (chỉ khi dùng cách Trình duyệt)  |
| `screenshots/` | Ảnh chụp khi đăng lỗi (cách Trình duyệt)                  |

Mặc định các thư mục này nằm cạnh `app.py`. Muốn để chỗ khác (ổ khác, thư mục đồng bộ…), đặt biến môi trường
`SUPLOAD_HOME` trước khi chạy, ví dụ Windows `set SUPLOAD_HOME=D:\SUploadData`, macOS/Linux `export SUPLOAD_HOME=~/SUploadData`.

**Sao lưu & dọn dẹp tự động** (mỗi ngày một lần khi ứng dụng chạy; hoặc bấm _Sao lưu & dọn dẹp ngay_ trong
**Cài đặt → Dữ liệu & sao lưu**):

- Sao lưu `data.json` vào `backups/data-NămThángNgày-GiờPhútGiây.json` (trước khi dọn).
- Xoá khỏi danh sách các bài **đã đăng** quá 90 ngày (đổi được: 30 ngày, 1 năm, hoặc giữ mãi). Bài lỗi/đang chờ không bị đụng tới.
- Xoá ảnh trong `uploads/` không còn bài hay flow nào dùng, sau 7 ngày (để không xoá nhầm ảnh trong bản nháp).

**Khôi phục từ bản sao lưu:** tắt ứng dụng, chép file mong muốn trong `backups/` đè lên `data.json`, rồi mở lại.

**Chỉ chạy được một ứng dụng mỗi lúc** trên cùng thư mục dữ liệu: nếu lỡ chạy `python app.py` lần hai, nó sẽ báo
“đã chạy ở cửa sổ khác” và mở lại giao diện đang chạy, thay vì chạy song song (hai phiên cùng chạy sẽ đăng trùng bài).

- **Không chia sẻ** `data.json`, `backups/` và `fb_profile/`: ai có chúng là đăng được lên Page của bạn.
  Các thư mục này đã nằm trong `.gitignore`.
- Ứng dụng chỉ mở ở `127.0.0.1`, máy khác trong mạng không truy cập được.

## 10. Xử lý lỗi thường gặp

| Hiện tượng                                                    | Cách xử lý                                                                                                                    |
| ------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `python` không được nhận diện                                 | Cài lại Python, tích “Add to PATH”; hoặc dùng `py` (Windows) / `python3` (macOS, Linux).                                      |
| “SUpload đã chạy ở cửa sổ khác”                               | Đã có một cửa sổ đang chạy: dùng giao diện đó (vừa được mở lại). Muốn khởi động lại thì tắt cửa sổ cũ bằng `Ctrl + C` trước.  |
| `Address already in use` / cổng 5050 bận                      | Chạy ở cổng khác: Windows `set PORT=5060` rồi `python app.py`; macOS/Linux `PORT=5060 python app.py`.                         |
| Trang trắng, báo “Chưa có giao diện”                          | Thư mục `web/` bị thiếu: tải lại mã nguồn, hoặc build lại (mục 12).                                                           |
| Lỗi `[190] ...`                                               | Token hết hạn/không hợp lệ: lấy User Token mới ở Graph API Explorer, rồi menu **⋯** của Page → _Đổi Access Token_.                                    |
| Lỗi `[200] ...` hoặc `[10] ...`                               | Thiếu quyền: tạo lại token với đủ 3 quyền và nhớ **chọn đúng Page** khi cấp quyền.                                            |
| Lỗi `[368] ...`                                               | Facebook tạm chặn vì đăng quá dày/nội dung giống spam: giãn lịch đăng, đa dạng nội dung.                                      |
| “Không có Page nào” khi lấy danh sách                         | Tài khoản chưa là admin của Page, hoặc khi cấp quyền chưa chọn Page đó.                                                       |
| Bài hẹn giờ không được đăng                                   | Bài _Đang chờ_ (chưa _Đã hẹn trên Facebook_) cần ứng dụng đang chạy lúc tới giờ; kiểm tra giờ của máy tính có đúng không.     |
| Bài bị “Dời sang …”                                           | Do **Giới hạn an toàn** (số bài/ngày, giãn cách). Chỉnh trong Cài đặt nếu muốn.                                               |
| “Không huỷ được bài hẹn trên Facebook”                        | Kiểm tra mạng rồi thử lại; hoặc chọn _Vẫn xoá khỏi danh sách_ rồi tự xoá bài hẹn trong mục _Bài viết đã lên lịch_ của Page.   |
| Bài bị đánh dấu Lỗi “Ứng dụng bị tắt khi đang đăng”           | Kiểm tra Page xem bài đã lên chưa rồi mới bấm **Đăng lại** để tránh trùng.                                                    |
| Cách Trình duyệt: `chưa cài playwright` / `chưa cài Chromium` | Chạy app trong `.venv` (`source .venv/bin/activate`), rồi `pip install -r requirements.txt` và `playwright install chromium`. |
| Cách Trình duyệt: không tìm thấy nút                          | Xem ảnh trong `screenshots/`; tắt chạy ẩn để quan sát; sửa `RE_*` trong `supload/integrations/browser.py`.                    |

Mọi hoạt động và lỗi đều được ghi ở trang **Nhật ký**.

## 11. Chạy kiểm thử (tuỳ chọn)

```bash
pip install -r requirements-dev.txt
python -m pytest
```

Facebook được giả lập trong mọi test, **không đăng bài thật**.

| File                                                                          | Kiểm tra                                                                                                                      |
| ----------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `tests/test_planner.py`                                                       | Giới hạn an toàn (logic thuần)                                                                                                |
| `tests/test_facebook.py`                                                      | Lớp Graph API: đăng, hẹn giờ, huỷ, kiểm tra trạng thái                                                                        |
| `tests/test_fb_scheduling.py`                                                 | Vòng đời bài hẹn trên Facebook, đối soát, giới hạn an toàn trong luồng nền                                                    |
| `tests/test_app.py`                                                           | API, luồng đăng nền, quản lý flow, token không lộ ra trình duyệt                                                              |
| `tests/test_pages.py`                                                         | Nhiều Page: chuyển dữ liệu cũ, đăng đúng Page, giới hạn theo Page                                                             |
| `tests/test_maintenance.py`, `tests/test_instance.py`, `tests/test_health.py` | Sao lưu & dọn dẹp, chặn chạy 2 lần, kiểm tra kết nối                                                                          |
| `tests/test_system.py`                                                        | Tự khởi động cùng Windows, đường dẫn khi đóng gói `.exe`                                                                      |
| `tests/test_ai.py`                                                            | Trợ lý AI (OpenAI API giả lập: không gọi mạng, không tốn phí)                                                                 |
| `tests/test_insights.py`                                                      | Lấy chỉ số tương tác, tổng hợp, giờ hiệu quả                                                                                  |
| `tests/test_video.py`                                                         | Video thường & Reels (tải lên 3 bước, hẹn giờ, đối soát)                                                                      |
| `tests/test_import.py`, `tests/test_library.py`                               | Nhập bài từ CSV/Excel, thư viện nội dung & ảnh                                                                                |
| `tests/test_e2e.py`                                                           | Giao diện thật bằng trình duyệt tự động (kể cả kéo thả trên Lịch) (cần `playwright install chromium`; tự bỏ qua nếu chưa cài) |

Kiểm thử bộ tính lịch của Flow (cần Node.js 18+):

```bash
cd frontend
npm install
npm test
```

## 12. Sửa giao diện (dành cho lập trình viên)

Mã nguồn giao diện nằm trong `frontend/` (Vite + React 18, Mantine, React Flow, Tabler Icons). Cần Node.js 18+.

```bash
python app.py                 # cửa sổ 1: chạy API ở cổng 5050
cd frontend && npm install    # cửa sổ 2
npm run dev                   # http://localhost:5173, tự tải lại khi sửa code
npm run build                 # build ra ../web để python app.py phục vụ
```

Thêm loại khối Flow mới: khai báo trong `frontend/src/features/flow/engine/nodes.jsx` (trường cấu hình, mặc định,
cách tính lịch); bảng Thuộc tính tự sinh giao diện từ khai báo đó.

## 13. Dùng bằng dòng lệnh (không cần giao diện)

Tạo `.env` từ mẫu `.env.example` và điền `FB_APP_ID`, `FB_APP_SECRET`, rồi:

```bash
python fb_poster.py token --user-token <USER_TOKEN>   # in ra FB_PAGE_ID / FB_PAGE_TOKEN để dán vào .env
python fb_poster.py post -m "Xin chào" -p ./anh.jpg
python fb_poster.py post -m "Hẹn giờ" -s "2026-12-01 09:00"   # Facebook tự đăng (10 phút – 30 ngày)
python fb_poster.py batch posts.json --delay 120              # mẫu: posts.example.json
```

Cách Trình duyệt bằng dòng lệnh:

```bash
python browser_poster.py login
python browser_poster.py post --page https://www.facebook.com/TenPage -m "Xin chào" -p ./anh.jpg
```

Giá trị trong `.env` (`FB_PAGE_ID`, `FB_PAGE_TOKEN`…) cũng được giao diện dùng làm mặc định khi chưa cấu hình.

## 14. Kiến trúc

```
app.py, fb_poster.py, browser_poster.py   Lối vào (chỉ vài dòng, gọi vào package supload/)
packaging/                    Đóng gói SUpload.exe (PyInstaller spec, launcher, build_windows.bat)

supload/                      Backend (Python, Flask)
  app.py                      create_app(config): ghép các phần lại (application factory)
  wsgi.py                     Lối vào khi chạy trên máy chủ (gunicorn), xem mục 15
  config.py                   Đường dẫn & cài đặt mặc định (không dùng biến toàn cục); SUPLOAD_MODE=server
  storage.py                  Store: đọc/ghi data.json an toàn luồng, transaction
  domain/                     Nghiệp vụ thuần, không phụ thuộc Flask/mạng
    posts.py                    vòng đời bài: pending → running/scheduled → done/error
    pages.py                    các Page đã kết nối, chuyển dữ liệu kiểu cũ
    health.py                   tình trạng kết nối từng Page, lỗi Facebook dễ hiểu
    flows.py  settings.py  users.py (tài khoản đăng nhập trên máy chủ)
    planner.py                  giới hạn an toàn: tính thời điểm đăng thực tế
  integrations/               Giao tiếp bên ngoài
    facebook.py                 Graph API (đăng, hẹn giờ, huỷ, kiểm tra)
    browser.py                  Playwright
  services/                   Điều phối
    publisher.py                đăng ngay / giao Facebook hẹn giờ / huỷ / đối soát
    scheduler.py                luồng nền: đối soát → đăng bài đến giờ → giao Facebook → kiểm tra kết nối → bảo trì
    maintenance.py              sao lưu & dọn dữ liệu hằng ngày
  api/                        HTTP, mỗi file một nhóm tài nguyên (Flask blueprint)
    state.py  posts.py  flows.py  pages.py  settings.py
    auth.py                     đăng nhập, phân quyền, chống CSRF (chỉ khi chạy trên máy chủ)
    webhooks.py                 webhook bình luận của Facebook, link ảnh public có chữ ký
  cli/                        Dòng lệnh (fb_poster.py, browser_poster.py, users.py: tài khoản trên máy chủ)

frontend/src/                 Giao diện (React + Mantine + React Flow)
  app/                        Khung ứng dụng, context dùng chung
  api/                        client.js (fetch) + endpoints.js (mọi API, gom theo nhóm)
  components/                 UI dùng chung: PageHeader, PhotoPicker, PostPreview, EmptyState…
  features/                   Mỗi tính năng một thư mục
    compose/  queue/  log/  settings/
    flow/  FlowPage, FlowList, FlowDialogs, editor/ (bảng vẽ, khối, thuộc tính), engine/ (tính lịch, danh mục khối)
  lib/                        Tiện ích: thời gian, localStorage, form, Page

web/                          Giao diện đã build (không sửa trực tiếp)
Dockerfile, docker-compose.yml, Caddyfile, .env.server.example   Chạy trên máy chủ (mục 15)
tests/                        Kiểm thử Python (pytest)
```

Nguyên tắc: `api/` chỉ nhận/trả HTTP rồi gọi `domain/` và `services/`; `domain/` không gọi mạng nên test nhanh,
không cần giả lập; mọi lời gọi Facebook đi qua `integrations/facebook.call` (test thay bằng bản giả).

## 15. Đưa lên máy chủ (VPS) để dùng như trang web

Chạy SUpload trên một máy chủ có tên miền, mở bằng `https://ten-mien-cua-ban` từ bất kỳ đâu. Khác với bản máy tính:

| | Bản máy tính | Bản máy chủ |
|---|---|---|
| Đăng nhập | Không cần | **Bắt buộc** (tài khoản quản trị / nhân viên) |
| Đăng bài | Graph API hoặc Trình duyệt | **Chỉ Graph API** (Facebook chặn đăng nhập trình duyệt từ máy chủ) |
| Bài hẹn giờ, Instagram | Cần để máy bật | Máy chủ chạy 24/7 |
| Bình luận mới | Hỏi 3 phút/lần | **Tức thì** qua webhook (hỏi dự phòng 30 phút/lần) |
| Ảnh cho Instagram | Tải tạm lên Facebook để lấy link | Ảnh JPEG dùng thẳng link của trang |

### Cần chuẩn bị

- Một **VPS** Ubuntu 22.04/24.04, tối thiểu 1 vCPU, 1–2 GB RAM, 20 GB ổ đĩa (nhà cung cấp trong nước hoặc
  Hetzner, DigitalOcean…). Mở cổng **80** và **443**.
- Một **tên miền** (hoặc tên miền con, vd `supload.tiembanh.vn`): tạo bản ghi **A** trỏ về IP của VPS.
- App Facebook như ở [mục 5](#5-kết-nối-page) (App ID, App Secret).

### Các bước

1. Đăng nhập VPS bằng SSH rồi cài Docker:

   ```bash
   curl -fsSL https://get.docker.com | sh
   ```

2. Tải mã nguồn (repo riêng tư thì dùng [deploy key](https://docs.github.com/authentication/connecting-to-github-with-ssh/managing-deploy-keys) hoặc token):

   ```bash
   git clone https://github.com/NgoSon285/SUpload.git && cd SUpload
   ```

3. Tạo file cấu hình rồi sửa `DOMAIN`, `FB_APP_ID`, `FB_APP_SECRET`:

   ```bash
   cp .env.server.example .env && nano .env
   ```

4. Chạy (lần đầu mất vài phút để build):

   ```bash
   docker compose up -d --build
   ```

   Caddy tự xin chứng chỉ HTTPS miễn phí cho tên miền. Cổng 8000 của ứng dụng không mở ra Internet.

5. Lấy **mã thiết lập** trong log:

   ```bash
   docker compose logs app | grep "Mã thiết lập"
   ```

   Mở `https://ten-mien-cua-ban`, nhập mã thiết lập, tên đăng nhập và mật khẩu để tạo **tài khoản quản trị**.
   Mã này để người lạ không chiếm được trang trước bạn.

6. Vào **Cài đặt → Thêm Page** và kết nối Page qua Graph API như bình thường.
   Thêm tài khoản cho nhân viên ở **Cài đặt → Người dùng** (hoặc menu tài khoản góc phải → *Quản lý người dùng*):
   - **Quản trị viên**: làm được mọi việc.
   - **Nhân viên**: soạn bài, lên lịch, trả lời bình luận; không đổi được cài đặt, Page, tài khoản.

7. (Nên làm) **Bình luận tức thì**: **Cài đặt → Bình luận tức thì (Webhook)** có sẵn *Callback URL* và *Verify token*.
   Trên trang App Facebook: **Webhooks** → chọn **Page** → *Subscribe to this object* → dán 2 giá trị → *Verify and save* →
   bật trường **feed**. Quay lại SUpload bấm **Bật cho các Page**. Token cần thêm quyền `pages_manage_metadata`.

### Cập nhật phiên bản mới

```bash
git pull && docker compose up -d --build
```

### Dữ liệu và sao lưu

Mọi dữ liệu nằm trong thư mục `data/` cạnh `docker-compose.yml`: `data.json`, ảnh/video (`uploads/`), bản sao lưu hằng
ngày (`backups/`), khoá phiên đăng nhập (`secret_key`). Bản sao lưu hằng ngày nằm **trên cùng ổ đĩa VPS**, nên hãy định kỳ
chép thư mục `data/` ra nơi khác, ví dụ từ máy tính của bạn:

```bash
scp -r root@IP-VPS:SUpload/data ./supload-backup-$(date +%F)
```

Chuyển sang VPS khác: chép thư mục `data/` và file `.env` sang, chạy lại bước 4.

### Quên mật khẩu

Quản trị viên đặt lại mật khẩu cho nhân viên ở **Cài đặt → Người dùng**. Quên mật khẩu quản trị thì chạy trên VPS:

```bash
docker compose exec app python -m supload.cli.users reset admin
```

Các lệnh khác: `... users list` (liệt kê), `... users add ten --admin` (thêm tài khoản quản trị).

### Bảo mật

- Mật khẩu được băm (scrypt), phiên đăng nhập là cookie `HttpOnly`, `Secure`, `SameSite`. Đổi mật khẩu thì mọi thiết bị khác bị
  đăng xuất. Sai mật khẩu 5 lần trong 15 phút thì tạm khoá đăng nhập.
- Mọi thao tác thay đổi dữ liệu được chống CSRF; webhook chỉ nhận request có chữ ký hợp lệ từ App Secret của bạn.
- Link ảnh public cho Instagram có chữ ký, không đoán được; thư mục `uploads/` vẫn cần đăng nhập.
- Các tính năng chỉ dành cho máy tính (hộp chọn thư mục, mở Finder/Explorer, đăng qua trình duyệt, Donut, tự khởi động)
  bị tắt trên máy chủ.
- Không mở cổng 8000 ra Internet, chỉ để Caddy (80/443). Cập nhật VPS thường xuyên (`apt upgrade`).
- App Facebook ở chế độ **Development** chỉ dùng được với Page của người có vai trò trong App: đủ cho bạn và nhóm.
  Muốn cho người ngoài dùng App của bạn thì cần Meta duyệt App (App Review).

## Lưu ý

- Chỉ dùng cho Page bạn quản lý và tuân thủ [Điều khoản của Facebook](https://www.facebook.com/terms).
- Đăng quá dày hoặc nội dung lặp lại có thể bị Facebook giới hạn: dùng khối **Khung giờ**, **Chờ ngẫu nhiên**
  và nhiều phiên bản nội dung để lịch đăng tự nhiên hơn.
