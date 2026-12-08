#!/usr/bin/env python3
"""Günün %50+ yükselen hisselerini bulur (Yahoo screener'lar), büyük şirketleri eler.
Kullanım: python3 threads/pick.py [--min 50] [--dislari AGXI,MOD]
Çıktı: JSON listesi, yüzdeye göre azalan: symbol, pct, price, mcap, name."""
import json, argparse, urllib.request
ap = argparse.ArgumentParser(); ap.add_argument("--min", type=float, default=50); ap.add_argument("--dislari", default="")
a = ap.parse_args(); ex = {x.strip().upper() for x in a.dislari.split(",") if x.strip()}
seen = {}
for scr in ["day_gainers", "small_cap_gainers", "aggressive_small_caps"]:
    try:
        req = urllib.request.Request(f"https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?scrIds={scr}&count=100", headers={"User-Agent": "Mozilla/5.0"})
        for q in json.load(urllib.request.urlopen(req, timeout=20))["finance"]["result"][0]["quotes"]:
            pct = q.get("regularMarketChangePercent") or 0; px = q.get("regularMarketPrice") or 0; mc = q.get("marketCap") or 0
            if q["symbol"] in ex or "." in q["symbol"] or pct < a.min or px < 0.10 or mc > 2e11: continue
            seen[q["symbol"]] = {"symbol": q["symbol"], "pct": round(pct, 1), "price": px, "mcap": mc, "name": q.get("shortName") or q.get("longName")}
    except Exception as e:
        print("uyarı:", scr, e, file=__import__("sys").stderr)
print(json.dumps(sorted(seen.values(), key=lambda x: -x["pct"]), ensure_ascii=False))
