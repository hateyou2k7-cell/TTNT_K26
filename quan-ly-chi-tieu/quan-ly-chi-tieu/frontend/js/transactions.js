// M1 triển khai xử lý giao diện trang Giao dịch.
// M1 — Trang Giao dịch: form thêm/sửa, bảng danh sách, nút Sửa/Xóa, hộp cảnh báo ngân sách.
// Chỉ gọi API qua apiRequest/getApi trong api.js; định dạng tiền/ngày dùng common.js.
const byId = (id) => document.getElementById(id);

const form = byId("tx-form");
const dateInput = byId("tx-date");
const amountInput = byId("tx-amount");
const typeSelect = byId("tx-type");
const categorySelect = byId("tx-category");
const noteInput = byId("tx-note");
const submitButton = byId("tx-submit");
const cancelButton = byId("tx-cancel");

const TYPE_TEXT = { income: "Thu", expense: "Chi" };

let categories = [];
let transactions = [];
let editingId = null; // null = đang ở chế độ thêm mới

// ======================= Ngày, thông báo =======================

// Dùng giờ máy (không dùng toISOString vì đó là giờ UTC, sáng sớm ở VN sẽ lệch ngày)
function todayText() {
  const now = new Date();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");
  return `${now.getFullYear()}-${month}-${day}`;
}

function showError(message) {
  showNotice(byId("tx-error"), message);
}

function showMessage(message) {
  showNotice(byId("tx-message"), message);
}

function clearNotices() {
  showError("");
  showMessage("");
  byId("budget-alert").hidden = true;
}

// ======================= Hộp cảnh báo ngân sách =======================

// Vàng khi warning, đỏ khi exceeded; ok/none thì không hiện gì.
function renderBudgetAlert(transaction, alert) {
  const box = byId("budget-alert");
  box.hidden = true;
  if (!alert || (alert.level !== "warning" && alert.level !== "exceeded")) return;

  const month = transaction.date.slice(5, 7) + "/" + transaction.date.slice(0, 4);
  const percent = formatPercent(alert.percent);
  const title = document.createElement("strong");
  const detail = document.createElement("span");
  if (alert.level === "warning") {
    title.textContent = `Danh mục ${transaction.category_name} đã dùng ${percent} ngân sách`;
  } else {
    title.textContent = `Đã vượt ngân sách ${transaction.category_name} ${percent}`;
  }
  detail.textContent =
    `Tháng ${month}: đã chi ${formatMoney(alert.spent)} / hạn mức ${formatMoney(alert.limit)}.`;

  box.className = `budget-alert ${alert.level}`;
  box.replaceChildren(title, detail);
  box.hidden = false;
}

// ======================= Danh mục trong form =======================

// Chỉ hiện danh mục cùng loại với giao dịch để khỏi chọn nhầm (backend vẫn kiểm tra lại).
function renderCategoryOptions(selectedId) {
  const options = categories
    .filter((item) => item.type === typeSelect.value)
    .map((item) => {
      const option = document.createElement("option");
      option.value = item.id;
      option.textContent = item.name;
      return option;
    });
  categorySelect.replaceChildren(...options);
  if (selectedId !== undefined) categorySelect.value = String(selectedId);
}

// ======================= Bảng danh sách =======================

function makeCell(text, className) {
  const cell = document.createElement("td");
  cell.textContent = text;
  if (className) cell.className = className;
  return cell;
}

function makeActionButton(label, className, onClick) {
  const button = document.createElement("button");
  button.type = "button";
  button.textContent = label;
  button.className = `tx-button small ${className}`;
  button.addEventListener("click", onClick);
  return button;
}

function renderRow(item) {
  const row = document.createElement("tr");
  const sign = item.type === "income" ? "+" : "−";
  const amountClass = item.type === "income" ? "positive" : "negative";

  const actions = document.createElement("td");
  const group = document.createElement("div");
  group.className = "tx-row-actions";
  group.append(
    makeActionButton("Sửa", "secondary", () => startEdit(item.id)),
    makeActionButton("Xóa", "danger", () => removeTransaction(item.id)),
  );
  actions.append(group);

  row.append(
    makeCell(formatDate(item.date)),
    makeCell(TYPE_TEXT[item.type]),
    makeCell(item.category_name),
    makeCell(item.note, "note-cell"),
    makeCell(`${sign}${formatMoney(item.amount)}`, amountClass),
    actions,
  );
  return row;
}

function renderTable() {
  byId("tx-table").hidden = transactions.length === 0;
  byId("tx-empty").hidden = transactions.length > 0;
  byId("tx-body").replaceChildren(...transactions.map(renderRow));
}

async function loadTransactions() {
  transactions = await getApi("/api/transactions");
  renderTable();
}

// ======================= Thêm / sửa / xóa =======================

function resetForm() {
  editingId = null;
  form.reset();
  dateInput.value = todayText();
  typeSelect.value = "expense";
  renderCategoryOptions();
  byId("form-title").textContent = "Thêm giao dịch";
  submitButton.textContent = "Thêm giao dịch";
  cancelButton.hidden = true;
}

function startEdit(id) {
  const item = transactions.find((entry) => entry.id === id);
  if (!item) return;
  clearNotices();
  editingId = id;
  dateInput.value = item.date;
  amountInput.value = item.amount;
  typeSelect.value = item.type;
  renderCategoryOptions(item.category_id);
  noteInput.value = item.note;
  byId("form-title").textContent = "Sửa giao dịch";
  submitButton.textContent = "Lưu thay đổi";
  cancelButton.hidden = false;
  form.scrollIntoView({ behavior: "smooth", block: "center" });
}

// Dữ liệu gửi lên; amount để backend kiểm tra (số âm, số lẻ, rỗng đều bị từ chối ở đó)
function readForm() {
  return {
    date: dateInput.value,
    amount: amountInput.value === "" ? null : Number(amountInput.value),
    type: typeSelect.value,
    category_id: categorySelect.value === "" ? null : Number(categorySelect.value),
    note: noteInput.value,
  };
}

async function handleSubmit(event) {
  event.preventDefault();
  clearNotices();
  const isEditing = editingId !== null;
  try {
    const result = await apiRequest(
      isEditing ? `/api/transactions/${editingId}` : "/api/transactions",
      { method: isEditing ? "PUT" : "POST", body: readForm() },
    );
    await loadTransactions();
    // Cảnh báo hiện ngay sau khi lưu, trước khi form bị đặt lại
    renderBudgetAlert(result.transaction, result.budget_alert);
    showMessage(isEditing ? "Đã cập nhật giao dịch." : "Đã thêm giao dịch.");
    resetForm();
  } catch (err) {
    showError(err.message);
  }
}

async function removeTransaction(id) {
  if (!confirm("Xóa giao dịch này?")) return;
  clearNotices();
  try {
    await apiRequest(`/api/transactions/${id}`, { method: "DELETE" });
    if (editingId === id) resetForm();
    await loadTransactions();
    showMessage("Đã xóa giao dịch.");
  } catch (err) {
    showError(err.message);
  }
}

// ======================= Khởi động =======================

async function init() {
  renderNavigation(byId("site-nav"));
  form.addEventListener("submit", handleSubmit);
  cancelButton.addEventListener("click", () => { clearNotices(); resetForm(); });
  typeSelect.addEventListener("change", () => renderCategoryOptions());
  try {
    categories = await getApi("/api/categories");
    resetForm();
    await loadTransactions();
  } catch (err) {
    showError(err.message);
  }
}

init();
