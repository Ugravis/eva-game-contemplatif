# Textures peintes des scenes 2, 3 et 4. Usage : python3 textures.py [capsule|commun|vaisseaux|s2|s3|s4 ...]
import sys, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures")
N = 1024

def noise(n, beta=2.0, seed=0, ax=1.0, ay=1.0, lo=0):
    """Bruit fractal raccordable, 0..1"""
    r = np.random.default_rng(seed)
    fx = np.fft.fftfreq(n)[None, :] * n * ax; fy = np.fft.fftfreq(n)[:, None] * n * ay
    f = np.sqrt(fx**2 + fy**2); f[0, 0] = 1
    a = f ** (-beta / 2) * (f >= lo); a[0, 0] = 0
    z = np.fft.ifft2(np.fft.fft2(r.normal(size=(n, n))) * a).real
    return np.clip((z - z.mean()) / (z.std() * 5) + .5, 0, 1)

def blur(a, s):
    n, m = a.shape
    k = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(m)[None, :] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * k).real

def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def cracks(n, seed, w=.006, dens=.62):
    a = np.abs(noise(n, 3.7, seed) - .5); m = noise(n, 3.2, seed + 50)
    return ss(w, 0, a) * ss(dens - .04, dens + .04, m)

def normal(h, k=4.0):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    z = np.ones_like(h); l = np.sqrt(dx**2 + dy**2 + 1)
    return np.stack([-dx / l * .5 + .5, dy / l * .5 + .5, z / l * .5 + .5], -1)

def save(name, a):
    a = np.clip(a, 0, 1)
    if a.ndim == 2: a = np.repeat(a[..., None], 3, -1)
    Image.fromarray((a * 255).astype(np.uint8)).save(os.path.join(OUT, name + ".png"), optimize=True); print(name)

def paint(n, seed, warm=.035):
    """fond peint clair : taches larges et legeres variations chaud/froid"""
    v = .86 + .22 * (noise(n, 3.2, seed) - .5) + .10 * (np.round(noise(n, 2.6, seed + 1) * 7) / 7 - .5)
    w = (noise(n, 3.4, seed + 2) - .5) * 2 * warm
    return np.stack([v + w, v + w * .3, v - w], -1)

def draw_mask(n, f, k=2):
    im = Image.new("L", (n * k, n * k), 0); f(ImageDraw.Draw(im), n * k); return np.asarray(im.resize((n, n), Image.LANCZOS)) / 255.

def glyph(d, x, y, r, seed, fill=255, w=None):
    """ecriture de la civilisation : anneau ouvert, points et traits"""
    g = np.random.default_rng(seed); w = w or max(1, int(r * .2))
    a = g.integers(0, 8) * 45; o = g.choice([60, 90, 130])
    d.arc([x - r, y - r, x + r, y + r], a + o / 2, a + 360 - o / 2, fill=fill, width=int(w))
    k = g.integers(0, 5)
    if k == 0: d.ellipse([x - w, y - w, x + w, y + w], fill=fill)
    elif k == 1: d.line([x - r * .5, y, x + r * .5, y], fill=fill, width=int(w))
    elif k == 2:
        t = math.radians(a); d.line([x + r * .55 * math.cos(t), y + r * .55 * math.sin(t), x + r * 1.35 * math.cos(t), y + r * 1.35 * math.sin(t)], fill=fill, width=int(w))
    elif k == 3:
        for s in (-.4, 0, .4): d.line([x - r * .45, y + r * s, x + r * .45, y + r * s], fill=fill, width=max(1, int(w * .7)))

def text(d, x0, y0, x1, y1, r, seed, fill, w=None):
    g = np.random.default_rng(seed); y = y0 + r; i = 0
    while y + r <= y1:
        x = x0 + r; end = x1 if y + 3.2 * r <= y1 else x0 + (x1 - x0) * .55
        while x + r <= end:
            if g.random() > .1: glyph(d, x, y, r, seed * 1000 + i, fill, w)
            x += r * 2.6; i += 1
        y += r * 3.1

def ring_text(d, cx, cy, R, r, n, seed, fill, w=None):
    for i in range(n):
        t = 2 * math.pi * i / n; glyph(d, cx + R * math.cos(t), cy + R * math.sin(t), r, seed + i, fill, w)

def circ(d, x, y, r, **k): d.ellipse([x - r, y - r, x + r, y + r], **k)

def to_img(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

def ground(w, h, col, seed, amp=.16):
    n = 1024; v = 1 + amp * 2 * (noise(n, 2.4, seed) - .5) - .35 * cracks(n, seed + 5)
    a = np.tile(v, (h // n + 1, w // n + 1))[:h, :w]
    return to_img(a[..., None] * np.array(col))

# --------------------------------------------------------------- COMMUN : cascade, passants, vues des deux portails
def capsule():
    """atlas de l'interieur de la capsule (scene 1), grille de 4 x 4 cases de 256. Objets humains, lettres latines"""
    from PIL import ImageFont
    F = lambda t: ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", t)
    def fond(w, h, c, seed, a=.10):
        g = 1 + (noise(1024, 2.4, seed)[:h, :w] - .5) * a * 4; return to_img(np.stack([g * k for k in c], -1))
    im = Image.new("RGB", (1024, 1024)); og = (240, 140, 60); bl = (228, 224, 212); no = (28, 28, 32); g = np.random.default_rng(3)
    def mid(d, x, y, t, s, c): d.text((x, y), t, font=F(s), fill=c, anchor="mm")
    p = fond(512, 256, (.17, .17, .19), 1); d = ImageDraw.Draw(p)      # clavier
    d.rounded_rectangle([10, 10, 501, 245], 14, outline=(70, 70, 76), width=4)
    for r in range(5):
        for k in range(14):
            if r == 4 and 3 < k < 9: continue
            x = 24 + k * 33.4; y = 24 + r * 43; c = og if (r, k) in ((0, 0), (2, 13), (4, 13)) else (214, 210, 198) if k > 10 else (92, 92, 100)
            d.rounded_rectangle([x, y + 3, x + 28, y + 38], 5, fill=tuple(v // 3 for v in c)); d.rounded_rectangle([x + 1, y, x + 27, y + 32], 5, fill=c); d.rectangle([x + 8, y + 9, x + 8 + int(g.integers(4, 11)), y + 13], fill=no if k > 10 else (190, 190, 190))
    d.rounded_rectangle([24 + 4 * 33.4, 196, 24 + 9 * 33.4 - 6, 228], 5, fill=(110, 110, 118)); im.paste(p, (0, 0))
    p = fond(512, 256, (.40, .40, .43), 2); d = ImageDraw.Draw(p)      # panneau de commutateurs
    for x0, x1, t in ((8, 170, "AIR"), (178, 340, "CAP"), (348, 504, "TEMPS")):
        d.rounded_rectangle([x0, 8, x1, 247], 10, outline=(215, 210, 198), width=3); d.rectangle([x0 + 30, 0, x1 - 30, 24], fill=(102, 102, 110)); mid(d, (x0 + x1) / 2, 14, t, 20, bl)
        for r in range(3):
            for k in range(4):
                x = x0 + 24 + k * 36; y = 52 + r * 64; d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=no); c = [(70, 60, 50), og, (190, 40, 30), (240, 200, 90)][int(g.integers(0, 4))]; d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=c); d.rectangle([x - 10, y + 16, x + 10, y + 20], fill=bl); d.rectangle([x - 6, y + 25, x + 6, y + 28], fill=(150, 148, 140))
    im.paste(p, (512, 0))
    for q, (t, a, n) in enumerate((("BAR", 205, 8), ("AN", 330, 12))):      # cadrans
        p = fond(256, 256, (.22, .22, .24), 4 + q); d = ImageDraw.Draw(p); d.ellipse([10, 10, 246, 246], fill=(120, 118, 114)); d.ellipse([22, 22, 234, 234], fill=(236, 230, 210))
        d.arc([44, 44, 212, 212], 330, 45, fill=(200, 50, 30), width=14)
        for k in range(n * 2 + 1):
            b = math.radians(135 + 270 * k / n / 2); r0 = 78 if k % 2 == 0 else 90; d.line([128 + r0 * math.cos(b), 128 + r0 * math.sin(b), 128 + 100 * math.cos(b), 128 + 100 * math.sin(b)], fill=no, width=5 if k % 2 == 0 else 3)
        mid(d, 128, 178, t, 30, no); b = math.radians(a); d.line([128 - 20 * math.cos(b), 128 - 20 * math.sin(b), 128 + 82 * math.cos(b), 128 + 82 * math.sin(b)], fill=(200, 50, 30), width=8); d.ellipse([114, 114, 142, 142], fill=no); im.paste(p, (q * 256, 256))
    p = fond(256, 256, (.36, .36, .39), 7); d = ImageDraw.Draw(p); d.rounded_rectangle([12, 12, 243, 243], 10, outline=(150, 148, 144), width=5)      # grille d'aeration
    for k in range(9): d.rounded_rectangle([30, 32 + k * 22, 225, 44 + k * 22], 5, fill=(16, 16, 18)); d.line([32, 46 + k * 22, 223, 46 + k * 22], fill=(140, 140, 144), width=2)
    for x in (22, 233):
        for y in (22, 233): d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(190, 186, 176))
    im.paste(p, (512, 256))
    a = np.asarray(fond(256, 256, (.80, .78, .74), 8, .06)) / 255.; yy, xx = np.mgrid[0:256, 0:256]; a = a * (1 - .10 * ((xx // 4 + yy // 4) % 2))[..., None]      # toile du siege, coutures
    p = to_img(a); d = ImageDraw.Draw(p)
    for y in (0, 64, 128, 192): d.rectangle([0, y, 255, y + 5], fill=(120, 116, 110)); [d.line([x, y + 11, x + 9, y + 11], fill=(236, 232, 222), width=2) for x in range(3, 256, 16)]
    im.paste(p, (768, 256))
    p = fond(256, 256, (.93, .90, .80), 9); d = ImageDraw.Draw(p); d.rectangle([0, 0, 255, 40], fill=(210, 90, 50)); mid(d, 128, 20, "AVANT DÉPART", 26, bl)      # liste
    for k, t in enumerate(("sas fermé", "air", "siège bloqué", "cap", "année", "retour ?")):
        y = 66 + k * 32; d.rectangle([18, y - 9, 36, y + 9], outline=no, width=3); d.text((48, y - 11), t, font=F(19), fill=no)
        if k < 5: d.line([20, y, 27, y + 8, 42, y - 13], fill=(40, 90, 170), width=4)
    im.paste(p, (0, 512))
    p = Image.new("RGB", (256, 256), (240, 236, 224)); d = ImageDraw.Draw(p)      # photographie : une maison pres d'un lac
    d.rectangle([14, 14, 241, 200], fill=(150, 190, 215)); d.ellipse([170, 30, 210, 70], fill=(250, 225, 160)); d.polygon([(14, 130), (80, 60), (140, 125), (180, 85), (241, 130)], fill=(110, 130, 150)); d.rectangle([14, 130, 241, 200], fill=(90, 140, 160)); d.polygon([(14, 150), (130, 140), (170, 200), (14, 200)], fill=(110, 150, 90))
    d.rectangle([56, 118, 104, 158], fill=(225, 205, 175)); d.polygon([(48, 120), (80, 92), (112, 120)], fill=(180, 80, 55)); d.rectangle([74, 134, 86, 158], fill=(110, 70, 50)); mid(d, 128, 226, "à bientôt", 28, (60, 60, 90)); im.paste(p, (256, 512))
    p = fond(256, 256, (.93, .92, .89), 11, .05); d = ImageDraw.Draw(p); d.rounded_rectangle([14, 14, 241, 241], 16, outline=(190, 186, 178), width=4); d.rectangle([104, 50, 152, 178], fill=(200, 50, 36)); d.rectangle([64, 90, 192, 138], fill=(200, 50, 36)); mid(d, 128, 210, "SECOURS", 32, (200, 50, 36)); im.paste(p, (512, 512))
    p = fond(256, 256, (.80, .20, .13), 12, .06); d = ImageDraw.Draw(p); d.rectangle([0, 70, 255, 190], fill=bl); mid(d, 128, 106, "EXTINCTEUR", 34, no); mid(d, 128, 150, "tirer, viser, presser", 21, no); im.paste(p, (768, 512))
    p = fond(512, 128, (.93, .55, .22), 13); d = ImageDraw.Draw(p)      # bande de danger
    for k in range(-1, 9): d.polygon([(k * 64, 128), (k * 64 + 32, 128), (k * 64 + 96, 0), (k * 64 + 64, 0)], fill=(34, 34, 38))
    im.paste(p, (0, 768))
    p = fond(512, 128, (.30, .46, .62), 14, .06); d = ImageDraw.Draw(p); d.rectangle([0, 0, 511, 12], fill=bl); d.rectangle([0, 115, 511, 127], fill=bl); mid(d, 256, 64, "O2  RESPIRATION", 44, bl); im.paste(p, (0, 896))
    for q, t in enumerate(("VIVRES", "OUTILS")):      # portes de casiers
        p = fond(256, 256, (.86, .85, .81), 15 + q); d = ImageDraw.Draw(p); d.rounded_rectangle([8, 8, 247, 247], 18, outline=(120, 118, 114), width=5); d.rounded_rectangle([22, 22, 233, 233], 12, outline=(170, 168, 162), width=3); d.rounded_rectangle([70, 168, 186, 206], 10, fill=(40, 40, 44)); d.rounded_rectangle([82, 176, 174, 190], 6, fill=(170, 168, 162)); mid(d, 128, 84, t, 40, (70, 70, 76)); d.rectangle([60, 112, 196, 120], fill=og)
        for x in (24, 231):
            for y in (24, 231): d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=(130, 128, 122))
        for k in range(14): x, y = g.integers(20, 230, 2); d.line([int(x), int(y), int(x + g.integers(-18, 18)), int(y + g.integers(-8, 8))], fill=(196, 194, 188), width=1)
        im.paste(p, (512 + q * 256, 768))
    im.save(os.path.join(OUT, "S1_Capsule.png"), optimize=True); print("S1_Capsule")

def commun():
    n = 512; a = noise(n, 2.7, 401, 1, 16); b = noise(n, 2.3, 402, 1, 11); c = noise(n, 3.0, 403, 1, 5); v = np.round((a * .5 + b * .3 + c * .4) / 1.2 * 9) / 9; f = ss(.30, .58, v)
    save("Commun_Cascade", np.array([.60, .70, .88]) * (1 - f[..., None]) + np.array([.97, .99, 1.]) * f[..., None])
    # passants : 8 silhouettes peintes sur fond transparent, a poser sur des plans (decoupe alpha)
    K = 3; W, H = 1024 * K, 256 * K; im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = np.random.default_rng(12)
    robes = [(92, 58, 128), (176, 132, 82), (66, 96, 110), (150, 72, 66), (206, 190, 164), (86, 74, 96), (188, 150, 70), (112, 120, 88)]
    for i, col in enumerate(robes):
        cx = (i + .5) * W / 8; h = H * (.93 if i != 5 else .70); y0 = H * .985; Y = lambda t: y0 - t * h; w = h * .5; dk = tuple(int(v * .68) for v in col); lt = tuple(min(255, int(v * 1.22)) for v in col); sk = (196, 150, 118) if i % 3 else (128, 88, 66); s = 1 if i % 2 else -1
        d.polygon([(cx - s * w * .10, Y(.06)), (cx - s * w * .24, Y(0)), (cx - s * w * .10, Y(0)), (cx, Y(.10))], fill=(54, 42, 44)); d.polygon([(cx + s * w * .10, Y(.06)), (cx + s * w * .26, Y(0)), (cx + s * w * .08, Y(0))], fill=(54, 42, 44))
        d.polygon([(cx - w * .13, Y(.82)), (cx + w * .13, Y(.82)), (cx + w * .20, Y(.76)), (cx + w * .17, Y(.50)), (cx + w * .30, Y(.05)), (cx - w * .28, Y(.05)), (cx - w * .17, Y(.50)), (cx - w * .20, Y(.76))], fill=col)
        d.polygon([(cx - s * w * .02, Y(.80)), (cx - s * w * .20, Y(.76)), (cx - s * w * .17, Y(.50)), (cx - s * w * .28, Y(.05)), (cx - s * w * .10, Y(.05))], fill=dk); d.line([(cx + s * w * .05, Y(.48)), (cx + s * w * .12, Y(.06))], fill=lt, width=4 * K)
        d.line([(cx + s * w * .17, Y(.76)), (cx + s * w * .27, Y(.60)), (cx + s * w * .20, Y(.46))], fill=dk, width=int(w * .085)); d.rectangle([cx - w * .165, Y(.52), cx + w * .165, Y(.49)], fill=(206, 164, 84))
        circ(d, cx, Y(.905), h * .058, fill=sk)
        if i in (0, 4, 6): d.polygon([(cx - w * .15, Y(.80)), (cx - w * .13, Y(.95)), (cx, Y(1.0)), (cx + w * .13, Y(.95)), (cx + w * .15, Y(.80)), (cx + s * w * .02, Y(.86))], fill=dk)
        else: d.pieslice([cx - h * .064, Y(.972), cx + h * .064, Y(.845)], 180 - 10 * s, 360 - 10 * s, fill=(58, 44, 46))
    im = im.resize((1024, 256), Image.LANCZOS); A = np.asarray(im).copy(); bg = A[..., 3] < 8; A[bg, :3] = (110, 90, 100); Image.fromarray(A).save(os.path.join(OUT, "Commun_Passants.png"), optimize=True); print("Commun_Passants")
    # portails de fin : a gauche notre epoque (ville de nuit, bleu), a droite leur monde (or)
    y, x = np.mgrid[0:512, 0:512] / 512.; r = np.hypot(x - .5, y - .5) * 2; q = noise(1024, 2.6, 410)[:512, :512]
    A = np.array([.05, .10, .24]) + (1 - y[..., None]) * np.array([.02, .05, .16]) + ss(.75, .1, np.abs(y - .62))[..., None] * np.array([.30, .34, .46]) + (np.round(q * 6) / 6 - .5)[..., None] * .10; im = to_img(A); d = ImageDraw.Draw(im); g = np.random.default_rng(4)
    for i in range(70): px, py = g.integers(0, 512), g.integers(0, 230); d.point((px, py), fill=(230, 236, 255))
    circ(d, 356, 120, 26, fill=(226, 232, 244)); circ(d, 346, 114, 6, fill=(200, 208, 226))
    for lay, (c0, hh) in enumerate((((62, 82, 128), 150), ((34, 46, 82), 110))):
        px = -10
        while px < 512:
            bw = int(g.integers(18, 46)); bh = int(hh * g.uniform(.45, 1.25)); d.rectangle([px, 400 - bh, px + bw, 512], fill=c0)
            for u in range(px + 4, px + bw - 4, 7):
                for t in range(400 - bh + 6, 400, 9):
                    if g.random() < .34: d.rectangle([u, t, u + 2, t + 4], fill=(255, 214, 140) if g.random() < .8 else (170, 220, 255))
            px += bw + int(g.integers(0, 6))
    d.polygon([(0, 512), (0, 420), (170, 396), (340, 410), (512, 392), (512, 512)], fill=(16, 24, 46)); d.polygon([(214, 408), (298, 408), (272, 512), (150, 512)], fill=(70, 84, 120)); left = np.asarray(im) / 255.
    B = np.array([.98, .80, .46]) * (1.12 - .42 * r[..., None]) + (np.round(q * 6) / 6 - .5)[..., None] * .12; B = B * (1 - ss(.5, 1.0, y)[..., None] * np.array([.12, .30, .22])); im = to_img(B); d = ImageDraw.Draw(im)
    for R_ in (96, 128, 164): circ(d, 256, 210, R_, outline=(255, 244, 206), width=5)
    circ(d, 256, 210, 62, fill=(255, 252, 232))
    for s in (-1, 1):
        for k in range(4): px = 256 + s * (70 + k * 44); h = 250 - k * 16; d.rectangle([px - 9, 420 - h, px + 9, 420], fill=(206 - k * 8, 150 - k * 6, 96)); d.polygon([(px - 9, 420 - h), (px + 9, 420 - h - s * 14), (px + 9, 420 - h)], fill=(206 - k * 8, 150 - k * 6, 96))
    d.polygon([(0, 512), (0, 424), (512, 424), (512, 512)], fill=(190, 134, 92)); d.polygon([(226, 424), (286, 424), (350, 512), (162, 512)], fill=(244, 206, 140))
    for i, (px, h) in enumerate(((150, 118), (196, 104), (318, 106), (364, 120), (108, 126), (408, 128))):
        b = 440 + (h - 100) * .9; c = (112, 66, 116) if i % 2 else (132, 84, 96); d.polygon([(px - h * .17, b), (px - h * .10, b - h * .74), (px + h * .10, b - h * .74), (px + h * .17, b)], fill=c); circ(d, px, b - h * .86, h * .075, fill=c); s = 1 if px < 256 else -1; d.line([(px + s * h * .08, b - h * .68), (px + s * h * .30, b - h * .62)], fill=c, width=6)
    right = np.asarray(im) / 255.; save("S4_Portails", np.concatenate([left, right], 1))

# --------------------------------------------------------------- SCENE 2
def s2():
    # facade : 4 travees x 4 etages, fenetres hautes a sommet arrondi, pilastres, bandeau
    k = 256
    def win(d, S, lit=None, frame=False):
        c = S // 4; g = np.random.default_rng(4)
        for j in range(4):
            for i in range(4):
                x, y = i * c, j * c; on = g.random() < .5; lev = int(g.integers(120, 256))
                if lit is True and not on: continue
                f = lev if lit is True else 255; e = 0.035 if frame else 0
                for s in (0, 1):
                    a, b = x + c * (.20 + .315 * s - e), x + c * (.485 + .315 * s + e)
                    t = y + c * (.17 - e); r = (b - a) / 2
                    d.rectangle([a, t + r, b, y + c * (.80 + e)], fill=f); d.ellipse([a, t, b, t + 2 * r], fill=f)
    glass = draw_mask(N, lambda d, S: win(d, S)); fr = draw_mask(N, lambda d, S: win(d, S, None, True)); lit = draw_mask(N, lambda d, S: win(d, S, True))
    def bars(d, S):
        c = S // 4
        for j in range(4):
            for q in (.42, .62): d.line([0, (j + q) * c, S, (j + q) * c], fill=255, width=S // 256)
        for i in range(4):
            for q in (.3425, .6575): d.line([(i + q) * c, 0, (i + q) * c, S], fill=255, width=S // 256)
    bar = draw_mask(N, bars) * glass; glass = np.clip(glass - bar, 0, 1)
    yy, xx = np.mgrid[0:N, 0:N]; u = (xx % k) / k; v = (yy % k) / k
    pil = ss(.09, .06, np.minimum(u, 1 - u)); band = ss(.90, .92, v) * ss(1.0, .985, v)
    P = paint(N, 11); h = .5 + pil * .3 + band * .5 + (fr - glass) * .25 - glass * .5
    ao = blur(h, 7) - h; joint = ((yy % 64) < 2) * (1 - fr) * (1 - band)
    stone = P * (1 - .55 * np.clip(ao, 0, 1))[..., None] * (1 - .16 * joint)[..., None] * (1 + .10 * pil + .10 * band)[..., None]
    stone *= (1 - .35 * cracks(N, 13, .004, .72))[..., None]
    gl = np.array([.20, .27, .38]) * (1 + .7 * (noise(N, 2.5, 9) - .5) + .5 * ss(.7, .2, v))[..., None]
    save("S2_Facade", stone * (1 - glass[..., None]) + gl * glass[..., None]); save("S2_Facade_N", normal(blur(h, 1.2) * 3, 1.4))
    vv = .55 + .45 * ss(.2, .8, v) ; save("S2_Facade_E", (lit * (1 - bar) * vv * (.85 + .3 * noise(N, 2, 3)))[..., None] * np.array([1., .66, .30]))
    # dallage : grandes dalles, bandes et anneaux ouverts aux croisements
    def j(d, S):
        c = S // 2; w = S // 170
        for i in range(3):
            d.line([i * c, 0, i * c, S], fill=255, width=w); d.line([0, i * c, S, i * c], fill=255, width=w)
        for a in range(2):
            for b in range(2):
                if (a + b) % 2 == 0: d.line([(a + .5) * c, b * c, (a + .5) * c, (b + 1) * c], fill=255, width=w)
                else: d.line([a * c, (b + .5) * c, (a + 1) * c, (b + .5) * c], fill=255, width=w)
    J = draw_mask(N, j); J = np.maximum(J, np.roll(np.roll(J, 1, 0), 1, 1)); P = paint(N, 21)
    g = np.random.default_rng(3).uniform(-.07, .07, (4, 4)); g[1, :2] = g[0, :2]; g[:2, 3] = g[:2, 2]; g[2:, 1] = g[2:, 0]; g[3, 2:] = g[2, 2:]; P = P + np.kron(g, np.ones((N // 4, N // 4)))[..., None] * .8
    cr = cracks(N, 23, .004, .66)
    save("S2_Dallage", P * (1 - .62 * blur(J, 1.2) - .18 * blur(J, 9) - .4 * cr)[..., None]); save("S2_Dallage_N", normal(-blur(J, 1.5) * 2 - cr * .7 + noise(N, 1.6, 8) * .6, 1.6))
    # atlas details 2048 : plan de la ville | medaillon | planches | dos de livres | banniere | cadran
    A = 2048; im = Image.new("RGB", (A, A)); ink = (43, 47, 92); vio = (124, 70, 214)
    # 0 plan (0,0)-(1024,1024)
    p = ground(1024, 1024, (.86, .79, .66), 31); d = ImageDraw.Draw(p); C = 512
    for r in (60, 150, 250, 350, 440): circ(d, C, C, r, outline=ink, width=5 if r in (150, 440) else 3)
    for i in range(16):
        t = 2 * math.pi * i / 16; r0 = 60 if i % 2 == 0 else 150; d.line([C + r0 * math.cos(t), C + r0 * math.sin(t), C + 440 * math.cos(t), C + 440 * math.sin(t)], fill=ink, width=3)
    g = np.random.default_rng(7)
    for q in range(230):
        r = g.choice([105, 200, 300, 395]) + g.uniform(-26, 26); t = g.uniform(0, 2 * math.pi)
        if abs((t / (2 * math.pi) * 16) % 1 - .5) > .38: continue
        s = g.uniform(8, 20); x, y = C + r * math.cos(t), C + r * math.sin(t)
        pts = [(x + s * math.cos(t + a), y + s * math.sin(t + a)) for a in (.7, 2.4, 3.9, 5.5)]; d.polygon(pts, outline=ink, fill=(198, 176, 146) if g.random() < .6 else None)
    circ(d, C, C, 40, outline=vio, width=10); ring_text(d, C, C, 474, 13, 60, 100, ink, 3); d.rectangle([14, 14, 1009, 1009], outline=ink, width=4)
    im.paste(p, (0, 0))
    # 1 medaillon sol (1024,0)-(2048,1024)
    p = ground(1024, 1024, (.78, .73, .66), 33); d = ImageDraw.Draw(p); dk = (74, 66, 74); go = (176, 130, 66)
    for r, w, c in ((505, 10, dk), (470, 5, dk), (380, 34, go), (335, 5, dk), (170, 26, go), (130, 5, dk)): circ(d, C, C, r, outline=c, width=w)
    ring_text(d, C, C, 424, 24, 36, 300, dk, 6)
    for i in range(12):
        t = 2 * math.pi * i / 12; a, b = (175, 332); q = .07
        d.polygon([(C + a * math.cos(t - q), C + a * math.sin(t - q)), (C + b * math.cos(t), C + b * math.sin(t)), (C + a * math.cos(t + q), C + a * math.sin(t + q))], fill=dk if i % 3 else go)
    circ(d, C, C, 52, fill=dk); circ(d, C, C, 30, fill=vio); im.paste(p, (1024, 0))
    # 2 et 3 planches d'ingenieur (0,1024) et (512,1024), 512x640
    for q in range(2):
        p = ground(512, 640, (.88, .83, .72), 35 + q); d = ImageDraw.Draw(p); d.rectangle([12, 12, 499, 627], outline=ink, width=3)
        if q == 0:   # elevation du grand anneau et de sa tour
            circ(d, 256, 190, 130, outline=ink, width=16); circ(d, 256, 190, 96, outline=ink, width=3); circ(d, 256, 190, 18, outline=vio, width=6)
            d.polygon([(206, 440), (232, 322), (280, 322), (306, 440)], outline=ink, width=4); d.line([60, 440, 452, 440], fill=ink, width=4)
            for i in range(9): d.line([40, 60 + i * 47, 40 + (24 if i % 2 else 12), 60 + i * 47], fill=ink, width=3)
            d.line([256, 40, 256, 440], fill=(150, 80, 70), width=2)
        else:        # coupe d'un pont et engrenage d'anneaux
            d.arc([50, 90, 462, 500], 180, 360, fill=ink, width=8); d.line([30, 90, 482, 90], fill=ink, width=8)
            for i in range(9): x = 66 + i * 47; d.line([x, 90, x, 295 - math.sqrt(max(0, 205**2 - (x - 256)**2))], fill=ink, width=3)
            for x, r in ((150, 60), (290, 84), (410, 44)): circ(d, x, 380, r, outline=ink, width=5); circ(d, x, 380, r * .3, outline=vio, width=4)
        text(d, 60, 490, 452, 610, 11, 40 + q, ink, 3); im.paste(p, (q * 512, 1024))
    # 4 dos de livres (0,1664)-(1024,2048)
    p = Image.new("RGB", (1024, 384), (24, 18, 18)); d = ImageDraw.Draw(p); x = 4; g = np.random.default_rng(12); i = 0
    pal = [(122, 52, 44), (56, 66, 92), (150, 112, 66), (70, 84, 70), (92, 66, 96), (164, 142, 108), (64, 50, 44)]
    while x < 1010:
        w = int(g.integers(26, 62)); h = int(g.integers(270, 372)); c = pal[g.integers(0, 7)]; w = min(w, 1020 - x)
        d.rectangle([x, 384 - h, x + w - 3, 384], fill=c); d.line([x + 3, 384 - h, x + 3, 384], fill=tuple(int(v * 1.35) for v in c), width=3); d.line([x + w - 6, 384 - h, x + w - 6, 384], fill=tuple(int(v * .6) for v in c), width=4)
        for q in (.18, .24, .8): d.line([x + 2, 384 - h * q, x + w - 5, 384 - h * q], fill=(206, 170, 100), width=3)
        if w > 34: glyph(d, x + w / 2 - 1, 384 - h * .6, w * .24, 500 + i, (216, 184, 120), 3)
        x += w; i += 1
    im.paste(p, (0, 1664))
    # 5 banniere (1024,1024)-(1536,2048)
    p = ground(512, 1024, (.36, .16, .22), 37, .1); d = ImageDraw.Draw(p); go = (206, 164, 92); d.rectangle([26, 26, 485, 997], outline=go, width=8); d.rectangle([44, 44, 467, 979], outline=go, width=3)
    circ(d, 256, 330, 150, outline=go, width=30); circ(d, 256, 330, 104, outline=go, width=4); d.polygon([(256, 250), (290, 330), (256, 410), (222, 330)], fill=(150, 104, 226))
    for i in range(5): glyph(d, 256, 570 + i * 84, 27, 610 + i, go, 6)
    im.paste(p, (1024, 1024))
    # 6 panneau grave (1536,1024)-(2048,1536) ; 7 carnet ouvert (1536,1536)-(2048,2048)
    p = ground(512, 512, (.72, .66, .58), 39); d = ImageDraw.Draw(p); d.rectangle([18, 18, 493, 493], outline=(80, 70, 66), width=6); text(d, 56, 60, 456, 460, 18, 70, (80, 70, 66), 5); im.paste(p, (1536, 1024))
    p = ground(512, 512, (.90, .85, .74), 41, .08); d = ImageDraw.Draw(p); d.line([256, 0, 256, 512], fill=(150, 130, 104), width=8); text(d, 34, 40, 226, 470, 10, 71, ink, 3); circ(d, 384, 150, 82, outline=ink, width=9); circ(d, 384, 150, 16, fill=vio); text(d, 290, 280, 480, 470, 10, 72, ink, 3); im.paste(p, (1536, 1536))
    im.save(os.path.join(OUT, "S2_Details.png"), optimize=True); print("S2_Details")

# --------------------------------------------------------------- SCENE 3
def vaisseaux():
    """tole des vaisseaux de la cite : 8 bandes raccordables en U, avec hublots allumes (carte d'emission)"""
    W, H, n = 1024, 128, 8; im = Image.new("RGB", (W, H * n)); em = Image.new("RGB", (W, H * n)); g = np.random.default_rng(17); og = (206, 152, 78); dk = (52, 46, 54); chaud = (255, 176, 84)
    def fond(c, seed, a=.10):
        z = 1 + (noise(1024, 2.6, seed)[:H, :] - .5) * a * 5 + (noise(1024, 2.0, seed + 9, .2, 3)[:H, :] - .5) * a * 2; return to_img(np.stack([z * k for k in c], -1))
    def plaques(d, c, pas, y0=0, y1=127, riv=True):
        x = 0
        while x < W:
            w = int(g.choice(pas)); w = min(w, W - x); d.line([x, y0, x, y1], fill=c, width=3); d.line([x + 3, y0, x + 3, y1], fill=tuple(min(255, int(v * 1.9 + 40)) for v in c), width=1)
            if riv: [d.ellipse([x + 9, y, x + 13, y + 4], fill=c) for y in range(y0 + 8, y1 - 6, 18)]
            x += w
    p = fond((.86, .79, .68), 1); d = ImageDraw.Draw(p); plaques(d, (120, 104, 88), (128, 192, 96)); d.line([0, 64, W, 64], fill=(150, 132, 112), width=3); [d.rectangle([x, 84, x + 40, 104], outline=(130, 112, 96), width=3) for x in range(60, W, 256)]; im.paste(p, (0, 0))      # 0 coque ivoire
    p = fond((.84, .77, .66), 2); e = Image.new("RGB", (W, H)); d = ImageDraw.Draw(p); de = ImageDraw.Draw(e); plaques(d, (120, 104, 88), (256,), 0, 127, False); d.rectangle([0, 14, W, 22], fill=og); d.rectangle([0, 106, W, 114], fill=og)
    for i in range(16):
        x = i * 64 + 14; d.rounded_rectangle([x - 5, 30, x + 41, 98], 20, fill=(150, 118, 78)); d.rounded_rectangle([x, 35, x + 36, 93], 17, fill=(44, 52, 72))
        if g.random() < .7: c = tuple(int(v * g.uniform(.75, 1)) for v in chaud); d.rounded_rectangle([x, 35, x + 36, 93], 17, fill=c); de.rounded_rectangle([x, 35, x + 36, 93], 17, fill=c)
        d.line([x + 18, 35, x + 18, 93], fill=(120, 92, 62), width=3); de.line([x + 18, 35, x + 18, 93], fill=0, width=3)
    im.paste(p, (0, H)); em.paste(e, (0, H))      # 1 rangee de fenetres
    p = fond((.34, .54, .49), 3, .16); d = ImageDraw.Draw(p); plaques(d, (44, 74, 68), (64, 64, 128)); [d.line([0, y, W, y], fill=(50, 82, 76), width=2) for y in (32, 64, 96)]; im.paste(p, (0, 2 * H))      # 2 cuivre patine, ecailles
    p = fond((.25, .22, .27), 4, .16); d = ImageDraw.Draw(p); [(d.rectangle([x, 0, x + 12, 127], fill=(84, 74, 82)), d.line([x + 13, 0, x + 13, 127], fill=(24, 20, 26), width=3)) for x in range(0, W, 64)]; d.rectangle([0, 58, W, 68], fill=(74, 64, 72)); im.paste(p, (0, 3 * H))      # 3 ventre nervure
    p = fond((.78, .57, .29), 5, .12); d = ImageDraw.Draw(p); [d.line([0, y, W, y], fill=(120, 80, 40), width=4) for y in (14, 113)]
    for i in range(16): glyph(d, i * 64 + 32, 64, 19, 700 + i, (104, 68, 36), 6)
    im.paste(p, (0, 4 * H))      # 4 bandeau d'or grave
    p = fond((.52, .35, .23), 6, .16); d = ImageDraw.Draw(p); [d.line([0, y, W, y], fill=(70, 44, 30), width=3) for y in range(0, 128, 16)]; [d.line([int(x), y, int(x), y + 16], fill=(70, 44, 30), width=3) for y in range(0, 128, 16) for x in g.integers(0, W, 6)]; im.paste(p, (0, 5 * H))      # 5 pont en bois
    p = fond((.20, .27, .40), 7, .20); d = ImageDraw.Draw(p); [d.line([x, 0, x + 70, 127], fill=(120, 150, 186), width=9) for x in range(40, W, 340)]; [d.line([x, 0, x, 127], fill=(196, 148, 80), width=10) for x in range(0, W, 128)]; d.rectangle([0, 0, W, 7], fill=(196, 148, 80)); d.rectangle([0, 120, W, 127], fill=(196, 148, 80)); im.paste(p, (0, 6 * H))      # 6 verriere
    p = Image.new("RGB", (W, H), (26, 20, 34)); e = Image.new("RGB", (W, H)); d = ImageDraw.Draw(p); de = ImageDraw.Draw(e)
    for x in range(0, W, 32): d.rectangle([x + 8, 10, x + 23, 117], fill=(150, 92, 255)); de.rectangle([x + 8, 10, x + 23, 117], fill=(140, 72, 255))
    im.paste(p, (0, 7 * H)); em.paste(e.filter(ImageFilter.GaussianBlur(2)), (0, 7 * H))      # 7 grille d'energie violette
    im.save(os.path.join(OUT, "S2_Vaisseaux.png"), optimize=True); em.save(os.path.join(OUT, "S2_Vaisseaux_E.png"), optimize=True); print("S2_Vaisseaux")

def s3():
    # regolithe
    P = paint(N, 111, .012); h = noise(N, 2.2, 112) * .8; g = np.random.default_rng(5); yy, xx = np.mgrid[0:N, 0:N]
    for i in range(70):
        x, y = g.integers(0, N, 2); r = 5 + 58 * g.random() ** 4
        dx = np.abs(xx - x); dx = np.minimum(dx, N - dx); dy = np.abs(yy - y); dy = np.minimum(dy, N - dy); q = np.sqrt(dx**2 + dy**2) / r
        h += (np.exp(-((q - 1) / .22) ** 2) * .5 - np.exp(-(q / .75) ** 4) * .6) * min(1, r / 34)
    sh = np.roll(h, 3, 1) - np.roll(h, -3, 1) + np.roll(h, 3, 0) - np.roll(h, -3, 0)
    save("S3_Regolithe", P * (1 - np.clip(sh * .55, -.16, .3) - .10 * (noise(N, .9, 6) - .5))[..., None]); save("S3_Regolithe_N", normal(blur(h, 1) * 4, 1.3))
    # monolithe : panneaux sombres, rainures decalees, quelques glyphes
    def pan(d, S):
        w = S // 200
        for y in (0, .25, .62, 1): d.line([0, y * S, S, y * S], fill=255, width=w)
        for x, a, b in ((.3, 0, .25), (.75, 0, .25), (.5, .25, .62), (0, .25, .62), (1, .25, .62), (.18, .62, 1), (.64, .62, 1)): d.line([x * S, a * S, x * S, b * S], fill=255, width=w)
    def gl(d, S):
        d.line([.06 * S, .435 * S, .16 * S, .435 * S], fill=255, width=S // 180); d.line([.34 * S, .435 * S, .44 * S, .435 * S], fill=255, width=S // 180)
        glyph(d, .25 * S, .435 * S, .062 * S, 903, 255, S // 110); glyph(d, .41 * S, .81 * S, .075 * S, 905, 255, S // 110)
        for i in range(8): glyph(d, (.555 + i * .053) * S, .30 * S, .014 * S, 920 + i, 255, S // 330)
    J = draw_mask(N, pan); J = np.maximum(J, np.maximum(J[::-1], 0) * 0 + J); G = draw_mask(N, gl); P = paint(N, 121, .02)
    e = np.clip(blur(J, 5) * 2, 0, 1)
    save("S3_Monolithe", P * (1 - .6 * J - .5 * G + .10 * e)[..., None] * (1 - .25 * ss(.55, .7, noise(N, 2.2, 125)))[..., None]); save("S3_Monolithe_N", normal(-blur(J, 1.2) * 2 - blur(G, 1) * 1.6 + noise(N, 1.4, 9) * .25, 1.6))
    # atlas : 0 medaillon sol | 1 schema des anneaux | 2 courbe de surcharge | 3 carte planete | 4 frise de la chute | 5 stele
    A = 2048; im = Image.new("RGB", (A, A)); C = 512
    p = ground(1024, 1024, (.30, .30, .34), 131); d = ImageDraw.Draw(p); go = (178, 142, 84); lt = (150, 148, 158); vio = (150, 92, 240)
    for r, w, c in ((504, 14, go), (462, 4, lt), (372, 4, lt), (350, 20, go), (210, 4, lt), (190, 12, go)): circ(d, C, C, r, outline=c, width=w)
    ring_text(d, C, C, 417, 25, 36, 700, lt, 6)
    for i in range(24): t = 2 * math.pi * i / 24; a, b = 216, (345 if i % 2 == 0 else 285); d.line([C + a * math.cos(t), C + a * math.sin(t), C + b * math.cos(t), C + b * math.sin(t)], fill=go if i % 6 == 0 else lt, width=8 if i % 6 == 0 else 4)
    circ(d, C, C, 90, outline=go, width=10); im.paste(p, (0, 0))
    bg = (13, 9, 24); v2 = (196, 160, 255); al = (255, 176, 92)
    def scr(): p = Image.new("RGB", (512, 512), bg); d = ImageDraw.Draw(p); d.rectangle([14, 14, 497, 497], outline=vio, width=4); return p, d
    p, d = scr()                                   # anneaux, l'un est rompu
    for r, w in ((60, 8), (108, 8)): circ(d, 256, 220, r, outline=v2, width=w)
    d.arc([96, 60, 416, 380], 330, 640 - 20, fill=v2, width=10); d.arc([112, 40, 432, 360], 262, 318, fill=al, width=10); circ(d, 256, 220, 22, fill=(236, 220, 255)); text(d, 60, 410, 452, 480, 11, 80, v2, 3); im.paste(p, (1024, 0))
    p, d = scr(); g = np.random.default_rng(8); pts = [(50 + i * 8, 370 - 250 * (i / 51) ** 5 - 40 * (i / 51) * abs(math.sin(i * .9)) - g.uniform(0, 12)) for i in range(52)]   # surcharge
    for i in range(6): d.line([46, 120 + i * 50, 466, 120 + i * 50], fill=(52, 34, 88), width=2)
    d.line(pts[:40], fill=v2, width=7); d.line(pts[39:], fill=al, width=9); d.line([46, 150, 466, 150], fill=al, width=3); text(d, 60, 404, 452, 480, 11, 81, v2, 3); text(d, 46, 40, 300, 80, 12, 82, al, 4); im.paste(p, (1536, 0))
    p, d = scr(); circ(d, 256, 230, 150, outline=v2, width=6)          # planete fendue
    for q in (.35, .75): d.ellipse([256 - 150 * q, 80, 256 + 150 * q, 380], outline=(96, 66, 160), width=3)
    for q in (-75, 0, 75): x = math.sqrt(150**2 - q * q); d.line([256 - x, 230 + q, 256 + x, 230 + q], fill=(96, 66, 160), width=3)
    d.line([(300, 90), (276, 150), (312, 190), (270, 240), (296, 290), (262, 340)], fill=al, width=9); text(d, 60, 410, 452, 480, 11, 83, v2, 3); im.paste(p, (1024, 512))
    p, d = scr(); text(d, 48, 50, 464, 470, 15, 84, v2, 4); im.paste(p, (1536, 512))
    # frise de la chute : 4 tableaux 512x640
    skin = (222, 206, 180); coat = [(150, 58, 54), (70, 74, 118), (176, 128, 62)]
    def fig(d, x, y, h, c, up=False):
        w = h * .17; d.polygon([(x - w * .55, y - h * .8), (x + w * .55, y - h * .8), (x + w * 1.1, y), (x - w * 1.1, y)], fill=c); circ(d, x, y - h * .89, h * .085, fill=skin)
        if up: d.line([x - w * .4, y - h * .74, x - w * 1.7, y - h * 1.05], fill=c, width=int(h * .06)); d.line([x + w * .4, y - h * .74, x + w * 1.7, y - h * 1.05], fill=c, width=int(h * .06))
    for q in range(4):
        base = [(.50, .47, .50), (.24, .22, .34), (.20, .13, .30), (.42, .40, .44)][q]; p = ground(512, 640, base, 141 + q); d = ImageDraw.Draw(p); go = (206, 164, 96)
        if q == 0:      # ils quittent la planete, batissent
            circ(d, 380, 130, 70, fill=(110, 140, 176)); [circ(d, 210, 300, r, outline=go, width=w) for r, w in ((120, 20), (86, 5))]; d.polygon([(150, 520), (190, 420), (230, 420), (270, 520)], fill=(74, 72, 90)); [fig(d, 60 + i * 92, 560, 110 - i % 2 * 8, coat[i % 3], i % 2 == 0) for i in range(5)]
        if q == 1:      # l'anneau boit la lumiere de la planete
            circ(d, 256, 120, 84, fill=(120, 150, 186)); d.polygon([(180, 110), (332, 110), (270, 330), (242, 330)], fill=(150, 104, 226)); circ(d, 256, 360, 110, outline=go, width=22); [fig(d, 70 + i * 124, 580, 100, coat[i % 3], True) for i in range(4)]
        if q == 2:      # rupture
            circ(d, 256, 150, 96, fill=(104, 120, 156)); d.line([(300, 60), (262, 120), (296, 160), (240, 246)], fill=(214, 180, 255), width=13)
            for i in range(11): t = 2 * math.pi * i / 11 + .2; r = 110 + (i * 37 % 60); d.regular_polygon((256 + r * math.cos(t), 390 + r * .8 * math.sin(t), 26), 4, rotation=i * 33, fill=go)
            [fig(d, 90 + i * 160, 610, 92, coat[i % 3]) for i in range(3)]
        if q == 3:      # silence
            circ(d, 256, 180, 80, outline=(120, 118, 130), width=5); d.pieslice([40, 380, 472, 812], 180, 360, fill=(92, 90, 102)); d.arc([176, 330, 336, 490], 170, 320, fill=go, width=18); fig(d, 256, 600, 96, (56, 54, 66))
        d.rectangle([10, 10, 501, 629], outline=go, width=6); im.paste(p, (q * 512, 1024))
    p = ground(1024, 384, (.34, .33, .38), 151); d = ImageDraw.Draw(p); d.rectangle([12, 12, 1011, 371], outline=(178, 142, 84), width=6); text(d, 50, 50, 980, 350, 22, 85, (190, 184, 200), 6); im.paste(p, (0, 1664))
    p = ground(1024, 384, (.17, .17, .20), 152); im.paste(p, (1024, 1664))
    im.save(os.path.join(OUT, "S3_Details.png"), optimize=True); print("S3_Details")

# --------------------------------------------------------------- SCENE 4
def s4():
    P = paint(N, 211, .03); ve = np.abs(noise(N, 3.8, 213) - .5); ve2 = np.abs(noise(N, 3.4, 214) - .5)
    vein = ss(.02, 0, ve) * .55 + ss(.008, 0, ve2) * .35 * ss(.45, .6, noise(N, 3, 215)); cr = cracks(N, 217, .004, .66); pits = ss(.70, .78, noise(N, 1.1, 218, lo=14))
    save("S4_Marbre", (P + .05) * (1 - .30 * vein - .5 * cr - .07 * pits)[..., None] * (1 - vein[..., None] * np.array([.02, .05, .0]))); save("S4_Marbre_N", normal(-cr * 1.4 - pits * .4 + noise(N, 2.0, 219) * 1.1, 1.8))
    A = 2048; im = Image.new("RGB", (A, A)); C = 512
    p = ground(1024, 1024, (.86, .82, .76), 231); d = ImageDraw.Draw(p); dk = (128, 116, 112); go = (190, 156, 104)
    for r, w, c in ((504, 8, dk), (470, 4, dk), (380, 4, dk), (360, 22, go), (120, 14, go)): circ(d, C, C, r, outline=c, width=w)
    ring_text(d, C, C, 425, 25, 36, 800, dk, 6)
    for i in range(72): t = 2 * math.pi * i / 72; a, b = (150 if i % 6 == 0 else 270), 340; d.line([C + a * math.cos(t), C + a * math.sin(t), C + b * math.cos(t), C + b * math.sin(t)], fill=dk, width=5 if i % 6 == 0 else 3)
    im.paste(p, (0, 0))
    p = ground(1024, 512, (.84, .80, .74), 233); d = ImageDraw.Draw(p); d.rectangle([16, 16, 1007, 495], outline=dk, width=6); text(d, 60, 60, 970, 460, 24, 86, dk, 6); im.paste(p, (1024, 0))
    p = ground(1024, 512, (.84, .80, .74), 235); d = ImageDraw.Draw(p)     # frise : silhouettes marchant vers l'anneau
    circ(d, 860, 250, 150, outline=go, width=26); d.line([0, 440, 1024, 440], fill=dk, width=6)
    for i in range(7):
        x = 60 + i * 98; h = 190; w = 30; c = (150, 136, 130); d.polygon([(x - w * .5, 440 - h * .8), (x + w * .5, 440 - h * .8), (x + w, 440), (x - w, 440)], fill=c); circ(d, x, 440 - h * .9, 17, fill=c)
    im.paste(p, (1024, 512))
    im.paste(ground(2048, 1024, (.84, .80, .74), 237), (0, 1024)); im.save(os.path.join(OUT, "S4_Details.png"), optimize=True); print("S4_Details")

if __name__ == "__main__":
    for a in sys.argv[1:] or ["s2", "s3", "s4"]: globals()[a]()
