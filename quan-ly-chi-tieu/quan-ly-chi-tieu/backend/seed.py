from contextlib import closing

from db import connect_db, init_db


EXPENSE_CATEGORIES = (
    "Ăn uống", "Đi lại", "Học tập", "Nhà ở",
    "Giải trí", "Mua sắm", "Sức khỏe", "Khác",
)
INCOME_CATEGORIES = ("Lương/Thu nhập", "Tiền gia đình", "Thu nhập khác")

# Các khoản chi tháng 11 được chọn để có cả cảnh báo vàng và đỏ.
NOVEMBER = (
    (1, "Lương/Thu nhập", 8_000_000, "Lương tháng 11"),
    (2, "Nhà ở", 1_800_000, "Tiền phòng"),
    (4, "Ăn uống", 450_000, "Đi chợ đầu tháng"),
    (5, "Đi lại", 180_000, "Đổ xăng"),
    (7, "Giải trí", 300_000, "Xem phim cuối tuần"),
    (8, "Học tập", 260_000, "Sách và tài liệu"),
    (10, "Ăn uống", 520_000, "Chi phí ăn trưa"),
    (11, "Mua sắm", 310_000, "Đồ dùng cá nhân"),
    (12, "Tiền gia đình", 1_200_000, "Tiền sinh hoạt"),
    (13, "Sức khỏe", 190_000, "Mua thuốc"),
    (15, "Giải trí", 350_000, "Vé hòa nhạc"),
    (17, "Đi lại", 120_000, "Vé xe"),
    (18, "Ăn uống", 330_000, "Đi siêu thị"),
    (19, "Ăn uống", 400_000, "Thực phẩm trong tuần"),
)


def sample_transactions(categories):
    for month, adjustment, rows in (
        (9, 20_000, NOVEMBER[:-1]),
        (10, 10_000, NOVEMBER[:-1]),
        (11, 0, NOVEMBER),
    ):
        for day, name, amount, note in rows:
            category_id, category_type = categories[name]
            if name == "Lương/Thu nhập":
                note = f"Lương tháng {month}"
            yield f"2026-{month:02d}-{day:02d}", amount - adjustment, category_type, category_id, note


def seed():
    with closing(connect_db()) as db:
        init_db(db)
        with db:
            # Khóa ghi trước lúc kiểm tra để chạy lại hoặc chạy đồng thời vẫn an toàn.
            db.execute("BEGIN IMMEDIATE")
            db.executemany("INSERT OR IGNORE INTO categories (name, type) VALUES (?, ?)",
                           [(name, "expense") for name in EXPENSE_CATEGORIES]
                           + [(name, "income") for name in INCOME_CATEGORIES])
            if db.execute("SELECT 1 FROM transactions LIMIT 1").fetchone():
                return False
            categories = {row["name"]: (row["id"], row["type"]) for row in
                          db.execute("SELECT id, name, type FROM categories")}
            if any(categories[name][1] != "expense" for name in EXPENSE_CATEGORIES) or any(
                categories[name][1] != "income" for name in INCOME_CATEGORIES
            ):
                raise ValueError("Loại của danh mục hiện có không khớp dữ liệu mẫu")
            db.executemany(
                "INSERT INTO transactions (date, amount, type, category_id, note) VALUES (?, ?, ?, ?, ?)",
                sample_transactions(categories),
            )
            limits = {"Ăn uống": 2_000_000, "Giải trí": 500_000, "Đi lại": 600_000, "Nhà ở": 2_500_000}
            db.executemany(
                "INSERT OR IGNORE INTO budgets (category_id, month, limit_amount) VALUES (?, ?, ?)",
                [(categories[name][0], "2026-11", limit) for name, limit in limits.items()],
            )
    return True


if __name__ == "__main__":
    if seed():
        print("Đã tạo 40 giao dịch mẫu cho tháng 09–11/2026.")
    else:
        print("Đã có giao dịch. Bỏ qua chèn dữ liệu mẫu.")
