# M2 — Danh mục, ngân sách (hạn mức) và cảnh báo.
# Đặc tả: AI_CONTEXT.md mục 5 (bảng dữ liệu) và mục 6 (API của M2).
import re
import sqlite3
from datetime import date

from flask import Blueprint, jsonify, request

from db import get_db

bp = Blueprint("budgets", __name__, url_prefix="/api")

# Ngưỡng cảnh báo (đơn vị: %)
WARNING_PERCENT = 80
EXCEEDED_PERCENT = 100

# Tháng hợp lệ: 'YYYY-MM' với MM từ 01 đến 12
MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


# ======================= Hàm phụ trợ =======================

def error(message, status):
    """Trả lỗi theo quy ước chung: {"error": "..."} kèm mã HTTP."""
    return jsonify({"error": message}), status


def is_valid_month(month):
    return isinstance(month, str) and MONTH_PATTERN.match(month) is not None


def get_month_param():
    """Lấy ?month=YYYY-MM; không truyền thì dùng tháng hiện tại. Sai định dạng trả None."""
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    if not is_valid_month(month):
        return None
    return month


def parse_limit_amount(value):
    """Hạn mức phải là số nguyên > 0. Không hợp lệ (0, âm, chữ, số lẻ...) thì trả None."""
    # True/False trong Python cũng là int nên phải loại riêng
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and value > 0:
        return value
    return None


def get_level(spent, limit):
    """Xếp mức cảnh báo.

    So sánh bằng số nguyên (spent * 100 với limit * ngưỡng) thay vì so percent,
    để 79,99% không bị làm tròn thành 80% và báo nhầm "warning".
    """
    if spent * 100 >= limit * EXCEEDED_PERCENT:
        return "exceeded"
    if spent * 100 >= limit * WARNING_PERCENT:
        return "warning"
    return "ok"


def get_percent(spent, limit):
    """Phần trăm đã dùng, làm tròn XUỐNG 1 chữ số thập phân (99,99% hiện 99.9 chứ không phải 100.0)."""
    return (spent * 1000 // limit) / 10


# ======================= Hàm dùng chung (M1 gọi) =======================

def get_spent(db, category_id, month):
    """Tổng các khoản CHI của một danh mục trong đúng tháng."""
    rows = db.execute(
        "SELECT amount FROM transactions "
        "WHERE category_id = ? AND type = 'expense' AND substr(date, 1, 7) = ?",
        (category_id, month),
    ).fetchall()
    spent = 0
    for row in rows:
        spent += row["amount"]
    return spent


def check_budget(db, category_id, month):
    """Kiểm tra ngân sách của một danh mục trong tháng 'YYYY-MM'.

    Trả về {level, spent, limit, percent}:
      - level: 'none' (chưa đặt hạn mức / khoản thu), 'ok' (< 80%),
               'warning' (80% đến < 100%), 'exceeded' (>= 100%)
      - limit, percent là None khi chưa đặt hạn mức.
    """
    spent = get_spent(db, category_id, month)
    budget = db.execute(
        "SELECT limit_amount FROM budgets WHERE category_id = ? AND month = ?",
        (category_id, month),
    ).fetchone()

    if budget is None:
        return {"level": "none", "spent": spent, "limit": None, "percent": None}

    limit = budget["limit_amount"]
    return {
        "level": get_level(spent, limit),
        "spent": spent,
        "limit": limit,
        "percent": get_percent(spent, limit),
    }


def list_budgets(db, month):
    """Mỗi danh mục chi kèm tình trạng ngân sách của tháng (kể cả danh mục chưa đặt)."""
    categories = db.execute(
        "SELECT c.id AS category_id, c.name AS category_name, b.id AS budget_id "
        "FROM categories c "
        "LEFT JOIN budgets b ON b.category_id = c.id AND b.month = ? "
        "WHERE c.type = 'expense' ORDER BY c.id",
        (month,),
    ).fetchall()

    result = []
    for cat in categories:
        status = check_budget(db, cat["category_id"], month)
        result.append({
            "id": cat["budget_id"],
            "category_id": cat["category_id"],
            "category_name": cat["category_name"],
            "limit_amount": status["limit"],
            "spent": status["spent"],
            "percent": status["percent"],
            "level": status["level"],
        })
    return result


# ======================= API danh mục =======================

@bp.get("/categories")
def get_categories():
    category_type = request.args.get("type")
    db = get_db()
    if category_type is None:
        rows = db.execute("SELECT id, name, type FROM categories ORDER BY id").fetchall()
    elif category_type in ("income", "expense"):
        rows = db.execute(
            "SELECT id, name, type FROM categories WHERE type = ? ORDER BY id",
            (category_type,),
        ).fetchall()
    else:
        return error("Loại danh mục phải là 'income' hoặc 'expense'", 400)
    return jsonify([dict(row) for row in rows])


@bp.post("/categories")
def add_category():
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    category_type = data.get("type")

    if not isinstance(name, str) or name.strip() == "":
        return error("Tên danh mục không được để trống", 400)
    if category_type not in ("income", "expense"):
        return error("Loại danh mục phải là 'income' hoặc 'expense'", 400)

    name = name.strip()
    db = get_db()
    try:
        cursor = db.execute(
            "INSERT INTO categories (name, type) VALUES (?, ?)", (name, category_type)
        )
        db.commit()
    except sqlite3.IntegrityError:
        # Cột name là UNIQUE
        return error(f"Danh mục '{name}' đã tồn tại", 409)
    return jsonify({"id": cursor.lastrowid, "name": name, "type": category_type}), 201


@bp.delete("/categories/<int:category_id>")
def delete_category(category_id):
    db = get_db()
    category = db.execute("SELECT id FROM categories WHERE id = ?", (category_id,)).fetchone()
    if category is None:
        return error("Không tìm thấy danh mục", 404)

    count = db.execute(
        "SELECT COUNT(*) AS n FROM transactions WHERE category_id = ?", (category_id,)
    ).fetchone()["n"]
    if count > 0:
        return error(f"Không thể xóa: danh mục đang có {count} giao dịch", 409)

    # Xóa hạn mức của danh mục trước, nếu không sẽ vướng khóa ngoại
    db.execute("DELETE FROM budgets WHERE category_id = ?", (category_id,))
    db.execute("DELETE FROM categories WHERE id = ?", (category_id,))
    db.commit()
    return jsonify({"message": "Đã xóa danh mục"})


# ======================= API ngân sách =======================

@bp.get("/budgets")
def get_budgets():
    month = get_month_param()
    if month is None:
        return error("Tháng phải có dạng YYYY-MM", 400)
    return jsonify(list_budgets(get_db(), month))


@bp.put("/budgets")
def set_budget():
    """Đặt hoặc sửa hạn mức (upsert): chưa có thì thêm, có rồi thì cập nhật."""
    data = request.get_json(silent=True) or {}
    category_id = data.get("category_id")
    month = data.get("month")
    limit_amount = parse_limit_amount(data.get("limit_amount"))

    if not isinstance(category_id, int) or isinstance(category_id, bool):
        return error("Thiếu hoặc sai category_id", 400)
    if not is_valid_month(month):
        return error("Tháng phải có dạng YYYY-MM", 400)
    if limit_amount is None:
        return error("Hạn mức phải là số nguyên lớn hơn 0", 400)

    db = get_db()
    category = db.execute("SELECT type FROM categories WHERE id = ?", (category_id,)).fetchone()
    if category is None:
        return error("Không tìm thấy danh mục", 404)
    if category["type"] != "expense":
        return error("Chỉ đặt hạn mức cho danh mục chi", 400)

    db.execute(
        "INSERT INTO budgets (category_id, month, limit_amount) VALUES (?, ?, ?) "
        "ON CONFLICT (category_id, month) DO UPDATE SET limit_amount = excluded.limit_amount",
        (category_id, month, limit_amount),
    )
    db.commit()
    for item in list_budgets(db, month):
        if item["category_id"] == category_id:
            return jsonify(item)


@bp.delete("/budgets/<int:budget_id>")
def delete_budget(budget_id):
    db = get_db()
    cursor = db.execute("DELETE FROM budgets WHERE id = ?", (budget_id,))
    db.commit()
    if cursor.rowcount == 0:
        return error("Không tìm thấy hạn mức", 404)
    return jsonify({"message": "Đã xóa hạn mức"})


# ======================= API cảnh báo =======================

@bp.get("/alerts")
def get_alerts():
    """Các danh mục đang 'warning' hoặc 'exceeded', % cao nhất đứng đầu.

    Dùng lại list_budgets() nên luôn khớp với bảng ở trang Ngân sách.
    """
    month = get_month_param()
    if month is None:
        return error("Tháng phải có dạng YYYY-MM", 400)

    alerts = []
    for item in list_budgets(get_db(), month):
        if item["level"] in ("warning", "exceeded"):
            alerts.append(item)
    alerts.sort(key=lambda item: item["percent"], reverse=True)
    return jsonify(alerts)
