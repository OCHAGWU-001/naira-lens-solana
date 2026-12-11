import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'))
from scoring import shield_score
def test_strong():
 s=shield_score({"liquidity_usd":900000,"volume_24h_usd":300000,"price_change_24h":5,"txns_24h":2000,"age_hours":2000}); assert s["score"]>=90 and not s["flags"]
def test_danger():
 s=shield_score({"liquidity_usd":1000,"volume_24h_usd":50000,"price_change_24h":300,"txns_24h":3,"age_hours":0.2}); assert s["label"]=="Danger" and len(s["flags"])>=4
def test_bounds():
 s=shield_score({}); assert 0<=s["score"]<=100
