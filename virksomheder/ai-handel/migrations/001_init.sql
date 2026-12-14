-- Money Maker: grundskema (fase 3). Alle beløb i øre (heltal). Alle tider i UTC epoch sekunder.
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_version (version INTEGER PRIMARY KEY, applied_at INTEGER NOT NULL);

-- Principaler: agenter (scoped credentials) og ejer. Rolle hentes ALTID herfra, aldrig fra en forespørgsel.
CREATE TABLE principals (
  id TEXT PRIMARY KEY,
  kind TEXT NOT NULL CHECK (kind IN ('agent','owner','system')),
  role TEXT NOT NULL,
  token_hash TEXT UNIQUE,           -- sha256 af agentens scoped token; ejer logger ind med passkey
  active INTEGER NOT NULL DEFAULT 1
);

-- Ejerens passkeys (WebAuthn). Ingen biometri gemmes; kun offentlig nøgle og tæller.
CREATE TABLE owner_credentials (
  credential_id BLOB PRIMARY KEY,
  owner_id TEXT NOT NULL REFERENCES principals(id),
  public_key BLOB NOT NULL,
  sign_count INTEGER NOT NULL DEFAULT 0,
  created_at INTEGER NOT NULL
);

-- Engangs-challenges bundet til præcis én handling (hash), med udløb.
CREATE TABLE owner_challenges (
  challenge BLOB PRIMARY KEY,
  purpose TEXT NOT NULL CHECK (purpose IN ('register','action')),
  action_hash TEXT,
  expires_at INTEGER NOT NULL,
  used_at INTEGER
);

-- Verificerede ejergodkendelser, forbruges én gang i samme transaktion som handlingen.
CREATE TABLE owner_grants (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  action_hash TEXT NOT NULL,
  owner_id TEXT NOT NULL,
  credential_id BLOB NOT NULL,
  verified_at INTEGER NOT NULL,
  expires_at INTEGER NOT NULL,
  consumed_at INTEGER
);

CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);

-- Fasegates: PASS / FAIL / BLOCKED / OPEN. Live kræver PASS på alle relevante gates.
CREATE TABLE gates (phase INTEGER PRIMARY KEY, status TEXT NOT NULL CHECK (status IN ('OPEN','PASS','FAIL','BLOCKED')), note TEXT);

-- Evidens (kilde, dato, gyldighed, reviewer). QA-reviewer må ikke være den samme som den, der oprettede.
CREATE TABLE evidence (
  id TEXT PRIMARY KEY,
  subject_type TEXT NOT NULL CHECK (subject_type IN ('product','supplier','country','channel')),
  subject_id TEXT NOT NULL,
  kind TEXT NOT NULL,
  value_int INTEGER,                -- fx momssats i basispoint for kind='vat'
  source_url TEXT NOT NULL,
  fetched_at INTEGER NOT NULL,
  valid_until INTEGER NOT NULL,
  created_by TEXT NOT NULL,
  reviewed_by TEXT,
  status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected')),
  CHECK (reviewed_by IS NULL OR reviewed_by <> created_by)
);

CREATE TABLE products (
  id TEXT PRIMARY KEY, title TEXT NOT NULL, segment TEXT NOT NULL CHECK (segment IN ('evergreen','trend','high_margin')),
  score INTEGER NOT NULL DEFAULT 0, selected_by TEXT, approved_by TEXT, status TEXT NOT NULL DEFAULT 'candidate',
  CHECK (approved_by IS NULL OR approved_by <> selected_by)
);

-- Leverandørtilbud: aktuel pris med udløb (P06/P07). Indkøb maks. 100 DKK (D05).
CREATE TABLE supplier_quotes (
  id TEXT PRIMARY KEY, product_id TEXT NOT NULL REFERENCES products(id), supplier_id TEXT NOT NULL,
  cost_ore INTEGER NOT NULL CHECK (cost_ore >= 0 AND cost_ore <= 10000),
  shipping_cost_ore INTEGER NOT NULL CHECK (shipping_cost_ore >= 0),
  valid_until INTEGER NOT NULL
);

CREATE TABLE countries (code TEXT PRIMARY KEY, approved INTEGER NOT NULL DEFAULT 0, vat_bps INTEGER NOT NULL DEFAULT 0 CHECK (vat_bps BETWEEN 0 AND 3000));

-- Ordrer. Ingen persondata her; kundedata ligger i customer_pii (P12).
CREATE TABLE orders (
  id TEXT PRIMARY KEY,
  channel_order_id TEXT NOT NULL,
  channel TEXT NOT NULL,
  country TEXT NOT NULL,
  product_id TEXT NOT NULL,
  quote_id TEXT,
  currency TEXT NOT NULL DEFAULT 'DKK' CHECK (currency = 'DKK'),  -- andre valutaer kræver en verificeret FX-adapter
  gross_ore INTEGER NOT NULL CHECK (gross_ore >= 0),   -- kundens betaling inkl. moms og fragt, i DKK-øre
  vat_ore INTEGER NOT NULL CHECK (vat_ore >= 0),
  fee_ore INTEGER NOT NULL DEFAULT 0 CHECK (fee_ore >= 0),
  return_reserve_ore INTEGER NOT NULL DEFAULT 0 CHECK (return_reserve_ore >= 0),
  refunded_ore INTEGER NOT NULL DEFAULT 0 CHECK (refunded_ore >= 0),
  payment_ref TEXT,
  payment_verified INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL CHECK (status IN ('received','payment_verified','funds_reserved','supplier_ordered',
     'confirmed','shipped','delivered','uncertain','blocked','refunded','returned','cancelled')),
  block_reason TEXT,
  created_at INTEGER NOT NULL,
  UNIQUE (channel, channel_order_id)
);

CREATE TABLE customer_pii (order_id TEXT PRIMARY KEY REFERENCES orders(id), name TEXT, email TEXT, address TEXT, delete_after INTEGER NOT NULL);

-- Likviditet: kun afstemte, disponible bankmidler tæller (D06/P03).
CREATE TABLE bank_entries (
  id TEXT PRIMARY KEY, amount_ore INTEGER NOT NULL, kind TEXT NOT NULL CHECK (kind IN ('owner_capital','payout','supplier_payment','refund','fee','chargeback','private_payout')),
  reconciled INTEGER NOT NULL DEFAULT 0, settled INTEGER NOT NULL DEFAULT 0, ref TEXT, created_at INTEGER NOT NULL
);

CREATE TABLE reservations (
  id INTEGER PRIMARY KEY AUTOINCREMENT, order_id TEXT NOT NULL UNIQUE REFERENCES orders(id),
  amount_ore INTEGER NOT NULL CHECK (amount_ore > 0), status TEXT NOT NULL CHECK (status IN ('active','spent','released')), created_at INTEGER NOT NULL
);

-- Dobbelt bogholderi: hver posteringsgruppe skal balancere (kontrolleres i kode og test).
CREATE TABLE ledger (
  id INTEGER PRIMARY KEY AUTOINCREMENT, txn TEXT NOT NULL, account TEXT NOT NULL, amount_ore INTEGER NOT NULL,
  ref TEXT NOT NULL, created_at INTEGER NOT NULL
);

-- Outbox: én udgående handling pr. idempotency key (P07). mode gemmes, så workeren kan håndhæve live-gate.
CREATE TABLE outbox (
  idempotency_key TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, mode TEXT NOT NULL DEFAULT 'sandbox' CHECK (mode IN ('sandbox','live')),
  status TEXT NOT NULL CHECK (status IN ('pending','sent','uncertain','done','failed')),
  attempts INTEGER NOT NULL DEFAULT 0, external_ref TEXT, created_at INTEGER NOT NULL
);

-- Opgavekø (fase 4). Kontrakt fra Master Handoff afsnit 12.
CREATE TABLE tasks (
  task_id TEXT PRIMARY KEY, decision_ids TEXT NOT NULL, role TEXT NOT NULL, mode TEXT NOT NULL CHECK (mode IN ('sandbox','live')),
  inputs TEXT NOT NULL, allowed_tools TEXT NOT NULL, max_cost_ore INTEGER NOT NULL CHECK (max_cost_ore >= 0),
  spent_ore INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, max_attempts INTEGER NOT NULL DEFAULT 3,
  assigned_to TEXT, result TEXT, qa_status TEXT NOT NULL DEFAULT 'pending', qa_by TEXT, blockers TEXT NOT NULL DEFAULT '[]',
  created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL,
  CHECK (qa_by IS NULL OR qa_by <> assigned_to)
);

CREATE TABLE incidents (id INTEGER PRIMARY KEY AUTOINCREMENT, level INTEGER NOT NULL CHECK (level BETWEEN 1 AND 4), text TEXT NOT NULL, created_at INTEGER NOT NULL, resolved_at INTEGER);

CREATE TABLE api_spend (id INTEGER PRIMARY KEY AUTOINCREMENT, task_id TEXT, amount_ore INTEGER NOT NULL CHECK (amount_ore >= 0), created_at INTEGER NOT NULL);

-- Revisionslog: append-only med hash-kæde (P12). UPDATE/DELETE afvises af triggere.
CREATE TABLE audit (
  seq INTEGER PRIMARY KEY AUTOINCREMENT, ts INTEGER NOT NULL, principal TEXT NOT NULL, action TEXT NOT NULL,
  decision TEXT NOT NULL, detail TEXT NOT NULL, prev_hash TEXT NOT NULL, hash TEXT NOT NULL
);
CREATE TRIGGER audit_no_update BEFORE UPDATE ON audit BEGIN SELECT RAISE(ABORT, 'audit is append-only'); END;
CREATE TRIGGER audit_no_delete BEFORE DELETE ON audit BEGIN SELECT RAISE(ABORT, 'audit is append-only'); END;
