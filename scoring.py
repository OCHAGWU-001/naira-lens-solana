"""Transparent risk scoring for Solana long-tail pools. Analytics only, not financial advice."""
from datetime import datetime, timezone

def _f(v, default=0.0):
    try: return float(v)
    except (TypeError, ValueError): return default

def shield_score(pool, now=None):
    now = now or datetime.now(timezone.utc)
    liq=_f(pool.get("liquidity_usd")); vol=_f(pool.get("volume_24h_usd"))
    change=abs(_f(pool.get("price_change_24h"))); txns=int(_f(pool.get("txns_24h")))
    age_h=pool.get("age_hours")
    if age_h is None and pool.get("created_at"):
        try:
            created=datetime.fromisoformat(str(pool["created_at"]).replace("Z","+00:00"))
            age_h=max(0,(now-created).total_seconds()/3600)
        except ValueError: age_h=0
    age_h=_f(age_h)
    flags=[]; parts={}
    parts["liquidity"]=30 if liq>=500_000 else 24 if liq>=100_000 else 16 if liq>=25_000 else 8 if liq>=5_000 else 2
    if liq<25_000: flags.append("Thin liquidity — exits may slip badly")
    ratio=(vol/liq) if liq else 0
    parts["activity"]=20 if 0.05<=ratio<=1.5 else 14 if ratio<=3 else 6 if ratio>0 else 2
    if ratio>3: flags.append("Volume is >3× liquidity — possible wash/manipulation")
    if ratio<0.01: flags.append("Very low trading activity")
    parts["age"]=20 if age_h>=720 else 16 if age_h>=168 else 10 if age_h>=24 else 5 if age_h>=1 else 2
    if age_h<24: flags.append("Pool under 24h old — highest rug/scam window")
    parts["stability"]=15 if change<20 else 10 if change<50 else 5 if change<100 else 1
    if change>=50: flags.append(f"Extreme 24h move ({change:.0f}%)")
    parts["trades"]=15 if txns>=500 else 11 if txns>=100 else 6 if txns>=20 else 2
    if txns<20: flags.append("Few trades in 24h")
    score=sum(parts.values())
    label="Stronger" if score>=75 else "Mixed" if score>=55 else "Risky" if score>=35 else "Danger"
    return {"score":score,"label":label,"parts":parts,"flags":flags,"age_hours":round(age_h,1),"volume_liquidity_ratio":round(ratio,3)}
