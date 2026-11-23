# M2 — Kiểm thử module budgets (các điểm biên trong PHAN_CONG_NHIEM_VU.md).
# Chạy từ thư mục backend:  python -m unittest tests.test_budgets -v
# Không phụ thuộc db.py của M5: test tự tạo CSDL SQLite trong bộ nhớ theo AI_CONTEXT.md mục 5.
import os
import sqlite3
import sys
import types
import unittest

from flask import Flask

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

SCHEMA = """
CREATE TABLE categories (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  name  TEXT NOT NULL UNIQUE,
  type  TEXT NOT NULL CHECK (type IN ('income','expense'))
);
CREATE TABLE transactions (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  date        TEXT NOT NULL,
  amount      INTEGER NOT NULL CHECK (amount > 0),
  type        TEXT NOT NULL CHECK (type IN ('income','expense')),
  category_id INTEGER NOT NULL REFERENCES categories(id),
  note        TEXT DEFAULT '',
  created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE budgets (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id  INTEGER NOT NULL REFERENCES categories(id),
  month        TEXT NOT NULL,
  limit_amount INTEGER NOT NULL CHECK (limit_amount > 0),
  UNIQUE (category_id, month)
);
"""

# Kết nối dùng chung cho test; module "db" giả trả về kết nối này
test_conn = None
fake_db = types.ModuleType("db")
fake_db.get_db = lambda: test_conn
sys.modules.setdefault("db", fake_db)

import modules.budgets as budgets  # noqa: E402  (phải import sau khi có module db giả)

budgets.get_db = lambda: test_conn

MONTH = "2026-11"


class BudgetTestBase(unittest.TestCase):
    def setUp(self):
        global test_conn
        test_conn = sqlite3.connect(":memory:")
        test_conn.row_factory = sqlite3.Row
        test_conn.execute("PRAGMA foreign_keys = ON")
        test_conn.executescript(SCHEMA)
        self.db = test_conn

        app = Flask(__name__)
        app.register_blueprint(budgets.bp)
        self.client = app.test_client()

        self.food = self.add_category("Ăn uống", "expense")
        self.travel = self.add_category("Đi lại", "expense")
        self.salary = self.add_category("Lương/Thu nhập", "income")

    def tearDown(self):
        self.db.close()

    def add_category(self, name, category_type):
        res = self.client.post("/api/categories", json={"name": name, "type": category_type})
        self.assertEqual(res.status_code, 201)
        return res.get_json()["id"]

    def add_transaction(self, category_id, amount, day=MONTH + "-15", tx_type="expense"):
        self.db.execute(
            "INSERT INTO transactions (date, amount, type, category_id) VALUES (?, ?, ?, ?)",
            (day, amount, tx_type, category_id),
        )
        self.db.commit()

    def set_limit(self, category_id, limit_amount, month=MONTH):
        return self.client.put("/api/budgets", json={
            "category_id": category_id, "month": month, "limit_amount": limit_amount,
        })


class TestCheckBudget(BudgetTestBase):
    def test_nguong_79_80_99_100_101(self):
        self.set_limit(self.food, 100)
        cases = [(79, "ok"), (80, "warning"), (99, "warning"), (100, "exceeded"), (101, "exceeded")]
        total = 0
        for spent, expected in cases:
            self.add_transaction(self.food, spent - total)
            total = spent
            with self.subTest(spent=spent):
                result = budgets.check_budget(self.db, self.food, MONTH)
                self.assertEqual(result["level"], expected)
                self.assertEqual(result["spent"], spent)
                self.assertEqual(result["limit"], 100)
                self.assertEqual(result["percent"], float(spent))

    def test_79_99_phan_tram_khong_bi_lam_tron_thanh_80(self):
        self.set_limit(self.food, 1_000_000)
        self.add_transaction(self.food, 799_999)
        result = budgets.check_budget(self.db, self.food, MONTH)
        self.assertEqual(result["level"], "ok")
        self.assertEqual(result["percent"], 79.9)

    def test_chua_dat_han_muc_la_none(self):
        self.add_transaction(self.food, 50_000)
        result = budgets.check_budget(self.db, self.food, MONTH)
        self.assertEqual(result, {"level": "none", "spent": 50_000, "limit": None, "percent": None})

    def test_han_muc_thang_khac_khong_ap_dung(self):
        self.set_limit(self.food, 100, month="2026-10")
        self.assertEqual(budgets.check_budget(self.db, self.food, MONTH)["level"], "none")

    def test_chi_tinh_khoan_chi_dung_thang_dung_danh_muc(self):
        self.set_limit(self.food, 1000)
        self.add_transaction(self.food, 100)                         # tính
        self.add_transaction(self.food, 200, day=MONTH + "-01")      # tính (đầu tháng)
        self.add_transaction(self.food, 300, day=MONTH + "-30")      # tính (cuối tháng)
        self.add_transaction(self.food, 5000, day="2026-10-31")      # khác tháng
        self.add_transaction(self.food, 5000, day="2026-12-01")      # khác tháng
        self.add_transaction(self.food, 5000, tx_type="income")      # không phải khoản chi
        self.add_transaction(self.travel, 5000)                      # khác danh mục
        self.assertEqual(budgets.check_budget(self.db, self.food, MONTH)["spent"], 600)

    def test_danh_muc_thu_la_none(self):
        self.add_transaction(self.salary, 10_000_000, tx_type="income")
        self.assertEqual(budgets.check_budget(self.db, self.salary, MONTH)["level"], "none")


class TestBudgetApi(BudgetTestBase):
    def test_han_muc_khong_hop_le_bi_tu_choi(self):
        for bad in (0, -1, "0", "abc", 1.5, None, True, ""):
            with self.subTest(limit_amount=bad):
                self.assertEqual(self.set_limit(self.food, bad).status_code, 400)
        count = self.db.execute("SELECT COUNT(*) FROM budgets").fetchone()[0]
        self.assertEqual(count, 0)

    def test_thang_sai_dinh_dang(self):
        for bad in ("2026-13", "2026-1", "11-2026", ""):
            with self.subTest(month=bad):
                self.assertEqual(self.set_limit(self.food, 100, month=bad).status_code, 400)
        self.assertEqual(self.client.get("/api/budgets?month=2026-00").status_code, 400)

    def test_upsert_sua_han_muc_khong_tao_dong_moi(self):
        self.add_transaction(self.food, 90)
        self.assertEqual(self.set_limit(self.food, 100).get_json()["level"], "warning")
        self.assertEqual(self.set_limit(self.food, 200).get_json()["level"], "ok")
        count = self.db.execute("SELECT COUNT(*) FROM budgets").fetchone()[0]
        self.assertEqual(count, 1)

    def test_khong_dat_han_muc_cho_danh_muc_thu(self):
        self.assertEqual(self.set_limit(self.salary, 100).status_code, 400)
        self.assertEqual(self.set_limit(999, 100).status_code, 404)

    def test_bang_ngan_sach_dung_dinh_dang(self):
        self.set_limit(self.food, 2_000_000)
        self.add_transaction(self.food, 1_700_000)
        items = self.client.get("/api/budgets?month=" + MONTH).get_json()
        self.assertEqual([i["category_id"] for i in items], [self.food, self.travel])
        food = items[0]
        self.assertEqual(set(food), {"id", "category_id", "category_name", "limit_amount",
                                     "spent", "percent", "level"})
        self.assertEqual((food["limit_amount"], food["spent"], food["percent"], food["level"]),
                         (2_000_000, 1_700_000, 85.0, "warning"))
        self.assertEqual((items[1]["id"], items[1]["limit_amount"], items[1]["level"]),
                         (None, None, "none"))

    def test_xoa_han_muc(self):
        budget_id = self.set_limit(self.food, 100).get_json()["id"]
        self.assertEqual(self.client.delete(f"/api/budgets/{budget_id}").status_code, 200)
        self.assertEqual(budgets.check_budget(self.db, self.food, MONTH)["level"], "none")
        self.assertEqual(self.client.delete(f"/api/budgets/{budget_id}").status_code, 404)

    def test_alerts_khop_bang_ngan_sach_va_xep_giam_dan(self):
        fun = self.add_category("Giải trí", "expense")
        self.set_limit(self.food, 2_000_000)
        self.add_transaction(self.food, 1_700_000)   # 85%  -> warning
        self.set_limit(fun, 500_000)
        self.add_transaction(fun, 650_000)           # 130% -> exceeded
        self.set_limit(self.travel, 1_000_000)
        self.add_transaction(self.travel, 100_000)   # 10%  -> ok

        table = self.client.get("/api/budgets?month=" + MONTH).get_json()
        alerts = self.client.get("/api/alerts?month=" + MONTH).get_json()
        expected = [i for i in table if i["level"] in ("warning", "exceeded")]
        self.assertEqual(sorted(a["category_id"] for a in alerts),
                         sorted(i["category_id"] for i in expected))
        self.assertEqual([a["category_id"] for a in alerts], [fun, self.food])
        self.assertEqual([a["percent"] for a in alerts], [130.0, 85.0])


class TestCategoryApi(BudgetTestBase):
    def test_loc_theo_loai(self):
        items = self.client.get("/api/categories?type=expense").get_json()
        self.assertEqual({i["id"] for i in items}, {self.food, self.travel})
        self.assertEqual(self.client.get("/api/categories?type=abc").status_code, 400)

    def test_ten_trung_hoac_rong(self):
        self.assertEqual(self.client.post("/api/categories",
                                          json={"name": "Ăn uống", "type": "expense"}).status_code, 409)
        self.assertEqual(self.client.post("/api/categories",
                                          json={"name": "  ", "type": "expense"}).status_code, 400)
        self.assertEqual(self.client.post("/api/categories",
                                          json={"name": "X", "type": "abc"}).status_code, 400)

    def test_khong_xoa_danh_muc_da_co_giao_dich(self):
        self.add_transaction(self.food, 10)
        self.assertEqual(self.client.delete(f"/api/categories/{self.food}").status_code, 409)

    def test_xoa_danh_muc_xoa_luon_han_muc(self):
        self.set_limit(self.travel, 100)
        self.assertEqual(self.client.delete(f"/api/categories/{self.travel}").status_code, 200)
        count = self.db.execute("SELECT COUNT(*) FROM budgets").fetchone()[0]
        self.assertEqual(count, 0)
        self.assertEqual(self.client.delete(f"/api/categories/{self.travel}").status_code, 404)


if __name__ == "__main__":
    unittest.main()
