-- AI-Based Cyber Threat Detection System
-- Database Schema (SQLite Compatible)
-- ============================================================

PRAGMA journal_mode=WAL;
PRAGMA foreign_keys=ON;

-- ============================================================
-- USERS TABLE (Admin Authentication)
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    role TEXT DEFAULT 'admin' CHECK(role IN ('admin', 'analyst', 'viewer')),
    is_active INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

-- ============================================================
-- NETWORK PACKETS TABLE (Raw traffic captures)
-- ============================================================
CREATE TABLE IF NOT EXISTS network_packets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source_ip TEXT NOT NULL,
    destination_ip TEXT NOT NULL,
    source_port INTEGER,
    destination_port INTEGER,
    protocol TEXT CHECK(protocol IN ('TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'DNS', 'FTP', 'SSH')),
    packet_size INTEGER,
    duration REAL,
    byte_rate REAL,
    packet_rate REAL,
    connections_per_sec REAL,
    flags TEXT,
    is_analyzed INTEGER DEFAULT 0
);

-- ============================================================
-- THREATS TABLE (Detected threats with ML classification)
-- ============================================================
CREATE TABLE IF NOT EXISTS threats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    packet_id INTEGER REFERENCES network_packets(id),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    source_ip TEXT NOT NULL,
    destination_ip TEXT NOT NULL,
    source_port INTEGER,
    destination_port INTEGER,
    protocol TEXT,
    attack_type TEXT NOT NULL CHECK(attack_type IN (
        'Normal', 'DDoS', 'BruteForce', 'SQLInjection',
        'Malware', 'Ransomware', 'Phishing', 'PortScan', 'Botnet'
    )),
    severity TEXT NOT NULL CHECK(severity IN ('Low', 'Medium', 'High', 'Critical')),
    confidence_score REAL NOT NULL,
    ml_model TEXT DEFAULT 'RandomForest',
    packet_size INTEGER,
    byte_rate REAL,
    packet_rate REAL,
    is_resolved INTEGER DEFAULT 0,
    resolved_at TIMESTAMP,
    notes TEXT
);

-- ============================================================
-- ALERTS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS alerts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    threat_id INTEGER REFERENCES threats(id),
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    alert_type TEXT CHECK(alert_type IN ('email', 'sms', 'ui', 'webhook')),
    message TEXT NOT NULL,
    severity TEXT NOT NULL,
    is_read INTEGER DEFAULT 0,
    is_sent INTEGER DEFAULT 0
);

-- ============================================================
-- AUDIT LOGS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id),
    action TEXT NOT NULL,
    resource TEXT,
    ip_address TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    details TEXT
);

-- ============================================================
-- INDEXES for performance
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_threats_timestamp ON threats(timestamp);
CREATE INDEX IF NOT EXISTS idx_threats_severity ON threats(severity);
CREATE INDEX IF NOT EXISTS idx_threats_attack_type ON threats(attack_type);
CREATE INDEX IF NOT EXISTS idx_threats_source_ip ON threats(source_ip);
CREATE INDEX IF NOT EXISTS idx_packets_timestamp ON network_packets(timestamp);
CREATE INDEX IF NOT EXISTS idx_alerts_is_read ON alerts(is_read);
