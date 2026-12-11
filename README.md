# ₦◎ NairaLens Solana — Long-Tail Risk Shield

**Built during the CoinGecko × Superteam “Long Tail” hackathon (1–15 Dec 2026) by Isaac Ochagwu Ijachi (@OCHAGWU001), Nigeria.**

Nigerian traders meet Solana's long tail through hype posts priced in dollars. NairaLens translates that market into naira and puts a transparent risk shield in front of every token — before the hype.

- GitHub: https://github.com/OCHAGWU-001/naira-lens-solana
- Superteam Earn: https://superteam.fun/earn/t/ochagwu001
- Demo video: `demo/naira-lens-demo.mp4` (40s, narrated)

![NairaLens desktop — live CoinGecko data, 11 Dec 2026](screenshots/desktop.png)
![NairaLens mobile — live CoinGecko data, 11 Dec 2026](screenshots/mobile.png)

## What it does
- **Live Solana long-tail radar** — trending and newly created DEX pools from the CoinGecko API (Analyst/Demo key) or CoinGecko's keyless GeckoTerminal API.
- **Prices in naira** — every token priced in USD *and* ₦ using CoinGecko SOL/NGN.
- **Shield Score (0–100)** — fully transparent heuristic: liquidity (30), volume/liquidity activity sanity (20), pool age (20), 24h stability (15), trade count (15), with plain-English red flags (thin liquidity, wash-volume pattern, brand-new pool, extreme moves).
- **Solana authority check** — one click checks a mint's mint/freeze authority on Solana mainnet RPC (revoked = one less rug lever).
- **Read-only wallet check** — paste any *public* Solana address to see SOL + SPL/Token-2022 balances via public RPC. No wallet connection, no signing, never a seed phrase.
- **Sort + filter** — by Shield Score, liquidity, volume, pool age or 24h move; search symbol/name/mint.
- **Score breakdown bars** — every component shown per token, no black box.
- **Watchlist + X draft generator** — star tokens locally; generate a factual, DYOR-labelled post draft for X.
- **Honest data labelling** — UI banner states live vs sample fallback; sample data is fictional and clearly marked.

## How CoinGecko API is used
- `GET /onchain/networks/solana/trending_pools` and `/new_pools` (keyed: Analyst `pro-api.coingecko.com` + `x-cg-pro-api-key`, or Demo `api.coingecko.com` + `x-cg-demo-api-key`; keyless fallback: `api.geckoterminal.com/api/v2/...`) with `include=base_token,dex` — price, 24h change, liquidity/reserve, volume, market cap/FDV, transactions, pool age, mint, DEX.
- `GET /simple/price?ids=solana&vs_currencies=usd,ngn` — naira conversion.
- Key stays server-side in an env var; responses cached 60–120s to respect rate limits.

## How Solana is used
- All market data is Solana DEX pools/tokens (mints shown for verification).
- Solana mainnet JSON-RPC (`getAccountInfo`, `getBalance`, `getTokenAccountsByOwner` for SPL + Token-2022) powers authority and wallet checks. Read-only only.

## Run it (30 seconds, no dependencies)
Requires Python 3.10+. Stdlib only.
```bash
python3 app.py            # http://localhost:8000  (keyless live data)
# With a CoinGecko key (Analyst hackathon key or free Demo key):
COINGECKO_API_KEY=CG-xxxx python3 app.py                 # Analyst/Pro
COINGECKO_API_KEY=CG-xxxx COINGECKO_KEY_TYPE=demo python3 app.py
```
Tests: `python3 -c "import tests.test_scoring as t; t.test_strong(); t.test_danger(); t.test_bounds(); print('ok')"`

## Safety / honesty
Analytics and education only — **not financial advice**. Shield Score is a heuristic, not a safety guarantee. Always verify a mint against official project sources. Never enter a seed phrase or private key anywhere in this app (it never asks).

## Roadmap
Holder-concentration via CoinGecko token info, price alerts, Telegram/X bot delivery, Hausa/Yoruba/Igbo/Pidgin explanations.
