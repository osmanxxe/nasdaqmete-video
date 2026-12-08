#!/usr/bin/env python3
"""Threads görseli: gerçek Yahoo fiyat verisinden telefon ekranı tarzı grafik kartı.
Kullanım:
  python3 threads/tcard.py TICKER OUT.png [--tutar 20000] [--etiket "Bugün"]
--tutar verilirse altta "20.000 TL → X TL" sonuç kartı çizilir (format 2).
Yüzde, Yahoo'nun son seans/canlı verisinden hesaplanır (önceki kapanışa göre). Çıktının son satırı:
  OK TICKER PCT PRICE SESSION_DATE
"""
import sys, json, argparse, urllib.request, datetime
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("ticker"); ap.add_argument("out")
ap.add_argument("--tutar", type=int, default=0)
ap.add_argument("--etiket", default="auto")
ap.add_argument("--hafta", action="store_true", help="haftalık yüzde: 5 günlük veri, taban = hafta öncesi kapanış")
a = ap.parse_args()
T = a.ticker.upper()

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return json.load(urllib.request.urlopen(req, timeout=20))

d = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{T}?range=5d&interval=5m&includePrePost=false")["chart"]["result"][0]
m = d["meta"]; ts = d["timestamp"]; cl = d["indicators"]["quote"][0]["close"]
off = m.get("gmtoffset", -18000)
days = {}
for t, c in zip(ts, cl):
    if c is None: continue
    day = datetime.datetime.fromtimestamp(t + off, datetime.timezone.utc).date()
    days.setdefault(day, []).append(c)
ds = sorted(days)
last = ds[-1]; series = days[last]
prev_close = days[ds[-2]][-1] if len(ds) > 1 else m.get("chartPreviousClose")
if a.hafta:
    series = [c for dd in ds for c in days[dd]]
    prev_close = m.get("chartPreviousClose") or series[0]
price = m.get("regularMarketPrice") or series[-1]
pct = (price / prev_close - 1) * 100
ny_today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=off)).date()
if a.hafta: a.etiket = "Son 5 gün"
elif a.etiket == "auto":
    gun = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
    a.etiket = "Bugün" if last == ny_today else ("Dün" if (ny_today - last).days == 1 else gun[last.weekday()])
name = m.get("shortName") or m.get("longName") or T

W, H = 1080, 1350
im = Image.new("RGB", (W, H), (0, 0, 0)); dr = ImageDraw.Draw(im)
B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"; R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
f = lambda s, b=True: ImageFont.truetype(B if b else R, s)
G = (52, 211, 110) if pct >= 0 else (240, 80, 80)
def tr(x, nd=2): return f"{x:,.{nd}f}".replace(",", "X").replace(".", ",").replace("X", ".")

dr.rounded_rectangle([40, 40, W - 40, H - 40], 40, fill=(12, 12, 14), outline=(40, 40, 46), width=2)
dr.text((90, 90), "←", font=f(48), fill=(230, 230, 230))
dr.text((90, 180), T, font=f(64), fill=(255, 255, 255))
tw = dr.textlength(T, font=f(64))
dr.rounded_rectangle([110 + tw, 192, 110 + tw + 200, 242], 12, fill=(38, 38, 44))
dr.text((126 + tw, 200), a.etiket, font=f(30, False), fill=(200, 200, 205))
dr.text((90, 265), name[:34], font=f(34, False), fill=(170, 170, 175))
dr.text((90, 320), "$" + tr(price), font=f(96), fill=(255, 255, 255))
pw = dr.textlength("$" + tr(price), font=f(96))
dr.text((110 + pw, 360), ("+%" if pct >= 0 else "-%") + tr(abs(pct), 2), font=f(48), fill=G)

# grafik
x0, y0, x1, y1 = 90, 500, W - 90, 930
lo, hi = min(series + [prev_close]), max(series + [prev_close])
sc = lambda v: y1 - (v - lo) / (hi - lo + 1e-9) * (y1 - y0)
yb = sc(prev_close)
for x in range(x0, x1, 18): dr.line([(x, yb), (x + 8, yb)], fill=(80, 80, 88), width=2)
dr.rounded_rectangle([x0, yb - 46, x0 + 170, yb - 6], 8, fill=(38, 38, 44))
dr.text((x0 + 12, yb - 42), "$" + tr(prev_close), font=f(26, False), fill=(200, 200, 205))
series = [prev_close] + series
n = len(series)
pts = [(x0 + i * (x1 - x0) / max(n - 1, 1), sc(v)) for i, v in enumerate(series)]
if len(pts) > 1: dr.line(pts, fill=G, width=6, joint="curve")
dr.ellipse([pts[-1][0] - 10, pts[-1][1] - 10, pts[-1][0] + 10, pts[-1][1] + 10], fill=G)
tabs = ["1G", "1H", "1A", "3A", "1Y", "5Y"]; tx = 90
for i, t in enumerate(tabs):
    sec = i == (1 if a.hafta else 0)
    if sec: dr.rounded_rectangle([tx - 14, 968, tx + 62, 1018], 10, fill=(38, 38, 44))
    dr.text((tx, 975), t, font=f(30, sec), fill=(230, 230, 230)); tx += 150

if a.tutar:
    son = round(a.tutar * (1 + pct / 100), -2)
    dr.rounded_rectangle([90, 1060, W - 90, 1240], 28, fill=(20, 40, 28), outline=G, width=3)
    dr.text((130, 1085), f"{'5 işlem günü önce' if a.hafta else 'Önceki kapanışta'} {tr(a.tutar, 0)} TL alsaydın", font=f(34, False), fill=(220, 230, 225))
    dr.text((130, 1145), f"→ {tr(son, 0)} TL", font=f(72), fill=G)
else:
    dr.text((90, 1090), f"{a.etiket} {T} %{tr(pct, 0)} yükseldi", font=f(40), fill=(255, 255, 255))
    dr.text((90, 1150), "Kanalda her gün bu tarz hisseleri konuşuyoruz.", font=f(32, False), fill=(170, 170, 175))
dr.text((W - 300, H - 100), "@nasdaqmete", font=f(30, False), fill=(110, 110, 118))
im.save(a.out)
son_v = round(a.tutar * (1 + pct / 100), -2) if a.tutar else 0
print("OK", T, round(pct, 2), round(price, 4), last.isoformat(), a.etiket, "SON_TL=%d" % son_v, name)
