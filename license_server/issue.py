"""CLI license issuer for DeepAlpha-Quant Pro."""

import os
import sys
import time
import sqlite3
import secrets
import string
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "licenses.db")


def generate_license_key() -> str:
    alphabet = string.ascii_uppercase + string.digits
    groups = ["".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3)]
    return "DA-PRO-" + "-".join(groups)


def ensure_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS licenses (
            license_key TEXT PRIMARY KEY,
            customer_name TEXT NOT NULL,
            machine_id TEXT DEFAULT '',
            issued_at INTEGER NOT NULL,
            expires_at INTEGER NOT NULL,
            is_active INTEGER DEFAULT 1,
            notes TEXT DEFAULT ''
        )
        """
    )
    conn.commit()
    return conn


def issue(customer_name: str, duration_days: int, count: int, notes: str = ""):
    conn = ensure_db()
    now = int(time.time())
    expires = now + duration_days * 24 * 3600
    results = []
    for _ in range(count):
        key = generate_license_key()
        conn.execute(
            """
            INSERT INTO licenses
                (license_key, customer_name, machine_id, issued_at, expires_at, is_active, notes)
            VALUES (?, ?, '', ?, ?, 1, ?)
            """,
            (key, customer_name, now, expires, notes),
        )
        results.append((key, expires))
    conn.commit()
    conn.close()

    print(f"Issued {len(results)} license(s) for: {customer_name}")
    print(f"Expiry: {datetime.fromtimestamp(expires).isoformat()} ({duration_days} days)")
    print("-" * 60)
    for key, exp in results:
        print(f"  {key}")
    print("-" * 60)
    print("Distribute license_key to the customer. First verification binds machine.")


def list_all():
    conn = ensure_db()
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM licenses ORDER BY issued_at DESC").fetchall()
    conn.close()
    if not rows:
        print("No licenses in database.")
        return
    print(f"{'LICENSE_KEY':<28} {'CUSTOMER':<20} {'MACHINE':<18} {'EXPIRES':<22} {'ACTIVE':<6}")
    print("-" * 100)
    for r in rows:
        expires_h = datetime.fromtimestamp(r["expires_at"]).isoformat()
        print(
            f"{r['license_key']:<28} {r['customer_name']:<20} "
            f"{(r['machine_id'] or '-'):<18} {expires_h:<22} {r['is_active']:<6}"
        )


def revoke(license_key: str):
    conn = ensure_db()
    cur = conn.execute(
        "UPDATE licenses SET is_active = 0 WHERE license_key = ?", (license_key,)
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        print(f"License not found: {license_key}")
    else:
        print(f"Revoked: {license_key}")


def unbind(license_key: str):
    conn = ensure_db()
    cur = conn.execute(
        "UPDATE licenses SET machine_id = '' WHERE license_key = ?", (license_key,)
    )
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        print(f"License not found: {license_key}")
    else:
        print(f"Unbound machine from: {license_key}")


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python issue.py issue <customer_name> [days] [count]")
        print("  python issue.py list")
        print("  python issue.py revoke <license_key>")
        print("  python issue.py unbind <license_key>")
        sys.exit(0)

    cmd = sys.argv[1]
    if cmd == "issue":
        if len(sys.argv) < 3:
            print("Missing customer_name")
            sys.exit(1)
        customer = sys.argv[2]
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 365
        count = int(sys.argv[4]) if len(sys.argv) > 4 else 1
        issue(customer, days, count)
    elif cmd == "list":
        list_all()
    elif cmd == "revoke":
        if len(sys.argv) < 3:
            print("Missing license_key")
            sys.exit(1)
        revoke(sys.argv[2])
    elif cmd == "unbind":
        if len(sys.argv) < 3:
            print("Missing license_key")
            sys.exit(1)
        unbind(sys.argv[2])
    else:
        print(f"Unknown command: {cmd}")


if __name__ == "__main__":
    main()
