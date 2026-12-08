"""nisansekerr5 meme videolari. Kullanim: python3 memevid.py spec.json out.mp4 [--check]"""
import sys, json, math, random, subprocess, wave, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, S = 1080, 1920, 30, 2
F = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
FONTS = {}
def font(n):
    if n not in FONTS: FONTS[n] = ImageFont.truetype(F, n * S)
    return FONTS[n]

INK, WHITE, SKIN = (22, 22, 28), (255, 255, 255), (255, 205, 160)
RED, GREEN, YEL = (235, 60, 70), (40, 205, 110), (255, 215, 60)

class C:
    """canvas drawing in 1080x1920 coordinates, supersampled"""
    def __init__(s, bg):
        s.im = Image.new("RGB", (W * S, H * S), bg); s.d = ImageDraw.Draw(s.im)
    def p(s, v): return [x * S for x in v]
    def rect(s, box, fill, r=0, outline=None, w=0):
        s.d.rounded_rectangle(s.p(box), r * S, fill=fill, outline=outline, width=w * S)
    def ell(s, box, fill, outline=INK, w=8):
        s.d.ellipse(s.p(box), fill=fill, outline=outline, width=w * S)
    def line(s, pts, fill=INK, w=10):
        q = [(x * S, y * S) for x, y in pts]
        s.d.line(q, fill=fill, width=w * S, joint="curve")
        for x, y in (q[0], q[-1]):
            r = w * S / 2; s.d.ellipse([x - r, y - r, x + r, y + r], fill=fill)
    def poly(s, pts, fill):
        s.d.polygon([(x * S, y * S) for x, y in pts], fill=fill)
    def text(s, x, y, t, n, fill=WHITE, stroke=0, anchor="mm"):
        s.d.text((x * S, y * S), t, font=font(n), fill=fill, anchor=anchor,
                 stroke_width=stroke * S, stroke_fill=INK)
    def out(s): return s.im.resize((W, H), Image.LANCZOS)

def man(c, x, y, k, mood, t, shirt):
    """original character: head centre (x,y), scale k"""
    def X(v): return x + v * k
    def Y(v): return y + v * k
    lw = max(4, int(9 * k))
    c.rect([X(-170), Y(130), X(170), Y(430)], shirt, r=int(90 * k), outline=INK, w=lw)
    c.ell([X(-165), Y(-165), X(165), Y(165)], SKIN, w=lw)
    c.line([(X(-20), Y(-160)), (X(5), Y(-225)), (X(40), Y(-195))], w=lw)
    for sx in (-62, 62):
        if mood == "sleep":
            c.line([(X(sx - 32), Y(-30)), (X(sx), Y(-14)), (X(sx + 32), Y(-30))], w=lw)
        elif mood == "cool":
            c.rect([X(sx - 52), Y(-60), X(sx + 52), Y(8)], INK, r=int(20 * k))
            c.line([(X(sx - 28), Y(-45)), (X(sx - 8), Y(-45))], WHITE, w=lw // 2)
        else:
            big = 52 if mood in ("shock", "tired", "cry") else 40
            c.ell([X(sx - big), Y(-30 - big), X(sx + big), Y(-30 + big)], WHITE, w=lw)
            j = random.uniform(-4, 4) if mood in ("shock", "tired") else 0
            r = 9 if mood in ("shock", "tired") else 17
            c.ell([X(sx - r + j), Y(-30 - r), X(sx + r + j), Y(-30 + r)], INK, w=1)
            if mood == "tired":
                c.line([(X(sx - 40), Y(36)), (X(sx), Y(52)), (X(sx + 40), Y(36))], (150, 90, 140), w=lw)
    if mood == "cool":
        c.line([(X(-12), Y(-35)), (X(12), Y(-35))], w=lw)
    if mood in ("sleep", "tired"):
        c.line([(X(-35), Y(85)), (X(0), Y(78)), (X(35), Y(85))], w=lw)
    elif mood == "shock":
        c.ell([X(-45), Y(45), X(45), Y(135)], (110, 30, 40), w=lw)
    elif mood == "cry":
        c.line([(X(-65), Y(105)), (X(-25), Y(70)), (X(25), Y(70)), (X(65), Y(105))], w=lw)
        for sx in (-95, 95):
            for i in range(3):
                dy = (t * 320 + i * 75) % 220
                c.ell([X(sx - 16), Y(20 + dy), X(sx + 16), Y(65 + dy)], (90, 180, 255), w=3)
    else:
        c.line([(X(-65), Y(65)), (X(-30), Y(100)), (X(30), Y(100)), (X(65), Y(65))], w=lw)

def chart(c, box, pts, upto, col):
    x0, y0, x1, y1 = box
    c.rect(box, (18, 22, 34), r=36, outline=(70, 80, 110), w=4)
    for i in range(1, 5):
        yy = y0 + (y1 - y0) * i / 5
        c.line([(x0 + 20, yy), (x1 - 20, yy)], (40, 46, 66), w=3)
    n = len(pts) - 1
    m = max(0.001, min(1, upto)) * n
    P = lambda i, v: (x0 + 50 + (x1 - x0 - 100) * i / n, y1 - 50 - (y1 - y0 - 100) * v)
    q = [P(i, pts[i]) for i in range(int(m) + 1)]
    if int(m) < n:
        f = m - int(m); i = int(m)
        q.append(P(m, pts[i] + (pts[i + 1] - pts[i]) * f))
    c.line(q, col, w=14)
    x, y = q[-1]
    c.ell([x - 20, y - 20, x + 20, y + 20], col, outline=WHITE, w=5)
    return x, y


LEAD, TAIL = .15, .45

def head_block(c, lines):
    c.rect([0, 0, W, 430], WHITE)
    for i, l in enumerate(lines[:2]):
        n = 62
        while c.d.textlength(l, font=font(n)) > 1000 * S: n -= 2
        c.text(540, 215 + i * 90, l, n, INK)

def prop(c, p, t):
    k = p.get("type")
    if k == "clock":
        c.rect([250, 480, 830, 700], INK, r=44)
        c.text(540, 590, p["text"], 120, GREEN if p.get("good", True) else RED)
    elif k == "panel":  # big screen: small title + big word
        c.rect([100, 480, 980, 800], (18, 22, 34), r=40)
        c.text(540, 560, p.get("title", ""), 52)
        n = 130
        while c.d.textlength(p["text"], font=font(n)) > 820 * S: n -= 4
        c.text(540, 690, p["text"], n, GREEN if p.get("good", True) else YEL)
    elif k == "chart":
        chart(c, [90, 470, 990, 880], [.1, .18, .14, .3, .27, .45, .4, .6, .72, .7, .88], t / 1.8, GREEN)
    elif k == "chat":  # list of [who, message]
        for i, (who, msg) in enumerate(p["messages"][:3]):
            if t >= i * .8:
                y = 470 + i * 160
                c.rect([90, y, 990, y + 145], (40, 48, 66), r=40)
                c.text(135, y + 40, who, 34, YEL, anchor="lm")
                c.text(135, y + 100, msg, 46, anchor="lm")

def frame(sc, t):
    c = C(tuple(sc.get("bg", [36, 30, 78])))
    p = sc.get("prop", {})
    prop(c, p, t)
    mood = sc.get("mood", "happy")
    bob = math.sin(t * (8 if mood == "cool" else 2.5)) * 10
    man(c, 540, 1150 + bob, 1.25, mood, t, (80, 190, 140))
    head_block(c, sc["head"])
    im = c.out()
    z, dx, dy = 1 + .015 * t, 0, 0
    hits = sc.get("hits", [])
    for h in hits:
        u = t - h
        if 0 <= u < .6:
            z += .13 * (1 - u / .6); a = 22 * (1 - u / .6)
            dx, dy = random.uniform(-a, a), random.uniform(-a, a)
    body = im.crop((0, 430, W, H)); bw, bh = body.size; cw, ch = bw / z, bh / z
    x = max(0, min(bw - cw, (bw - cw) / 2 + dx)); y = max(0, min(bh - ch, (bh - ch) * .35 + dy))
    im.paste(body.resize((bw, bh), Image.BILINEAR, box=(x, y, x + cw, y + ch)), (0, 430))
    said = [w for w, s in sc.get("words", []) if s + LEAD <= t and not w.startswith("[")]
    if said:
        txt = " ".join(said[(len(said) - 1) // 2 * 2:]).replace("i", "İ").upper()
        d = ImageDraw.Draw(im); n = 76
        while d.textlength(txt, font=ImageFont.truetype(F, n)) > 980: n -= 4
        d.text((540, 1470), txt, font=ImageFont.truetype(F, n), fill=YEL, anchor="mm", stroke_width=10, stroke_fill=INK)
    for h in hits:
        if 0 <= t - h < .1: im = Image.blend(im, Image.new("RGB", im.size, WHITE), .5)
    return im

def main(spec_path, out, check=False):
    spec = json.load(open(spec_path)); base = os.path.dirname(os.path.abspath(spec_path))
    sr = 44100; voices, durs = [], []
    for sc in spec["scenes"]:
        v = np.zeros(0)
        if sc.get("voice"):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(base, sc["voice"]), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True, check=True).stdout
            v = np.frombuffer(raw, np.float32).astype(float)
            assert len(v) > sr * .5, "voice file too short: " + sc["voice"]
        voices.append(v)
        durs.append(round(max(sc.get("min", 1.8), len(v) / sr + LEAD + TAIL) * FPS) / FPS)
    total = sum(durs)
    assert total <= 35, f"too long: {total:.1f}s"
    if check:
        sheet = Image.new("RGB", (W * len(durs), H))
        for i, sc in enumerate(spec["scenes"]): sheet.paste(frame(sc, durs[i] - .3), (i * W, 0))
        sheet.resize((400 * len(durs), 711)).save(out); return
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".v.mp4"], stdin=subprocess.PIPE)
    for i, sc in enumerate(spec["scenes"]):
        random.seed(i)
        for n in range(round(durs[i] * FPS)): p.stdin.write(frame(sc, n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    a = np.zeros(int(sr * total)); rng = np.random.default_rng(2)
    def add(at, sig):
        i = int(at * sr); n = min(len(sig), len(a) - i)
        if n > 0: a[i:i + n] += sig[:n]
    tt = lambda d: np.arange(int(sr * d)) / sr
    x = tt(.25); kick = .22 * np.sin(2 * np.pi * (45 * x + 6 * (1 - np.exp(-x * 25)))) * np.exp(-x * 14)
    x = tt(.05); hat = .05 * rng.standard_normal(len(x)) * np.exp(-x * 90)
    x = tt(.4); boom = .4 * np.sin(2 * np.pi * (38 * x + 4 * (1 - np.exp(-x * 20)))) * np.exp(-x * 7)
    x = tt(.18); whoosh = .25 * rng.standard_normal(len(x)) * np.sin(np.pi * x / .18) ** 2
    beat = 60 / spec.get("bpm", 112)
    for i in range(int(total / beat) + 1): add(i * beat, kick); add(i * beat + beat / 2, hat)
    t0 = 0
    for sc, v, d in zip(spec["scenes"], voices, durs):
        add(t0, whoosh)
        for h in sc.get("hits", []): add(t0 + h, boom)
        if len(v): add(t0 + LEAD, v / np.abs(v).max() * .85)
        t0 += d
    a = np.clip(a, -1, 1) * .95
    with wave.open(out + ".wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((a * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".v.mp4", "-i", out + ".wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    os.remove(out + ".v.mp4"); os.remove(out + ".wav")
    print(f"ok {out} {total:.1f}s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--check" in sys.argv)
