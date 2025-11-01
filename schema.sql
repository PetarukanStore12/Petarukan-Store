
-- Tambahan tabel produk & pesanan (lanjutan / opsional)
CREATE TABLE IF NOT EXISTS products (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  name TEXT,
  price INTEGER,
  stock INTEGER DEFAULT 0,
  is_active INTEGER DEFAULT 1
);

CREATE TABLE IF NOT EXISTS orders (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  tg_id INTEGER,
  product_id INTEGER,
  qty INTEGER,
  amount INTEGER,
  status TEXT, -- 'pending'|'paid'|'done'|'cancel'
  created_at TEXT
);
