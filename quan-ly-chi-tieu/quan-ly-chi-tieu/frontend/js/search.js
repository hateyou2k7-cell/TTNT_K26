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
      <label>Đến ngày// Trang Tìm kiếm (M4): gửi bộ lọc tới /api/search rồi hiện kết quả.
// Bọc trong hàm để tên hàm/biến không đụng với common.js, api.js của M5.
(function () {
  const FILTER_IDS = ['q', 'type', 'category_id', 'from', 'to', 'min', 'max', 'sort_by', 'order'];

  // Hiển thị số tiền dạng 1.250.000 ₫
  function formatMoney(amount) {
    return new Intl.NumberFormat('vi-VN').format(amount) + ' ₫';
  }

  // Đổi 'YYYY-MM-DD' thành 'dd/mm/yyyy' để hiển thị
  function formatDate(isoDate) {
    const [year, month, day] = isoDate.split('-');
    return `${day}/${month}/${year}`;
  }

  // Chỉ gửi những ô có giá trị (mọi tham số đều tùy chọn)
  function collectParams() {
    const params = {};
    for (const id of FILTER_IDS) {
      const value = document.getElementById(id).value.trim();
      if (value !== '') {
        params[id] = value;
      }
    }
    return params;
  }

  function showError(message) {
    const box = document.getElementById('search-error');
    box.textContent = message;
    box.hidden = message === '';
  }

  function makeCell(text, className) {
    const cell = document.createElement('td');
    cell.textContent = text; // dùng textContent để ghi chú không chèn được HTML
    if (className) {
      cell.className = className;
    }
    return cell;
  }

  function makeRow(item) {
    const row = document.createElement('tr');
    const isIncome = item.type === 'income';
    row.appendChild(makeCell(formatDate(item.date)));
    row.appendChild(makeCell(isIncome ? 'Thu' : 'Chi', isIncome ? 'type-income' : 'type-expense'));
    row.appendChild(makeCell(item.category_name));
    row.appendChild(makeCell(item.note));
    row.appendChild(makeCell(formatMoney(item.amount), 'amount'));
    return row;
  }

  function renderResults(items) {
    const body = document.querySelector('#search-result tbody');
    body.replaceChildren(...items.map(makeRow));
    document.getElementById('search-count').textContent = `Tìm thấy ${items.length} giao dịch`;
    document.getElementById('search-empty').hidden = items.length > 0;
    document.getElementById('search-result').hidden = items.length === 0;
  }

  async function runSearch() {
    showError('');
    try {
      const items = await getApi('/api/search', collectParams());
      renderResults(items);
    } catch (error) {
      renderResults([]);
      document.getElementById('search-count').textContent = '';
      showError(error.message || 'Không tìm kiếm được, vui lòng thử lại');
    }
  }

  // Đổ danh sách danh mục vào ô chọn (gọi /api/categories của M2)
  async function loadCategories() {
    const select = document.getElementById('category_id');
    try {
      const categories = await getApi('/api/categories');
      for (const cat of categories) {
        const option = document.createElement('option');
        option.value = cat.id;
        option.textContent = `${cat.name} (${cat.type === 'income' ? 'Thu' : 'Chi'})`;
        select.appendChild(option);
      }
    } catch (error) {
      showError('Không tải được danh sách danh mục');
    }
  }

  function resetFilters() {
    document.getElementById('search-form').reset();
    runSearch();
  }

  document.getElementById('search-form').addEventListener('submit', (event) => {
    event.preventDefault(); // không để trình duyệt tải lại trang
    runSearch();
  });
  document.getElementById('btn-reset').addEventListener('click', resetFilters);

  loadCategories();
  runSearch(); // mở trang là hiện toàn bộ giao dịch
})();
