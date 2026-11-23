# M3 — Thống kê thu chi.
# Đặc tả: AI_CONTEXT.md mục 6 (API của M3) và mục 7 (thuật toán: hash map + min-heap).
import re
from datetime import date

from flask import Blueprint, jsonify, request

from db import get_db

bp = Blueprint("stats", __name__, url_prefix="/api/stats")

MONTH_PATTERN = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")
YEAR_PATTERN = re.compile(r"^\d{4}$")
MAX_TOP_N = 100


# ======================= Hàm phụ trợ =======================

def error(message, status):
    """Trả lỗi theo quy ước chung: {"error": "..."} kèm mã HTTP."""
    return jsonify({"error": message}), status


def get_month_param():
    """Lấy ?month=YYYY-MM; không truyền thì dùng tháng hiện tại. Sai định dạng trả None."""
    month = request.args.get("month") or date.today().strftime("%Y-%m")
    if MONTH_PATTERN.match(month) is None:
        return None
    return month


def get_year_param():
    """Lấy ?year=YYYY; không truyền thì dùng năm hiện tại. Sai định dạng trả None."""
    year = request.args.get("year") or str(date.today().year)
    if YEAR_PATTERN.match(year) is None:
        return None
    return year


def get_transactions(db, prefix):
    """Giao dịch có ngày bắt đầu bằng prefix ('YYYY-MM' cho 1 tháng, 'YYYY' cho 1 năm)."""
    rows = db.execute(
        "SELECT t.id, t.date, t.amount, t.type, t.category_id, "
        "       c.name AS category_name, t.note "
        "FROM transactions t JOIN categories c ON c.id = t.category_id "
        "WHERE substr(t.date, 1, ?) = ?",
        (len(prefix), prefix),
    ).fetchall()
    return [dict(row) for row in rows]


# ======================= Thuật toán 1: gom nhóm bằng hash map =======================

def group_expense_by_category(transactions):
    """Cộng tổng chi theo danh mục bằng dict (hash map): O(n), mỗi lần tra/ghi dict O(1)."""
    groups = {}
    for t in transactions:
        if t["type"] != "expense":
            continue
        key = t["category_id"]
        if key not in groups:
            groups[key] = {"category_id": key, "category_name": t["category_name"], "total": 0}
        groups[key]["total"] += t["amount"]
    return list(groups.values())


# ======================= Thuật toán 2: top-N bằng min-heap kích thước k =======================
# Heap lưu trong list: phần tử i có con ở 2i+1 và 2i+2, cha ở (i-1)//2.
# Gốc heap[0] luôn là khoản NHỎ NHẤT trong k khoản đang giữ.

def heap_key(t):
    # Bằng tiền thì so thêm id để kết quả luôn cố định
    return (t["amount"], t["id"])


def sift_up(heap, i):
    """Đẩy phần tử ở vị trí i lên trên khi nó nhỏ hơn cha."""
    while i > 0:
        parent = (i - 1) // 2
        if heap_key(heap[i]) >= heap_key(heap[parent]):
            break
        heap[i], heap[parent] = heap[parent], heap[i]
        i = parent


def sift_down(heap, i):
    """Đẩy phần tử ở vị trí i xuống dưới khi nó lớn hơn con nhỏ nhất."""
    size = len(heap)
    while True:
        smallest = i
        left, right = 2 * i + 1, 2 * i + 2
        if left < size and heap_key(heap[left]) < heap_key(heap[smallest]):
            smallest = left
        if right < size and heap_key(heap[right]) < heap_key(heap[smallest]):
            smallest = right
        if smallest == i:
            return
        heap[i], heap[smallest] = heap[smallest], heap[i]
        i = smallest


def heap_pop(heap):
    """Lấy phần tử nhỏ nhất (gốc) ra khỏi heap."""
    smallest = heap[0]
    last = heap.pop()
    if heap:
        heap[0] = last
        sift_down(heap, 0)
    return smallest


def top_n(items, n):
    """n phần tử lớn nhất, xếp giảm dần. O(m log n) với m = số phần tử, bộ nhớ O(n)."""
    heap = []
    for item in items:
        if len(heap) < n:
            heap.append(item)
            sift_up(heap, len(heap) - 1)
        elif heap_key(item) > heap_key(heap[0]):
            # Khoản mới lớn hơn khoản nhỏ nhất đang giữ -> thay vào gốc
            heap[0] = item
            sift_down(heap, 0)

    # Lấy dần phần tử nhỏ nhất ra được thứ tự tăng dần, đảo lại thành giảm dần
    result = []
    while heap:
        result.append(heap_pop(heap))
    result.reverse()
    return result


# ======================= API =======================

@bp.get("/summary")
def get_summary():
    month = get_month_param()
    if month is None:
        return error("Tháng phải có dạng YYYY-MM", 400)

    transactions = get_transactions(get_db(), month)
    total_income = 0
    total_expense = 0
    for t in transactions:
        if t["type"] == "income":
            total_income += t["amount"]
        else:
            total_expense += t["amount"]
    return jsonify({
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income - total_expense,
        "transaction_count": len(transactions),
    })


@bp.get("/by-category")
def get_by_category():
    month = get_month_param()
    if month is None:
        return error("Tháng phải có dạng YYYY-MM", 400)

    groups = group_expense_by_category(get_transactions(get_db(), month))
    total_expense = 0
    for g in groups:
        total_expense += g["total"]
    for g in groups:
        g["percent"] = round(g["total"] * 100 / total_expense, 1)

    # Nhiều tiền đứng trước; bằng tiền thì theo id danh mục
    groups.sort(key=lambda g: (-g["total"], g["category_id"]))
    return jsonify(groups)


@bp.get("/by-month")
def get_by_month():
    year = get_year_param()
    if year is None:
        return error("Năm phải có dạng YYYY", 400)

    # Tạo sẵn đủ 12 tháng = 0 để tháng không có giao dịch vẫn có mặt
    months = {}
    for m in range(1, 13):
        key = f"{year}-{m:02d}"
        months[key] = {"month": key, "income": 0, "expense": 0}

    for t in get_transactions(get_db(), year):
        months[t["date"][:7]][t["type"]] += t["amount"]
    return jsonify(list(months.values()))


@bp.get("/top-expenses")
def get_top_expenses():
    month = get_month_param()
    if month is None:
        return error("Tháng phải có dạng YYYY-MM", 400)

    n_text = request.args.get("n", "5")
    if not n_text.isdigit() or not 1 <= int(n_text) <= MAX_TOP_N:
        return error(f"n phải là số nguyên từ 1 đến {MAX_TOP_N}", 400)

    expenses = []
    for t in get_transactions(get_db(), month):
        if t["type"] == "expense":
            expenses.append(t)
    return jsonify(top_n(expenses, int(n_text)))
