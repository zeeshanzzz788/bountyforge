#!/usr/bin/env python3
"""Scaffold a professional bug bounty report from templates."""

from __future__ import annotations

import argparse
import re
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates"

VULN_MAP = {
    "idor": "01-idor.md",
    "xss": "02-xss-reflected.md",
    "ssrf": "03-ssrf.md",
    "auth": "04-auth-bypass.md",
    "sqli": "05-sqli.md",
    "csrf": "06-csrf.md",
    "race": "07-race-condition.md",
    "info": "08-info-disclosure.md",
    "generic": "00-generic.md",
}


def slug(s: str) -> str:
    s = s.lower().strip()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "report"


def main() -> None:
    p = argparse.ArgumentParser(description="Scaffold a bounty report")
    p.add_argument("--vuln", default="generic", choices=sorted(VULN_MAP))
    p.add_argument("--program", required=True, help="Program name")
    p.add_argument("--asset", default="", help="Affected asset / URL")
    p.add_argument("--title", default="", help="Optional report title")
    p.add_argument("--out", default="./reports", help="Output directory")
    args = p.parse_args()

    src = TEMPLATES / VULN_MAP[args.vuln]
    if not src.exists():
        raise SystemExit(f"Template missing: {src}")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    name = f"{date.today().isoformat()}-{slug(args.program)}-{args.vuln}.md"
    dest = out_dir / name

    text = src.read_text(encoding="utf-8")
    title = args.title or f"{args.vuln.upper()} on {args.asset or args.program}"
    replacements = {
        "{{TITLE}}": title,
        "{{PROGRAM}}": args.program,
        "{{ASSET}}": args.asset or "TBD",
        "{{DATE}}": date.today().isoformat(),
        "{{SEVERITY}}": "TBD",
        "{{CVSS}}": "TBD",
    }
    for k, v in replacements.items():
        text = text.replace(k, v)

    dest.write_text(text, encoding="utf-8")
    # Copy evidence folder stub
    evidence = dest.with_suffix("").as_posix() + "-evidence"
    Path(evidence).mkdir(exist_ok=True)
    (Path(evidence) / "README.txt").write_text(
        "Put screenshots, request/response redacted logs, and PoC notes here.\n",
        encoding="utf-8",
    )
    print(f"Wrote {dest}")
    print(f"Evidence folder: {evidence}")


if __name__ == "__main__":
    main()
