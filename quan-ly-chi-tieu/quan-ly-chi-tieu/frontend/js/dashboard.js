const colors = ["#277665", "#e4ab4a", "#6996bb", "#92a857", "#b481af", "#dd785d", "#8b9da2", "#52849b"];
const byId = (id) => document.getElementById(id);
let expenseChart;
let latestRequest = 0;
let currentCategories = [];

function node(tag, value, className) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.textContent = value;
  return element;
}

function renderSummary(summary) {
  byId("total-income").textContent = formatMoney(summary.total_income);
  byId("total-expense").textContent = formatMoney(summary.total_expense);
  byId("balance").textContent = formatMoney(summary.balance);
}

function renderLegend(categories) {
  const items = categories.map((item, index) => {
    const row = node("li", "", "legend-row");
    const swatch = node("span", "", "swatch");
    swatch.style.background = colors[index % colors.length];
    swatch.setAttribute("aria-hidden", "true");
    row.append(swatch, node("span", item.category_name), node("strong", formatPercent(item.percent)));
    row.title = formatMoney(item.total);
    row.setAttribute("aria-label", `${item.category_name}, ${formatMoney(item.total)}, ${formatPercent(item.percent)}`);
    return row;
  });
  byId("chart-legend").replaceChildren(...items);
}

function renderChart(categories) {
  const chart = byId("expense-chart");
  const ring = byId("chart-ring");
  expenseChart?.destroy();
  expenseChart = undefined;
  byId("chart-grid").hidden = !categories.length;
  byId("chart-empty").hidden = Boolean(categories.length);
  if (!categories.length) return;

  const total = categories.reduce((sum, item) => sum + item.total, 0);
  byId("chart-total").textContent = formatMoney(total);
  renderLegend(categories);
  chart.hidden = !window.Chart;
  ring.hidden = Boolean(window.Chart);
  if (window.Chart) {
    expenseChart = new window.Chart(chart, {
      type: "doughnut",
      data: {
        labels: categories.map((item) => item.category_name),
        datasets: [{
          data: categories.map((item) => item.total),
          backgroundColor: categories.map((_, index) => colors[index % colors.length]),
          borderWidth: 2,
        }],
      },
      options: {
        cutout: "75%", animation: false, maintainAspectRatio: false,
        plugins: { legend: { display: false }, tooltip: {
          callbacks: { label: (context) => formatMoney(context.raw) },
        } },
      },
    });
  } else {
    // Đọc được tỷ trọng kể cả khi trình duyệt không tải được CDN.
    renderChartRing(ring, categories, total);
  }
}

function renderChartRing(ring, categories, total) {
  let start = 0;
  const stops = categories.map((item, index) => {
    const end = start + item.total / total * 100;
    const stop = `${colors[index % colors.length]} ${start}% ${end}%`;
    start = end;
    return stop;
  });
  ring.style.background = `conic-gradient(${stops.join(", ")})`;
}

function renderAlerts(alerts) {
  const items = alerts.map((alert) => {
    const exceeded = alert.level === "exceeded";
    const item = node("li", "", exceeded ? "alert alert-red" : "alert alert-yellow");
    const line = node("div", "", "alert-heading");
    line.append(node("strong", alert.category_name), node("span", formatPercent(alert.percent)));
    const message = exceeded ? "Đã chạm hoặc vượt hạn mức" : "Sắp chạm hạn mức";
    item.append(line, node("p", `${message} · ${formatMoney(alert.spent)} / ${formatMoney(alert.limit_amount)}`));
    const track = node("div", "", "progress-track");
    const bar = node("div", "", "progress-bar");
    track.setAttribute("aria-hidden", "true");
    bar.style.width = `${Math.min(100, alert.percent)}%`;
    track.append(bar);
    item.append(track);
    return item;
  });
  byId("alert-list").replaceChildren(...items);
  byId("alerts-empty").hidden = Boolean(items.length);
}

function renderTransactions(allTransactions, month) {
  const records = allTransactions.filter((item) => item.date.startsWith(`${month}-`)).slice(0, 5);
  const rows = records.map((item) => {
    const row = document.createElement("tr");
    const income = item.type === "income";
    row.append(
      node("td", formatDate(item.date)),
      node("td", item.category_name),
      node("td", item.note || "—"),
      node("td", `${income ? "+" : "−"}${formatMoney(item.amount)}`, income ? "positive" : "negative")
    );
    return row;
  });
  byId("recent-transactions").replaceChildren(...rows);
  byId("recent-table").hidden = !rows.length;
  byId("transactions-empty").hidden = Boolean(rows.length);
}

function resetDashboard() {
  for (const id of ["total-income", "total-expense", "balance"]) byId(id).textContent = "…";
  currentCategories = [];
  expenseChart?.destroy();
  expenseChart = undefined;
  for (const id of ["chart-grid", "chart-empty", "alerts-empty", "recent-table", "transactions-empty"]) {
    byId(id).hidden = true;
  }
  byId("alert-list").replaceChildren();
}

async function loadDashboard(month) {
  const sequence = ++latestRequest;
  const [year, monthNumber] = month.split("-");
  byId("month-heading").textContent = `Tháng ${Number(monthNumber)} năm ${year}`;
  resetDashboard();
  const status = byId("dashboard-status");
  showNotice(status, "Đang tải số liệu…");
  try {
    const [summary, categories, alerts, transactions] = await Promise.all([
      getApi("/api/stats/summary", { month }),
      getApi("/api/stats/by-category", { month }),
      getApi("/api/alerts", { month }),
      getApi("/api/transactions"),
    ]);
    // Người dùng có thể đổi tháng trong khi API trước đó vẫn đang trả kết quả.
    if (sequence !== latestRequest) return;
    renderSummary(summary);
    currentCategories = categories;
    renderChart(categories);
    renderAlerts(alerts);
    renderTransactions(transactions, month);
    showNotice(status, "");
  } catch (error) {
    if (sequence === latestRequest) {
      showNotice(status, `Không tải được dữ liệu. ${error.message}`);
    }
  }
}

renderNavigation(byId("site-nav"));
const pendingPage = new URLSearchParams(location.search).get("pending");
const pendingLabel = navigation[`/${pendingPage}.html`];
if (pendingLabel) showNotice(byId("module-notice"), `Trang ${pendingLabel} sẽ xuất hiện sau khi module được tích hợp.`);
byId("chart-library").addEventListener("load", () => {
  if (currentCategories.length) renderChart(currentCategories);
});
const monthInput = byId("month");
monthInput.addEventListener("change", () => {
  if (monthInput.value && monthInput.checkValidity()) {
    loadDashboard(monthInput.value);
  } else {
    latestRequest += 1;
    resetDashboard();
    byId("month-heading").textContent = "Chọn tháng để xem báo cáo";
    showNotice(byId("dashboard-status"), "Vui lòng chọn tháng hợp lệ.");
  }
});
loadDashboard(monthInput.value);
