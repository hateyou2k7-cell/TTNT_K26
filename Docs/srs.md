# Đặc tả yêu cầu phần mềm (SRS)

## Ứng dụng quản lý chi tiêu cá nhân có cảnh báo ngân sách theo danh mục

| Thông tin | Nội dung |
|---|---|
| Môn học | Trí tuệ nhân tạo |
| Nhóm thực hiện | TTNT_K26 |
| Nhóm trưởng | Đậu Văn Hoàng – M5 |
| Phiên bản tài liệu | 0.2 – Nội dung đã duyệt |
| Ngày cập nhật | 24/11/2026 |
| Phạm vi đặc tả | Sản phẩm chung gồm năm module M1–M5 |
| Căn cứ đối chiếu | SRS phiên bản 0.1, `AI_CONTEXT.md`, `PHAN_CONG_NHIEM_VU.md`, README và bản demo M5 |

## 1. Mục đích và phạm vi

### 1.1. Mục đích của sản phẩm

Ứng dụng phục vụ người dùng cá nhân có nhu cầu ghi nhận thu chi và kiểm soát ngân sách sinh hoạt theo tháng. Mỗi khi theo dõi chi tiêu, người dùng cần trả lời được ba câu hỏi:

1. Trong tháng đã thu bao nhiêu, chi bao nhiêu và chênh lệch còn lại là bao nhiêu?
2. Danh mục nào đã gần chạm hoặc vượt hạn mức?
3. Những giao dịch nào tạo nên con số đang hiển thị?

Ví dụ, trong dữ liệu mẫu tháng 11/2026, người dùng có tổng thu **9.200.000 đồng**, tổng chi **5.210.000 đồng** và số dư tháng **3.990.000 đồng**. Tuy nhiên, riêng danh mục Giải trí đã chi **650.000 đồng** trên hạn mức **500.000 đồng**. Vì vậy, ứng dụng phải hiển thị đồng thời số dư toàn tháng và cảnh báo theo từng danh mục. Chỉ nhìn số dư dương sẽ bỏ qua khoản vượt ngân sách này.

### 1.2. Phạm vi phiên bản

Sản phẩm gồm năm màn hình: **Tổng quan, Giao dịch, Ngân sách, Thống kê và Tìm kiếm**. Ứng dụng chạy trên máy cá nhân, sử dụng đồng Việt Nam và quản lý ngân sách theo tháng. Các chức năng nhiều tài khoản, đồng bộ ngân hàng, đa tiền tệ, dự báo chi tiêu bằng học máy và xuất Excel nằm ngoài phạm vi phiên bản này.

**Phạm vi nghiệm thu:** Các yêu cầu dưới đây áp dụng cho sản phẩm hoàn chỉnh của cả nhóm. Bản demo M5 đã dùng để đối chiếu trang Tổng quan và các API đọc dữ liệu. Các luồng thêm, sửa, xóa giao dịch và hiện cảnh báo ngay sau khi lưu cần được nghiệm thu trên bản đã ghép module tương ứng.

## 2. Người sử dụng và phân công

**Người dùng chính** là cá nhân trực tiếp nhập giao dịch, đặt ngân sách và xem kết quả. **M1–M5** là mã phân công phát triển của nhóm. Người sử dụng ứng dụng không cần chọn vai trò M1–M5 khi thao tác.

| Mã | Thành viên | MSSV | Phạm vi phụ trách |
|---|---|---|---|
| M1 | Nguyễn Tiến Thịnh | 062205000966 | Quản lý giao dịch, kiểm tra đầu vào và hiển thị cảnh báo sau khi lưu |
| M2 | Phan Trường Hải | 075206020982 | Quản lý danh mục, hạn mức và quy tắc xác định mức cảnh báo |
| M3 | Phạm Hiểu Ngân Trình | 054206007530 | Tổng hợp thu chi, thống kê theo tháng và danh mục |
| M4 | Võ Duy Kha | 062206000116 | Tìm kiếm, lọc và sắp xếp giao dịch |
| M5 | **Đậu Văn Hoàng – Nhóm trưởng** | 074207006871 | Khung ứng dụng, SQLite, Tổng quan, ghép module và kiểm tra tích hợp |

## 3. Quy tắc nghiệp vụ

### 3.1. Giao dịch và kỳ ngân sách

- Mỗi giao dịch thuộc một danh mục và có một loại: **thu** hoặc **chi**.
- Số tiền được nhập bằng số nguyên dương, đơn vị đồng. Loại giao dịch quyết định khoản tiền được cộng vào tổng thu hay tổng chi.
- Tháng của giao dịch được xác định từ **ngày giao dịch**. Ví dụ, khoản chi ngày 31/10 được tính vào tháng 10 dù người dùng nhập khoản đó vào tháng 11.
- Một danh mục chi có tối đa một hạn mức cho mỗi tháng. Khi người dùng đặt lại hạn mức cho cùng danh mục và tháng, hệ thống cập nhật giá trị hiện có.
- **Số dư tháng = tổng thu trong tháng − tổng chi trong tháng.** Giá trị này thể hiện chênh lệch của kỳ đang xem, vì vậy có thể âm.

### 3.2. Quy tắc cảnh báo ngân sách

Gọi **S** là tổng các khoản chi thuộc **đúng danh mục, đúng tháng** và **L** là hạn mức dương của danh mục trong tháng đó. Khi có hạn mức, tỷ lệ sử dụng bằng **S × 100 / L**.

| Điều kiện | Trạng thái | Trang Ngân sách | Danh sách cảnh báo trên Tổng quan |
|---|---|---|---|
| Chưa đặt hạn mức | `none` | Cho biết danh mục chưa có hạn mức | Bỏ qua danh mục |
| Có hạn mức, tỷ lệ dưới 80% | `ok` | Hiển thị mức bình thường, màu xanh | Bỏ qua danh mục |
| Tỷ lệ từ 80% đến dưới 100% | `warning` | Hiển thị mức sắp chạm hạn mức, màu vàng | Hiển thị cảnh báo vàng |
| Tỷ lệ từ 100% trở lên | `exceeded` | Hiển thị mức đã chạm hoặc vượt hạn mức, màu đỏ | Hiển thị cảnh báo đỏ |

Hệ thống phải xác định trạng thái **trước khi làm tròn tỷ lệ để hiển thị**. Với hạn mức 2.000.000 đồng, tổng chi 1.999.999 đồng vẫn thuộc mức vàng. Thêm đúng 1 đồng thì chuyển sang đỏ. Khi người dùng xem một cảnh báo, số đã chi và hạn mức phải đủ rõ để họ kiểm tra được kết luận này.

### 3.3. Liên hệ với môn Trí tuệ nhân tạo

Phần vận dụng kiến thức của học phần nằm ở **quyết định dựa trên luật**. Hệ thống tổng hợp lịch sử giao dịch thành trạng thái hiện tại gồm danh mục, tháng, số đã chi và hạn mức. Sau đó, chương trình đối chiếu trạng thái với bảng điều kiện để chọn thông báo phù hợp. Người dùng có thể giải thích từng kết quả bằng chính dữ liệu tạo ra nó. Hai ngưỡng 80% và 100% là quy tắc do nhóm xác định trước.

## 4. Yêu cầu chức năng

### 4.1. M1 – Quản lý giao dịch

| Mã | Yêu cầu và điều kiện chấp nhận |
|---|---|
| FR-M1-01 | Người dùng xem, thêm, sửa và xóa được giao dịch. Danh sách hiển thị tên danh mục và ưu tiên giao dịch mới nhất. Sau khi xóa thành công, giao dịch phải biến mất khỏi danh sách và khỏi số tổng khi tải lại kỳ tương ứng. |
| FR-M1-02 | Trước khi ghi, backend phải kiểm tra ngày có thật, số tiền nguyên dương, loại hợp lệ, danh mục tồn tại và cùng loại với giao dịch. Ghi chú tối đa 200 ký tự. Dữ liệu sai phải trả lỗi và giữ nguyên dữ liệu đang có. |
| FR-M1-03 | Sau khi thêm hoặc sửa thành công, phản hồi phải chứa `transaction` và `budget_alert`. Nếu khoản chi đạt mức vàng hoặc đỏ, **trang Giao dịch phải hiện cảnh báo ngay sau thao tác lưu**, để người dùng thấy kết quả trước khi chuyển trang. Khoản thu nhận mức `none`. |

### 4.2. M2 – Danh mục, ngân sách và cảnh báo

| Mã | Yêu cầu và điều kiện chấp nhận |
|---|---|
| FR-M2-01 | Người dùng xem, thêm và xóa được danh mục thu hoặc chi. Tên danh mục phải duy nhất. Nếu danh mục đã được giao dịch sử dụng, yêu cầu xóa trả HTTP `409` và dữ liệu liên quan được giữ nguyên. |
| FR-M2-02 | Người dùng đặt, sửa và xóa được hạn mức dương cho từng danh mục chi theo tháng. Hai lần đặt hạn mức cho cùng danh mục và tháng phải cho kết quả là một hạn mức đã cập nhật. |
| FR-M2-03 | Hệ thống phải tính lại số đã chi từ các giao dịch thuộc đúng danh mục, đúng tháng và trả một trong bốn trạng thái tại mục 3.2. Khoản thu và khoản chi của tháng khác phải được loại khỏi tổng đang xét. |
| FR-M2-04 | Trang Ngân sách hiển thị hạn mức, số đã chi, tỷ lệ và trạng thái. API danh sách cảnh báo trả các danh mục `warning` và `exceeded`, sắp theo tỷ lệ sử dụng giảm dần. |

### 4.3. M3 – Thống kê

| Mã | Yêu cầu và điều kiện chấp nhận |
|---|---|
| FR-M3-01 | Với tháng được chọn, hệ thống trả tổng thu, tổng chi, số dư và số lượng giao dịch. Tháng không phát sinh có các giá trị bằng 0. |
| FR-M3-02 | Hệ thống tổng hợp **khoản chi** theo danh mục, tính tỷ trọng trên tổng chi của tháng và xếp theo số tiền giảm dần. Tháng không có khoản chi phải cho kết quả rỗng và xử lý được trường hợp tổng chi bằng 0. |
| FR-M3-03 | Biểu đồ theo năm phải có đủ 12 tháng. Tháng không phát sinh thu hoặc chi có giá trị tương ứng bằng 0 để giữ đúng vị trí trên trục thời gian. |
| FR-M3-04 | Hệ thống trả được `n` khoản chi lớn nhất trong tháng. Trang Thống kê hiển thị tối đa năm khoản. Nếu tháng chỉ có ba khoản chi thì chỉ hiển thị ba khoản thực tế. |

### 4.4. M4 – Tìm kiếm, lọc và sắp xếp

| Mã | Yêu cầu và điều kiện chấp nhận |
|---|---|
| FR-M4-01 | Người dùng tìm được giao dịch theo từ khóa trong ghi chú, không phân biệt chữ hoa và chữ thường. Có thể kết hợp bộ lọc loại giao dịch, danh mục, khoảng ngày và khoảng tiền. Mỗi dòng kết quả phải thỏa **tất cả** điều kiện đã chọn. |
| FR-M4-02 | Người dùng sắp xếp được kết quả theo ngày hoặc số tiền, theo chiều tăng hoặc giảm. Màn hình hiển thị số giao dịch tìm thấy. Khi kết quả bằng 0, bảng cũ phải được thay bằng thông báo phù hợp. |

### 4.5. M5 – Tổng quan và tích hợp

| Mã | Yêu cầu và điều kiện chấp nhận |
|---|---|
| FR-M5-01 | Người dùng chọn được tháng để xem tổng thu, tổng chi, số dư, biểu đồ cơ cấu chi và cảnh báo. Khi đổi tháng liên tiếp, các thành phần trên trang phải phản ánh **tháng được chọn sau cùng**. |
| FR-M5-02 | Tổng quan hiển thị tối đa năm giao dịch mới nhất **trong tháng đang xem**. Giao dịch được xếp theo ngày giảm dần, cùng ngày thì ưu tiên ID lớn hơn. Tháng rỗng hiển thị các thẻ số bằng 0 và trạng thái trống ở từng khu vực. |
| FR-M5-03 | Bản tích hợp cung cấp thanh điều hướng chung cho năm màn hình. Dashboard phải sử dụng dữ liệu từ API của module đã ghép. Trong bản demo M5, các API đọc dự phòng phục vụ những đường dẫn tương ứng còn thiếu. |
| FR-M5-04 | Khi nạp mẫu vào cơ sở dữ liệu mới, hệ thống tạo bộ 40 giao dịch thuộc các tháng 09–11/2026. Tháng 11 phải có ít nhất một cảnh báo vàng và một cảnh báo đỏ để người kiểm thử đối chiếu trực tiếp. |

## 5. Ca sử dụng chính – Thêm khoản chi vừa chạm ngưỡng 80%

| Thành phần | Nội dung |
|---|---|
| Mã ca sử dụng | UC-01 |
| Tác nhân | Người dùng cá nhân |
| Module phối hợp | M1 ghi giao dịch, M2 tính cảnh báo, M3 tổng hợp số liệu, M5 hiển thị Tổng quan |
| Tiền điều kiện | Ăn uống có hạn mức tháng 11 là 2.000.000 đồng. Tổng đã chi trước thao tác là 1.590.000 đồng. |
| Kích hoạt | Người dùng muốn ghi một khoản ăn uống 10.000 đồng phát sinh trong tháng 11. |

**Luồng thành công**

1. Người dùng mở trang Giao dịch, chọn loại **Chi**, danh mục **Ăn uống**, nhập ngày thuộc tháng 11 và số tiền **10.000 đồng**.
2. Người dùng nhấn **Lưu**. Backend kiểm tra dữ liệu và ghi một giao dịch mới.
3. Hệ thống tính tổng mới là **1.600.000 đồng**, vừa bằng **80%** hạn mức.
4. Trang Giao dịch thông báo đã lưu và hiển thị cảnh báo vàng cho danh mục Ăn uống.
5. Khi mở Tổng quan cùng tháng, người dùng thấy mức vàng **80%**. Tổng chi tháng tăng 10.000 đồng, số dư tháng giảm 10.000 đồng, tổng thu giữ nguyên.

**Luồng ngoại lệ**

- Nếu nhập ngày không tồn tại hoặc số tiền bằng 0, hệ thống báo lỗi, giữ tổng đã chi ở **1.590.000 đồng** và không tạo giao dịch.
- Nếu khoản chi thuộc tháng 10, hệ thống phải xét ngân sách tháng 10. Tổng Ăn uống của tháng 11 vẫn là **1.590.000 đồng**.
- Nếu ngày và số tiền hợp lệ nhưng danh mục của tháng đó chưa được đặt hạn mức, hệ thống vẫn lưu giao dịch và trả mức `none`.

**Điều kiện nghiệm thu:** Phải quan sát được cả thông báo **ngay sau khi nhấn Lưu** lẫn kết quả **khi mở Tổng quan**. Ảnh Dashboard hoặc kết quả gọi API riêng chỉ xác nhận được một phần của ca sử dụng này.

## 6. Yêu cầu dữ liệu và giao diện tích hợp

### 6.1. Dữ liệu cần lưu

| Bảng | Trường chính | Ràng buộc nghiệp vụ |
|---|---|---|
| `categories` | `id`, `name`, `type` | Tên duy nhất. Loại là `income` hoặc `expense`. |
| `transactions` | `id`, `date`, `amount`, `type`, `category_id`, `note`, `created_at` | Số tiền nguyên dương. Danh mục tồn tại và cùng loại. Ngày giao dịch quyết định kỳ thống kê. |
| `budgets` | `id`, `category_id`, `month`, `limit_amount` | Hạn mức dương. Một bản ghi cho mỗi cặp danh mục chi và tháng. |

API dùng ngày `YYYY-MM-DD`, tháng `YYYY-MM` và số tiền theo đồng. Giao diện trình bày ngày `dd/mm/yyyy` và tiền theo định dạng Việt Nam, ví dụ **1.250.000 ₫**. Backend chịu trách nhiệm kiểm tra dữ liệu cả khi yêu cầu được gửi trực tiếp đến API.

### 6.2. Các API chính theo thiết kế

| Module | API | Mục đích |
|---|---|---|
| M1 | `GET`, `POST /api/transactions` · `PUT`, `DELETE /api/transactions/<id>` | Đọc danh sách và ghi thay đổi giao dịch |
| M2 | `GET`, `POST /api/categories` · `DELETE /api/categories/<id>` | Quản lý danh mục |
| M2 | `GET`, `PUT /api/budgets` · `DELETE /api/budgets/<id>` · `GET /api/alerts?month=YYYY-MM` | Quản lý hạn mức và lấy danh sách cảnh báo |
| M3 | `GET /api/stats/summary` · `GET /api/stats/by-category` · `GET /api/stats/by-month` · `GET /api/stats/top-expenses` | Tổng hợp thu chi, cơ cấu chi, thống kê năm và khoản chi lớn |
| M4 | `GET /api/search` | Tìm giao dịch theo từ khóa và bộ lọc |
| M5 | Sử dụng các API đọc giao dịch, tổng hợp, cơ cấu chi và cảnh báo | Ghép dữ liệu theo kỳ để hiển thị Tổng quan |

API trao đổi dữ liệu bằng JSON. Khi từ chối yêu cầu, phản hồi cần có trường `error` bằng tiếng Việt. Các mã chính gồm `201` khi tạo mới thành công, `400` khi dữ liệu sai, `404` khi không tìm thấy đối tượng và `409` khi thao tác xung đột với dữ liệu đang sử dụng.

## 7. Yêu cầu phi chức năng

| Mã | Yêu cầu | Cách đánh giá |
|---|---|---|
| NFR-01 | Chạy được trên máy cá nhân theo hướng dẫn Windows CMD trong README. | Từ bản mã nguồn đã giải nén, cài thư viện, nạp dữ liệu mẫu, khởi động Flask và mở được `http://localhost:5000`. |
| NFR-02 | Giao diện dùng tiếng Việt có dấu, hiển thị rõ ngày, tiền và trạng thái. | Người dùng đọc được tên danh mục, số đã chi, hạn mức và thông báo bằng chữ, kể cả khi khó phân biệt màu vàng và đỏ. |
| NFR-03 | Dữ liệu hợp lệ được lưu bền vững; yêu cầu sai không làm thay đổi số liệu. | Thêm một giao dịch hợp lệ rồi khởi động lại để kiểm tra. Gửi một giao dịch sai và so sánh số bản ghi trước, sau. |
| NFR-04 | Tổng quan xử lý được tháng rỗng và lỗi tải dữ liệu. | Chuyển từ tháng có dữ liệu sang tháng rỗng hoặc gây lỗi một API. Trang phải hiển thị trạng thái tương ứng, tránh để người dùng hiểu số cũ là số của tháng mới. |
| NFR-05 | Người dùng vẫn đọc được cơ cấu chi khi trình duyệt chưa tải được Chart.js từ CDN. | Chặn riêng yêu cầu tải thư viện trong khi API hoạt động. Kiểm tra vòng tỷ trọng dự phòng và chú giải theo danh mục. |

## 8. Tiêu chí nghiệm thu

| Mã | Yêu cầu liên quan | Thao tác kiểm tra | Kết quả mong đợi |
|---|---|---|---|
| TC-01 | FR-M1-01, FR-M1-02 | Thêm khoản chi hợp lệ, sửa số tiền rồi xóa. Thử riêng ngày `31/02` và số tiền âm. | Dữ liệu hợp lệ thay đổi đúng. Dữ liệu sai trả `400`, không sinh thêm bản ghi. |
| TC-02 | FR-M2-01, FR-M2-02 | Đặt hạn mức hai lần cho cùng danh mục và tháng. Thử xóa danh mục đã có giao dịch. | Chỉ có một hạn mức với giá trị mới nhất. Xóa danh mục đang dùng trả `409`. |
| TC-03 | FR-M1-03, FR-M2-03, FR-M2-04 | Với hạn mức 2.000.000 đồng, đưa tổng chi lần lượt lên 1.599.999, 1.600.000, 1.999.999 và 2.000.000 đồng. | Trạng thái lần lượt là `ok`, `warning`, `warning`, `exceeded`. Các mức vàng và đỏ xuất hiện ngay sau lưu. |
| TC-04 | FR-M2-03 | Thêm khoản chi cùng tháng nhưng khác danh mục, rồi thêm khoản đúng danh mục nhưng khác tháng. | Cả hai khoản đều không làm thay đổi số đã chi của cặp danh mục–tháng đang xét. |
| TC-05 | FR-M3-01 đến FR-M3-04 | Chọn năm 2026 và tháng 11. Đối chiếu số tổng, tỷ trọng, biểu đồ năm và danh sách khoản chi lớn. | Biểu đồ đủ 12 tháng. Tổng hợp và thứ tự khớp dữ liệu nguồn. Danh sách khoản chi lớn có tối đa năm dòng. |
| TC-06 | FR-M4-01, FR-M4-02 | Kết hợp lọc theo danh mục và khoảng ngày, sắp theo số tiền giảm dần. Thử tiếp một từ khóa không có kết quả. | Từng dòng thỏa tất cả bộ lọc, thứ tự và số lượng đúng. Tìm kiếm rỗng có thông báo. |
| TC-07 | FR-M5-01 đến FR-M5-04 | Nạp bộ seed mới, chọn 11/2026 rồi chuyển sang 08/2026. | Tháng 11 có thu **9.200.000 ₫**, chi **5.210.000 ₫**, số dư **3.990.000 ₫**; Giải trí **130%**, Ăn uống **85%**. Tháng 8 có các thẻ số bằng 0 và trạng thái trống. |
| TC-08 | FR-M5-01, FR-M5-02 | Chọn liên tiếp hai tháng khi phản hồi của tháng đầu về muộn. | Tiêu đề, thẻ số, biểu đồ, cảnh báo và năm giao dịch đều thuộc tháng chọn sau cùng. |

**Cách chốt nghiệm thu của nhóm:** Với từng ca, ghi **mã commit hoặc phiên bản đã chạy, người kiểm thử, kết quả thực tế, trạng thái đạt/chưa đạt và ảnh hoặc phản hồi API làm minh chứng**. Riêng **TC-03**, cần kiểm tra từ nút **Lưu** trên trang Giao dịch vì đây là điểm nối giữa phần việc M1 và M2, đồng thời là tính năng nhóm nhấn mạnh trong báo cáo.
