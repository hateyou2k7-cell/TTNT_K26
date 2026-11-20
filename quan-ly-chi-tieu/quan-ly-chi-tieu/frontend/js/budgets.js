// M2 — Trang Ngân sách: bảng hạn mức theo tháng, thanh tiến độ đổi màu, cảnh báo.
// Màu lấy theo `level` do backend tính (check_budget), không tự tính lại ở đây,
// nhờ vậy bảng này luôn khớp với /api/alerts.

// ---- TẠM: khi M5 đẩy api.js / common.js thì đổi sang hàm dùng chung và xóa 2 hàm này ----
async function m2Request(method, path, body) {
  const options = { method: method, headers: { "Content-Type": "application/json" } };
  if (body !== undefined) {
    options.body = JSON.stringify(body);
  }
  const response = await fetch("/api" + path, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.error || "Lỗi máy chủ (" + response.status + ")");
  }
  return data;
}

function m2FormatMoney(amount) {
  if (amount === null) return "—";
  return new Intl.NumberFormat("vi-VN").format(amount) + " ₫";
}
// ---- HẾT PHẦN TẠM ----

const LEVEL_TEXT = {
  ok: "Trong hạn mức",
  warning: "Sắp vượt",
  exceeded: "Đã vượt",
  none: "Chưa đặt",
};

const monthInput = document.getElementById("month-input");
const budgetBody = document.getElementById("budget-body");
const alertBox = document.getElementById("alert-box");
const errorText = document.getElementById("error-text");

// Chống chèn mã HTML qua tên danh mục do người dùng nhập (tên còn nằm trong thuộc tính data-name nên phải thoát cả dấu ")
function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function showError(message) {
  errorText.textContent = message || "";
}

function renderRow(item) {
  // Vượt 100% thì thanh vẫn chỉ đầy 100%, màu đỏ báo đã vượt
  const width = item.percent === null ? 0 : Math.min(item.percent, 100);
  const percentText = item.percent === null ? "" : " (" + item.percent + "%)";
  const name = escapeHtml(item.category_name);
  const deleteBudgetButton = item.id === null ? ""
    : `<button type="button" data-action="delete-budget" data-id="${item.id}">Xóa hạn mức</button>`;

  return `
    <tr data-category-id="${item.category_id}" data-name="${name}">
      <td>${name}</td>
      <td class="money">${m2FormatMoney(item.spent)}</td>
      <td class="money">${m2FormatMoney(item.limit_amount)}</td>
      <td><div class="progress"><div class="progress-bar level-${item.level}" style="width: ${width}%"></div></div></td>
      <td><span class="badge level-${item.level}">${LEVEL_TEXT[item.level]}${percentText}</span></td>
      <td>
        <form class="limit-form" data-action="set-limit">
          <input type="number" min="1" step="1" required placeholder="Số tiền (₫)" value="${item.limit_amount ?? ""}">
          <button type="submit">${item.limit_amount === null ? "Đặt" : "Sửa"}</button>
        </form>
      </td>
      <td>
        ${deleteBudgetButton}
        <button type="button" data-action="delete-category">Xóa danh mục</button>
      </td>
    </tr>`;
}

function renderAlerts(alerts) {
  if (alerts.length === 0) {
    alertBox.innerHTML = "<b>Cảnh báo:</b> chưa có danh mục nào sắp hoặc đã vượt hạn mức.";
    return;
  }
  let html = "<b>Cảnh báo</b><ul>";
  for (const item of alerts) {
    html += `<li><span class="badge level-${item.level}">${item.percent}%</span>
      ${escapeHtml(item.category_name)}: đã chi ${m2FormatMoney(item.spent)} / ${m2FormatMoney(item.limit_amount)}
      — ${LEVEL_TEXT[item.level].toLowerCase()}</li>`;
  }
  alertBox.innerHTML = html + "</ul>";
}

async function loadBudgets() {
  const month = monthInput.value;
  try {
    const budgets = await m2Request("GET", "/budgets?month=" + month);
    const alerts = await m2Request("GET", "/alerts?month=" + month);
    if (budgets.length === 0) {
      budgetBody.innerHTML = '<tr><td colspan="7">Chưa có danh mục chi nào.</td></tr>';
    } else {
      budgetBody.innerHTML = budgets.map(renderRow).join("");
    }
    renderAlerts(alerts);
    showError("");
  } catch (err) {
    showError(err.message);
  }
}

// Đặt / sửa hạn mức (bắt sự kiện ở tbody vì các dòng được vẽ lại mỗi lần tải)
budgetBody.addEventListener("submit", async (event) => {
  event.preventDefault();
  const row = event.target.closest("tr");
  const limitAmount = Number(event.target.querySelector("input").value);
  if (!Number.isInteger(limitAmount) || limitAmount <= 0) {
    showError("Hạn mức phải là số nguyên lớn hơn 0");
    return;
  }
  try {
    await m2Request("PUT", "/budgets", {
      category_id: Number(row.dataset.categoryId),
      month: monthInput.value,
      limit_amount: limitAmount,
    });
    await loadBudgets();
  } catch (err) {
    showError(err.message);
  }
});

// Nút "Xóa hạn mức" và "Xóa danh mục"
budgetBody.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (button === null) return;
  const row = button.closest("tr");
  const name = row.dataset.name;
  try {
    if (button.dataset.action === "delete-budget") {
      if (!confirm(`Xóa hạn mức tháng ${monthInput.value} của "${name}"?`)) return;
      await m2Request("DELETE", "/budgets/" + button.dataset.id);
    } else if (button.dataset.action === "delete-category") {
      if (!confirm(`Xóa danh mục "${name}"?`)) return;
      await m2Request("DELETE", "/categories/" + row.dataset.categoryId);
    }
    await loadBudgets();
  } catch (err) {
    showError(err.message);
  }
});

document.getElementById("add-category-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const nameInput = document.getElementById("category-name-input");
  try {
    await m2Request("POST", "/categories", { name: nameInput.value.trim(), type: "expense" });
    nameInput.value = "";
    await loadBudgets();
  } catch (err) {
    showError(err.message);
  }
});

// Mặc định chọn tháng hiện tại
const today = new Date();
monthInput.value = today.getFullYear() + "-" + String(today.getMonth() + 1).padStart(2, "0");
monthInput.addEventListener("change", loadBudgets);
loadBudgets();
