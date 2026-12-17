-- Jura som kode (15-12-2026): personlige varer, kundedesign og prishistorik til førpris-reglen.
ALTER TABLE products ADD COLUMN personal INTEGER NOT NULL DEFAULT 0 CHECK (personal IN (0,1));
ALTER TABLE products ADD COLUMN motif_prompt TEXT;

-- Kundens eget billede/tekst/logo pr. ordre. Selve billedet gemmes aldrig her (kun en reference).
CREATE TABLE customer_designs (
  order_id TEXT PRIMARY KEY REFERENCES orders(id),
  status TEXT NOT NULL CHECK (status IN ('approved','held','rejected')),
  reasons TEXT NOT NULL DEFAULT '',
  file_ref TEXT NOT NULL,
  checked_by TEXT NOT NULL,
  released_by TEXT,
  created_at INTEGER NOT NULL
);

-- Alle publicerede priser, så en førpris kun kan være den laveste pris de seneste 30 dage.
CREATE TABLE price_history (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  product_id TEXT NOT NULL REFERENCES products(id),
  channel TEXT NOT NULL,
  price_ore INTEGER NOT NULL CHECK (price_ore > 0),
  created_at INTEGER NOT NULL
);
