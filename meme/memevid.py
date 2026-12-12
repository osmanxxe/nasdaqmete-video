"""nisansekerr5 meme videolari (sinematik tek cumle stili).
Kullanim: python3 memevid.py spec.json out.mp4 [--check]
spec: {"text": "...", "scene": "sahil|sehir|yagmur|yol", "sure": 8, "seed": 1, "klip": "meme/klipler/x.mp4" (opsiyonel)}
Siyah cerceve, ortada goruntu bandi, ortada kalin beyaz/siyah kenarli tek cumle, duygusal muzik, seslendirme yok."""
import sys, json, math, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, SR = 1080, 1920, 30, 44100
BY, BH = 440, 1040                      # goruntu bandi
FONT = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
BW, BHH = 1188, 1144                    # zoom payi (%10)

def grad(stops):
    ys = np.linspace(0, 1, BHH); p = [s[0] for s in stops]
    col = np.stack([np.interp(ys, p, [s[1][i] for s in stops]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(col[:, None, :], BW, 1).astype(np.uint8))

def glow(im, x, y, r, col, a=255):
    lay = Image.new("RGB", im.size, (0, 0, 0))
    ImageDraw.Draw(lay).ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * a / 255) for c in col))
    lay = lay.filter(ImageFilter.GaussianBlur(r * .6))
    A = np.asarray(im, np.float32); B = np.asarray(lay, np.float32)
    return Image.fromarray((255 - (255 - A) * (255 - B) / 255).astype(np.uint8))

def figure(im, cx, top, k, col=(6, 6, 9)):
    """arkadan gorunen kapusonlu silüet"""
    s = 3; m = Image.new("L", (BW * s, BHH * s), 0); d = ImageDraw.Draw(m)
    P = lambda pts: [((cx + x * k) * s, (top + y * k) * s) for x, y in pts]
    def bez(a, b, c, e):
        return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*e[i] for i in (0, 1)) for t in np.linspace(0, 1, 24)]
    body = (bez((-48, 118), (-70, 150), (-150, 150), (-162, 235)) + bez((-162, 235), (-178, 330), (-180, 420), (-168, 500))
            + [(-112, 505), (-104, 400), (-100, 520), (-92, 900), (-20, 900), (0, 640), (20, 900), (92, 900), (100, 520), (104, 400), (112, 505), (168, 500)]
            + bez((168, 500), (180, 420), (178, 330), (162, 235)) + bez((162, 235), (150, 150), (70, 150), (48, 118)))
    d.polygon(P(body), fill=255)
    head = bez((-50, 130), (-92, 80), (-78, -8), (0, -12)) + bez((0, -12), (78, -8), (92, 80), (50, 130))
    d.polygon(P(head), fill=255)
    m = m.resize((BW, BHH), Image.LANCZOS)
    rim = Image.new("RGB", (BW, BHH), (0, 0, 0))
    rim.paste((150, 100, 90), (0, 0), m.filter(ImageFilter.MaxFilter(7)))
    im.paste(rim, (0, 0), m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: v // 2))
    im.paste(col, (0, 0), m)
    return im

def scene(name, rng):
    """(arka plan, her karede cagrilan canli katman)"""
    if name == "sahil":
        hor = 640
        im = grad([(0, (18, 20, 48)), (.3, (80, 46, 84)), (.48, (214, 98, 70)), (.56, (255, 176, 96)), (.561, (96, 52, 66)), (1, (8, 10, 22))])
        im = glow(im, 760, hor - 40, 150, (255, 190, 110)); im = glow(im, 760, hor - 30, 55, (255, 236, 190))
        d = ImageDraw.Draw(im); d.rectangle([0, hor, BW, hor + 2], fill=(120, 66, 76))
        waves = [(rng.uniform(0, BW), rng.uniform(0, 1) ** 1.4, rng.uniform(0, 6.3)) for _ in range(520)]
        def live(f, t):
            d = ImageDraw.Draw(f, "RGBA")
            for x, q, ph in waves:
                y = hor + 6 + q * (BHH - hor - 6); near = math.exp(-((x - 760) / (70 + q * 240)) ** 2)
                a = int(max(0, math.sin(t * 2.2 + ph)) * (30 + 190 * near))
                if a > 8: d.line([(x - 6 - 40 * q, y), (x + 6 + 40 * q, y)], fill=(255, 190, 130, a), width=2 + int(3 * q))
            return f
        bg = im.filter(ImageFilter.GaussianBlur(1.5)); fg = figure(bg.copy(), 400, 700, .78)
        mask = Image.fromarray(((np.abs(np.asarray(fg, np.int16) - np.asarray(bg, np.int16)).max(2) > 3) * 255).astype(np.uint8))
        def over(f, t): f = live(f, t); f.paste(fg, (0, 0), mask); return f
        return fg, over, None
    if name in ("sehir", "yagmur"):
        im = grad([(0, (7, 10, 26)), (.55, (30, 34, 70)), (.75, (70, 44, 80)), (1, (10, 10, 18))])
        d = ImageDraw.Draw(im); x = -20
        while x < BW:
            w = int(rng.uniform(70, 150)); top = int(rng.uniform(300, 700))
            d.rectangle([x, top, x + w, BHH], fill=(12, 14, 28))
            for wy in range(top + 18, BHH - 120, 34):
                for wx in range(x + 12, x + w - 14, 26):
                    if rng.random() < .22: d.rectangle([wx, wy, wx + 9, wy + 13], fill=(255, int(rng.uniform(170, 225)), 120))
            x += w + 6
        im = im.filter(ImageFilter.GaussianBlur(3 if name == "sehir" else 9))
        cols = [(255, 180, 90), (255, 90, 110), (90, 170, 255), (255, 230, 170)]
        for _ in range(26 if name == "sehir" else 60):
            im = glow(im, rng.uniform(0, BW), rng.uniform(620, 1080), rng.uniform(12, 40), cols[rng.integers(4)], int(rng.uniform(100, 220)))
        if name == "sehir":
            def live(f, t): return f
            fg = figure(im, 594, 700, .8); ImageDraw.Draw(fg).rectangle([0, 960, BW, 978], fill=(5, 5, 8))
            return fg, live, None
        drops = [(rng.uniform(0, BW), rng.uniform(0, BHH), rng.uniform(2, 7), rng.uniform(0, 1)) for _ in range(380)]
        def live(f, t):
            d = ImageDraw.Draw(f, "RGBA")
            for x, y, r, sp in drops:
                yy = (y + (t * 260 * (sp - .8) * 5 if sp > .8 else 0)) % BHH
                d.ellipse([x - r, yy - r, x + r, yy + r * 1.4], fill=(160, 190, 230, 46), outline=(10, 12, 24, 120))
                d.ellipse([x - r * .4, yy + r * .2, x + r * .4, yy + r], fill=(255, 235, 210, 150))
                if sp > .8: d.line([(x, yy - 60), (x, yy - r)], fill=(190, 210, 240, 40), width=int(r))
            return f
        return figure(im, 594, 700, .85), live, None
    if name in ("dag", "yildiz", "kar"):
        sky = {"dag": [(0, (30, 44, 84)), (.45, (150, 96, 130)), (.62, (255, 170, 120)), (1, (60, 40, 66))],
               "yildiz": [(0, (3, 4, 16)), (.55, (18, 24, 62)), (.8, (50, 40, 90)), (1, (8, 8, 20))],
               "kar": [(0, (26, 38, 62)), (.55, (90, 110, 144)), (.75, (150, 164, 190)), (1, (36, 44, 66))]}[name]
        im = grad(sky)
        if name != "kar": im = glow(im, rng.uniform(200, 990), rng.uniform(230, 420), 60, (255, 236, 205))
        if name == "yildiz":
            d = ImageDraw.Draw(im)
            for _ in range(420):
                x, y = rng.uniform(0, BW), rng.uniform(0, 800); r = rng.uniform(.6, 2.4); v = int(rng.uniform(110, 255))
                d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, 255))
        d = ImageDraw.Draw(im)
        for i, base_y in enumerate((700, 820, 940)):
            pts = [(-20, BHH)] + [(x, base_y + rng.uniform(-110, 70)) for x in range(-20, BW + 160, 130)] + [(BW + 140, BHH)]
            v = 3 - i
            d.polygon(pts, fill=(12 + v * 14, 12 + v * 12, 26 + v * 20))
        if name == "kar":
            flakes = [(rng.uniform(0, BW), rng.uniform(0, BHH), rng.uniform(1.5, 6), rng.uniform(.5, 1.5)) for _ in range(300)]
            def live(f, t):
                d = ImageDraw.Draw(f, "RGBA")
                for x, y, r, sp in flakes:
                    xx = x + math.sin(t * sp + y) * 18; yy = (y + t * 90 * sp) % BHH
                    d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(235, 242, 255, int(60 + r * 28)))
                return f
        else:
            def live(f, t): return f
        cx = int(rng.uniform(330, 860))
        return figure(im, cx, 700, .75), live, None
    # yol
    hor = 520
    im = grad([(0, (6, 9, 24)), (.3, (26, 34, 66)), (.45, (130, 72, 84)), (.456, (16, 16, 24)), (1, (4, 4, 8))])
    d = ImageDraw.Draw(im); d.polygon([(560, hor), (628, hor), (1250, BHH), (-60, BHH)], fill=(20, 20, 28))
    for _ in range(90):
        x = rng.uniform(0, BW)
        if abs(x - 594) > 60: im = glow(im, x, hor - rng.uniform(0, 40), rng.uniform(4, 11), (255, 190, 110), int(rng.uniform(90, 220)))
    def live(f, t):
        d = ImageDraw.Draw(f, "RGBA")
        for lane, col in ((-.42, (255, 70, 60)), (.42, (255, 240, 205))):
            for i in range(7):
                q = ((i / 7 + t * (.22 if lane > 0 else .14)) % 1) ** 2
                for dx in (-.05, .05):
                    x = 594 + (lane + dx) * 1100 * q; y = hor + (BHH - hor) * q; r = 2 + 9 * q
                    d.ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=col + (45,))
                    d.line([(x, y), (594 + (lane + dx) * 1100 * q * .86, hor + (BHH - hor) * q * .86)], fill=col + (200,), width=int(r))
        return f
    return im, live, (594, 700, .7)

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and d.textlength(t, font=font) > maxw: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def caption(text):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); n = 66
    while True:
        f = ImageFont.truetype(FONT, n); lines = wrap(d, text, f, 900)
        if len(lines) <= 4 or n <= 44: break
        n -= 2
    lh = int(n * 1.3); y = BY + 560 - lh * len(lines) // 2
    for i, l in enumerate(lines):
        d.text((W // 2, y + i * lh), l, font=f, fill=(255, 255, 255), anchor="ma", stroke_width=7, stroke_fill=(0, 0, 0))
    return lay

def music(total, path, seed):
    """sakin, duygusal piyano + pad (kendimiz uretiyoruz, telifsiz)"""
    a = np.zeros(int(SR * total)); hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]
    if seed % 2: chords = [[50, 53, 57], [46, 53, 62], [53, 57, 60], [48, 55, 64]]
    def add(at, sig):
        i = int(at * SR); n = min(len(sig), len(a) - i)
        if n > 0: a[i:i + n] += sig[:n]
    def key(m, vel, L=2.2):
        t = np.arange(int(SR * L)) / SR
        s = sum(np.sin(2 * np.pi * hz(m) * h * t) * np.exp(-t * (1.6 + h)) / h ** 1.6 for h in (1, 2, 3, 4))
        return vel * s * np.minimum(1, t / .006)
    bar = 2.4
    for b in range(int(total / bar) + 1):
        c = chords[b % 4]
        for i, m in enumerate([c[0], c[1], c[2], c[0] + 12, c[2], c[1]]): add(b * bar + i * bar / 6, key(m + 12, .16))
        add(b * bar, key(c[0] - 12, .3, 2.4))
        t = np.arange(int(SR * bar * 1.1)) / SR
        pad = sum(np.sin(2 * np.pi * hz(m) * t) + .5 * np.sin(2 * np.pi * hz(m) * 1.004 * t) for m in c)
        add(b * bar, .035 * pad * np.sin(np.pi * t / t[-1]))
    echo = int(SR * .31)
    for g in (.35, .18): a[echo:] += g * a[:-echo].copy(); echo *= 2
    t = np.arange(len(a)) / SR
    a *= np.minimum(1, t / .15) * np.minimum(1, (total - t) / .7)
    a = a / np.abs(a).max() * .8
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((a * 32767).astype(np.int16).tobytes())

def has_audio(p):
    return "audio" in subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", p], capture_output=True, text=True).stdout

TONLAR = {"dogal": np.float32([1, 1, 1]), "mavi": np.float32([.72, .92, 1.3]), "sicak": np.float32([1.22, 1.0, .74]),
          "mor": np.float32([1.08, .82, 1.25]), "yesil": np.float32([.76, 1.12, .96])}

def tekrar_kontrol(spec):
    log = os.path.join(os.path.dirname(os.path.abspath(__file__)), "log.json")
    if not os.path.exists(log): return
    old = json.load(open(log, encoding="utf-8"))
    norm = lambda x: "".join(c for c in x.lower() if c.isalnum())
    for e in old:
        if norm(e.get("konu", "")) == norm(spec["text"]): sys.exit("HATA: bu yazi daha once kullanildi")
    if not spec.get("klip"):
        last = [(e.get("sahne"), e.get("ton")) for e in old if e.get("sahne")]
        if (spec.get("scene", "sahil"), spec.get("ton", "dogal")) in last: sys.exit("HATA: bu sahne+ton daha once kullanildi")
        if last and last[-1][0] == spec.get("scene", "sahil"): sys.exit("HATA: onceki videoyla ayni sahne")

def main(spec_path, out, check=False):
    spec = json.load(open(spec_path, encoding="utf-8")); total = float(spec.get("sure", 8)); assert 5 <= total <= 35
    seed = int(spec.get("seed", 1)); rng = np.random.default_rng(seed); cap = caption(spec["text"]); clip = spec.get("klip"); tekrar_kontrol(spec)
    if clip:
        assert os.path.exists(clip), "klip yok: " + clip
        cap.save(out + ".cap.png")
        src = ["-stream_loop", "-1", "-i", clip]
        if has_audio(clip): au, amap = [], "0:a"
        else:
            music(total, out + ".wav", seed); au, amap = ["-i", out + ".wav"], "2:a"
        vf = (f"[0:v]scale={W}:{BH}:force_original_aspect_ratio=increase,crop={W}:{BH},fps={FPS},"
              f"pad={W}:{H}:0:{BY}:black[v0];[v0][1:v]overlay=0:0[v]")
        cmd = ["ffmpeg", "-v", "error", "-y"] + src + ["-i", out + ".cap.png"] + au + ["-filter_complex", vf, "-map", "[v]", "-map", amap,
               "-t", str(total), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
        if check: cmd = cmd[:cmd.index("-t")] + ["-frames:v", "1", "-an", out]; cmd.remove("-map"); cmd.remove(amap)
        subprocess.run(cmd, check=True); os.remove(out + ".cap.png")
        if os.path.exists(out + ".wav"): os.remove(out + ".wav")
        print("ok", out); return
    base, live, extra = scene(spec.get("scene", "sahil"), rng)
    ton = TONLAR[spec.get("ton", "dogal")]
    if extra: base = figure(base, extra[0], extra[1], extra[2])
    yy, xx = np.mgrid[0:BH, 0:W]
    vig = (1 - .55 * np.clip(((xx / W - .5) ** 2 + (yy / BH - .5) ** 2) * 2 - .1, 0, 1)).astype(np.float32)[..., None]
    grain = [rng.normal(0, 6, (BH, W, 1)).astype(np.float32) for _ in range(6)]
    def frame(k):
        t = k / FPS; f = live(base.copy(), t)
        z = 1 + .09 * t / total; cw, ch = BW / z, BHH / z
        f = f.resize((W, BH), Image.BILINEAR, box=((BW - cw) / 2, (BHH - ch) / 2, (BW + cw) / 2, (BHH + ch) / 2))
        A = np.clip(np.asarray(f, np.float32) * ton * vig * min(1, .4 + t * 2) + grain[k % 6], 0, 255).astype(np.uint8)
        im = Image.new("RGB", (W, H), (0, 0, 0)); im.paste(Image.fromarray(A), (0, BY)); im.paste(cap, (0, 0), cap)
        return im
    if check: frame(FPS * 3).save(out); return
    music(total, out + ".wav", seed)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", out + ".wav",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "44100",
        "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for k in range(int(total * FPS)): p.stdin.write(frame(k).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.remove(out + ".wav")
    print(f"ok {out} {total:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--check" in sys.argv)
