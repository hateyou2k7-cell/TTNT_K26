# AI_CONTEXT.md — Bối cảnh & quy tắc chung của nhóm

> File này là "nguồn sự thật duy nhất" của nhóm. Ai dùng AI (Claude, ChatGPT, Copilot...) thì **dán nguyên file này vào đầu cuộc trò chuyện**, nói rõ mình là Người số mấy / Module nào. Muốn đổi bất cứ thứ gì trong file (tên bảng, API, quy tắc) thì **báo nhóm trước, sửa file này, rồi mới sửa code**.

---

## 1. Bối cảnh

- **Môn học:** Bài tập lớn (nhóm 5 người).
- **Hạn nộp:** 24/11/2026, 23:59. **Mục tiêu nộp sớm trong ngày 23/11.**
- **Hồ sơ nộp gồm 2 phần:**
  1. Báo cáo Word, trình bày theo file mẫu, gồm 8 mục: (1) Tên đề tài, (2) Mục lục, (3) Phân công công việc cho từng thành viên, (4) Phân tích bài toán: mục đích, cách làm, **nhấn mạnh đóng góp mới so với app đã có**, (5) Các thuật toán sử dụng (pseudocode hoặc sơ đồ), (6) Giao diện & kết quả chạy chương trình, (7) Phụ lục (nếu cần), (8) Tài liệu tham khảo.
  2. Mã nguồn: link GitHub/Repository.
- **Lưu ý quan trọng:** thầy/cô có thể hỏi vấn đáp từng người về code của mình. **Ai cũng phải hiểu từng dòng mình nộp**, kể cả khi có dùng AI.

## 2. Đề tài

**Tên đề tài:** Ứng dụng quản lý chi tiêu cá nhân có cảnh báo ngân sách theo danh mục.

**Hình thức sản phẩm:** Trang web chạy trên máy cục bộ (localhost), không cần deploy.

**Mục đích:** Giúp người dùng (sinh viên, người đi làm) ghi lại thu/chi hằng ngày, đặt hạn mức chi theo từng danh mục mỗi tháng, và được cảnh báo ngay khi chi tiêu gần chạm hoặc vượt hạn mức.

**Điểm đóng góp mới (dùng cho mục 4 của báo cáo):**
- Cảnh báo **theo từng danh mục, theo từng tháng**, 2 mức: sắp vượt (>= 80%) và đã vượt (>= 100%).
- Cảnh báo hiện **ngay lúc thêm giao dịch**, không phải đợi đến lúc mở trang thống kê.
- Thanh tiến độ đổi màu (xanh / vàng / đỏ) cho từng danh mục, nhìn là biết.
- Nhóm cần tự tìm hiểu 1-2 app quản lý chi tiêu phổ biến, ghi lại **những gì thật sự quan sát được** để so sánh. Không bịa tính năng của app khác.

**Ngoài phạm vi (KHÔNG làm, để khỏi lan man):** đăng nhập/đăng ký nhiều tài khoản, ví nhiều loại tiền, đồng bộ ngân hàng, app mobile, AI/dự đoán, xuất Excel.

## 3. Công nghệ (đã chốt)

| Thành phần | Dùng | Ghi chú |
|---|---|---|
| Backend | Python 3 + Flask | Mỗi module là 1 Blueprint |
| Cơ sở dữ liệu | SQLite (file `backend/data.db`) | Không cần cài server |
| Frontend | HTML + CSS + JavaScript thuần | Không dùng framework |
| Biểu đồ | Chart.js qua CDN | Chỉ M5 và M3 dùng |
| Thư viện Python | Chỉ `flask` | Không thêm thư viện khác nếu chưa báo nhóm |

> Nếu nhóm quyết định đổi stack (ví dụ Node.js), **sửa mục này trước khi ai bắt đầu code**.

**Cách chạy:**
```
pip install -r backend/requirements.txt
python backend/seed.py      # tạo dữ liệu mẫu (chạy 1 lần)
python backend/app.py       # mở http://localhost:5000
```
Flask phục vụ luôn thư mục `frontend/`, nên **không bị lỗi CORS**.

## 4. Cấu trúc thư mục & ai sở hữu file nào

```
quan-ly-chi-tieu/
├─ README.md                      (M5)
├─ AI_CONTEXT.md                  (cả nhóm, sửa phải báo)
├─ backend/
│  ├─ app.py                      (M5)  khởi tạo Flask, đăng ký các Blueprint
│  ├─ db.py                       (M5)  hàm get_db(), kết nối SQLite
│  ├─ schema.sql                  (M5)  tạo bảng
│  ├─ seed.py                     (M5)  dữ liệu mẫu
│  ├─ requirements.txt            (M5)
│  └─ modules/
│     ├─ transactions.py          (M1)
│     ├─ budgets.py               (M2)  gồm cả categories + alerts
│     ├─ stats.py                 (M3)
│     └─ search.py                (M4)
├─ frontend/
│  ├─ index.html                  (M5)  Dashboard
│  ├─ transactions.html           (M1)
│  ├─ budgets.html                (M2)
│  ├─ stats.html                  (M3)
│  ├─ search.html                 (M4)
│  ├─ css/style.css               (M5)  style chung
│  └─ js/
│     ├─ api.js                   (M5)  hàm gọi API dùng chung
│     ├─ common.js                (M5)  format tiền, ngày, hiện thông báo
│     ├─ transactions.js          (M1)
│     ├─ budgets.js               (M2)
│     ├─ stats.js                 (M3)
│     ├─ search.js                (M4)
│     └─ dashboard.js             (M5)
└─ docs/
   ├─ screenshots/                ảnh chụp cho mục 6 báo cáo
   └─ report/                     file Word, pseudocode, sơ đồ
```

**Quy tắc sở hữu:** chỉ sửa file của module mình. Muốn sửa file của người khác → nhắn người đó (hoặc M5 nếu là file chung).

**Khung ban đầu (app.py, db.py, schema.sql, seed.py, api.js, common.js, style.css)** do M5 đẩy lên GitHub **trước trưa 19/11** để mọi người bắt đầu từ cùng một nền.

## 5. Mô hình dữ liệu (SQLite)

```sql
CREATE TABLE categories (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  name  TEXT NOT NULL UNIQUE,
  type  TEXT NOT NULL CHECK (type IN ('income','expense'))
);

CREATE TABLE transactions (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  date        TEXT NOT NULL,              -- 'YYYY-MM-DD'
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- đồng VND, số nguyên
  type        TEXT NOT NULL CHECK (type IN ('income','expense')),
  category_id INTEGER NOT NULL REFERENCES categories(id),
  note        TEXT DEFAULT '',            -- tối đa 200 ký tự
  created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE budgets (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id  INTEGER NOT NULL REFERENCES categories(id),
  month        TEXT NOT NULL,             -- 'YYYY-MM'
  limit_amount INTEGER NOT NULL CHECK (limit_amount > 0),
  UNIQUE (category_id, month)
);
```

**Quy ước:**
- Tiền là **số nguyên VND**, không dùng số thực. Hiển thị bằng `Intl.NumberFormat('vi-VN')`, ví dụ `1.250.000 ₫`.
- Tháng của một giao dịch = 7 ký tự đầu của `date` (`'2026-11-18'` → `'2026-11'`).
- Ngân sách chỉ áp dụng cho danh mục `expense`.
- Giao dịch phải có `type` trùng với `type` của danh mục.

**Danh mục mặc định (seed):**
- Chi (expense): Ăn uống, Đi lại, Học tập, Nhà ở, Giải trí, Mua sắm, Sức khỏe, Khác.
- Thu (income): Lương/Thu nhập, Tiền gia đình, Thu nhập khác.

## 6. Quy ước API (hợp đồng chung — KHÔNG tự ý đổi)

- Tiền tố: `/api`. Dữ liệu vào/ra: JSON. Tên trường: `snake_case`.
- Lỗi trả về dạng `{"error": "mô tả ngắn bằng tiếng Việt"}` kèm mã HTTP: 400 (dữ liệu sai), 404 (không tìm thấy), 409 (xung đột).
- Thành công: 200 (đọc/sửa/xóa), 201 (tạo mới).

### M1 — Giao dịch
| Method | Đường dẫn | Mô tả |
|---|---|---|
| GET | `/api/transactions` | Toàn bộ giao dịch, mới nhất trước. Mỗi dòng có thêm `category_name` |
| POST | `/api/transactions` | Body: `{date, amount, type, category_id, note}` |
| PUT | `/api/transactions/<id>` | Sửa, body như POST |
| DELETE | `/api/transactions/<id>` | Xóa |

**Phản hồi của POST và PUT (quan trọng nhất của đề tài):**
```json
{
  "transaction": { "id": 12, "date": "2026-11-18", "amount": 150000, "type": "expense",
                   "category_id": 1, "category_name": "Ăn uống", "note": "Cơm trưa" },
  "budget_alert": { "level": "warning", "spent": 1700000, "limit": 2000000, "percent": 85.0 }
}
```
`level` có 4 giá trị: `none` (chưa đặt ngân sách hoặc là khoản thu), `ok` (< 80%), `warning` (80% đến < 100%), `exceeded` (>= 100%).
M1 **gọi hàm `check_budget()` do M2 viết** để lấy `budget_alert`.

**Kiểm tra dữ liệu (validation):** `amount` là số nguyên > 0; `date` đúng định dạng `YYYY-MM-DD` và là ngày có thật; `type` thuộc `income|expense`; `category_id` tồn tại và cùng `type`; `note` <= 200 ký tự.

### M2 — Danh mục, ngân sách, cảnh báo
| Method | Đường dẫn | Mô tả |
|---|---|---|
| GET | `/api/categories` | Danh sách danh mục (có thể lọc `?type=expense`) |
| POST | `/api/categories` | Body: `{name, type}` |
| DELETE | `/api/categories/<id>` | 409 nếu đã có giao dịch dùng danh mục này |
| GET | `/api/budgets?month=YYYY-MM` | Mỗi danh mục chi: `{id, category_id, category_name, limit_amount, spent, percent, level}`. Danh mục chưa đặt ngân sách thì `limit_amount = null`, `level = "none"` |
| PUT | `/api/budgets` | Đặt/sửa hạn mức (upsert). Body: `{category_id, month, limit_amount}` |
| DELETE | `/api/budgets/<id>` | Xóa hạn mức |
| GET | `/api/alerts?month=YYYY-MM` | Chỉ các danh mục đang `warning` hoặc `exceeded`, xếp theo `percent` giảm dần |

**Hàm dùng chung (Python, đặt trong `modules/budgets.py`):**
`check_budget(db, category_id, month) -> dict` trả về `{level, spent, limit, percent}`.

### M3 — Thống kê
| Method | Đường dẫn | Trả về |
|---|---|---|
| GET | `/api/stats/summary?month=YYYY-MM` | `{total_income, total_expense, balance, transaction_count}` |
| GET | `/api/stats/by-category?month=YYYY-MM` | `[{category_id, category_name, total, percent}]` (chỉ khoản chi, xếp giảm dần) |
| GET | `/api/stats/by-month?year=YYYY` | 12 phần tử `[{month, income, expense}]` (tháng không có dữ liệu thì bằng 0) |
| GET | `/api/stats/top-expenses?month=YYYY-MM&n=5` | `n` khoản chi lớn nhất trong tháng |

### M4 — Tìm kiếm, lọc, sắp xếp
| Method | Đường dẫn | Tham số (đều tùy chọn) |
|---|---|---|
| GET | `/api/search` | `q` (từ khóa trong ghi chú, không phân biệt hoa thường), `type`, `category_id`, `from`, `to` (YYYY-MM-DD), `min`, `max` (số tiền), `sort_by` (`date`\|`amount`), `order` (`asc`\|`desc`) |

Trả về mảng giao dịch cùng định dạng như `GET /api/transactions`.

## 7. Thuật toán từng module (để viết mục 5 của báo cáo)

> **Khuyến nghị:** mỗi module nên **tự cài** ít nhất 1 thuật toán thay vì chỉ gọi hàm có sẵn (`sorted`, `heapq`...), vì mục 5 chấm phần thuật toán. Nếu muốn chắc, hỏi thầy/cô xem có bắt buộc không.

| Module | Thuật toán chính | Độ phức tạp | Gợi ý |
|---|---|---|---|
| M1 | Kiểm tra dữ liệu + thêm/sửa/xóa | O(1) mỗi thao tác (SQL) | Vẽ lưu đồ luồng "thêm giao dịch → kiểm tra → lưu → kiểm tra ngân sách" |
| M2 | Kiểm tra ngưỡng ngân sách | O(n) quét giao dịch của danh mục trong tháng | Pseudocode bên dưới |
| M3 | Gom nhóm bằng hash map; lấy top-N bằng heap | O(n) và O(n log k) | Tự cài min-heap kích thước k cho top-N |
| M4 | Lọc tuyến tính + sắp xếp; tìm theo khoảng ngày | O(n) và O(n log n); tìm nhị phân O(log n) | Tự cài merge sort; binary search khi giao dịch đã xếp theo ngày |
| M5 | Ghép hệ thống, vẽ biểu đồ | — | Mục 5 của M5: lưu đồ tổng thể + sơ đồ kiến trúc |

**Pseudocode M2 (mẫu):**
```
HÀM check_budget(category_id, month):
    limit ← hạn mức của (category_id, month)
    NẾU limit không tồn tại: TRẢ VỀ {level: "none"}
    spent ← 0
    VỚI MỖI giao dịch t trong tháng month:
        NẾU t.type = "expense" VÀ t.category_id = category_id:
            spent ← spent + t.amount
    percent ← spent / limit × 100
    NẾU percent >= 100: level ← "exceeded"
    NGƯỢC LẠI NẾU percent >= 80: level ← "warning"
    NGƯỢC LẠI: level ← "ok"
    TRẢ VỀ {level, spent, limit, percent}
```

## 8. Giao diện (5 trang, dùng chung thanh menu ở đầu trang)

Thanh menu: **Tổng quan | Giao dịch | Ngân sách | Thống kê | Tìm kiếm**. Có ô chọn tháng (`<input type="month">`) ở các trang cần.

1. **Tổng quan (`index.html`, M5):** 3 thẻ (Tổng thu, Tổng chi, Số dư) của tháng đang chọn; khung cảnh báo liệt kê danh mục đang vàng/đỏ (gọi `/api/alerts`); biểu đồ tròn chi theo danh mục; 5 giao dịch gần nhất.
2. **Giao dịch (`transactions.html`, M1):** form thêm (ngày, số tiền, loại, danh mục, ghi chú) + bảng danh sách có nút Sửa/Xóa. **Sau khi thêm khoản chi mà `budget_alert.level` là `warning` hoặc `exceeded`, hiện hộp cảnh báo ngay** (vàng: "Danh mục Ăn uống đã dùng 85% ngân sách"; đỏ: "Đã vượt ngân sách Giải trí 130%").
3. **Ngân sách (`budgets.html`, M2):** bảng mỗi danh mục chi: hạn mức, đã chi, % và thanh tiến độ (xanh < 80%, vàng 80-99%, đỏ >= 100%); nút đặt/sửa hạn mức; thêm/xóa danh mục.
4. **Thống kê (`stats.html`, M3):** biểu đồ cột thu vs chi theo 12 tháng; bảng top 5 khoản chi lớn của tháng; bảng chi theo danh mục kèm %.
5. **Tìm kiếm (`search.html`, M4):** form lọc (từ khóa, loại, danh mục, khoảng ngày, khoảng tiền, kiểu sắp xếp) + bảng kết quả + dòng "Tìm thấy N giao dịch".

**Yêu cầu chung:** tiếng Việt có dấu; số tiền định dạng `1.250.000 ₫`; ngày hiển thị `dd/mm/yyyy`; chạy được trên Chrome; không lỗi đỏ trong Console; có thông báo khi không có dữ liệu ("Chưa có giao dịch nào").

## 9. Đầu ra sản phẩm & cách demo (kịch bản chấm điểm)

Sản phẩm xong khi chạy được kịch bản sau từ đầu đến cuối, không lỗi:
1. Mở trang Tổng quan: thấy số liệu tháng 11/2026 và ít nhất 1 cảnh báo vàng, 1 cảnh báo đỏ từ dữ liệu mẫu.
2. Vào Ngân sách: đặt hạn mức "Ăn uống" = 2.000.000 cho 11/2026.
3. Vào Giao dịch: thêm khoản chi Ăn uống làm tổng vượt 80% → hộp cảnh báo vàng hiện ngay.
4. Thêm tiếp khoản chi làm tổng vượt 100% → cảnh báo đỏ.
5. Sửa số tiền một giao dịch → cảnh báo cập nhật đúng. Xóa một giao dịch → số liệu giảm đúng.
6. Vào Thống kê: biểu đồ và top 5 khớp với dữ liệu.
7. Vào Tìm kiếm: lọc theo danh mục + khoảng ngày + sắp xếp theo số tiền giảm dần ra đúng kết quả.

**Dữ liệu mẫu (`seed.py`, M5 viết):** khoảng 40 giao dịch trải 3 tháng (9, 10, 11/2026), có đủ thu và chi. Tháng 11/2026 đặt sẵn: Ăn uống hạn mức 2.000.000, đã chi 1.700.000 (85% → vàng); Giải trí hạn mức 500.000, đã chi 650.000 (130% → đỏ); các danh mục khác dưới 80%.

**Kiểm thử tối thiểu mỗi module:** thử dữ liệu hợp lệ, dữ liệu sai (số âm, ngày sai, thiếu trường), danh sách rỗng. Ghi lại kết quả để chụp ảnh cho mục 6.

## 10. Quy tắc làm việc nhóm với Git

- Nhánh `main` luôn chạy được. **Không push thẳng lên `main`.**
- Mỗi người làm trên nhánh riêng: `m1-transactions`, `m2-budgets`, `m3-stats`, `m4-search`, `m5-ui`. Xong thì tạo Pull Request vào `main`, nhờ 1 bạn xem nhanh rồi gộp.
- Trước khi bắt đầu mỗi buổi: `git pull origin main`.
- Commit nhỏ, thường xuyên. Mẫu: `[M2] thêm hàm check_budget`, `[M1] sửa lỗi không nhận số tiền 0`.
- Không commit `data.db`, `__pycache__`, `.venv` (đã có trong `.gitignore`).
- Hai người cùng cần sửa một file chung → nhắn trong nhóm trước.

## 11. Quy tắc code

- Python: tên hàm/biến `snake_case`. JavaScript: `camelCase`. Tên file `chu-thuong-khong-dau`.
- Comment bằng **tiếng Việt**, ngắn gọn, giải thích "vì sao" chứ không chép lại code.
- Mỗi hàm làm một việc. Không viết hàm quá 40 dòng.
- Luôn dùng câu lệnh SQL có tham số (`?`), **không nối chuỗi** để tránh lỗi và SQL injection.
- Backend luôn kiểm tra dữ liệu đầu vào, không tin frontend.
- Frontend gọi API **chỉ qua `api.js`**, không tự viết `fetch` rải rác.
- Không để lại code chết, `console.log` debug, hay đoạn comment bỏ đi trước khi tạo Pull Request.

## 12. Quy tắc khi dùng AI (để cả nhóm đồng bộ)

1. **Luôn dán file này vào đầu cuộc trò chuyện** và nói rõ: "Tôi là Người số X, phụ trách Module Y. Chỉ viết code cho các file của module tôi."
2. **AI không được tự đổi** tên bảng, tên cột, đường dẫn API, định dạng JSON ở mục 5 và 6. Nếu AI đề xuất đổi → dừng lại, hỏi nhóm.
3. Yêu cầu AI: code **đơn giản, kiểu người mới học**, có comment tiếng Việt, không thêm thư viện ngoài danh sách ở mục 3.
4. Bắt AI **giải thích từng đoạn** và tự hỏi lại mình: "Nếu thầy hỏi dòng này làm gì, mình trả lời được không?" Không hiểu thì không commit.
5. **Chạy thử trước khi commit.** Code AI viết thường sai ở chi tiết nhỏ (tên trường, định dạng ngày).
6. Phần báo cáo: có thể nhờ AI gợi ý dàn ý/sửa lỗi chính tả, nhưng **tự viết lại bằng lời của mình** và đúng với code thật của mình. Không dán nguyên văn văn bản AI vào báo cáo.
7. Pseudocode và sơ đồ ở mục 5 phải **khớp với code thật** đã viết.
8. Không đưa dữ liệu cá nhân thật (tên, số tài khoản, chi tiêu thật) vào dữ liệu mẫu hay đoạn chat với AI.

**Mẫu câu mở đầu khi chat với AI:**
```
[dán toàn bộ AI_CONTEXT.md]

Tôi là Người số 2, phụ trách Module M2 (danh mục, ngân sách, cảnh báo).
Hãy viết file backend/modules/budgets.py theo đúng mục 5 (dữ liệu) và mục 6 (API) ở trên.
Yêu cầu: dùng Flask Blueprint, SQLite với câu lệnh có tham số, comment tiếng Việt,
code đơn giản. Không đổi tên bảng/cột/đường dẫn API. Sau khi viết xong, hãy giải thích
từng hàm và đưa 5 test case để tôi tự kiểm tra.
```

## 13. Phân công & mốc thời gian

| Người | Họ tên | Module | Phần báo cáo |
|---|---|---|---|
| M1 | [điền tên] | Giao dịch (CRUD + validation) | Mục 1, 3 + mục 5, 6 phần M1 |
| M2 | [điền tên] | Danh mục + ngân sách + cảnh báo | Mục 4 (đóng góp mới) + mục 5, 6 phần M2 |
| M3 | [điền tên] | Thống kê | Mục 5, 6 phần M3 |
| M4 | [điền tên] | Tìm kiếm / lọc / sắp xếp | Mục 5, 6 phần M4 |
| M5 | [điền tên] | Khung dự án, Dashboard, biểu đồ, ghép hệ thống | Mục 2, 7, 8 + mục 5, 6 phần M5 + ráp file Word cuối |

> Mục 3 của báo cáo phải ghi đúng việc thực tế từng người. Điền bảng này xong rồi mới chép sang báo cáo.

| Ngày | Việc cần xong |
|---|---|
| 18/11 (tối) | Chốt stack, tạo repo, điền bảng phân công, mọi người đọc file này |
| 19/11 (trưa) | M5 đẩy khung dự án (app.py, db.py, schema.sql, seed.py, api.js, common.js, style.css) |
| 19-21/11 | Mỗi người code module của mình + test + chụp ảnh giao diện |
| 21/11 (tối) | Mỗi người tạo Pull Request, M5 ghép vào `main` |
| 22/11 | Chạy kịch bản demo mục 9, sửa lỗi; mỗi người nộp xong phần báo cáo của mình |
| 23/11 | M5 ráp báo cáo Word theo file mẫu, cả nhóm đọc soát; **nộp bài** |
| 24/11 | Chỉ dự phòng, không phụ thuộc vào ngày này |

## 14. Bảng đối chiếu: mục báo cáo cần gì từ code

| Mục báo cáo | Nội dung cần | Lấy từ đâu |
|---|---|---|
| 1. Tên đề tài | Tên ở mục 2 | File này |
| 2. Mục lục | Tự tạo bằng Word (Heading) | M5 |
| 3. Phân công | Bảng mục 13 (đúng thực tế) | M1 |
| 4. Phân tích bài toán | Mục đích, cách làm, so sánh app khác, điểm đóng góp mới | Mục 2 file này + M2 viết |
| 5. Thuật toán | Pseudocode/sơ đồ khớp code thật của từng module | Mục 7, mỗi người tự viết phần mình |
| 6. Giao diện & kết quả | Ảnh chụp 5 trang + kết quả chạy kịch bản mục 9, kèm chú thích | `docs/screenshots/` |
| 7. Phụ lục | Link GitHub, hướng dẫn cài đặt/chạy, cấu trúc DB | Mục 3, 4, 5 |
| 8. Tài liệu tham khảo | Flask, SQLite, Chart.js docs, các app đã khảo sát | M5 gom |
