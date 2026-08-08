#!/usr/bin/env python3
"""
BountyForge crypto checkout + automated delivery.

Legal digital-goods sale: buyer sends USDT/USDC (or ETH) to the company wallet,
submits the tx hash, server verifies on-chain, returns a one-time download.

No private keys are used for signing outbound txs here — receive-only verification.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import sqlite3
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PAY_DIR = Path(__file__).resolve().parent
ZIP_PATH = ROOT / "dist" / "bountyforge-premium.zip"
ADDR_FILE = PAY_DIR / "PUBLIC_ADDRESS.txt"
DB_PATH = Path(os.environ.get("BF_DB", "/var/lib/bountyforge/sales.db"))
HOST = os.environ.get("BF_HOST", "0.0.0.0")
PORT = int(os.environ.get("BF_PORT", "8890"))

PRICE_USDT = float(os.environ.get("BF_PRICE_USDT", "19"))
PRICE_ETH_WEI = int(os.environ.get("BF_PRICE_ETH_WEI", str(int(0.006 * 10**18))))  # ~fallback

RECEIVE = ADDR_FILE.read_text().strip()

# Prefer low-fee Polygon USDT for buyers
TOKENS = {
    # chain_id: {symbol: (contract, decimals)}
    1: {
        "USDT": ("0xdAC17F958D2ee523a2206206994597C13D831ec7", 6),
        "USDC": ("0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48", 6),
    },
    137: {
        "USDT": ("0xc2132D05D31c914a87C6611C10748AEb04B58e8F", 6),
        "USDC": ("0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359", 6),
        "USDC.e": ("0x2791Bca1f2de4661ED88A30C99A7a9449Aa84174", 6),
    },
}

RPCS = {
    1: [
        "https://ethereum.publicnode.com",
        "https://eth.llamarpc.com",
        "https://rpc.mevblocker.io",
        "https://1rpc.io/eth",
        "https://cloudflare-eth.com",
    ],
    137: [
        "https://polygon-bor.publicnode.com",
        "https://polygon.llamarpc.com",
        "https://1rpc.io/matic",
        "https://polygon.meowrpc.com",
        "https://rpc-mainnet.matic.quiknode.pro",
    ],
}

# ERC-20 Transfer(address,address,uint256)
TRANSFER_TOPIC = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"

lock = threading.Lock()


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS claims (
                tx_hash TEXT PRIMARY KEY,
                chain_id INTEGER,
                amount_note TEXT,
                token TEXT,
                download_token TEXT UNIQUE,
                created_at REAL,
                downloads INTEGER DEFAULT 0
            )
            """
        )
        conn.commit()


def rpc(chain_id: int, method: str, params: list):
    last_err = None
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for url in RPCS.get(chain_id, []):
        try:
            req = Request(
                url,
                data=body,
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "BountyForgePay/1.0",
                },
                method="POST",
            )
            with urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode())
            if "error" in data:
                last_err = data["error"]
                continue
            return data.get("result")
        except Exception as e:  # noqa: BLE001
            last_err = e
            continue
    raise RuntimeError(f"RPC failed chain={chain_id}: {last_err}")


def norm_addr(a: str) -> str:
    return a.lower().replace("0x", "").rjust(64, "0")


def topic_to_addr(topic: str) -> str:
    t = topic.lower().replace("0x", "")
    return "0x" + t[-40:]


def parse_amount_hex(data_hex: str, decimals: int) -> float:
    h = data_hex[2:] if data_hex.startswith("0x") else data_hex
    if not h:
        return 0.0
    raw = int(h, 16)
    return raw / (10**decimals)


def verify_payment(tx_hash: str, chain_id: int) -> dict:
    if not tx_hash.startswith("0x") or len(tx_hash) != 66:
        raise ValueError("tx_hash must be 0x + 64 hex chars")

    receipt = rpc(chain_id, "eth_getTransactionReceipt", [tx_hash])
    if not receipt:
        raise ValueError("transaction not found / not yet mined")
    if receipt.get("status") not in ("0x1", 1, "0x01"):
        raise ValueError("transaction failed on-chain")

    tx = rpc(chain_id, "eth_getTransactionByHash", [tx_hash])
    if not tx:
        raise ValueError("transaction missing")

    receive = RECEIVE.lower()
    # Native ETH/MATIC payment
    to_addr = (tx.get("to") or "").lower()
    value_wei = int(tx.get("value") or "0x0", 16)
    if to_addr == receive and value_wei >= PRICE_ETH_WEI:
        return {
            "ok": True,
            "token": "NATIVE",
            "amount_note": f"{value_wei / 10**18:.6f} native",
            "from": tx.get("from"),
        }

    # ERC-20 Transfer logs to our address
    logs = receipt.get("logs") or []
    tokens = TOKENS.get(chain_id, {})
    for log in logs:
        topics = log.get("topics") or []
        if len(topics) < 3:
            continue
        if topics[0].lower() != TRANSFER_TOPIC:
            continue
        contract = (log.get("address") or "").lower()
        to_a = topic_to_addr(topics[2]).lower()
        if to_a != receive:
            continue
        for symbol, (addr, decimals) in tokens.items():
            if contract == addr.lower():
                amount = parse_amount_hex(log.get("data") or "0x0", decimals)
                if amount + 1e-9 >= PRICE_USDT:
                    return {
                        "ok": True,
                        "token": symbol,
                        "amount_note": f"{amount} {symbol}",
                        "from": topic_to_addr(topics[1]),
                    }
                raise ValueError(f"amount too low: {amount} {symbol} (need {PRICE_USDT})")

    raise ValueError(
        f"no qualifying payment to {RECEIVE} found in tx "
        f"(send ≥ {PRICE_USDT} USDT/USDC on Ethereum or Polygon, or enough native ETH)"
    )


def issue_token(tx_hash: str, chain_id: int, info: dict) -> str:
    with lock:
        with sqlite3.connect(DB_PATH) as conn:
            row = conn.execute(
                "SELECT download_token FROM claims WHERE tx_hash = ?", (tx_hash.lower(),)
            ).fetchone()
            if row:
                return row[0]
            token = secrets.token_urlsafe(24)
            conn.execute(
                "INSERT INTO claims (tx_hash, chain_id, amount_note, token, download_token, created_at, downloads) "
                "VALUES (?, ?, ?, ?, ?, ?, 0)",
                (
                    tx_hash.lower(),
                    chain_id,
                    info.get("amount_note", ""),
                    info.get("token", ""),
                    token,
                    time.time(),
                ),
            )
            conn.commit()
            return token


def page_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Buy BountyForge Premium — Crypto</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background:#0b1220; color:#e8eefc; margin:0; }}
    .wrap {{ max-width:720px; margin:0 auto; padding:2rem 1rem 4rem; }}
    .card {{ background:#121a2b; border:1px solid #243049; border-radius:14px; padding:1.25rem; margin:1rem 0; }}
    code, .addr {{ word-break:break-all; background:#0a101c; padding:.35rem .5rem; border-radius:8px; display:inline-block; }}
    input, select, button {{ font:inherit; padding:.65rem .75rem; border-radius:8px; border:1px solid #243049; width:100%; margin:.35rem 0; box-sizing:border-box; }}
    button {{ background:#5b8cff; color:#fff; border:none; font-weight:700; cursor:pointer; }}
    .muted {{ color:#9db0d0; }}
    .ok {{ color:#3dd68c; }}
    .err {{ color:#ff7b7b; }}
    a {{ color:#8eb6ff; }}
    h1 {{ margin-top:0; }}
  </style>
</head>
<body>
  <div class="wrap">
    <h1>BountyForge Premium — $19 in crypto</h1>
    <p class="muted">Automated on-chain checkout. Legal digital download. No bank account required for the buyer.</p>

    <div class="card">
      <h3>1) Send payment</h3>
      <p><strong>Amount:</strong> <span class="ok">{PRICE_USDT} USDT or USDC</span> (preferred on <strong>Polygon</strong> for low fees)</p>
      <p><strong>Receive address (EVM):</strong></p>
      <p class="addr" id="addr">{RECEIVE}</p>
      <p class="muted">Also accepts native ETH on Ethereum (≥ ~0.006 ETH equivalent floor). Same address for ETH / Polygon.</p>
      <p class="muted">Do <strong>not</strong> send from an exchange withdrawal if it might delay memo/tag issues — wallet-to-wallet is best.</p>
    </div>

    <div class="card">
      <h3>2) Claim download</h3>
      <label>Chain</label>
      <select id="chain">
        <option value="137">Polygon (recommended)</option>
        <option value="1">Ethereum mainnet</option>
      </select>
      <label>Transaction hash</label>
      <input id="tx" placeholder="0x..." />
      <button id="btn">Verify &amp; unlock download</button>
      <p id="msg" class="muted"></p>
      <p id="link"></p>
    </div>

    <div class="card">
      <h3>What you get</h3>
      <ul>
        <li>Extra report templates</li>
        <li>CVSS worksheet, 30-day bounty plan</li>
        <li>Client mini-SOW + freelance pricing ladder</li>
      </ul>
      <p class="muted">Free starter templates remain on <a href="https://github.com/zeeshanzzz788/bountyforge">GitHub</a>.</p>
    </div>
  </div>
  <script>
    const msg = document.getElementById('msg');
    const link = document.getElementById('link');
    document.getElementById('btn').onclick = async () => {{
      msg.textContent = 'Verifying on-chain...';
      msg.className = 'muted';
      link.innerHTML = '';
      const body = {{
        tx_hash: document.getElementById('tx').value.trim(),
        chain_id: parseInt(document.getElementById('chain').value, 10)
      }};
      try {{
        const r = await fetch('/api/claim', {{
          method: 'POST',
          headers: {{'Content-Type':'application/json'}},
          body: JSON.stringify(body)
        }});
        const j = await r.json();
        if (!r.ok) throw new Error(j.error || 'claim failed');
        msg.textContent = 'Payment verified: ' + j.amount_note;
        msg.className = 'ok';
        link.innerHTML = '<a href="'+j.download_url+'">Download BountyForge Premium ZIP</a>';
      }} catch (e) {{
        msg.textContent = e.message || String(e);
        msg.className = 'err';
      }}
    }};
  </script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    server_version = "BountyForgePay/1.0"

    def log_message(self, fmt: str, *args) -> None:
        print("[%s] %s" % (self.log_date_time_string(), fmt % args))

    def _cors(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_HEAD(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in ("/", "/index.html", "/buy", "/api/info", "/health"):
            self.send_response(200)
            self._cors()
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/health":
            self._json(200, {"ok": True, "receive": RECEIVE})
            return
        if parsed.path in ("/", "/index.html", "/buy"):
            body = page_html().encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self._cors()
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/api/info":
            payload = {
                "receive_address": RECEIVE,
                "price_usdt": PRICE_USDT,
                "chains": ["polygon:137", "ethereum:1"],
                "assets": ["USDT", "USDC", "ETH(native floor)"],
                "product": "BountyForge Premium",
            }
            self._json(200, payload)
            return

        if parsed.path.startswith("/download/"):
            token = parsed.path.split("/download/", 1)[1].strip("/")
            self._download(token)
            return

        self._json(404, {"error": "not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            data = json.loads(raw.decode() or "{}")
        except json.JSONDecodeError:
            self._json(400, {"error": "invalid json"})
            return

        if parsed.path == "/api/claim":
            try:
                tx_hash = (data.get("tx_hash") or "").strip()
                chain_id = int(data.get("chain_id") or 137)
                if chain_id not in RPCS:
                    raise ValueError("unsupported chain_id")
                info = verify_payment(tx_hash, chain_id)
                token = issue_token(tx_hash, chain_id, info)
                self._json(
                    200,
                    {
                        "ok": True,
                        "amount_note": info.get("amount_note"),
                        "token": info.get("token"),
                        "download_url": f"/download/{token}",
                        "download_token": token,
                    },
                )
            except Exception as e:  # noqa: BLE001
                self._json(400, {"error": str(e)})
            return

        self._json(404, {"error": "not found"})

    def _json(self, code: int, obj: dict) -> None:
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self._cors()
        self.end_headers()
        self.wfile.write(body)

    def _download(self, token: str) -> None:
        if not ZIP_PATH.exists():
            self._json(500, {"error": "product file missing on server"})
            return
        with sqlite3.connect(DB_PATH) as conn:
            row = conn.execute(
                "SELECT downloads FROM claims WHERE download_token = ?", (token,)
            ).fetchone()
            if not row:
                self._json(403, {"error": "invalid download token"})
                return
            if row[0] >= 10:
                self._json(403, {"error": "download limit reached for this payment"})
                return
            conn.execute(
                "UPDATE claims SET downloads = downloads + 1 WHERE download_token = ?",
                (token,),
            )
            conn.commit()
        data = ZIP_PATH.read_bytes()
        # integrity header
        sha = hashlib.sha256(data).hexdigest()
        self.send_response(200)
        self.send_header("Content-Type", "application/zip")
        self.send_header(
            "Content-Disposition", 'attachment; filename="bountyforge-premium.zip"'
        )
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-SHA256", sha)
        self._cors()
        self.end_headers()
        self.wfile.write(data)


def main() -> None:
    if not ZIP_PATH.exists():
        raise SystemExit(f"Missing product zip: {ZIP_PATH}")
    init_db()
    httpd = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"BountyForge pay server on http://{HOST}:{PORT}")
    print(f"Receive: {RECEIVE}")
    print(f"Price: {PRICE_USDT} USDT/USDC")
    httpd.serve_forever()


if __name__ == "__main__":
    main()
