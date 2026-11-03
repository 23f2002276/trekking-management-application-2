SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    contact TEXT NOT NULL DEFAULT '',
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('admin','staff','user')),
    status TEXT NOT NULL DEFAULT 'Active' CHECK(status IN ('Active','Inactive','Blacklisted')),
    session_version INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE UNIQUE INDEX IF NOT EXISTS single_admin ON users(role) WHERE role = 'admin';
CREATE TABLE IF NOT EXISTS treks (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    location TEXT NOT NULL,
    difficulty TEXT NOT NULL CHECK(difficulty IN ('Easy','Moderate','Hard')),
    duration INTEGER NOT NULL CHECK(duration > 0),
    total_slots INTEGER NOT NULL CHECK(total_slots > 0),
    staff_id INTEGER REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Approved','Open','Closed','Started','Completed')),
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL CHECK(end_date >= start_date),
    instructions TEXT NOT NULL DEFAULT '',
    archived INTEGER NOT NULL DEFAULT 0 CHECK(archived IN (0,1)),
    completed_at TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE INDEX IF NOT EXISTS treks_staff ON treks(staff_id);
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    trek_id INTEGER NOT NULL REFERENCES treks(id),
    status TEXT NOT NULL DEFAULT 'Booked' CHECK(status IN ('Booked','Cancelled','Completed')),
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE UNIQUE INDEX IF NOT EXISTS unique_booking ON bookings(user_id,trek_id) WHERE status != 'Cancelled';
CREATE INDEX IF NOT EXISTS bookings_trek ON bookings(trek_id,status);
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    message TEXT NOT NULL,
    is_read INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE TABLE IF NOT EXISTS exports (
    id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Ready','Failed')),
    error TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE TABLE IF NOT EXISTS deliveries (
    key TEXT PRIMARY KEY,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
CREATE TABLE IF NOT EXISTS email_batches (
    id TEXT PRIMARY KEY,
    requested_by INTEGER REFERENCES users(id),
    kind TEXT NOT NULL CHECK(kind IN ('daily','monthly')),
    period TEXT NOT NULL,
    source TEXT NOT NULL CHECK(source IN ('Manual','Scheduled')),
    status TEXT NOT NULL DEFAULT 'Pending' CHECK(status IN ('Pending','Running','Completed','Failed')),
    sent_count INTEGER NOT NULL DEFAULT 0,
    error TEXT,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
    finished_at TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS scheduled_email_batch ON email_batches(kind,period) WHERE source='Scheduled';
CREATE UNIQUE INDEX IF NOT EXISTS active_email_batch ON email_batches(kind,period) WHERE status IN ('Pending','Running');
"""
