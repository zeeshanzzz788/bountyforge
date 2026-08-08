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

### Support / buy

When the store link is live, it will appear here and on the landing page.

- Free: star this repo, use the templates
- Paid: Premium Pack ($19) — [set up in SELL.md]
