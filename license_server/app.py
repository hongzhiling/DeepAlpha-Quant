"""DeepAlpha-Quant Pro License Server"""

import os
import json
import time
import sqlite3
import secrets
import string
from contextlib import contextmanager
from datetime import datetime, timedelta

from fastapi import FastAPI, Header, HTTPException, Depends, Request
from pydantic import BaseModel
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.backends import default_backend

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "licenses.db")
PRIVATE_KEY_PATH = os.path.join(BASE_DIR, "server_private_key.pem")
PUBLIC_KEY_PATH = os.path.join(BASE_DIR, "server_public_key.pem")

ADMIN_TOKEN = os.getenv("ADMIN_TOKEN", "change-me-in-production")

if ADMIN_TOKEN == "change-me-in-production":
    import logging
    logging.warning("=" * 60)
    logging.warning("WARNING: ADMIN_TOKEN is using the default value!")
    logging.warning("Set the ADMIN_TOKEN environment variable in production.")
    logging.warning("=" * 60)

# HFT 策略核心参数（由服务器下发，客户端无源码）
# 这些参数是策略运行的"灵魂"，没有它们策略即使有源码也是空壳
CORE_PARAMS = {
    "hft_ofi": {"window": 10, "threshold": 500, "trade_vol": 100, "max_pos": 2000},
    "hft_imbalance": {"window": 20, "threshold": 0.7},
    "hft_micro_momentum": {"window": 30, "threshold": 0.002},
    "hft_ob_derivative": {"window": 20},
    "hft_tick_vwap": {"window": 100, "dev_threshold": 0.0015},
    "hft_volatility_breakout": {"window": 50, "z_score": 2.0},
}

app = FastAPI(title="DeepAlpha-Quant Pro License Server")


def ensure_keypair():
    if os.path.exists(PRIVATE_KEY_PATH):
        with open(PRIVATE_KEY_PATH, "rb") as f:
            private_key = serialization.load_pem_private_key(
                f.read(), password=None, backend=default_backend()
            )
        return private_key

    private_key = rsa.generate_private_key(
        public_exponent=65537, key_size=2048, backend=default_backend()
    )
    priv_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    )
    with open(PRIVATE_KEY_PATH, "wb") as f:
        f.write(priv_pem)

    pub_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    )
    with open(PUBLIC_KEY_PATH, "wb") as f:
        f.write(pub_pem)

    print(f"[license-server] Generated new keypair: {PRIVATE_KEY_PATH}")
    print(f"[license-server] Distribute public key to clients: {PUBLIC_KEY_PATH}")
    return private_key


PRIVATE_KEY = ensure_keypair()


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS licenses (
                license_key TEXT PRIMARY KEY,
                customer_name TEXT NOT NULL,
                machine_id TEXT DEFAULT '',
                issued_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL,
                is_active INTEGER DEFAULT 1,
                notes TEXT DEFAULT '',
                licensed_strategies TEXT DEFAULT 'all'
            )
            """
        )
        try:
            conn.execute("ALTER TABLE licenses ADD COLUMN licensed_strategies TEXT DEFAULT 'all'")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE licenses ADD COLUMN last_ip TEXT DEFAULT ''")
        except Exception:
            pass
        try:
            conn.execute("ALTER TABLE licenses ADD COLUMN last_seen_at INTEGER DEFAULT 0")
        except Exception:
            pass

        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS verify_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                license_key TEXT,
                ip TEXT,
                machine_id TEXT,
                mode TEXT DEFAULT 'unknown',
                valid INTEGER,
                timestamp INTEGER NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_logs_key ON verify_logs(license_key)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_logs_ts ON verify_logs(timestamp)")


init_db()


def sign_payload(payload: dict) -> str:
    payload_str = json.dumps(payload, sort_keys=True)
    signature = PRIVATE_KEY.sign(
        payload_str.encode(),
        padding.PKCS1v15(),
        hashes.SHA256(),
    )
    return signature.hex()


def generate_license_key() -> str:
    alphabet = string.ascii_uppercase + string.digits
    groups = ["".join(secrets.choice(alphabet) for _ in range(4)) for _ in range(3)]
    return "DA-PRO-" + "-".join(groups)


class VerifyRequest(BaseModel):
    machine_id: str
    license_key: str
    timestamp: int
    mode: str = "unknown"


class IssueRequest(BaseModel):
    customer_name: str
    duration_days: int = 365
    count: int = 1
    notes: str = ""
    licensed_strategies: str = "all"


class RevokeRequest(BaseModel):
    license_key: str


class UnbindRequest(BaseModel):
    license_key: str


def require_admin(authorization: str = Header(None)):
    if authorization != f"Bearer {ADMIN_TOKEN}":
        raise HTTPException(status_code=403, detail="invalid admin token")
    return True


@app.post("/api/verify")
def verify(req: VerifyRequest, request: Request):
    client_ip = request.client.host if request.client else ""
    xff = request.headers.get("x-forwarded-for", "")
    if xff:
        client_ip = xff.split(",")[0].strip()

    now = int(time.time())

    with get_db() as conn:
        def log(valid: bool):
            conn.execute(
                "INSERT INTO verify_logs (license_key, ip, machine_id, mode, valid, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                (req.license_key, client_ip, req.machine_id, req.mode, 1 if valid else 0, now),
            )

        row = conn.execute(
            "SELECT * FROM licenses WHERE license_key = ?", (req.license_key,)
        ).fetchone()

        if row is None:
            payload = {
                "valid": False,
                "reason": "license not found",
                "license_key": req.license_key,
            }
            log(False)
            return {"valid": False, "payload": payload, "signature": sign_payload(payload)}

        if not row["is_active"]:
            payload = {
                "valid": False,
                "reason": "license revoked",
                "license_key": req.license_key,
            }
            log(False)
            return {"valid": False, "payload": payload, "signature": sign_payload(payload)}

        if row["expires_at"] < now:
            payload = {
                "valid": False,
                "reason": "license expired",
                "license_key": req.license_key,
                "expires_at": row["expires_at"],
            }
            log(False)
            return {"valid": False, "payload": payload, "signature": sign_payload(payload)}

        bound_machine = row["machine_id"] or ""
        if not bound_machine:
            conn.execute(
                "UPDATE licenses SET machine_id = ? WHERE license_key = ?",
                (req.machine_id, req.license_key),
            )
            bound_machine = req.machine_id
        elif bound_machine != req.machine_id:
            payload = {
                "valid": False,
                "reason": "machine mismatch",
                "license_key": req.license_key,
                "expected_machine": bound_machine,
            }
            log(False)
            return {"valid": False, "payload": payload, "signature": sign_payload(payload)}

        licensed_str = row["licensed_strategies"] or "all"
        if licensed_str == "all":
            filtered_params = CORE_PARAMS
        else:
            allowed = {s.strip() for s in licensed_str.split(",") if s.strip()}
            filtered_params = {k: v for k, v in CORE_PARAMS.items() if k in allowed}

        conn.execute(
            "UPDATE licenses SET last_ip = ?, last_seen_at = ? WHERE license_key = ?",
            (client_ip, now, req.license_key),
        )
        log(True)

        payload = {
            "valid": True,
            "license_key": req.license_key,
            "machine_id": bound_machine,
            "customer": row["customer_name"],
            "issued_at": row["issued_at"],
            "expires_at": row["expires_at"],
            "core_params": filtered_params,
        }
        return {"valid": True, "payload": payload, "signature": sign_payload(payload)}


@app.post("/api/admin/issue", dependencies=[Depends(require_admin)])
def issue(req: IssueRequest):
    issued = []
    now = int(time.time())
    expires = now + req.duration_days * 24 * 3600
    with get_db() as conn:
        for _ in range(req.count):
            key = generate_license_key()
            conn.execute(
                """
                INSERT INTO licenses
                    (license_key, customer_name, machine_id, issued_at, expires_at, is_active, notes, licensed_strategies)
                VALUES (?, ?, '', ?, ?, 1, ?, ?)
            """,
                (key, req.customer_name, now, expires, req.notes, req.licensed_strategies),
            )
            issued.append(
                {
                    "license_key": key,
                    "customer_name": req.customer_name,
                    "expires_at": expires,
                    "expires_at_human": datetime.fromtimestamp(expires).isoformat(),
                }
            )
    return {"issued": issued, "count": len(issued)}


@app.post("/api/admin/revoke", dependencies=[Depends(require_admin)])
def revoke(req: RevokeRequest):
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE licenses SET is_active = 0 WHERE license_key = ?",
            (req.license_key,),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="license not found")
    return {"revoked": req.license_key}


@app.post("/api/admin/unbind", dependencies=[Depends(require_admin)])
def unbind(req: UnbindRequest):
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE licenses SET machine_id = '' WHERE license_key = ?",
            (req.license_key,),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="license not found")
    return {"unbound": req.license_key}


@app.get("/api/admin/licenses", dependencies=[Depends(require_admin)])
def list_licenses():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM licenses ORDER BY issued_at DESC"
        ).fetchall()
    return {"licenses": [dict(r) for r in rows]}


@app.get("/api/admin/analytics/ips", dependencies=[Depends(require_admin)])
def analytics_ips():
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT license_key,
                   COUNT(DISTINCT ip) AS ip_count,
                   GROUP_CONCAT(DISTINCT ip) AS ips,
                   MAX(timestamp) AS last_seen
            FROM verify_logs
            GROUP BY license_key
            HAVING ip_count > 1
            ORDER BY ip_count DESC
            """
        ).fetchall()
    return {
        "multi_ip_licenses": [
            {
                "license_key": r["license_key"],
                "ip_count": r["ip_count"],
                "ips": r["ips"].split(",") if r["ips"] else [],
                "last_seen": r["last_seen"],
                "last_seen_human": datetime.fromtimestamp(r["last_seen"]).isoformat(),
            }
            for r in rows
        ]
    }


@app.get("/api/admin/analytics/activity", dependencies=[Depends(require_admin)])
def analytics_activity():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT timestamp FROM verify_logs WHERE valid = 1"
        ).fetchall()
    hour_dist = {h: 0 for h in range(24)}
    for r in rows:
        h = datetime.fromtimestamp(r["timestamp"]).hour
        hour_dist[h] += 1
    active_hours = sum(1 for c in hour_dist.values() if c > 0)
    night_count = sum(hour_dist[h] for h in range(0, 6))
    return {
        "hour_distribution": {str(h): hour_dist[h] for h in range(24)},
        "active_hours": active_hours,
        "night_hours_count": night_count,
        "is_7x24": night_count >= 2,
        "total_verified": sum(hour_dist.values()),
    }


@app.get("/api/admin/analytics/frequency", dependencies=[Depends(require_admin)])
def analytics_frequency():
    since = int(time.time()) - 86400
    with get_db() as conn:
        rows = conn.execute(
            """
            SELECT license_key, COUNT(*) AS cnt
            FROM verify_logs
            WHERE timestamp >= ?
            GROUP BY license_key
            ORDER BY cnt DESC
            """,
            (since,),
        ).fetchall()
    SUSPICIOUS_THRESHOLD = 3
    return {
        "window_hours": 24,
        "suspicious_threshold": SUSPICIOUS_THRESHOLD,
        "high_frequency": [
            {
                "license_key": r["license_key"],
                "verify_count_24h": r["cnt"],
                "is_suspicious": r["cnt"] > SUSPICIOUS_THRESHOLD,
            }
            for r in rows
        ],
    }


@app.get("/health")
def health():
    return {"status": "ok", "time": int(time.time())}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
