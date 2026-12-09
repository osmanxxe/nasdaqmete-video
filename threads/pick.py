#!/usr/bin/env python3
"""Günün %50+ yükselen hisselerini bulur (Yahoo screener'lar), büyük şirketleri eler.
Kullanım: python3 threads/pick.py [--min 50] [--dislari AGXI,MOD]
Çıktı: JSON listesi, yüzdeye göre azalan: symbol, pct, price, mcap, name."""
import json, argparse, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("--min", type=float, default=50); ap.add_argument("--dislari", default=""); ap.add_argument("--hafta", action="store_true", help="5 işlem günlük yükselişe göre seç")
a = ap.parse_args(); ex = {x.strip().upper() for x in a.dislari.split(",") if x.strip()}
seen = {}; seen_all = {}
for scr in ["day_gainers", "small_cap_gainers", "aggressive_small_caps", "most_actives", "growth_technology_stocks", "undervalued_growth_stocks"]:
    try:
        req = urllib.request.Request(f"https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?scrIds={scr}&count=100", headers={"User-Agent": "Mozilla/5.0"})
        for q in json.load(urllib.request.urlopen(req, timeout=20))["finance"]["result"][0]["quotes"]:
            pct = q.get("regularMarketChangePercent") or 0; px = q.get("regularMarketPrice") or 0; mc = q.get("marketCap") or 0
            seen_all[q["symbol"]] = {"px": px, "mc": mc, "name": q.get("shortName") or q.get("longName")}
            if q["symbol"] in ex or "." in q["symbol"] or pct < a.min or px < 0.10 or mc > 2e11: continue
            seen[q["symbol"]] = {"symbol": q["symbol"], "pct": round(pct, 1), "price": px, "mcap": mc, "name": q.get("shortName") or q.get("longName")}
    except Exception as e:
        print("uyarı:", scr, e, file=__import__("sys").stderr)
if a.hafta:
    # aday havuzu: günlük listeler + en aktifler + küçük/agresif listeler; 5 günlük değişimi grafikten hesapla
    pool = dict(seen_all)
    out = {}
    for sym, q in pool.items():
        if sym in ex or "." in sym or q["px"] < 0.10 or q["mc"] > 2e11: continue
        try:
            req = urllib.request.Request(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d", headers={"User-Agent": "Mozilla/5.0"})
            cl = [c for c in json.load(urllib.request.urlopen(req, timeout=20))["chart"]["result"][0]["indicators"]["quote"][0]["close"] if c]
            if len(cl) < 6: continue
            pct = (cl[-1] / cl[-6] - 1) * 100
            if pct >= a.min: out[sym] = {"symbol": sym, "pct": round(pct, 1), "price": cl[-1], "mcap": q["mc"], "name": q["name"], "hafta": True}
        except Exception as e:
            pass
    seen = out
print(json.dumps(sorted(seen.values(), key=lambda x: -x["pct"]), ensure_ascii=False))
