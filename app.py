#!/usr/bin/env python3
"""NairaLens Solana — CoinGecko Long Tail hackathon entry.
Stdlib only. API key (optional) stays server-side.
Live data: CoinGecko Analyst/Demo onchain API if COINGECKO_API_KEY set,
otherwise CoinGecko's keyless GeckoTerminal public API. Solana wallet lookup
is read-only public RPC (paste a public address; never a seed/private key).
"""
import json, os, re, time, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from scoring import shield_score

ROOT=os.path.dirname(os.path.abspath(__file__)); CACHE={}
SAMPLE=[{"name":"SAMPLE / SOL","symbol":"SAMPLE","mint":"SampleMint1111111111111111111111111111111","pool":"SamplePool1111111111111111111111111111111","price_usd":0.042,"price_change_24h":18.4,"liquidity_usd":184000,"volume_24h_usd":92000,"market_cap_usd":4200000,"fdv_usd":8400000,"txns_24h":842,"created_at":"2026-11-20T00:00:00Z","dex":"sample-dex"},
{"name":"DEMO2 / SOL","symbol":"DEMO2","mint":"DemoMint222222222222222222222222222222222","pool":"DemoPool222222222222222222222222222222222","price_usd":0.00031,"price_change_24h":142,"liquidity_usd":8200,"volume_24h_usd":61000,"market_cap_usd":310000,"fdv_usd":310000,"txns_24h":96,"created_at":"2026-12-11T18:00:00Z","dex":"sample-dex"}]

def fetch_json(url, headers=None, data=None, timeout=12):
    req=urllib.request.Request(url,headers={"Accept":"application/json","User-Agent":"NairaLens/1.0",**(headers or {})},data=data)
    with urllib.request.urlopen(req,timeout=timeout) as r: return json.loads(r.read())

def cached(key, ttl, fn):
    hit=CACHE.get(key)
    if hit and time.time()-hit[0]<ttl: return hit[1]
    val=fn(); CACHE[key]=(time.time(),val); return val

def normalize(payload):
    included={x.get("id"):x for x in payload.get("included",[])}
    out=[]
    for item in payload.get("data",[]):
        a=item.get("attributes",{}); rel=item.get("relationships",{})
        base_id=((rel.get("base_token") or {}).get("data") or {}).get("id","")
        base=(included.get(base_id) or {}).get("attributes",{})
        mint=base_id.split("_",1)[-1] if "_" in base_id else base.get("address","")
        tx=(a.get("transactions") or {}).get("h24") or {}
        pool={"name":a.get("name") or base.get("name") or "Unknown pool","symbol":base.get("symbol") or (a.get("name","?").split("/")[0].strip()),
        "mint":mint,"pool":a.get("address") or item.get("id",""),"price_usd":a.get("base_token_price_usd"),
        "price_change_24h":((a.get("price_change_percentage") or {}).get("h24")),"liquidity_usd":a.get("reserve_in_usd"),
        "volume_24h_usd":((a.get("volume_usd") or {}).get("h24")),"market_cap_usd":a.get("market_cap_usd"),"fdv_usd":a.get("fdv_usd"),
        "txns_24h":(tx.get("buys") or 0)+(tx.get("sells") or 0),"created_at":a.get("pool_created_at"),
        "dex":(((rel.get("dex") or {}).get("data") or {}).get("id") or "")}
        pool["shield"]=shield_score(pool); out.append(pool)
    return out

def pools(kind):
    kind="new_pools" if kind=="new" else "trending_pools"
    key=os.environ.get("COINGECKO_API_KEY","").strip(); ktype=os.environ.get("COINGECKO_KEY_TYPE","pro").lower()
    def load():
        if key:
            if ktype=="demo": url=f"https://api.coingecko.com/api/v3/onchain/networks/solana/{kind}?include=base_token,dex"; hdr={"x-cg-demo-api-key":key}
            else: url=f"https://pro-api.coingecko.com/api/v3/onchain/networks/solana/{kind}?include=base_token,dex"; hdr={"x-cg-pro-api-key":key}
            source="CoinGecko API (keyed)"
        else:
            url=f"https://api.geckoterminal.com/api/v2/networks/solana/{kind}?include=base_token,dex"; hdr={}; source="CoinGecko keyless GeckoTerminal API"
        return {"source":source,"live":True,"pools":normalize(fetch_json(url,hdr))}
    try: return cached(kind,60,load)
    except Exception as e:
        sample=[]
        for p in SAMPLE: q=dict(p); q["shield"]=shield_score(q); sample.append(q)
        return {"source":f"Sample fallback (live fetch failed: {type(e).__name__})","live":False,"pools":sample}

def fx():
    def load():
        d=fetch_json("https://api.coingecko.com/api/v3/simple/price?ids=solana&vs_currencies=usd,ngn")
        s=d["solana"]; return {"sol_usd":s["usd"],"sol_ngn":s["ngn"],"usd_ngn":s["ngn"]/s["usd"],"live":True}
    try: return cached("fx",120,load)
    except Exception: return {"sol_usd":None,"sol_ngn":None,"usd_ngn":None,"live":False}

def wallet(address):
    if not re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}",address or ""): raise ValueError("Enter a valid Solana public address (32–44 base58 characters). Never enter a seed phrase or private key.")
    rpc=os.environ.get("SOLANA_RPC_URL","https://api.mainnet-beta.solana.com")
    def call(method,params):
        body=json.dumps({"jsonrpc":"2.0","id":1,"method":method,"params":params}).encode()
        d=fetch_json(rpc,{"Content-Type":"application/json"},body)
        if "error" in d: raise RuntimeError(str(d["error"])[:200])
        return d["result"]
    bal=call("getBalance",[address])["value"]/1e9
    tokens=[]
    for prog in ["TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA","TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb"]:
        try:
            res=call("getTokenAccountsByOwner",[address,{"programId":prog},{"encoding":"jsonParsed"}])
            for acc in res.get("value",[]):
                info=acc["account"]["data"]["parsed"]["info"]; amt=info["tokenAmount"]
                if float(amt.get("uiAmount") or 0)>0: tokens.append({"mint":info["mint"],"amount":amt.get("uiAmountString"),"decimals":amt.get("decimals")})
        except Exception: pass
    return {"address":address,"sol":bal,"tokens":tokens[:50],"token_count":len(tokens),"note":"Read-only public RPC lookup. No wallet connection, no signing."}

def mint_info(address):
    if not re.fullmatch(r"[1-9A-HJ-NP-Za-km-z]{32,44}",address or ""): raise ValueError("Enter a valid Solana mint address.")
    rpc=os.environ.get("SOLANA_RPC_URL","https://api.mainnet-beta.solana.com")
    body=json.dumps({"jsonrpc":"2.0","id":1,"method":"getAccountInfo","params":[address,{"encoding":"jsonParsed"}]}).encode()
    d=fetch_json(rpc,{"Content-Type":"application/json"},body)
    val=(d.get("result") or {}).get("value")
    if not val: return {"mint":address,"found":False}
    info=((val.get("data") or {}).get("parsed") or {}).get("info") or {}
    return {"mint":address,"found":True,"owner_program":val.get("owner"),"decimals":info.get("decimals"),"supply":info.get("supply"),"mint_authority":info.get("mintAuthority"),"freeze_authority":info.get("freezeAuthority"),"mint_revoked":info.get("mintAuthority") is None,"freeze_revoked":info.get("freezeAuthority") is None,"note":"Revoked authorities reduce one risk; they do not guarantee safety."}

class H(SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a,directory=os.path.join(ROOT,"static"),**k)
    def send_json(self,obj,code=200):
        b=json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type","application/json"); self.send_header("X-Content-Type-Options","nosniff"); self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path); q=parse_qs(u.query)
        try:
            if u.path=="/api/pools": return self.send_json(pools(q.get("kind",["trending"])[0]))
            if u.path=="/api/fx": return self.send_json(fx())
            if u.path=="/api/wallet": return self.send_json(wallet(q.get("address",[""])[0].strip()))
            if u.path=="/api/mint": return self.send_json(mint_info(q.get("address",[""])[0].strip()))
            if u.path=="/api/health": return self.send_json({"ok":True,"app":"NairaLens Solana"})
        except ValueError as e: return self.send_json({"error":str(e)},400)
        except Exception as e: return self.send_json({"error":f"{type(e).__name__}: {e}"},502)
        if u.path=="/": self.path="/index.html"
        return super().do_GET()
    def end_headers(self):
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        super().end_headers()
    def log_message(self,*a): pass

if __name__=="__main__":
    port=int(os.environ.get("PORT","8000")); print(f"NairaLens http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0",port),H).serve_forever()
