# BountyForge

**Zero-cost security research toolkit** — professional bug-bounty report templates, severity guides, API checklists, and freelance security-service packages.

Built for researchers and freelancers who need **bounty-ready reports** and **client-ready security offers** without buying expensive template packs.

## What's free (this repo)

| Path | Description |
|------|-------------|
| `templates/` | HackerOne/Bugcrowd-style report templates (Markdown) |
| `checklists/` | Web, API, auth, and mobile recon checklists |
| `freelance/` | Service SKUs + proposal / Fiverr gig copy you can post for free |
| `scripts/report_scaffold.py` | CLI: scaffold a new report folder in seconds |

## Premium pack (for sale — $19)

Contents in `premium/` (zip for Gumroad / Payhip / Ko-fi):

- 20 industry-style report templates (IDOR, XSS, SSRF, auth bypass, race, cache, mass assignment…)
- CVSS 3.1 quick calculator worksheet
- Client pentest mini-SOW + invoice outline
- “First 30 days bounty plan” workbook
- Full freelance pricing ladder

**Publish steps (0$ platforms):** see [docs/SELL.md](docs/SELL.md)

## Quick start

```bash
# Scaffold a new report
python3 scripts/report_scaffold.py \
  --vuln idor \
  --program "Example H1" \
  --asset "https://api.example.com" \
  --out ./reports

# Open the generated Markdown and fill placeholders
```

## Demo / sales landing

Static page: open `docs/index.html` or host on GitHub Pages after push.

## License

- Free folder content: **MIT** (use commercially, attribute appreciated)
- `premium/` sale pack: **commercial license for buyers** (see `premium/LICENSE-BUYER.txt`)

## Author

Zeeshan · security research + full-stack  
GitHub: [zeeshanzzz788](https://github.com/zeeshanzzz788)

---

### Support / buy (crypto — automated)

**Premium Pack = 19 USDC** (preferred on **Base**, chain id `8453`) · also USDT/USDC on Polygon / Ethereum.

| | |
|--|--|
| **Checkout (auto delivery)** | http://85.208.51.234:8890/ |
| **Landing** | https://zeeshanzzz788.github.io/bountyforge/ |
| **Receive address (EVM)** | `0x058556B3bfCb2DDBCF18B0F35673BDe254eCD965` |
| **Preferred** | **19 USDC on Base** (low fees, default on checkout) |
| **Also accepted** | USDT/USDC on Polygon or Ethereum; native ETH floor on mainnet |

**Buyer flow**
1. Send **exactly 19 USDC** to the receive address on **Base** (wallet-to-wallet).
2. Open [checkout](http://85.208.51.234:8890/), leave chain on **Base**, paste tx hash.
3. ZIP unlocks automatically (one-time download token).

- Free: star this repo, use the templates
- Paid: Premium Pack via crypto checkout above
