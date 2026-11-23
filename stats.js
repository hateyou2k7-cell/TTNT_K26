// M3 — Trang Thống kê: tổng quan tháng, biểu đồ thu/chi 12 tháng, top 5 khoản chi, chi theo danh mục.

// ---- TẠM: khi M5 đẩy api.js / common.js thì đổi sang hàm dùng chung và xóa 3 hàm này ----
async function m3Request(path) {
  const response = await fetch("/api" + path);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Lỗi máy chủ (" + response.status + ")");
  }
  return data;
}

function m3FormatMoney(amount) {
  return new Intl.NumberFormat("vi-VN").format(amount) + " ₫";
}

// 'YYYY-MM-DD' -> 'dd/mm/yyyy'
function m3FormatDate(isoDate) {
  const parts = isoDate.split("-");
  return parts[2] + "/" + parts[1] + "/" + parts[0];
}
// ---- HẾT PHẦN TẠM ----

const monthInput = document.getElementById("month-input");
const errorText = document.getElementById("error-text");
const topBody = document.getElementById("top-body");
const categoryBody = document.getElementById("category-body");

// Giữ biểu đồ hiện tại để hủy trước khi vẽ lại, tránh chồng nhiều biểu đồ lên một canvas
let monthChart = null;

// Chống chèn mã HTML qua ghi chú / tên danh mục do người dùng nhập
function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderSummary(summary) {
  document.getElementById("total-income").textContent = m3FormatMoney(summary.total_income);
  document.getElementById("total-expense").textContent = m3FormatMoney(summary.total_expense);
  document.getElementById("balance").textContent = m3FormatMoney(summary.balance);
  document.getElementById("transaction-count").textContent = summary.transaction_count;
}

function renderTopExpenses(items) {
  if (items.length === 0) {
    topBody.innerHTML = '<tr><td colspan="5" class="empty">Chưa có dữ liệu</td></tr>';
    return;
  }
  let html = "";
  items.forEach((t, index) => {
    html += `<tr>
      <td>${index + 1}</td>
      <td>${m3FormatDate(t.date)}</td>
      <td>${escapeHtml(t.category_name)}</td>
      <td>${escapeHtml(t.note || "")}</td>
      <td class="money">${m3FormatMoney(t.amount)}</td>
    </tr>`;
  });
  topBody.innerHTML = html;
}

function renderByCategory(items) {
  if (items.length === 0) {
    categoryBody.innerHTML = '<tr><td colspan="3" class="empty">Chưa có dữ liệu</td></tr>';
    return;
  }
  let html = "";
  for (const c of items) {
    html += `<tr>
      <td>${escapeHtml(c.category_name)}</td>
      <td class="money">${m3FormatMoney(c.total)}</td>
      <td class="money">${c.percent}%</td>
    </tr>`;
  }
  categoryBody.innerHTML = html;
}

function renderMonthChart(year, months) {
  document.getElementById("chart-title").textContent = "Thu và chi theo tháng, năm " + year;
  if (monthChart !== null) {
    monthChart.destroy();
  }
  monthChart = new Chart(document.getElementById("month-chart"), {
    type: "bar",
    data: {
      labels: months.map((m) => "T" + Number(m.month.slice(5))),
      datasets: [
        { label: "Thu", data: months.map((m) => m.income), backgroundColor: "#16a34a" },
        { label: "Chi", data: months.map((m) => m.expense), backgroundColor: "#dc2626" },
      ],
    },
    options: {
      maintainAspectRatio: false,
      scales: { y: { beginAtZero: true, ticks: { callback: (value) => m3FormatMoney(value) } } },
      plugins: {
        tooltip: { callbacks: { label: (ctx) => ctx.dataset.label + ": " + m3FormatMoney(ctx.parsed.y) } },
      },
    },
  });
}

async function loadStats() {
  const month = monthInput.value;
  const year = month.slice(0, 4);
  try {
    const summary = await m3Request("/stats/summary?month=" + month);
    const months = await m3Request("/stats/by-month?year=" + year);
    const top = await m3Request("/stats/top-expenses?month=" + month + "&n=5");
    const byCategory = await m3Request("/stats/by-category?month=" + month);
    renderSummary(summary);
    renderMonthChart(year, months);
    renderTopExpenses(top);
    renderByCategory(byCategory);
    errorText.textContent = "";
  } catch (err) {
    errorText.textContent = err.message;
  }
}

// Mặc định chọn tháng hiện tại
const today = new Date();
monthInput.value = today.getFullYear() + "-" + String(today.getMonth() + 1).padStart(2, "0");
monthInput.addEventListener("change", loadStats);
loadStats();
