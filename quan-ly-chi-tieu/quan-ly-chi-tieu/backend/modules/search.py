# M4 triển khai Blueprint cho phần Tìm kiếm.
"""Module M4 - Tìm kiếm / lọc / sắp xếp giao dịch (GET /api/search)."""
import unicodedata
from datetime import datetime
from functools import partial

from flask import Blueprint, jsonify, request

from db import get_db

search_bp = Blueprint("search", __name__)

# True: tìm không phân biệt dấu ("com" khớp "Cơm"). Nhóm thống nhất xong thì đổi ở đây.
IGNORE_ACCENTS = True

SQL_ALL_TRANSACTIONS = """
    SELECT t.id, t.date, t.amount, t.type, t.category_id,
           c.name AS category_name, t.note
    FROM transactions t
    JOIN categories c ON c.id = t.category_id
    ORDER BY t.date ASC, t.id ASC
"""


class ParamError(Exception):
    """Tham số truy vấn sai -> trả về HTTP 400."""


# ---------- 1. Đọc và kiểm tra tham số ----------

def get_arg(args, name):
    """Lấy tham số, bỏ khoảng trắng; ô để trống coi như không truyền."""
    value = args.get(name)
    if value is None:
        return None
    return value.strip() or None


def parse_optional_int(args, name):
    value = get_arg(args, name)
    if value is None:
        return None
    try:
        number = int(value)
    except ValueError:
        raise ParamError(f"Tham số {name} phải là số nguyên")
    if number < 0:
        raise ParamError(f"Tham số {name} không được âm")
    return number


def parse_optional_date(args, name):
    value = get_arg(args, name)
    if value is None:
        return None
    ok = len(value) == 10  # strptime chấp nhận "2026-1-5" nên phải kiểm tra thêm độ dài
    if ok:
        try:
            datetime.strptime(value, "%Y-%m-%d")
        except ValueError:
            ok = False
    if not ok:
        raise ParamError(f"Tham số {name} phải đúng dạng YYYY-MM-DD và là ngày có thật")
    return value


def parse_choice(args, name, allowed, default):
    value = get_arg(args, name) or default
    if value not in allowed:
        raise ParamError(f"Tham số {name} chỉ nhận: {', '.join(allowed)}")
    return value


def check_ranges(params):
    """Khoảng ngày / khoảng tiền phải hợp lý (from <= to, min <= max)."""
    if params["from"] and params["to"] and params["from"] > params["to"]:
        raise ParamError("Ngày bắt đầu (from) không được sau ngày kết thúc (to)")
    low, high = params["min"], params["max"]
    if low is not None and high is not None and low > high:
        raise ParamError("Số tiền tối thiểu (min) không được lớn hơn tối đa (max)")


def parse_params(args):
    params = {
        "q": get_arg(args, "q"),
        "type": get_arg(args, "type"),
        "category_id": parse_optional_int(args, "category_id"),
        "from": parse_optional_date(args, "from"),
        "to": parse_optional_date(args, "to"),
        "min": parse_optional_int(args, "min"),
        "max": parse_optional_int(args, "max"),
        "sort_by": parse_choice(args, "sort_by", ("date", "amount"), "date"),
        "order": parse_choice(args, "order", ("asc", "desc"), "desc"),
    }
    if params["type"] not in (None, "income", "expense"):
        raise ParamError("Tham số type chỉ nhận: income, expense")
    check_ranges(params)
    return params


# ---------- 2. Lấy dữ liệu ----------

def fetch_all_transactions(db):
    """Lấy toàn bộ giao dịch, đã xếp ngày tăng dần (điều kiện để tìm nhị phân)."""
    cursor = db.execute(SQL_ALL_TRANSACTIONS)
    columns = [col[0] for col in cursor.description]
    rows = [dict(zip(columns, row)) for row in cursor.fetchall()]
    for row in rows:
        row["note"] = row["note"] or ""
    return rows


# ---------- 3. Tìm nhị phân theo khoảng ngày: O(log n) ----------

def lower_bound(rows, target):
    """Vị trí đầu tiên có date >= target."""
    low, high = 0, len(rows)
    while low < high:
        mid = (low + high) // 2
        if rows[mid]["date"] < target:
            low = mid + 1
        else:
            high = mid
    return low


def upper_bound(rows, target):
    """Vị trí đầu tiên có date > target."""
    low, high = 0, len(rows)
    while low < high:
        mid = (low + high) // 2
        if rows[mid]["date"] <= target:
            low = mid + 1
        else:
            high = mid
    return low


def filter_by_date_range(rows, date_from, date_to):
    """Cắt đoạn [from, to]; dùng được vì chuỗi YYYY-MM-DD so sánh đúng thứ tự thời gian."""
    start = lower_bound(rows, date_from) if date_from else 0
    end = upper_bound(rows, date_to) if date_to else len(rows)
    return rows[start:end]


# ---------- 4. Lọc tuyến tính: O(n) ----------

def normalize_text(text):
    """Về chữ thường (và bỏ dấu nếu IGNORE_ACCENTS) để so khớp từ khóa."""
    text = text.lower()
    if not IGNORE_ACCENTS:
        return unicodedata.normalize("NFC", text)
    text = unicodedata.normalize("NFD", text)
    text = "".join(ch for ch in text if unicodedata.category(ch) != "Mn")
    return text.replace("đ", "d")  # "đ" không tách được dấu nên xử lý riêng


def matches(row, params, keyword):
    """Một giao dịch có thỏa tất cả bộ lọc đang bật không."""
    if params["type"] and row["type"] != params["type"]:
        return False
    if params["category_id"] is not None and row["category_id"] != params["category_id"]:
        return False
    if params["min"] is not None and row["amount"] < params["min"]:
        return False
    if params["max"] is not None and row["amount"] > params["max"]:
        return False
    if keyword and keyword not in normalize_text(row["note"]):
        return False
    return True


def filter_rows(rows, params):
    keyword = normalize_text(params["q"]) if params["q"] else None
    return [row for row in rows if matches(row, params, keyword)]


# ---------- 5. Merge sort tự cài: O(n log n) ----------

def sort_key(row, sort_by):
    """Thêm date/id vào khóa để các dòng bằng nhau luôn có thứ tự cố định."""
    if sort_by == "amount":
        return (row["amount"], row["date"], row["id"])
    return (row["date"], row["id"])


def merge(left, right, key, descending):
    """Trộn hai danh sách đã xếp thành một danh sách đã xếp."""
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if descending:
            take_left = key(left[i]) >= key(right[j])
        else:
            take_left = key(left[i]) <= key(right[j])
        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def merge_sort(rows, key, descending):
    """Chia đôi, xếp từng nửa, rồi trộn lại."""
    if len(rows) <= 1:
        return rows
    mid = len(rows) // 2
    left = merge_sort(rows[:mid], key, descending)
    right = merge_sort(rows[mid:], key, descending)
    return merge(left, right, key, descending)


# ---------- 6. API ----------

@search_bp.route("/api/search", methods=["GET"])
def search():
    try:
        params = parse_params(request.args)
    except ParamError as error:
        return jsonify({"error": str(error)}), 400

    rows = fetch_all_transactions(get_db())
    rows = filter_by_date_range(rows, params["from"], params["to"])
    rows = filter_rows(rows, params)
    key = partial(sort_key, sort_by=params["sort_by"])
    rows = merge_sort(rows, key, params["order"] == "desc")
    return jsonify(rows)
