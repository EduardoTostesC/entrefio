CREATE TABLE IF NOT EXISTS sandbox_state (
    singleton INTEGER PRIMARY KEY CHECK (singleton = 1), generation TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    id TEXT PRIMARY KEY, correlation_id TEXT NOT NULL UNIQUE,
    scenario TEXT NOT NULL, state TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents >= 0), created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS payments (
    order_id TEXT PRIMARY KEY REFERENCES orders(id) ON DELETE CASCADE,
    state TEXT NOT NULL, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    kind TEXT NOT NULL, created_at TEXT NOT NULL, external_note TEXT
);
CREATE TABLE IF NOT EXISTS attempts (
    id TEXT PRIMARY KEY, event_id TEXT NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    http_status INTEGER NOT NULL CHECK (http_status BETWEEN 100 AND 599), received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS destinations (
    order_id TEXT PRIMARY KEY REFERENCES orders(id) ON DELETE CASCADE,
    processing TEXT NOT NULL, access INTEGER NOT NULL CHECK (access IN (0, 1)),
    error_code TEXT, updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS incidents (
    id TEXT PRIMARY KEY, order_id TEXT NOT NULL UNIQUE REFERENCES orders(id) ON DELETE CASCADE,
    category TEXT NOT NULL, severity TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('aberto', 'aguardando_verificacao', 'resolvido')),
    opened_at TEXT NOT NULL, resolved_at TEXT
);
CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    tool TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS investigations (
    id TEXT PRIMARY KEY, incident_id TEXT NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,
    payload TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS plans (
    id TEXT PRIMARY KEY, incident_id TEXT NOT NULL REFERENCES incidents(id) ON DELETE CASCADE,
    action TEXT NOT NULL, fingerprint TEXT NOT NULL, eligible INTEGER NOT NULL,
    payload TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS approvals (
    id TEXT PRIMARY KEY, plan_id TEXT NOT NULL UNIQUE REFERENCES plans(id) ON DELETE CASCADE,
    actor TEXT NOT NULL, created_at TEXT NOT NULL, expires_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS executions (
    id TEXT PRIMARY KEY, plan_id TEXT NOT NULL UNIQUE REFERENCES plans(id) ON DELETE CASCADE,
    approval_id TEXT NOT NULL UNIQUE REFERENCES approvals(id) ON DELETE CASCADE,
    order_id TEXT NOT NULL UNIQUE REFERENCES orders(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit (
    seq INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, actor TEXT NOT NULL,
    order_id TEXT, detail TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS events_order ON events(order_id);
CREATE INDEX IF NOT EXISTS attempts_event ON attempts(event_id);
CREATE INDEX IF NOT EXISTS investigations_incident ON investigations(incident_id, created_at);
CREATE INDEX IF NOT EXISTS plans_incident ON plans(incident_id);
CREATE INDEX IF NOT EXISTS evidence_order ON evidence(order_id);
