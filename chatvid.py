#!/usr/bin/env python3
"""Viral voiced chat video. Usage: python3 chatvid.py spec.json out.mp4"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SR = 1080, 1920, 30, 44100
FB = "/usr/share/fonts/opentype/inter/"
F = lambda n, s: ImageFont.truetype(FB + n, s)
F_MSG = F("Inter-Medium.otf", 46); F_TIME = F("Inter-Regular.otf", 24); F_NAME = F("Inter-SemiBold.otf", 40)
F_SUBN = F("Inter-Regular.otf", 28); F_HOOK = F("InterDisplay-Black.otf", 70); F_BIG = F("InterDisplay-Black.otf", 150)
F_CARD = F("InterDisplay-Black.otf", 64); F_CARDS = F("Inter-SemiBold.otf", 38); F_CTA = F("InterDisplay-Black.otf", 64)
F_SMALL = F("Inter-Medium.otf", 24); F_STAT = F("Inter-SemiBold.otf", 30)
EMO = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
_emo_cache = {}

def is_emoji(ch): return ord(ch) >= 0x2190 and not (0x2190 <= ord(ch) <= 0x21FF) or ord(ch) in (0x2764,)

def emoji_img(ch, size):
    key = (ch, size)
    if key not in _emo_cache:
        im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 0), ch, font=EMO, embedded_color=True)
        bb = im.getbbox() or (0, 0, 1, 1)
        im = im.crop(bb); s = size / im.height
        _emo_cache[key] = im.resize((max(1, int(im.width * s)), size), Image.LANCZOS)
    return _emo_cache[key]

def tokens(text):
    out, cur = [], ""
    for ch in text:
        if ch in "️‍": continue
        if is_emoji(ch):
            if cur: out.append(("t", cur)); cur = ""
            out.append(("e", ch))
        else: cur += ch
    if cur: out.append(("t", cur))
    return out

def text_w(s, font):
    w = 0
    for k, v in tokens(s):
        w += font.getlength(v) if k == "t" else font.size * 1.15
    return w

def draw_rich(img, xy, s, font, fill, stroke=0, stroke_fill=None):
    d = ImageDraw.Draw(img); x, y = xy
    for k, v in tokens(s):
        if k == "t":
            d.text((x, y), v, font=font, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
            x += font.getlength(v)
        else:
            e = emoji_img(v, int(font.size * 1.0)); img.alpha_composite(e, (int(x + 2), int(y + font.size * 0.12))); x += font.size * 1.15

def wrap(s, font, maxw):
    words, lines, line = s.split(" "), [], ""
    for w in words:
        t = (line + " " + w).strip()
        if line and text_w(t, font) > maxw: lines.append(line); line = w
        else: line = t
    if line: lines.append(line)
    return lines

# ---------------------------------------------------------------- audio helpers
def decode(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
    nz = np.where(np.abs(a) > 0.012)[0]
    return a[max(nz[0] - 600, 0): nz[-1] + 1500] if len(nz) else a

def tone(f, L, decay, amp=0.5):
    t = np.arange(int(SR * L)) / SR
    return (amp * np.sin(2 * np.pi * f * t) * np.exp(-t * decay)).astype(np.float32)

def pop():
    t = np.arange(int(SR * 0.09)) / SR
    return (0.45 * np.sin(2 * np.pi * (900 + 900 * np.exp(-t * 60)) * t) * np.exp(-t * 45)).astype(np.float32)

def click():
    rng = np.random.default_rng(); n = int(SR * 0.025)
    return (0.10 * rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 260)).astype(np.float32)

def chaching():
    a = tone(1568, 0.7, 6, 0.35); b = np.pad(tone(2093, 0.6, 6, 0.35), (int(SR * 0.08), 0)); a[:len(b)] += b[:len(a)]
    n = int(SR * 0.12); a[:n] += 0.3 * np.random.default_rng(1).standard_normal(n) * np.exp(-np.arange(n) / SR * 40)
    t = np.arange(int(SR * 0.7)) / SR
    boom = 0.7 * np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t * 22)) / SR) * np.exp(-t * 5)
    return (a + boom).astype(np.float32)

def whoosh(L=0.45):
    from scipy.signal import lfilter
    n = int(SR * L); nz = np.random.default_rng(3).standard_normal(n).astype(np.float32); y = np.zeros(n, np.float32)
    for c in range(8):
        a = 0.03 + 0.45 * (c / 7) ** 1.5; s0, s1 = c * n // 8, (c + 1) * n // 8
        y[s0:s1] = lfilter([a], [1, a - 1], nz[s0:s1])
    return 0.5 * y / (np.abs(y).max() + 1e-9) * np.sin(np.pi * np.arange(n) / n) ** 2

def music(total):
    n = int(SR * total); out = np.zeros(n, np.float32); bpm = 140; beat = 60 / bpm
    hz = lambda m: 440 * 2 ** ((m - 69) / 12); rng = np.random.default_rng(9); roots = [57, 53, 55, 52]
    for k in range(int(total / beat) + 1):
        s = int(k * beat * SR)
        if s >= n: break
        L = min(int(0.4 * SR), n - s); t = np.arange(L) / SR
        if k % 8 in (0, 3, 6):
            out[s:s + L] += 0.6 * np.sin(2 * np.pi * np.cumsum(42 + 80 * np.exp(-t * 28)) / SR) * np.exp(-t * 5)
        if k % 4 == 2:
            Ls = min(int(0.18 * SR), n - s); out[s:s + Ls] += 0.22 * rng.standard_normal(Ls) * np.exp(-np.arange(Ls) / SR * 25)
        for h in range(2):
            hs = s + int(h * beat / 2 * SR); Lh = min(int(0.04 * SR), n - hs)
            if Lh > 0: out[hs:hs + Lh] += 0.05 * np.diff(rng.standard_normal(Lh), prepend=0) * np.exp(-np.arange(Lh) / SR * 80)
        if k % 2 == 0:  # pluck melody
            r = roots[(k // 8) % 4]; m = r + [12, 15, 19, 15, 22, 19, 15, 12][(k // 2) % 8]
            Lp = min(int(0.3 * SR), n - s); tp = np.arange(Lp) / SR
            out[s:s + Lp] += 0.10 * np.sign(np.sin(2 * np.pi * hz(m) * tp)) * np.exp(-tp * 12)
        if k % 8 == 0:
            r = roots[(k // 8) % 4]; Lb = min(int(beat * 8 * SR), n - s); tb = np.arange(Lb) / SR
            out[s:s + Lb] += 0.20 * np.sin(2 * np.pi * hz(r - 24) * tb) * np.exp(-tb * 0.6)
    t = np.arange(n) / SR
    out *= np.minimum(1, t / 0.02) * np.minimum(1, (total - t) / 0.8)
    return out / (np.abs(out).max() + 1e-9) * 0.9

# ---------------------------------------------------------------- build timeline
TAIL = 1.0  # sondaki TAKİP ET ekranı

def build(spec, base):
    TYPE, GAP = 0.42, 0.10
    t = 0.0  # ilk mesaj ve ses 0. saniyede başlar (izleyici kaçmasın)
    events = []
    for m in spec["msgs"]:
        a = decode(os.path.join(base, m["audio"]))
        ev = dict(m); ev["t_type"] = t; ev["t_show"] = t + (TYPE if events else 0.0); ev["audio"] = a
        ev["dur"] = len(a) / SR
        if m.get("card"): ev["t_card"] = ev["t_show"] + ev["dur"] * 0.55
        t = ev["t_show"] + ev["dur"] + GAP
        events.append(ev)
    total = t + TAIL
    return events, total

# ---------------------------------------------------------------- drawing
BG = (11, 20, 26); BUB_L = (32, 44, 51); BUB_R = (0, 92, 75); HDR = (32, 44, 51)

def make_wallpaper():
    im = Image.new("RGBA", (W, H), BG + (255,)); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); rng = np.random.default_rng(2)
    syms = ["$", "%", "↑", "+", "₺", "★"]
    for _ in range(170):
        x, y = rng.uniform(0, W), rng.uniform(0, H); s = rng.choice(syms)
        d.text((x, y), s, font=F("Inter-Bold.otf", int(rng.uniform(26, 44))), fill=(255, 255, 255, 16))
    im.alpha_composite(lay); return im

def ease_out(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def back_out(x):
    x = min(max(x, 0), 1); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def bubble_img(ev, side, now):
    pad, maxw = 30, 740
    if ev.get("kind") == "card":
        c = ev["card"]; w, h = 760, 430
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle([0, 0, w, h], 34, fill=BUB_L)
        d.rounded_rectangle([18, 18, w - 18, h - 70], 26, fill=(14, 26, 22))
        draw_rich(im, (48, 40), f"{c['ticker']} 📈", F_CARD, (255, 255, 255))
        d.text((w - 48, 52), c.get("period", "BUGÜN"), font=F_CARDS, fill=(150, 170, 160), anchor="ra")
        p = ease_out((now - ev["t_card"]) / 0.9)
        d.text((48, 120), f"+%{c['pct'] * p:.0f}", font=F_BIG, fill=(37, 211, 102))
        fr_v = c["from"]; to_v = c.get("to") or c["from"] * (1 + c["pct"] / 100)
        cur = fr_v + (to_v - fr_v) * p
        fmt = lambda v: f"{v:,.0f}".replace(",", ".") + " TL"
        d.text((48, h - 62), f"{fmt(fr_v)}  →  ", font=F_CARDS, fill=(200, 210, 205), anchor="lm")
        x2 = 48 + F_CARDS.getlength(f"{fmt(fr_v)}  →  ")
        d.text((x2, h - 62), fmt(cur), font=F_CARD, fill=(255, 214, 64), anchor="lm")
        return im
    lines = wrap(ev["text"], F_MSG, maxw - 2 * pad)
    tw = max(text_w(l, F_MSG) for l in lines)
    w = int(max(tw + 2 * pad, 200)); h = int(len(lines) * 60 + 2 * pad + 22)
    im = Image.new("RGBA", (w + 14, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = BUB_R if side == "R" else BUB_L
    ox = 0 if side == "R" else 14
    d.rounded_rectangle([ox, 0, ox + w, h], 30, fill=col)
    if side == "R": d.polygon([(w - 20, 0), (w + 14, 0), (w, 26)], fill=col)
    else: d.polygon([(34, 0), (0, 0), (14, 26)], fill=col)
    for i, l in enumerate(lines):
        draw_rich(im, (ox + pad, pad - 6 + i * 60), l, F_MSG, (233, 237, 239))
    d.text((ox + w - 22, h - 14), ev.get("time", "21:30") + ("  ✓✓" if side == "R" else ""), font=F_TIME, fill=(170, 200, 190) if side == "R" else (140, 150, 156), anchor="rb")
    return im

def typing_img(now):
    w, h = 170, 96; im = Image.new("RGBA", (w + 14, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 0, 14 + w, h], 30, fill=BUB_L); d.polygon([(34, 0), (0, 0), (14, 26)], fill=BUB_L)
    for i in range(3):
        a = 0.5 + 0.5 * math.sin(now * 12 - i * 1.1)
        d.ellipse([54 + i * 38 - 10, 48 - 10 - 6 * a, 54 + i * 38 + 10, 48 + 10 - 6 * a], fill=(140, 150, 156, int(150 + 100 * a)))
    return im

def draw_frame(spec, events, total, now, WALL, STATIC):
    fr = WALL.copy()
    # stack messages bottom-up
    items = []
    for ev in events:
        if now >= ev["t_show"]:
            items.append((ev, ev["side"], bubble_img(ev, ev["side"], now), ev["t_show"]))
            if ev.get("card") and now >= ev["t_card"]:
                ce = dict(ev); ce["kind"] = "card"
                items.append((ce, "L", bubble_img(ce, "L", now), ev["t_card"]))
        elif now >= ev["t_type"] and ev["side"] == "L":
            items.append((ev, "L", typing_img(now), ev["t_type"]))
    y = 1500
    placed = []
    for ev, side, im, t0 in reversed(items):
        p = back_out((now - t0) / 0.28) if t0 > 0 else 1.0
        h = im.height + 22
        y -= h * (min(1, ease_out((now - t0) / 0.2) + 0.0001) if t0 > 0 else 1)
        placed.append((ev, side, im, y, p))
    for ev, side, im, yy, p in placed:
        if yy + im.height < 380: continue
        s = 0.6 + 0.4 * p
        imr = im if s > 0.995 else im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
        x = (W - 30 - imr.width) if side == "R" else 30
        fr.alpha_composite(imr, (int(x), int(yy + (im.height - imr.height) / 2)))
    fr.alpha_composite(STATIC, (0, 0))
    d = ImageDraw.Draw(fr)
    # header status
    typing_now = any(e["t_type"] <= now < e["t_show"] and e["side"] == "L" for e in events)
    d.text((250, 158), "yazıyor..." if typing_now else "çevrimiçi", font=F_SUBN, fill=(0, 200, 120) if typing_now else (140, 150, 156))
    # hook banner: ilk mesaj boyunca ortada ve büyük, sonra yukarı kayar
    intro_end = events[1]["t_type"] if len(events) > 1 else 2.0
    mv = ease_out((now - intro_end) / 0.3)
    lines = spec["hook"].split("\n"); hy = 620 + (250 - 620) * mv
    for i, l in enumerate(lines):
        tw = text_w(l, F_HOOK); col = (255, 255, 255) if i else (255, 214, 64)
        layer = Image.new("RGBA", (int(tw) + 40, 130), (0, 0, 0, 0))
        draw_rich(layer, (20, 14), l, F_HOOK, col, stroke=7, stroke_fill=(0, 0, 0))
        k = 1 + (min(1.32, (W - 60) / layer.width) - 1) * (1 - mv)
        if k != 1: layer = layer.resize((max(1, int(layer.width * k)), int(layer.height * k)), Image.BILINEAR)
        fr.alpha_composite(layer, (int((W - layer.width) / 2), int(hy + i * 86 * (1 + 0.32 * (1 - mv)) - 14)))
    # açık döngü: sonuç gizli, izleyici kartı beklesin
    card = next((e["card"] for e in events if e.get("card")), None)
    if card and now < intro_end:
        spin = int(card["from"] * (1.05 + 0.9 * ((now * 7.3) % 1)))
        tz = f"{card['from']:,.0f}  →  {spin:,.0f} TL ?".replace(",", ".")
        tw = F_CARD.getlength(tz); yy = hy + len(lines) * 112 + 110
        d.rounded_rectangle([(W - tw) / 2 - 40, yy - 62, (W + tw) / 2 + 40, yy + 62], 40, fill=(14, 26, 22), outline=(37, 211, 102), width=4)
        d.text((W / 2, yy), tz, font=F_CARD, fill=(255, 214, 64), anchor="mm")
    # CTA
    if now > total - TAIL:
        cp = back_out((now - (total - TAIL)) / 0.35); s = (1 + 0.04 * math.sin(now * 9)) * (0.5 + 0.5 * cp)
        fr.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * min(1, cp)))))
        bw, bh = int(640 * s), int(130 * s)
        cta = Image.new("RGBA", (bw + 10, bh + 10), (0, 0, 0, 0)); cd = ImageDraw.Draw(cta)
        cd.rounded_rectangle([5, 5, bw + 5, bh + 5], bh // 2, fill=(255, 45, 85))
        tw = text_w("TAKİP ET 🔔", F_CTA) * s
        cta2 = Image.new("RGBA", (int(text_w("TAKİP ET 🔔", F_CTA)) + 20, 90), (0, 0, 0, 0))
        draw_rich(cta2, (0, 0), "TAKİP ET 🔔", F_CTA, (255, 255, 255))
        cta2 = cta2.resize((max(1, int(cta2.width * s)), max(1, int(cta2.height * s))))
        cta.alpha_composite(cta2, (int((bw + 10 - cta2.width) / 2), int((bh + 10 - cta2.height) / 2 + 6 * s)))
        fr.alpha_composite(cta, (int((W - bw) / 2), int(880 - bh / 2)))
        d.text((W / 2, 1020), "Her gün en çok yükselen hisseler", font=F_CARDS, fill=(255, 255, 255), anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
    d.text((W / 2, 1894), spec.get("disclaimer", "Yatırım tavsiyesi değildir"), font=F_SMALL, fill=(120, 130, 136), anchor="mm")
    # camera: punch zoom + shake at card reveal
    z, sx, sy = 1.0 + 0.03 * now / total, 0, 0
    if now < 0.7:
        k = math.exp(-now * 6); z += 0.10 * k
        sx, sy = 12 * k * math.sin(now * 60), 8 * k * math.cos(now * 47)
    for ev in events:
        if ev.get("card"):
            dt = now - ev["t_card"]
            if 0 <= dt < 0.6:
                k = math.exp(-dt * 6); z += 0.07 * k
                sx, sy = 14 * k * math.sin(dt * 70), 10 * k * math.cos(dt * 55)
    if z != 1.0 or sx or sy:
        cw, ch = W / z, H / z; x0 = (W - cw) / 2 + sx; y0 = (H - ch) / 2 + sy
        x0 = max(0.0, min(x0, W - cw)); y0 = max(0.0, min(y0, H - ch))
        fr = fr.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
    return fr.convert("RGB")

def make_static(spec):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 220], fill=HDR)
    d.text((60, 30), "21:30", font=F_STAT, fill=(233, 237, 239))
    d.text((W - 60, 30), "5G  ▮▮▮  87%", font=F_STAT, fill=(233, 237, 239), anchor="ra")
    d.text((40, 112), "‹", font=F("Inter-Regular.otf", 80), fill=(233, 237, 239))
    d.ellipse([110, 100, 210, 200], fill=tuple(spec.get("avatar_color", (240, 120, 60))))
    d.text((160, 150), spec["contact"][0], font=F("InterDisplay-Bold.otf", 50), fill=(255, 255, 255), anchor="mm")
    d.text((250, 108), spec["contact"], font=F_NAME, fill=(233, 237, 239))
    for i, x in enumerate((870, 970)):
        d.rounded_rectangle([x - 26, 135, x + 26, 175], 8, outline=(233, 237, 239), width=4) if i == 0 else d.ellipse([x - 22, 133, x + 22, 177], outline=(233, 237, 239), width=4)
    # top fade under header (for hook readability)
    g = np.zeros((330, W, 4), np.uint8); g[..., :3] = BG
    a = np.concatenate([np.full(200, 255.0), np.linspace(255, 0, 130)])
    g[..., 3] = (a[:, None] * np.ones((1, W))).astype(np.uint8)
    im.alpha_composite(Image.fromarray(g), (0, 220))
    # input bar
    d.rectangle([0, 1730, W, H], fill=BG)
    d.rounded_rectangle([24, 1752, W - 150, 1852], 50, fill=(32, 44, 51))
    draw_rich(im, (70, 1776), "🙂", F_MSG, (0, 0, 0))
    d.text((150, 1802), "Mesaj", font=F_MSG, fill=(130, 140, 146), anchor="lm")
    d.ellipse([W - 130, 1752, W - 30, 1852], fill=(0, 168, 132))
    d.rounded_rectangle([W - 92, 1774, W - 68, 1816], 12, fill=(255, 255, 255)); d.arc([W - 100, 1790, W - 60, 1830], 0, 180, fill=(255, 255, 255), width=4)
    return im

def render(spec_path, out):
    spec = json.load(open(spec_path, encoding="utf-8")); base = os.path.dirname(os.path.abspath(spec_path))
    events, total = build(spec, base)
    WALL = make_wallpaper(); STATIC = make_static(spec)
    n = int(total * FPS); tmp = out + ".v.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for k in range(n): ff.stdin.write(draw_frame(spec, events, total, k / FPS, WALL, STATIC).tobytes())
    ff.stdin.close(); assert ff.wait() == 0
    # audio
    N = int(SR * total); voice = np.zeros(N, np.float32); sfx = np.zeros(N, np.float32)
    def put(buf, a, t, g=1.0):
        s = int(t * SR); e = min(N, s + len(a)); buf[s:e] += g * a[: e - s]
    put(sfx, whoosh(), 0.05, 0.6)
    for ev in events:
        put(voice, ev["audio"], ev["t_show"])
        put(sfx, pop(), ev["t_show"], 0.8)
        if ev["side"] == "L":
            for j in range(4): put(sfx, click(), ev["t_type"] + 0.08 * j, 1.0)
        if ev.get("card"): put(sfx, chaching(), ev["t_card"], 0.7)
    put(sfx, tone(1318, 0.5, 7, 0.3), total - TAIL, 0.7); put(sfx, tone(1760, 0.4, 7, 0.3), total - TAIL + 0.1, 0.7)
    mus = music(total); hop = 1024
    env = np.array([np.sqrt(np.mean(voice[i:i + hop] ** 2)) for i in range(0, N, hop)])
    act = np.convolve((env > 0.01).astype(np.float32), np.ones(10) / 10, mode="same")
    gain = np.repeat(0.30 - 0.20 * np.clip(act * 1.5, 0, 1), hop)[:N]
    mix = voice + mus * gain + sfx; mix /= max(1.0, np.abs(mix).max() / 0.98)
    wav = out + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    t2 = out + ".tmp.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=44100", "-c:a", "aac", "-b:a", "192k", "-ac", "2",
                    "-movflags", "+faststart", "-shortest", t2], check=True)
    os.replace(t2, out); os.remove(tmp); os.remove(wav)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", out], capture_output=True, text=True).stdout)
    types = [s["codec_type"] for s in info["streams"]]
    if "audio" not in types or "video" not in types: sys.exit("HATA: ses ya da görüntü akışı yok, paylaşma!")
    print("OK", out, info["format"]["duration"], types)

if __name__ == "__main__":
    if len(sys.argv) > 3 and sys.argv[3] == "frames":
        spec = json.load(open(sys.argv[1], encoding="utf-8")); base = os.path.dirname(os.path.abspath(sys.argv[1]))
        events, total = build(spec, base); WALL = make_wallpaper(); STATIC = make_static(spec)
        for t in map(float, sys.argv[4:]):
            draw_frame(spec, events, total, t, WALL, STATIC).save(sys.argv[2] + f"_{t}.png")
        print("total", total)
    else:
        render(sys.argv[1], sys.argv[2])
