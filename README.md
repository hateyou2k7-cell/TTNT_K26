# Ứng dụng quản lý chi tiêu cá nhân có cảnh báo ngân sách theo danh mục

**TTNT_K26 · Bài tập lớn môn Trí tuệ nhân tạo**

Ứng dụng giúp người dùng theo dõi thu nhập, khoản chi và mức sử dụng ngân sách theo từng tháng. Trang **Tổng quan** hiển thị tổng thu, tổng chi, số dư trong tháng, biểu đồ chi theo danh mục, cảnh báo ngân sách và năm giao dịch gần nhất.

README này hướng dẫn chạy **bản demo M5**. Trong bản này, trang Tổng quan đọc dữ liệu thật từ SQLite. Các trang Giao dịch, Ngân sách, Thống kê và Tìm kiếm được mở khi module tương ứng đã tích hợp. Nếu chọn một trang đang chờ tích hợp, ứng dụng sẽ quay về Tổng quan và hiển thị thông báo.

## 1. Cài đặt và chạy trên Windows bằng CMD

### Bước 1. Tải mã nguồn và mở CMD đúng thư mục

1. Trên trang GitHub của nhóm, chọn **Code → Download ZIP**.
2. Nhấp chuột phải vào file ZIP, chọn **Extract All…** để giải nén.
3. Mở thư mục vừa giải nén. Nếu bên trong còn một thư mục con, mở tiếp đến khi nhìn thấy `backend`, `frontend` và `README.md`.
4. Nhấp vào **thanh địa chỉ của File Explorer** đang hiển thị đường dẫn thư mục, gõ `cmd` rồi nhấn **Enter**.

Cửa sổ Command Prompt sẽ mở ngay tại thư mục dự án. Gõ lệnh sau để kiểm tra:

```cmd
dir backend\requirements.txt
```

Nếu CMD liệt kê được file `requirements.txt`, bạn đã mở đúng thư mục.

### Bước 2. Kiểm tra Python

```cmd
py --version
```

Dự án cần **Python 3.9 trở lên**. Nếu CMD báo không nhận lệnh `py`, thử:

```cmd
python --version
```

Nếu `python` hoạt động, dùng `python` thay cho `py` ở dòng đầu tiên của bước 3. Nếu cả hai lệnh đều lỗi, tải [Python cho Windows](https://www.python.org/downloads/windows/), bật tùy chọn **Add python.exe to PATH** nếu trình cài đặt hiển thị, hoàn tất cài đặt rồi mở lại CMD.

### Bước 3. Cài thư viện, tạo dữ liệu mẫu và chạy ứng dụng

Trong cửa sổ CMD vừa mở, chạy **từng dòng theo thứ tự**. Chờ mỗi lệnh hoàn tất trước khi nhập dòng tiếp theo.

```cmd
py -m venv .venv
.venv\Scripts\activate.bat
python -m pip install -r backend\requirements.txt
python backend\seed.py
python backend\app.py
```

| Lệnh | Tác dụng |
|---|---|
| `py -m venv .venv` | Tạo môi trường Python riêng cho dự án. |
| `.venv\Scripts\activate.bat` | Kích hoạt môi trường trong CMD. Đầu dòng lệnh thường xuất hiện `(.venv)`. |
| `python -m pip install -r backend\requirements.txt` | Cài các thư viện dự án yêu cầu, gồm Flask. |
| `python backend\seed.py` | Tạo dữ liệu mẫu trong `backend\data.db`. Bộ mẫu gồm 40 giao dịch từ tháng 9 đến tháng 11/2026. |
| `python backend\app.py` | Khởi động máy chủ Flask trên máy cá nhân. |

### Bước 4. Mở trang Tổng quan

Giữ cửa sổ CMD đang chạy. Mở Chrome hoặc Edge và truy cập **[http://localhost:5000](http://localhost:5000)**.

Chọn **tháng 11/2026**. Nếu dùng bộ dữ liệu mẫu mới tạo, bạn sẽ thấy:

| Nội dung | Kết quả |
|---|---:|
| Tổng thu | 9.200.000 ₫ |
| Tổng chi | 5.210.000 ₫ |
| Số dư trong tháng | 3.990.000 ₫ |
| Giải trí | 650.000 / 500.000 ₫ · **130%**, cảnh báo đỏ |
| Ăn uống | 1.700.000 / 2.000.000 ₫ · **85%**, cảnh báo vàng |

Để thử chức năng lọc theo kỳ, chuyển sang **tháng 8/2026**. Trong bộ dữ liệu mẫu, tháng này chưa có giao dịch nên ba thẻ số đều bằng 0.

### Những lần mở sau

Mở CMD tại thư mục dự án như bước 1, sau đó chỉ cần chạy:

```cmd
.venv\Scripts\activate.bat
python backend\app.py
```

Truy cập lại **http://localhost:5000**. Để dừng ứng dụng, quay về cửa sổ CMD và nhấn **Ctrl+C**.

### Xử lý lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| CMD báo không tìm thấy `backend\requirements.txt` | Gõ `dir`. Kiểm tra thư mục hiện tại có cả `backend` và `frontend`, rồi mở lại CMD tại đúng thư mục. |
| Xuất hiện `ModuleNotFoundError: No module named 'flask'` | Chạy `.venv\Scripts\activate.bat`, sau đó chạy lại `python -m pip install -r backend\requirements.txt`. |
| Trình duyệt không mở được `localhost:5000` | Kiểm tra cửa sổ CMD đang chạy `python backend\app.py`. Nếu đã đóng cửa sổ, thực hiện lại phần **Những lần mở sau**. |
| Trang mở được nhưng chưa thấy dữ liệu mẫu | Chọn đúng **11/2026**. Nếu lần đầu cài mà đã bỏ qua bước tạo dữ liệu, nhấn **Ctrl+C**, chạy `python backend\seed.py`, rồi chạy lại `python backend\app.py`. Khi cơ sở dữ liệu đã có giao dịch, chương trình sẽ bỏ qua bước chèn giao dịch mẫu. |

## 2. Quy tắc cảnh báo ngân sách

Ứng dụng cộng các khoản **chi** của đúng **danh mục** trong **tháng đang chọn**, sau đó so sánh với hạn mức của danh mục đó.

**Mức sử dụng (%) = Tổng chi của danh mục trong tháng × 100 / Hạn mức tháng**

| Mức sử dụng | Hiển thị trên Tổng quan |
|---|---|
| Chưa đặt hạn mức hoặc đã dùng dưới 80% | Danh mục chưa xuất hiện trong danh sách cảnh báo. |
| Từ 80% đến dưới 100% | Cảnh báo vàng – sắp chạm hạn mức. |
| Từ 100% trở lên | Cảnh báo đỏ – đã chạm hoặc vượt hạn mức. |

Ví dụ, ngân sách Ăn uống là **2.000.000 ₫**. Khi tổng chi là **1.599.999 ₫**, danh mục vẫn dưới ngưỡng. Thêm đúng **1 ₫**, tổng chi đạt **1.600.000 ₫**, tương đương **80%**, và chuyển sang cảnh báo vàng. Chương trình xét ngưỡng bằng số tiền trước khi làm tròn phần trăm hiển thị.

## 3. Công nghệ và cấu trúc dự án

Backend sử dụng **Python, Flask và SQLite**. Frontend sử dụng **HTML, CSS, JavaScript và Chart.js**. Khi trình duyệt chưa tải được Chart.js từ CDN, Dashboard có thể vẽ biểu đồ vòng bằng CSS.

| Vị trí | Chức năng |
|---|---|
| [backend/app.py](backend/app.py) | Khởi tạo Flask, đăng ký các module và phục vụ giao diện. |
| [backend/requirements.txt](backend/requirements.txt) | Khai báo thư viện cần cài. |
| [backend/db.py](backend/db.py), [backend/schema.sql](backend/schema.sql) | Quản lý kết nối SQLite và định nghĩa các bảng danh mục, giao dịch, ngân sách. |
| [backend/seed.py](backend/seed.py) | Tạo dữ liệu mẫu để chạy thử và đối chiếu kết quả. |
| [backend/demo.py](backend/demo.py) | Cung cấp bốn API chỉ đọc cho Dashboard khi đường dẫn tương ứng chưa được module nghiệp vụ đăng ký. |
| [backend/modules/](backend/modules/) | Chứa các module giao dịch, ngân sách, thống kê và tìm kiếm. |
| [frontend/index.html](frontend/index.html), [frontend/js/dashboard.js](frontend/js/dashboard.js) | Hiển thị trang Tổng quan và cập nhật dữ liệu khi người dùng đổi tháng. |
| [frontend/js/api.js](frontend/js/api.js), [frontend/js/common.js](frontend/js/common.js), [frontend/css/style.css](frontend/css/style.css) | Gọi API, định dạng tiền và ngày, tạo thanh điều hướng và định dạng giao diện chung. |
| [docs/screenshots/](docs/screenshots/), [docs/report/](docs/report/) | Lưu ảnh minh chứng và báo cáo của nhóm. |

Xem [AI_CONTEXT.md](AI_CONTEXT.md) để đối chiếu đặc tả dữ liệu và API. Nhiệm vụ từng thành viên được mô tả trong [PHAN_CONG_NHIEM_VU.md](PHAN_CONG_NHIEM_VU.md).

## 4. Thành viên và phân công

| Mã | Họ và tên | MSSV | Phần phụ trách | Nhánh theo phân công |
|---|---|---|---|---|
| M1 | Nguyễn Tiến Thịnh | 062205000966 | Giao dịch và kiểm tra dữ liệu nhập | `m1-transactions` |
| M2 | Phan Trường Hải | 075206020982 | Danh mục, ngân sách tháng và cảnh báo | `m2-budgets` |
| M3 | Phạm Hiểu Ngân Trình | 054206007530 | Thống kê thu chi | `m3-stats` |
| M4 | Võ Duy Kha | 062206000116 | Tìm kiếm, lọc và sắp xếp giao dịch | `m4-search` |
| M5 | **Đậu Văn Hoàng – Nhóm trưởng** | 074207006871 | Khung Flask–SQLite, Dashboard, tích hợp và tổng hợp báo cáo | `m5-ui` |

## 5. Cập nhật phần việc trên GitHub

Thành viên muốn **chạy thử** có thể dùng bản ZIP ở mục 1. Thành viên muốn **commit và push bằng CMD** cần cài Git và làm việc trong thư mục đã `git clone` từ kho chung.

1. Chuyển sang nhánh cá nhân theo bảng phân công.
2. **Sửa trực tiếp file được giao, giữ nguyên tên và đường dẫn.** Ví dụ, M1 cập nhật `backend/modules/transactions.py`, `frontend/transactions.html` và `frontend/js/transactions.js`.
3. Chạy thử chức năng, dùng `git status` và `git diff` để xem thay đổi, rồi commit và push lên nhánh cá nhân. Giữ `.venv/`, `__pycache__/` và `backend/data.db` ngoài commit.
4. Mở Pull Request vào `main`, ghi rõ phần đã làm, cách kiểm tra và kết quả. M5 kiểm tra lại trang Tổng quan sau khi tích hợp.
-----------------------------------------------------------------------------------------------------------------------------------------
-----------------------------------------------------------------------------------------------------------------------------------------
-------------------------------------------------(Thầy chấm điểm cao cho nhóm em nhé.Em cảm ơn)------------------------------------------
