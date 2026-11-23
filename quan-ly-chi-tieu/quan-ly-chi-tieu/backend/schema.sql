CREATE TABLE IF NOT EXISTS categories (
  id    INTEGER PRIMARY KEY AUTOINCREMENT,
  name  TEXT NOT NULL UNIQUE,
  type  TEXT NOT NULL CHECK (type IN ('income','expense'))
);

CREATE TABLE IF NOT EXISTS transactions (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  date        TEXT NOT NULL,              -- 'YYYY-MM-DD'
  amount      INTEGER NOT NULL CHECK (amount > 0),   -- đồng VND, số nguyên
  type        TEXT NOT NULL CHECK (type IN ('income','expense')),
  category_id INTEGER NOT NULL REFERENCES categories(id),
  note        TEXT DEFAULT '',            -- tối đa 200 ký tự
  created_at  TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS budgets (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  category_id  INTEGER NOT NULL REFERENCES categories(id),
  month        TEXT NOT NULL,             -- 'YYYY-MM'
  limit_amount INTEGER NOT NULL CHECK (limit_amount > 0),
  UNIQUE (category_id, month)
);
-- M5 khai báo bảng theo mục 5 của AI_CONTEXT.md.
