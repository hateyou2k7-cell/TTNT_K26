const numberFormat = new Intl.NumberFormat("vi-VN");
const percentFormat = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 1 });
const navigation = {
  "/": "Tổng quan",
  "/transactions.html": "Giao dịch",
  "/budgets.html": "Ngân sách",
  "/stats.html": "Thống kê",
  "/search.html": "Tìm kiếm",
};

function formatMoney(amount) {
  return `${numberFormat.format(amount)} ₫`;
}

function formatDate(date) {
  return date.split("-").reverse().join("/");
}

function formatPercent(value) {
  return `${percentFormat.format(value)}%`;
}

function showNotice(element, message) {
  element.textContent = message;
  element.hidden = !message;
}

function renderNavigation(element) {
  const currentPath = location.pathname === "/index.html" ? "/" : location.pathname;
  for (const [path, label] of Object.entries(navigation)) {
    const link = document.createElement("a");
    link.href = path;
    link.textContent = label;
    if (currentPath === path) link.setAttribute("aria-current", "page");
    element.append(link);
  }
}
