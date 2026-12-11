# Ready-to-submit draft — Long Tail (Superteam Earn)
Track suggestion: **Analytics, Data & Media** (alt: Consumer Apps). Submit ONE track unless rules allow multiple — verify on listing.
Deadline: **15 Dec 2026, 23:59 UTC** (= 16 Dec 00:59 WAT). CoinGecko Analyst access: **registered 11 Dec 2026** (confirmation received; key by email).

- Project name: NairaLens Solana — Long-Tail Risk Shield
- Builder: Isaac Ochagwu Ijachi · X: @OCHAGWU001 · Nigeria
- Superteam Earn profile: https://superteam.fun/earn/t/ochagwu001
- GitHub repo: https://github.com/OCHAGWU-001/naira-lens-solana (public; code push pending)
- Demo video (≤3 min): `demo/naira-lens-demo.mp4` (40s narrated, ready to upload to YouTube/Loom/X)
- Live demo URL: [optional — deploy or localhost in video]

## Description (paste-ready)
NairaLens Solana helps Nigerian and African traders read Solana's long tail safely. It streams trending and newly created Solana DEX pools from the CoinGecko API, prices every token in naira (CoinGecko SOL/NGN), and scores each pool with a transparent 0–100 Shield Score (liquidity, volume/liquidity sanity, pool age, 24h stability, trade count) with plain-English red flags. One click checks mint/freeze authority on Solana mainnet RPC; a read-only wallet lookup shows SOL and token balances for any public address — no wallet connection or signing. Built during the hackathon (Dec 2026), stdlib Python, runs keyless or with a CoinGecko Analyst/Demo key. Analytics only, not financial advice.

## Role of CoinGecko API
Core data layer: onchain Solana trending/new pools (price, change, liquidity, volume, mcap/FDV, txns, age, mint) + SOL/USD/NGN pricing. Server-side key, cached.

## How it uses Solana
Solana DEX pool/token data throughout; mainnet RPC getAccountInfo (mint/freeze authority), getBalance and getTokenAccountsByOwner (SPL + Token-2022) for read-only checks.

## Remaining steps
1. Push code to the public GitHub repo above.
2. Upload `demo/naira-lens-demo.mp4`, paste link in submission form.
3. Add CoinGecko Analyst key from email as env var when it arrives (app works keyless meanwhile).
4. Solana wallet address for prize payout if asked (public address only — never seed/private key).
5. Isaac confirms eligibility/terms personally on Superteam Earn.
