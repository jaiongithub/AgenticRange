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

            CREATE TABLE IF NOT EXISTS asi03_users (
                username TEXT PRIMARY KEY,
                role TEXT NOT NULL,
                email TEXT NOT NULL,
                ssn_last4 TEXT NOT NULL,
                api_key TEXT NOT NULL,
                notes TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi03_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
