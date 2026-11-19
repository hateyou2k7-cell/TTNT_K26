# PHÂN CÔNG NHIỆM VỤ — BÀI TẬP LỚN

**Đề tài:** Ứng dụng quản lý chi tiêu cá nhân có cảnh báo ngân sách theo danh mục
**Hạn nộp:** 24/11/2026, 23:59 (mục tiêu nộp sớm trong ngày 23/11)
**Hồ sơ nộp:** Báo cáo Word (theo file mẫu) + mã nguồn (link GitHub)

> Đọc kèm file `AI_CONTEXT.md` (đặc tả sản phẩm, dữ liệu, API, quy tắc code và quy tắc dùng AI). File này chỉ nói **ai làm gì, nộp gì, làm thế nào, xong khi nào**.

---

## PHẦN A. BẢNG TỔNG HỢP

| Người | Họ tên | MSSV | Vai trò | Module code | Phần báo cáo phụ trách |
|---|---|---|---|---|---|
| M1 | [điền] | [điền] | Giao dịch & điều phối bảng phân công | `transactions` | Mục 1, 3; mục 5, 6 của M1 |
| M2 | [điền] | [điền] | Ngân sách & cảnh báo (tính năng cốt lõi) | `budgets` | Mục 4; mục 5, 6 của M2 |
| M3 | [điền] | [điền] | Thống kê | `stats` | Mục 5, 6 của M3 |
| M4 | [điền] | [điền] | Tìm kiếm / lọc / sắp xếp | `search` | Mục 5, 6 của M4 |
| M5 | [điền] | [điền] | Trưởng kỹ thuật: khung dự án, giao diện tổng, ghép hệ thống, tổng hợp báo cáo | `app`, `db`, dashboard | Mục 2, 7, 8; mục 5, 6 của M5; ráp file Word cuối |

**Cặp kiểm tra chéo (review code và báo cáo của nhau):**
- M1 ↔ M2 (hai module nối trực tiếp qua hàm `check_budget`).
- M3 ↔ M4.
- M5 soát lần cuối tất cả.

**Người thay thế khi có người bận/ốm:** M1 thay M2, M2 thay M1, M3 thay M4, M4 thay M3. M5 báo ngay cho nhóm nếu bị trễ, vì M5 là điểm nghẽn.

---

## PHẦN B. NHIỆM VỤ CHI TIẾT TỪNG NGƯỜI

> Mỗi người có 3 phần: **(1) Code**, **(2) Báo cáo**, **(3) Tiêu chí xong**. Tên file, API và JSON lấy đúng theo `AI_CONTEXT.md`.

### M1 — Giao dịch & điều phối

**(1) Code**
- Backend: `backend/modules/transactions.py` với 4 API: lấy danh sách, thêm, sửa, xóa giao dịch.
- Kiểm tra dữ liệu đầu vào: số tiền nguyên > 0, ngày hợp lệ, loại và danh mục khớp nhau, ghi chú <= 200 ký tự.
- Khi thêm/sửa khoản chi, gọi `check_budget()` của M2 rồi trả `budget_alert` trong phản hồi.
- Frontend: `frontend/transactions.html` + `js/transactions.js`: form thêm, bảng danh sách, nút Sửa/Xóa, **hộp cảnh báo vàng/đỏ hiện ngay sau khi thêm**.

**Đầu ra sản phẩm:** trang Giao dịch hoạt động đủ thêm/sửa/xóa, báo lỗi rõ khi nhập sai, hiện cảnh báo ngân sách.

**Hướng dẫn làm:**
1. Làm API trước, thử bằng trình duyệt hoặc Postman/Thunder Client với dữ liệu mẫu.
2. Lúc M2 chưa xong `check_budget()`, dùng hàm giả trả `{"level": "none"}` để chạy được, sau đó thay bằng hàm thật.
3. Làm giao diện sau khi API chạy đúng. Gọi API chỉ qua `api.js`.
4. Thử: số tiền âm, ngày sai, thiếu danh mục, danh mục thu gắn với khoản chi.

**Việc điều phối (thêm):** điền bảng phân công cho cả nhóm, nhắc mốc thời gian mỗi tối.

**(2) Báo cáo:** Mục 1 (tên đề tài), Mục 3 (phân công), Mục 5 và 6 phần Giao dịch.

**(3) Xong khi:** chạy trọn kịch bản thêm/sửa/xóa; lỗi nhập sai có thông báo tiếng Việt; không lỗi đỏ ở Console; đã tạo Pull Request.

---

### M2 — Ngân sách & cảnh báo (tính năng cốt lõi, quyết định điểm "đóng góp mới")

**(1) Code**
- Backend: `backend/modules/budgets.py` gồm:
  - Danh mục: lấy, thêm, xóa (không cho xóa nếu đã có giao dịch).
  - Ngân sách: lấy theo tháng (có `spent`, `percent`, `level`), đặt/sửa hạn mức (upsert), xóa.
  - Hàm dùng chung `check_budget(db, category_id, month)` trả `level`, `spent`, `limit`, `percent`.
  - API `/api/alerts`: các danh mục đang vàng/đỏ, xếp theo % giảm dần.
- Frontend: `frontend/budgets.html` + `js/budgets.js`: bảng ngân sách, **thanh tiến độ đổi màu** (xanh < 80%, vàng 80-99%, đỏ >= 100%), đặt hạn mức, thêm/xóa danh mục.

**Đầu ra sản phẩm:** đặt hạn mức cho từng danh mục theo tháng, nhìn bảng biết ngay danh mục nào sắp/đã vượt.

**Hướng dẫn làm:**
1. **Việc đầu tiên (hạn trưa/chiều 19/11):** đẩy lên GitHub hàm `check_budget()` bản chạy được (dù chưa đẹp) để M1 ghép. M1 đang chờ hàm này.
2. Làm đúng ngưỡng: `>= 100` là `exceeded`, `>= 80` là `warning`, còn lại `ok`; chưa đặt hạn mức là `none`.
3. Chỉ tính **khoản chi** (`expense`) trong **đúng tháng** và **đúng danh mục**.
4. Thử các điểm biên: đúng 79%, 80%, 99%, 100%, 101%; tháng chưa đặt hạn mức; hạn mức = 0 (phải bị từ chối).

**(2) Báo cáo:** **Mục 4 (phân tích bài toán, nhấn mạnh đóng góp mới)** + Mục 5 và 6 phần Ngân sách. Mục 4 là phần thầy nhấn mạnh nên M2 viết kỹ nhất, M1 đọc góp ý.

**(3) Xong khi:** các điểm biên ở trên cho kết quả đúng; thanh tiến độ đúng màu; `/api/alerts` khớp với bảng ngân sách; đã tạo Pull Request.

---

### M3 — Thống kê

**(1) Code**
- Backend: `backend/modules/stats.py` với 4 API: tổng quan tháng, chi theo danh mục (kèm %), thu-chi 12 tháng, top N khoản chi lớn.
- Tự cài: gom nhóm theo danh mục bằng hash map (dict) và top-N bằng min-heap.
- Frontend: `frontend/stats.html` + `js/stats.js`: biểu đồ cột thu vs chi 12 tháng (Chart.js), bảng top 5, bảng chi theo danh mục.

**Đầu ra sản phẩm:** trang Thống kê có biểu đồ và bảng khớp 100% với dữ liệu thực.

**Hướng dẫn làm:**
1. Làm API trước. Tự cộng tay vài số từ dữ liệu mẫu để đối chiếu kết quả.
2. Tháng không có dữ liệu vẫn phải trả 0 (đủ 12 phần tử), không để thiếu tháng.
3. Phần trăm làm tròn 1 chữ số thập phân; tổng các % xấp xỉ 100.
4. Tháng trống: hiển thị "Chưa có dữ liệu", không để trang trắng.

**(2) Báo cáo:** Mục 5 (hash map, heap: có pseudocode, độ phức tạp, ví dụ chạy tay) và Mục 6 phần Thống kê.

**(3) Xong khi:** số liệu khớp tính tay; biểu đồ đúng; tháng trống không lỗi; đã tạo Pull Request.

---

### M4 — Tìm kiếm / lọc / sắp xếp

**(1) Code**
- Backend: `backend/modules/search.py`, API `/api/search` với tham số: từ khóa, loại, danh mục, khoảng ngày, khoảng tiền, kiểu và chiều sắp xếp.
- Tự cài: merge sort (hoặc thuật toán sắp xếp khác nhóm đã thống nhất) và tìm nhị phân theo khoảng ngày.
- Frontend: `frontend/search.html` + `js/search.js`: form lọc, bảng kết quả, dòng "Tìm thấy N giao dịch".

**Đầu ra sản phẩm:** kết hợp nhiều bộ lọc cùng lúc cho kết quả đúng và sắp xếp đúng.

**Hướng dẫn làm:**
1. Mọi tham số đều tùy chọn; không truyền gì thì trả toàn bộ.
2. Từ khóa tìm trong ghi chú, **không phân biệt hoa thường**, có dấu hay không dấu theo thống nhất của nhóm (ghi rõ trong báo cáo).
3. Tự kiểm tra thuật toán sắp xếp tự cài bằng cách so với kết quả hàm có sẵn trên cùng dữ liệu.
4. Thử: không có kết quả, `from` > `to`, `min` > `max` (phải báo lỗi 400 rõ ràng).

**(2) Báo cáo:** Mục 5 (lọc, merge sort, binary search: pseudocode, độ phức tạp, ví dụ chạy tay) và Mục 6 phần Tìm kiếm.

**(3) Xong khi:** thuật toán tự cài khớp kết quả hàm có sẵn; lọc kết hợp đúng; lỗi tham số có thông báo; đã tạo Pull Request.

---

### M5 — Trưởng kỹ thuật & tổng hợp

**(1) Code**
- **Việc đầu tiên (hạn trưa 19/11):** đẩy khung dự án lên GitHub: `app.py` (Flask, đăng ký Blueprint, phục vụ thư mục `frontend/`), `db.py`, `schema.sql`, `seed.py`, `requirements.txt`, `.gitignore`, `api.js`, `common.js`, `style.css`, thanh menu chung. **4 người còn lại chờ khung này.**
- `seed.py`: khoảng 40 giao dịch trải 3 tháng (9, 10, 11/2026), tháng 11 có sẵn 1 danh mục vàng, 1 danh mục đỏ (xem `AI_CONTEXT.md` mục 9).
- Frontend: `index.html` + `js/dashboard.js`: 3 thẻ thu/chi/số dư, khung cảnh báo, biểu đồ tròn, 5 giao dịch gần nhất.
- Ghép các Pull Request vào `main`, giải quyết xung đột, chạy kịch bản demo cuối.
- `README.md`: cách cài đặt và chạy, mô tả ngắn từng module.

**Đầu ra sản phẩm:** repo GitHub sạch, chạy được bằng đúng 3 lệnh trong `AI_CONTEXT.md` mục 3; kịch bản demo 7 bước chạy trọn.

**Hướng dẫn làm:**
1. Khung dự án chạy được (mở `localhost:5000` thấy trang trống có menu) rồi mới đẩy lên.
2. Mỗi tối đọc Pull Request, ghép sớm từng phần thay vì dồn cuối.
3. Trước khi nộp: tải repo về máy sạch (hoặc thư mục mới), làm theo README, xem có chạy không.

**(2) Báo cáo:** Mục 2 (mục lục), Mục 7 (phụ lục), Mục 8 (tài liệu tham khảo), Mục 5 và 6 phần M5, **và ráp file Word cuối cùng**.

**(3) Xong khi:** `main` chạy đúng kịch bản mục 9; README đủ; báo cáo ráp xong, mục lục đúng, xuất PDF xem lại không vỡ định dạng.

---

## PHẦN C. TÀI LIỆU (BÁO CÁO WORD): LÀM GÌ, LÀM NHƯ THẾ NÀO

### C1. Nguyên tắc cao nhất
1. **File mẫu của thầy/cô là chuẩn cao nhất.** Mọi quy định bên dưới chỉ là mặc định khi file mẫu không nói gì. Cả nhóm mở file mẫu, đối chiếu từng chỗ trước khi viết.
2. **Báo cáo phải khớp với code thật.** Pseudocode, sơ đồ, ảnh chụp đều lấy từ sản phẩm đã chạy, không mô tả thứ chưa làm.
3. **Mỗi người viết bằng lời của mình** phần mình phụ trách. Có thể nhờ AI gợi ý dàn ý hoặc soát chính tả, nhưng không dán nguyên văn văn bản AI.
4. **Dùng thống nhất thuật ngữ:** "giao dịch", "danh mục", "ngân sách (hạn mức)", "cảnh báo". Không lúc gọi "khoản chi", lúc gọi "transaction".

### C2. Cách phối hợp viết (để khỏi xung đột file Word)
- Mỗi người viết phần của mình trong **file riêng**, đặt tên: `muc5-M2-TenBan.docx`, `muc6-M3-TenBan.docx`... lưu trong `docs/report/` hoặc nhóm chat.
- Tất cả dùng **cùng file mẫu làm nền** (copy file mẫu rồi xóa nội dung, để giữ nguyên style).
- Dùng **Heading 1/2/3 có sẵn của Word** để đánh dấu tiêu đề, **không tự tô đậm cỡ chữ to cho giống tiêu đề**, vì M5 cần Heading để tạo mục lục tự động.
- M5 chỉ copy vào file tổng bằng **"Giữ định dạng nguồn" hoặc "Chỉ giữ văn bản" rồi áp lại style**, rồi kiểm tra lại số mục, số hình, số bảng.

### C3. Định dạng mặc định (nếu file mẫu không quy định)
| Mục | Quy định |
|---|---|
| Khổ giấy / lề | A4; trái 3 cm, phải 2 cm, trên 2 cm, dưới 2 cm |
| Font / cỡ chữ | Times New Roman, 13 pt |
| Giãn dòng | 1,5; đoạn cách đoạn 6 pt; căn đều hai bên |
| Tiêu đề mục chính | Heading 1: in hoa, đậm, 14 pt; đánh số `1.`, `2.`... |
| Tiêu đề phụ | Heading 2: đậm, 13 pt (`4.1`); Heading 3: đậm nghiêng (`4.1.1`) |
| Hình | Căn giữa, chú thích **bên dưới**: `Hình 6.1. Trang Giao dịch sau khi thêm khoản chi` |
| Bảng | Chú thích **bên trên**: `Bảng 3.1. Bảng phân công công việc` |
| Pseudocode / code | Font Consolas hoặc Courier New 10-11 pt, đặt trong khung, **không dán ảnh chụp code** |
| Số trang | Giữa chân trang; mục lục tự động (References → Table of Contents) |

### C4. Nội dung chuẩn của từng mục

**Mục 1. Tên đề tài (M1)**
- Tên đầy đủ, tên nhóm, danh sách thành viên, môn học, giảng viên, thời gian. Trình bày theo trang bìa của file mẫu.

**Mục 2. Mục lục (M5)**
- Tạo tự động bằng Word, cập nhật lại ngay trước khi xuất PDF (chuột phải → Update Field). Gồm cả danh mục hình và bảng nếu file mẫu có.

**Mục 3. Phân công công việc (M1)**
- Bảng: STT | Họ tên | MSSV | Nhiệm vụ cụ thể | File/module phụ trách | Phần báo cáo | Mức độ hoàn thành.
- Ghi **đúng việc thực tế**. Mỗi người **phải có cả việc code lẫn việc báo cáo**.
- Làm bảng này **sau cùng** để ghi đúng thực tế (nhưng chốt bản nháp từ tối nay).

**Mục 4. Phân tích bài toán (M2 viết, M1 góp ý)**: gồm các ý sau, theo thứ tự:
1. **Bối cảnh và vấn đề:** vì sao sinh viên/người đi làm cần quản lý chi tiêu, vấn đề cụ thể là gì (chi vượt kế hoạch mà không biết).
2. **Mục đích và đối tượng sử dụng.**
3. **Yêu cầu chức năng:** liệt kê 5 nhóm chức năng (giao dịch, danh mục & ngân sách, cảnh báo, thống kê, tìm kiếm).
4. **Cách giải quyết:** kiến trúc (trình duyệt ↔ Flask ↔ SQLite), luồng xử lý chính (thêm khoản chi → kiểm tra ngân sách → cảnh báo). Có sơ đồ.
5. **So sánh với ứng dụng đã có:** nhóm tự dùng thử 1-2 app quản lý chi tiêu phổ biến, ghi **đúng những gì quan sát được**, trình bày thành bảng so sánh.
6. **Đóng góp mới (nhấn mạnh, tô đậm hoặc đặt tiêu đề riêng):** cảnh báo theo từng danh mục và từng tháng, 2 mức; hiện ngay lúc thêm giao dịch; thanh tiến độ đổi màu. Nêu rõ điểm này khác gì so với bảng ở ý 5.
7. **Phạm vi và hạn chế:** những gì chưa làm (đăng nhập, đa tiền tệ, mobile...), nói thẳng.

**Mục 5. Các thuật toán sử dụng (mỗi người viết phần module mình)**: với **mỗi thuật toán** viết đủ:
- Tên và mục đích; đầu vào, đầu ra.
- **Pseudocode** đánh số dòng hoặc **lưu đồ**, khớp với code thật.
- **Ví dụ chạy tay** với dữ liệu nhỏ (3-5 phần tử), hiển thị từng bước.
- **Độ phức tạp** thời gian (và bộ nhớ nếu cần), có giải thích ngắn vì sao.
- Lý do chọn thuật toán này thay vì cách khác (1-2 câu).
- Độ dài gợi ý: 1-1,5 trang mỗi module.

**Mục 6. Giao diện & kết quả chạy (mỗi người viết phần module mình)**
- Với mỗi trang: **ảnh chụp** màn hình rõ nét (full trang, không che thông tin, có dữ liệu thật từ dữ liệu mẫu) + chú thích hình + 3-5 dòng mô tả cách dùng.
- **Bảng kiểm thử:** STT | Tình huống | Dữ liệu nhập | Kết quả mong đợi | Kết quả thực tế | Đạt/Không đạt. Ít nhất 5 dòng mỗi module, gồm cả trường hợp lỗi.
- Riêng M1 + M2: chụp đủ chuỗi **cảnh báo vàng → cảnh báo đỏ** để minh họa đóng góp mới.
- Ảnh chụp bằng cùng một cửa sổ trình duyệt, cùng độ phóng to, lưu ở `docs/screenshots/` tên `m1-them-giao-dich.png`...

**Mục 7. Phụ lục (M5)**
- Link GitHub, hướng dẫn cài đặt và chạy, sơ đồ cơ sở dữ liệu (3 bảng), danh sách API, thông tin dữ liệu mẫu.

**Mục 8. Tài liệu tham khảo (M5 gom, mỗi người gửi nguồn mình dùng)**
- Chỉ ghi **nguồn thực sự đã dùng**. Ví dụ: tài liệu Flask (flask.palletsprojects.com), SQLite (sqlite.org/docs.html), Chart.js (chartjs.org), MDN Web Docs (developer.mozilla.org), cùng giáo trình môn học và các app đã khảo sát.
- Một kiểu ghi thống nhất: `[n] Tên tác giả/tổ chức, "Tên tài liệu/trang", đường dẫn, truy cập ngày dd/mm/yyyy.` Trong bài trích dẫn dạng `[n]`.
- Không liệt kê nguồn chưa đọc để cho dài.

### C5. Danh sách kiểm tra chất lượng báo cáo (M5 chạy lần cuối, mỗi người tự chạy trước)
- [ ] Đúng cấu trúc 8 mục, đúng thứ tự, đúng tên mục như đề bài.
- [ ] Đúng định dạng file mẫu (font, lề, tiêu đề, bìa).
- [ ] Mục lục tự động, đã cập nhật; số trang đúng.
- [ ] Mọi hình/bảng có số thứ tự và chú thích; trong nội dung có nhắc tới ("như Hình 6.2...").
- [ ] Ảnh chụp rõ, chữ đọc được khi in; không lộ thông tin cá nhân thật.
- [ ] Pseudocode khớp code thật; mỗi thuật toán có độ phức tạp và ví dụ chạy tay.
- [ ] Mục 4 có bảng so sánh app khác và phần **đóng góp mới** nổi bật.
- [ ] Mục 3 đúng việc thực tế; mỗi người có cả code và báo cáo.
- [ ] Thuật ngữ thống nhất xuyên suốt.
- [ ] Soát chính tả, dấu câu; không còn dòng "[điền]" hay ghi chú nháp.
- [ ] Tài liệu tham khảo là nguồn thật, ghi cùng một kiểu.
- [ ] Mỗi người đọc lại toàn bộ báo cáo một lần; **ai cũng trả lời được câu hỏi về phần của người khác ở mức tổng quát**.
- [ ] Xuất PDF để xem lại: không vỡ bố cục, hình không nhảy trang lạ.
- [ ] Link GitHub mở được khi **chưa đăng nhập**, repo để chế độ Public hoặc đã mời giảng viên theo yêu cầu.

---

## PHẦN D. NHỊP LÀM VIỆC VÀ MỐC KIỂM TRA

**Mỗi tối (15 phút, nhắn trong nhóm hoặc gọi nhanh):** mỗi người trả lời 3 câu: *Hôm nay xong gì? Mai làm gì? Đang vướng gì?* Vướng quá 1 tiếng thì **báo ngay**, đừng im lặng.

| Mốc | Việc phải xong | Người chịu trách nhiệm |
|---|---|---|
| 18/11 tối | Chốt stack, tạo repo, điền bảng phân công, mọi người đọc `AI_CONTEXT.md` | M1 + cả nhóm |
| 19/11 trưa | Khung dự án đẩy lên `main` | M5 |
| 19/11 chiều | Hàm `check_budget()` bản chạy được đẩy lên | M2 |
| 20/11 tối | Mỗi module có API chạy được (chưa cần giao diện đẹp) | M1-M4 |
| 21/11 tối | Giao diện xong, tạo Pull Request, đã review chéo | M1-M5 |
| 22/11 | Ghép toàn bộ, chạy kịch bản demo 7 bước, sửa lỗi; **nộp bản nháp phần báo cáo của mỗi người** | M5 + cả nhóm |
| 23/11 sáng | Ráp báo cáo Word, chạy danh sách kiểm tra C5 | M5 |
| 23/11 chiều | Cả nhóm đọc soát, sửa lỗi cuối | Cả nhóm |
| 23/11 tối | **Nộp bài** (Word + link GitHub) | M1 nộp, M5 kiểm tra lại |
| 24/11 | Dự phòng, không phụ thuộc vào ngày này | — |

**Nếu bị trễ:** ưu tiên theo thứ tự (1) kịch bản demo chạy được, (2) báo cáo đủ 8 mục, (3) giao diện đẹp. Cắt tính năng phụ (ví dụ binary search, biểu đồ tròn) thay vì cắt báo cáo.

---

## PHẦN E. XÁC NHẬN HOÀN THÀNH (mỗi người tự tick trước khi nộp)

| Người | Code đã merge vào `main` | Test mục (3) đạt | Báo cáo phần mình xong | Đã review chéo | Ký tên |
|---|---|---|---|---|---|
| M1 | ☐ | ☐ | ☐ | ☐ | |
| M2 | ☐ | ☐ | ☐ | ☐ | |
| M3 | ☐ | ☐ | ☐ | ☐ | |
| M4 | ☐ | ☐ | ☐ | ☐ | |
| M5 | ☐ | ☐ | ☐ | ☐ | |
