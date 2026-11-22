// M4 triển khai xử lý giao diện trang Tìm kiếm.
<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tìm kiếm giao dịch</title>
  <link rel="stylesheet" href="css/style.css">
  <style>
    /* Chỉ định dạng riêng cho trang tìm kiếm; style chung do M5 giữ trong style.css */
    .search-form { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin: 16px 0; }
    .search-form label { display: flex; flex-direction: column; font-size: 14px; gap: 4px; }
    .search-actions { display: flex; gap: 8px; align-items: end; }
    #search-error { color: #c0392b; margin: 8px 0; }
    #search-count { margin: 8px 0; font-weight: bold; }
    #search-result { width: 100%; border-collapse: collapse; }
    #search-result th, #search-result td { border-bottom: 1px solid #ddd; padding: 6px 8px; text-align: left; }
    #search-result td.amount { text-align: right; white-space: nowrap; }
    .type-income { color: #27ae60; }
    .type-expense { color: #c0392b; }
  </style>
</head>
<body>
  <nav>
    <a href="index.html">Tổng quan</a> |
    <a href="transactions.html">Giao dịch</a> |
    <a href="budgets.html">Ngân sách</a> |
    <a href="stats.html">Thống kê</a> |
    <a href="search.html">Tìm kiếm</a>
  </nav>

  <main>
    <h1>Tìm kiếm giao dịch</h1>

    <form id="search-form" class="search-form">
      <label>Từ khóa (ghi chú)
        <input type="text" id="q" placeholder="Ví dụ: cơm">
      </label>
      <label>Loại
        <select id="type">
          <option value="">Tất cả</option>
          <option value="expense">Chi</option>
          <option value="income">Thu</option>
        </select>
      </label>
      <label>Danh mục
        <select id="category_id"><option value="">Tất cả</option></select>
      </label>
      <label>Từ ngày
        <input type="date" id="from">
      </label>
      <label>Đến ngày
        <input type="date" id="to">
      </label>
      <label>Số tiền từ (₫)
        <input type="number" id="min" min="0" step="1">
      </label>
      <label>Số tiền đến (₫)
        <input type="number" id="max" min="0" step="1">
      </label>
      <label>Sắp xếp theo
        <select id="sort_by">
          <option value="date">Ngày</option>
          <option value="amount">Số tiền</option>
        </select>
      </label>
      <label>Thứ tự
        <select id="order">
          <option value="desc">Giảm dần</option>
          <option value="asc">Tăng dần</option>
        </select>
      </label>
      <div class="search-actions">
        <button type="submit">Tìm kiếm</button>
        <button type="button" id="btn-reset">Xóa bộ lọc</button>
      </div>
    </form>

    <p id="search-error" hidden></p>
    <p id="search-count"></p>

    <table id="search-result">
      <thead>
        <tr><th>Ngày</th><th>Loại</th><th>Danh mục</th><th>Ghi chú</th><th>Số tiền</th></tr>
      </thead>
      <tbody></tbody>
    </table>
    <p id="search-empty" hidden>Chưa có giao dịch nào</p>
  </main>

  <script src="js/api.js"></script>
  <script src="js/search.js"></script>
</body>
</html>
