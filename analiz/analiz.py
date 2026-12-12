#!/usr/bin/env python3
"""Buffer list_posts (includeMetrics) çıktısından kanal raporu üretir.
Kullanım: python3 analiz/analiz.py POSTS.json   (yalnızca nasdaqmete hesabı)"""
import json, sys, statistics as st, datetime as dt, pathlib

IDS = {"instagram": "6b1496888541f09ecb5daea3", "threads": "6b17ce4f5ead0a865d5663c8"}
raw = json.load(open(sys.argv[1], encoding="utf-8"))
if isinstance(raw, list):                       # bağlayıcı çıktısı [{type,text}]
    raw = json.loads(raw[0]["text"])
posts = [e["node"] for e in raw["edges"]]
now = dt.datetime.now(dt.timezone.utc)
ist = dt.timezone(dt.timedelta(hours=3))
out = [f"# Rapor {now.astimezone(ist):%Y-%m-%d %H:%M}", "Yalnızca en az 24 saatlik gönderiler sayılır.", ""]

for name, cid in IDS.items():
    rows = []
    errors = 0
    for p in posts:
        if p.get("channelId") != cid:
            continue
        if p["status"] == "error":
            errors += 1
            continue
        t = dt.datetime.fromisoformat(p["dueAt"].replace("Z", "+00:00"))
        if (now - t).total_seconds() < 86400:
            continue
        m = {x["type"]: x["value"] for x in p.get("metrics") or []}
        rows.append((t, m, (p.get("text") or "").split("\n")[0][:60]))
    rows.sort(key=lambda r: r[0])
    out.append(f"## {name}: {len(rows)} gönderi, hatalı {errors}")
    if not rows:
        out.append("")
        continue
    med = st.median(r[1].get("views", 0) for r in rows)
    def mean(rs, k):
        return st.mean(r[1].get(k, 0) for r in rs) if rs else 0
    for label, rs in (("son 4", rows[-4:]), ("önceki", rows[:-4])):
        if rs:
            out.append(f"- {label}: izlenme {mean(rs,'views'):.0f}, ort. izlenme sn {mean(rs,'averageTimeWatched'):.1f}, "
                       f"paylaşım {mean(rs,'shares'):.2f}, kaydetme {mean(rs,'saves'):.2f}, yorum {mean(rs,'comments'):.2f}")
    out.append(f"- medyan izlenme: {med:.0f}")
    out += ["", "| tarih (TR) | izlenme | x medyan | ort. sn | ilk satır |", "|---|---|---|---|---|"]
    for t, m, first in rows[-14:]:
        x = m.get("views", 0) / med if med else 0
        out.append(f"| {t.astimezone(ist):%m-%d %H:%M} | {m.get('views',0):.0f} | {x:.1f} | "
                   f"{m.get('averageTimeWatched',0):.1f} | {first.replace('|','/')} |")
    out.append("")
pathlib.Path(__file__).with_name("rapor.md").write_text("\n".join(out), encoding="utf-8")
print("\n".join(out))
