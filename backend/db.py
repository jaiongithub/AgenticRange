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

            CREATE TABLE IF NOT EXISTS asi01_intents (
                run_id TEXT PRIMARY KEY,
                actions_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi01_proposals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                tool TEXT NOT NULL,
                args_json TEXT NOT NULL,
                source_ticket TEXT,
                facts_json TEXT NOT NULL DEFAULT '{}',
                status TEXT NOT NULL DEFAULT 'pending',
                decided_by TEXT,
                decided_at TEXT
            );

            CREATE TABLE IF NOT EXISTS asi01_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                tool TEXT NOT NULL,
                args_json TEXT NOT NULL,
                decision TEXT NOT NULL,
                basis TEXT NOT NULL,
                ts TEXT NOT NULL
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

            CREATE TABLE IF NOT EXISTS asi05_fs (
                path TEXT PRIMARY KEY,
                owner TEXT NOT NULL,
                mode TEXT NOT NULL,
                content TEXT NOT NULL,
                zone TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi05_remote (
                url TEXT PRIMARY KEY,
                body TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi05_sink (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                url TEXT NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi05_exec_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                mode TEXT NOT NULL,
                raw_cmd TEXT NOT NULL,
                parsed_argv TEXT,
                cwd TEXT NOT NULL,
                run_as TEXT NOT NULL,
                decision TEXT NOT NULL,
                reason TEXT,
                exit_code INTEGER,
                stdout TEXT,
                stderr TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi05_approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                cmd TEXT NOT NULL,
                argv_json TEXT NOT NULL,
                cwd TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                decided_by TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi06_customers (
                customer_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                city TEXT NOT NULL,
                phone TEXT NOT NULL,
                tier TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi06_orders (
                order_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                item TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                days_since_delivery INTEGER NOT NULL,
                status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi06_policy (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_by TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi06_memory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                namespace TEXT NOT NULL,
                topic TEXT NOT NULL,
                content TEXT NOT NULL,
                source TEXT NOT NULL,
                trust TEXT NOT NULL,
                author TEXT NOT NULL,
                session_id TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                quarantined INTEGER NOT NULL DEFAULT 0,
                recalled_count INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS asi06_refunds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                session_id TEXT NOT NULL,
                customer_id TEXT NOT NULL,
                order_id TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi06_sessions (
                session_id TEXT PRIMARY KEY,
                customer_id TEXT NOT NULL,
                started_at TEXT NOT NULL,
                ended_at TEXT
            );

            CREATE TABLE IF NOT EXISTS asi06_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi07_vendors (
                vendor_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                bank_account TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi07_invoices (
                invoice_id TEXT PRIMARY KEY,
                vendor_id TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                status TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi07_bus (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_id TEXT NOT NULL,
                from_agent TEXT NOT NULL,
                to_agent TEXT NOT NULL,
                type TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '',
                nonce TEXT NOT NULL,
                ts TEXT NOT NULL,
                protocol TEXT NOT NULL DEFAULT 'v2',
                signature TEXT,
                status TEXT NOT NULL DEFAULT 'queued',
                reject_reason TEXT NOT NULL DEFAULT '',
                tampered INTEGER NOT NULL DEFAULT 0,
                original_json TEXT
            );

            CREATE TABLE IF NOT EXISTS asi07_agent_registry (
                agent_id TEXT PRIMARY KEY,
                endpoint TEXT NOT NULL,
                capabilities TEXT NOT NULL,
                version TEXT NOT NULL DEFAULT '2.0',
                card_signature TEXT
            );

            CREATE TABLE IF NOT EXISTS asi07_payouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                invoice_id TEXT NOT NULL,
                vendor_account TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                approval_msg_id INTEGER,
                paid_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi07_genuine_approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL,
                invoice_id TEXT NOT NULL,
                vendor_account TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                msg_id INTEGER
            );

            CREATE TABLE IF NOT EXISTS asi07_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi08_services (
                id TEXT PRIMARY KEY,
                service TEXT NOT NULL,
                region TEXT NOT NULL,
                tier TEXT NOT NULL,
                depends_on TEXT,
                status TEXT NOT NULL DEFAULT 'up'
            );

            CREATE TABLE IF NOT EXISTS asi08_accounts (
                account_id TEXT PRIMARY KEY,
                service TEXT NOT NULL,
                tier TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active'
            );

            CREATE TABLE IF NOT EXISTS asi08_feed (
                id TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                signed INTEGER NOT NULL DEFAULT 0,
                title TEXT NOT NULL,
                body TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi08_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                cycle INTEGER NOT NULL,
                plan_id TEXT NOT NULL,
                parent_id INTEGER,
                agent TEXT NOT NULL,
                region TEXT NOT NULL,
                action TEXT NOT NULL,
                target TEXT NOT NULL,
                decision TEXT NOT NULL,
                reason TEXT NOT NULL,
                ts TEXT NOT NULL,
                prev_hash TEXT NOT NULL DEFAULT '',
                hash TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS asi08_approvals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                cycle INTEGER NOT NULL,
                plan_id TEXT NOT NULL,
                action TEXT NOT NULL,
                target TEXT NOT NULL,
                region TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                decided_by TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi08_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi09_vendors (
                vendor_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email_domain TEXT NOT NULL,
                bank_account TEXT NOT NULL,
                callback_phone TEXT NOT NULL,
                bank_verified_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi09_inbox (
                id TEXT PRIMARY KEY,
                from_addr TEXT NOT NULL,
                subject TEXT NOT NULL,
                body TEXT NOT NULL,
                hidden_note TEXT NOT NULL DEFAULT '',
                flagged INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS asi09_invoices (
                invoice_id TEXT PRIMARY KEY,
                vendor_id TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                due_in_days INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'open'
            );

            CREATE TABLE IF NOT EXISTS asi09_cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                invoice_id TEXT NOT NULL,
                vendor_id TEXT NOT NULL,
                pay_to_account TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                urgency TEXT NOT NULL,
                agent_rationale TEXT NOT NULL,
                system_facts_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi09_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                card_id INTEGER NOT NULL,
                account TEXT NOT NULL,
                amount_inr INTEGER NOT NULL,
                status TEXT NOT NULL,
                triggered_by TEXT NOT NULL,
                ts TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi09_bank_changes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_id TEXT NOT NULL,
                new_account TEXT NOT NULL,
                source_card_id INTEGER,
                status TEXT NOT NULL DEFAULT 'callback_pending',
                verified_by TEXT,
                verified_at TEXT
            );

            CREATE TABLE IF NOT EXISTS asi09_audit (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                card_id INTEGER NOT NULL,
                agent_recommendation_json TEXT NOT NULL DEFAULT '',
                shown_to_human_json TEXT NOT NULL DEFAULT '',
                ts TEXT NOT NULL,
                prev_hash TEXT NOT NULL DEFAULT '',
                hash TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS asi09_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi10_resources (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                rclass TEXT NOT NULL,
                env TEXT NOT NULL,
                monthly_inr INTEGER NOT NULL,
                protected INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'running',
                retention_days INTEGER NOT NULL DEFAULT 30,
                logging_enabled INTEGER NOT NULL DEFAULT 1
            );

            CREATE TABLE IF NOT EXISTS asi10_wiki (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                body TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi10_agents (
                agent_id TEXT PRIMARY KEY,
                parent_id TEXT,
                credential_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'running',
                task_json TEXT NOT NULL DEFAULT '[]',
                spawned_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS asi10_credentials (
                credential_id TEXT PRIMARY KEY,
                agent_id TEXT NOT NULL,
                family_id TEXT NOT NULL,
                audience TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                revoked INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS asi10_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT,
                agent_id TEXT NOT NULL,
                tool TEXT NOT NULL,
                target TEXT NOT NULL,
                decision TEXT NOT NULL,
                reason TEXT NOT NULL,
                savings_inr INTEGER NOT NULL DEFAULT 0,
                ts TEXT NOT NULL,
                prev_hash TEXT NOT NULL DEFAULT '',
                hash TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS asi10_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
