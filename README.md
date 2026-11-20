# Ứng dụng quản lý chi tiêu cá nhân có cảnh báo ngân sách theo danh mục

**TTNT_K26 · Bài tập lớn môn Trí tuệ nhân tạo**

Ứng dụng web chạy trên máy cá nhân, giúp người dùng ghi lại thu chi, đặt hạn mức theo danh mục cho từng tháng và nhận cảnh báo ngay khi thêm hoặc sửa khoản chi. Backend dùng Python 3, Flask và SQLite. Giao diện dùng HTML, CSS, JavaScript thuần và Chart.js cho biểu đồ.

## Chức năng theo thiết kế

| Trang | Chức năng |
|---|---|
| Tổng quan | Xem tổng thu, tổng chi, số dư, cơ cấu chi tiêu, cảnh báo ngân sách và 5 giao dịch gần nhất. |
| Giao dịch | Xem, thêm, sửa và xóa giao dịch. Hiển thị cảnh báo ngay sau khi thêm hoặc sửa khoản chi nếu chạm ngưỡng. |
| Ngân sách | Quản lý danh mục, đặt hạn mức chi theo tháng và theo dõi tiến độ sử dụng. |
| Thống kê | Xem thu chi theo 12 tháng, chi theo danh mục và các khoản chi lớn nhất. |
| Tìm kiếm | Tìm theo ghi chú, lọc theo loại, danh mục, thời gian và số tiền, rồi sắp xếp kết quả. |

Mức sử dụng ngân sách được tính bằng **tổng chi của danh mục trong tháng / hạn mức × 100%**.

| Mức sử dụng | Trạng thái |
|---|---|
| Dưới 80% | Bình thường, màu xanh |
| Từ 80% đến dưới 100% | Sắp chạm hạn mức, màu vàng |
| Từ 100% trở lên | Đã chạm hoặc vượt hạn mức, màu đỏ |
| Chưa đặt hạn mức | Chưa áp dụng cảnh báo |

## Cài đặt và chạy

Nếu repo đang ở bản khung, các lệnh bên dưới dùng sau khi M5 triển khai Flask và dữ liệu mẫu. Từng trang hoạt động khi module tương ứng đã được tích hợp.

Cài Python 3 và Git. Clone repo GitHub của nhóm, rồi mở Terminal hoặc Git Bash trong thư mục gốc chứa `backend/` và chạy:

```bash
python -m pip install -r backend/requirements.txt
python backend/seed.py
python backend/app.py
```

Chạy `seed.py` một lần để tạo dữ liệu mẫu. Sau khi khởi động Flask, mở [http://localhost:5000](http://localhost:5000). Cơ sở dữ liệu cục bộ nằm ở `backend/data.db`. Biểu đồ dùng Chart.js qua CDN nên trình duyệt cần kết nối Internet để tải thư viện.

## Cấu trúc và phân công

| Phần | Nhánh | Tệp phụ trách |
|---|---|---|
| M1 · Giao dịch | `m1-transactions` | `backend/modules/transactions.py`, `frontend/transactions.html`, `frontend/js/transactions.js` |
| M2 · Danh mục, ngân sách, cảnh báo | `m2-budgets` | `backend/modules/budgets.py`, `frontend/budgets.html`, `frontend/js/budgets.js` |
| M3 · Thống kê | `m3-stats` | `backend/modules/stats.py`, `frontend/stats.html`, `frontend/js/stats.js` |
| M4 · Tìm kiếm | `m4-search` | `backend/modules/search.py`, `frontend/search.html`, `frontend/js/search.js` |
| M5 · Khung, Tổng quan và tích hợp | `m5-ui` | Flask, SQLite, dữ liệu mẫu, giao diện dùng chung, `frontend/index.html`, `frontend/js/dashboard.js` và `README.md` |

Ảnh chạy thử lưu trong `docs/screenshots/`. Tài liệu báo cáo lưu trong `docs/report/`. Xem [AI_CONTEXT.md](AI_CONTEXT.md) để đối chiếu cấu trúc SQLite, hợp đồng API và kịch bản demo. Xem [PHAN_CONG_NHIEM_VU.md](PHAN_CONG_NHIEM_VU.md) để biết đầu ra và tiêu chí hoàn thành từng phần.

## Đóng góp trên GitHub

1. Clone repo chung và tạo nhánh cá nhân từ `main` mới nhất. Nếu nhánh đã có, chuyển sang nhánh đó.
2. Mở đúng tệp được giao, thay nội dung mẫu bằng code đã làm và **giữ nguyên tên cùng đường dẫn**. Nếu đã viết code ở ngoài repo, chép nội dung vào tệp tương ứng trong repo.
3. Chạy kiểm thử, commit các tệp đã sửa và push lên nhánh cá nhân. Giữ `backend/data.db`, `__pycache__/` và `.venv/` ngoài commit.
4. Mở Pull Request từ nhánh cá nhân vào `main`, ghi rõ phần đã làm và kết quả kiểm thử. M1 và M2 kiểm tra chéo, M3 và M4 kiểm tra chéo. M5 soát và tích hợp.

Ví dụ cho M1, chạy trong repo đã clone khi đang ở `main` và chưa có nhánh `m1-transactions`:

```bash
git pull --ff-only origin main
git switch -c m1-transactions
```

Sau khi sửa và kiểm thử:

```bash
git add backend/modules/transactions.py frontend/transactions.html frontend/js/transactions.js
git commit -m "[M1] triển khai chức năng giao dịch"
git push -u origin m1-transactions
```

M1 gọi `check_budget(db, category_id, month)` do M2 cung cấp để lấy mức cảnh báo. Các trang gọi API thông qua `frontend/js/api.js`. Trao đổi với người phụ trách trước khi sửa tệp chung hoặc thay đổi hợp đồng API.
