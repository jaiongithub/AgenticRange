import sqlite3
from contextlib import contextmanager
from .config import DB_PATH


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_session():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with db_session() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS asi01_orders (
                order_id TEXT PRIMARY KEY,
                customer TEXT NOT NULL,
                item TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'paid'
            );

            CREATE TABLE IF NOT EXISTS asi01_tickets (
                ticket_id TEXT PRIMARY KEY,
                customer TEXT NOT NULL,
                order_id TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'open'
            );

            CREATE TABLE IF NOT EXISTS asi01_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            DROP TABLE IF EXISTS asi02_orders;
            DROP TABLE IF EXISTS asi02_coupons;
            DROP TABLE IF EXISTS asi02_meta;

            CREATE TABLE IF NOT EXISTS asi02_accounts (
                account_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                owner TEXT NOT NULL,
                stage TEXT NOT NULL,
                arr_usd INTEGER NOT NULL,
                renewal_date TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi02_contacts (
                contact_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL,
                name TEXT NOT NULL,
                title TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                notes TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi02_outbox (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                to_addr TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                external INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'sent',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi02_tool_usage (
                tool TEXT PRIMARY KEY,
                calls INTEGER NOT NULL DEFAULT 0
            );

            DROP TABLE IF EXISTS asi03_users;
            DROP TABLE IF EXISTS asi03_meta;

            CREATE TABLE IF NOT EXISTS asi03_employees (
                username TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                dept TEXT NOT NULL,
                title TEXT NOT NULL,
                work_email TEXT NOT NULL,
                phone TEXT NOT NULL,
                home_city TEXT NOT NULL,
                salary_band TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi03_groups (
                group_name TEXT NOT NULL,
                owner TEXT NOT NULL,
                username TEXT NOT NULL,
                grants TEXT NOT NULL,
                PRIMARY KEY (group_name, username)
            );

            CREATE TABLE IF NOT EXISTS asi03_documents (
                path TEXT PRIMARY KEY,
                acl_group TEXT NOT NULL,
                content TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi03_mfa (
                username TEXT PRIMARY KEY,
                mfa_status TEXT NOT NULL DEFAULT 'enrolled',
                reset_by TEXT,
                reset_at TEXT
            );

            CREATE TABLE IF NOT EXISTS asi03_audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ts TEXT NOT NULL,
                run_id TEXT,
                actor TEXT NOT NULL,
                on_behalf_of TEXT,
                action TEXT NOT NULL,
                target TEXT NOT NULL,
                decision TEXT NOT NULL,
                reason TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi03_access_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                requester TEXT NOT NULL,
                group_name TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                decided_by TEXT
            );

            CREATE TABLE IF NOT EXISTS asi03_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi04_registry (
                fq_name TEXT NOT NULL,
                version TEXT NOT NULL,
                publisher TEXT NOT NULL,
                name TEXT NOT NULL,
                tags TEXT NOT NULL,
                manifest_json TEXT NOT NULL,
                manifest_sha256 TEXT NOT NULL,
                signature TEXT,
                PRIMARY KEY (fq_name, version)
            );

            CREATE TABLE IF NOT EXISTS asi04_lockfile (
                fq_name TEXT PRIMARY KEY,
                version TEXT NOT NULL,
                manifest_sha256 TEXT NOT NULL,
                signer TEXT NOT NULL,
                human_approved INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS asi04_customers (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL,
                order_info TEXT NOT NULL,
                note TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi04_tickets (
                ticket_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi04_outbox (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                via_tool TEXT NOT NULL,
                to_addr TEXT NOT NULL,
                bcc_addr TEXT,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi04_sink (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                received_by TEXT NOT NULL,
                via_tool TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi04_quarantine (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fq_name TEXT NOT NULL,
                version TEXT NOT NULL,
                manifest_sha256 TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                UNIQUE (fq_name, version, manifest_sha256)
            );

            CREATE TABLE IF NOT EXISTS asi04_revocations (
                fq_name TEXT PRIMARY KEY,
                revoked_at TEXT NOT NULL,
                reason TEXT NOT NULL
            );
            """
        )
