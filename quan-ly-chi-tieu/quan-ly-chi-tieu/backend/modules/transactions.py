# M1 triển khai Blueprint cho phần Giao dịch.
# M1 — Giao dịch: lấy danh sách, thêm, sửa, xóa + kiểm tra dữ liệu đầu vào.
# Đặc tả: AI_CONTEXT.md mục 5 (bảng dữ liệu) và mục 6 (API của M1).
# Khi thêm/sửa giao dịch, gọi check_budget() của M2 để trả về budget_alert.
import re
from datetime import datetime

from flask import Blueprint, jsonify, request

from db import get_db
from modules.budgets import check_budget

bp = Blueprint("transactions", __name__, url_prefix="/api")

TYPES = ("income", "expense")
MAX_NOTE_LENGTH = 200
# Chặn số quá lớn để không tràn kiểu INTEGER của SQLite (1.000 tỷ đồng là quá đủ)
MAX_AMOUNT = 1_000_000_000_000
DATE_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2}$")

# Cùng cột trả về cho mọi API để định dạng JSON luôn giống nhau
SELECT_TRANSACTION = (
    "SELECT t.id, t.date, t.amount, t.type, t.category_id, "
    "c.name AS category_name, t.note "
    "FROM transactions t JOIN categories c ON c.id = t.category_id"
)


# ======================= Hàm phụ trợ =======================

def error(message, status=400):
    """Trả lỗi theo quy ước chung: {"error": "..."} kèm mã HTTP."""
    return jsonify({"error": message}), status


def parse_amount(value):
    """Số tiền phải là số nguyên > 0. Sai (âm, 0, số lẻ, chữ...) thì trả None."""
    # True/False trong Python cũng là int nên phải loại riêng
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and 0 < value <= MAX_AMOUNT:
        return value
    return None


def is_valid_date(value):
    """Đúng dạng YYYY-MM-DD và là ngày có thật (loại 2026-02-30, 2026-13-01...)."""
    if not isinstance(value, str) or DATE_PATTERN.match(value) is None:
        return False
    try:
        datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        return False
    return True


def validate_category(db, category_id, transaction_type):
    """Danh mục phải tồn tại và cùng loại với giao dịch. Trả về thông báo lỗi hoặc None."""
    if not isinstance(category_id, int) or isinstance(category_id, bool):
        return "Vui lòng chọn danh mục"
    category = db.execute("SELECT type FROM categories WHERE id = ?", (category_id,)).fetchone()
    if category is None:
        return "Danh mục không tồn tại"
    if category["type"] != transaction_type:
        return "Loại giao dịch không khớp với loại của danh mục"
    return None


def validate_transaction(db, data):
    """Kiểm tra toàn bộ dữ liệu gửi lên (không tin frontend).

    Trả về (dữ liệu sạch, None) nếu hợp lệ, hoặc (None, thông báo lỗi) nếu sai.
    """
    if not isinstance(data, dict):
        return None, "Dữ liệu gửi lên không hợp lệ"

    if not is_valid_date(data.get("date")):
        return None, "Ngày phải có dạng YYYY-MM-DD và là ngày có thật"

    amount = parse_amount(data.get("amount"))
    if amount is None:
        limit_text = f"{MAX_AMOUNT:,}".replace(",", ".")
        return None, f"Số tiền phải là số nguyên lớn hơn 0 và không quá {limit_text}"

    transaction_type = data.get("type")
    if transaction_type not in TYPES:
        return None, "Loại giao dịch phải là 'income' hoặc 'expense'"

    category_id = data.get("category_id")
    message = validate_category(db, category_id, transaction_type)
    if message:
        return None, message

    note = data.get("note")
    note = "" if note is None else note
    if not isinstance(note, str) or len(note.strip()) > MAX_NOTE_LENGTH:
        return None, f"Ghi chú không được quá {MAX_NOTE_LENGTH} ký tự"

    return {
        "date": data["date"],
        "amount": amount,
        "type": transaction_type,
        "category_id": category_id,
        "note": note.strip(),
    }, None


def get_transaction(db, transaction_id):
    """Lấy 1 giao dịch kèm category_name; không có thì trả None."""
    row = db.execute(SELECT_TRANSACTION + " WHERE t.id = ?", (transaction_id,)).fetchone()
    return dict(row) if row else None


def build_budget_alert(db, transaction):
    """Tính budget_alert cho giao dịch vừa lưu.

    Khoản thu không có ngân sách nên level = 'none'. Khoản chi thì hỏi check_budget()
    của M2 theo đúng danh mục và đúng tháng của giao dịch (7 ký tự đầu của date).
    """
    if transaction["type"] != "expense":
        return {"level": "none", "spent": 0, "limit": None, "percent": None}
    return check_budget(db, transaction["category_id"], transaction["date"][:7])


def saved_response(db, transaction_id, status):
    """Phản hồi chung của POST và PUT: {transaction, budget_alert}."""
    transaction = get_transaction(db, transaction_id)
    return jsonify({
        "transaction": transaction,
        "budget_alert": build_budget_alert(db, transaction),
    }), status


# ======================= API giao dịch =======================

@bp.get("/transactions")
def list_transactions():
    """Toàn bộ giao dịch, mới nhất trước (cùng ngày thì giao dịch tạo sau đứng trước)."""
    rows = get_db().execute(SELECT_TRANSACTION + " ORDER BY t.date DESC, t.id DESC").fetchall()
    return jsonify([dict(row) for row in rows])


@bp.post("/transactions")
def add_transaction():
    db = get_db()
    clean, message = validate_transaction(db, request.get_json(silent=True))
    if message:
        return error(message)

    cursor = db.execute(
        "INSERT INTO transactions (date, amount, type, category_id, note) VALUES (?, ?, ?, ?, ?)",
        (clean["date"], clean["amount"], clean["type"], clean["category_id"], clean["note"]),
    )
    db.commit()
    return saved_response(db, cursor.lastrowid, 201)


@bp.put("/transactions/<int:transaction_id>")
def update_transaction(transaction_id):
    db = get_db()
    if get_transaction(db, transaction_id) is None:
        return error("Không tìm thấy giao dịch", 404)

    clean, message = validate_transaction(db, request.get_json(silent=True))
    if message:
        return error(message)

    db.execute(
        "UPDATE transactions SET date = ?, amount = ?, type = ?, category_id = ?, note = ? "
        "WHERE id = ?",
        (clean["date"], clean["amount"], clean["type"], clean["category_id"],
         clean["note"], transaction_id),
    )
    db.commit()
    return saved_response(db, transaction_id, 200)


@bp.delete("/transactions/<int:transaction_id>")
def delete_transaction(transaction_id):
    db = get_db()
    cursor = db.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
    db.commit()
    if cursor.rowcount == 0:
        return error("Không tìm thấy giao dịch", 404)
    return jsonify({"message": "Đã xóa giao dịch"})
