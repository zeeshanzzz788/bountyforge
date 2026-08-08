# How BountyForge Premium is sold ($0 investment, crypto)

## Live automated path (no Gumroad / no bank)

| Item | Value |
|------|--------|
| Checkout | http://85.208.51.234:8890/ |
| Receive wallet | `0x058556B3bfCb2DDBCF18B0F35673BDe254eCD965` |
| Price | **19 USDC** preferred on **Base** (8453) |
| Also accepted | USDT/USDC on Polygon (137) or Ethereum (1); ETH floor on mainnet |
| Delivery | On-chain verify → one-time download token |
| Service | `bountyforge-pay.service` on this VPS |
| Private key | `/root/projects/bountyforge/secrets/receive_wallet.json` (mode 600, not in git) |
| Health | `GET /health` · product info `GET /api/info` |

### Buyer steps
1. Send **19 USDC** to the address on **Base** (preferred; wallet-to-wallet).
2. Open checkout URL, confirm chain is **Base**, paste tx hash.
3. Download ZIP (token is one-time / rate-limited).

### Operator steps (withdraw)
1. Import private key into a secure company wallet / multisig when ready to cash out.
2. Bridge/swap to fiat via a licensed exchange **under company KYC** when desired.
3. Never commit or paste the private key into chat/git.

## Optional fiat mirrors (still free)

Gumroad / Payhip / Ko-fi remain optional if you later want card checkout.
