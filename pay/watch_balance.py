#!/usr/bin/env python3
"""Poll receive wallet balances and append to sales log if non-zero."""

from __future__ import annotations

import json
import time
from pathlib import Path
from urllib.request import Request, urlopen

ADDR = Path(__file__).with_name("PUBLIC_ADDRESS.txt").read_text().strip()
LOG = Path("/var/lib/bountyforge/balance.log")
LOG.parent.mkdir(parents=True, exist_ok=True)

USDT_POLY = "0xc2132D05D31c914a87C6611C10748AEb04B58e8F"
USDT_ETH = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
# balanceOf(address)
SEL = "0x70a08231"


def rpc(url: str, method: str, params: list):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "BountyForgeWatch/1.0"},
        method="POST",
    )
    with urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode())
    if "error" in data:
        raise RuntimeError(data["error"])
    return data["result"]


def eth_call(rpc_url: str, to: str, data: str) -> str:
    return rpc(rpc_url, "eth_call", [{"to": to, "data": data}, "latest"])


def balance_of(rpc_url: str, token: str, holder: str) -> int:
    data = SEL + holder.lower().replace("0x", "").rjust(64, "0")
    out = eth_call(rpc_url, token, data)
    return int(out, 16)


def native(rpc_url: str, holder: str) -> int:
    return int(rpc(rpc_url, "eth_getBalance", [holder, "latest"]), 16)


def main() -> None:
    poly = "https://polygon-bor.publicnode.com"
    eth = "https://ethereum.publicnode.com"
    row = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "address": ADDR,
        "polygon_matic_wei": native(poly, ADDR),
        "polygon_usdt": balance_of(poly, USDT_POLY, ADDR) / 1e6,
        "eth_wei": native(eth, ADDR),
        "eth_usdt": balance_of(eth, USDT_ETH, ADDR) / 1e6,
    }
    line = json.dumps(row)
    print(line)
    with LOG.open("a") as f:
        f.write(line + "\n")
    # If any USDT received, note it
    total_usdt = row["polygon_usdt"] + row["eth_usdt"]
    if total_usdt > 0:
        print(f"INCOME_DETECTED usdt_total={total_usdt}")


if __name__ == "__main__":
    main()
