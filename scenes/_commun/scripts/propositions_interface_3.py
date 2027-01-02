# Propositions, tour 3. Usage : python3 propositions_interface_3.py
#   tour_3/Bulle_1a_gestes.jpg : la bulle 1a sans cercle, sur neuf vraies interactions ; tour_3/Interface_5..10.jpg : six interfaces, moins ornees que la 1
#   Icones : Phosphor (MIT) ; polices Jost, Marcellus, Caveat (OFL) ; tout est dans propositions/polices
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import propositions_interface as I
from propositions_interface import Toile, titre, corps, W, H, S, OR, IVOIRE, LILAS, NUIT, VIOLET, SCENES, PAUSE, MESSAGE, DIT, PROP, fond, noir, vignette, rayon, portrait, coupe
OUT = PROP + "/tour_3"; ENCRE = (38, 26, 58); DORE = (226, 184, 112)
IC = dict(paume=0xe298, index=0xe29a, tape=0xec90, saisir=0xe57c, tourner=0xe094, oeil=0xe220, pas=0xea88, lire=0xe8f2, jumelles=0xea64)
def icone(t, x, y, r, n, c=OR):
    if n != "saisir": return t.texte(x, y, chr(IC[n]), ImageFont.truetype(PROP + "/polices/Phosphor-Fill.ttf", int(r * 2 * S)), c)
    k = int(r * 2.1 * S); m = Image.new("L", (k, k)); d = ImageDraw.Draw(m); d.text((k / 2, k / 2), chr(0xea4e), font=ImageFont.truetype(PROP + "/polices/Phosphor-Bold.ttf", k), fill=255, anchor="mm"); d.rectangle([0, 0, k, k * .44], fill=0); d.rectangle([k * .53, 0, k, k * .575], fill=0); u, v, q = k * .60, k * .27, k * .20; d.polygon([(u, v - q), (u + q * .8, v), (u, v + q), (u - q * .8, v)], fill=255)      # une paume qui porte un objet
    t.im.paste(Image.new("RGBA", (k, k), tuple(c[:3]) + (255,)), (int(x * S - k / 2), int(y * S - k / 2)), m); t.d = ImageDraw.Draw(t.im, "RGBA")
def main_(t): return lambda k: ImageFont.truetype(PROP + "/polices/Caveat.ttf", k * S)
def manuscrit(k, g=700): f = ImageFont.truetype(PROP + "/polices/Caveat.ttf", k * S); f.set_variation_by_axes([g]); return f
def fil(t, p, c=OR, e=3, bout=True):      # le fil qui designe : une ombre pour tenir sur tout fond, un point pose sur l'objet
    t.ligne(p, (0, 0, 0, 190), e + 5, 4); t.ligne(p, c, e)
    if bout: x, y = p[-1]; t.rond(x, y, 11, (0, 0, 0, 170), flou=3); t.rond(x, y, 7, c); t.rond(x, y, 3, IVOIRE)
# ---------------------------------------------------------------- bulle 1a
def b1a(t, x, y, mot, ic, cote=1, haut=150):
    f = corps(30, 600); l = t.larg(mot, f) + 118; h = 60; cx = min(max(x + cote * 95, l / 2 + 24), W - l / 2 - 24); cy = y - haut; x0, x1 = cx - l / 2, cx + l / 2; px = min(max(x + cote * 45, x0 + 30), x1 - 30); fil(t, [(px, cy + h / 2), (x, y)])
    t.poly(coupe(x0, cy - h / 2 + 6, x1, cy + h / 2 + 6, 13), (0, 0, 0, 170), flou=9); t.poly(coupe(x0, cy - h / 2, x1, cy + h / 2, 13), (34, 26, 46, 248), OR + (255,), 2.6); t.ligne([(x0 + 64, cy - 18), (x0 + 64, cy + 18)], OR + (150,), 1.5); icone(t, x0 + 35, cy, 20, ic); t.texte((x0 + 64 + x1) / 2 + 1, cy - 1, mot, f)
GESTES = [("S1_2_2", "Poser la main sur le front", "paume", 356, 352, 1, 190, None), ("S1_0_2", "Appuyer sur le bouton", "index", 480, 408, -1, 170, (.18, .2, .72)), ("S2_4_4", "Pincer les cordes", "tape", 580, 380, 1, 180, None), ("S3_2_4", "Prendre le cristal", "saisir", 540, 330, 1, 200, None), ("S2_0_2", "Prendre la longue-vue", "saisir", 478, 462, -1, 170, None),
          ("S1_1_4", "Tenir, et diriger la lumière", "tourner", 500, 438, 1, 180, None), ("S2_3_4", "Prendre et lire", "lire", 410, 520, 1, 210, None), ("S2_2_3", "Regarder le globe", "oeil", 500, 520, -1, 200, None), ("S1_3_0", "Se placer sur la dalle", "pas", 500, 556, 1, 190, None)]
TYPES = ["Poser la main", "Appuyer", "Toucher, pincer", "Saisir un objet", "Saisir un outil", "Tenir et tourner", "Lire un livre", "Regarder", "Se déplacer"]
def gestes():
    r = []
    for k, (n, mot, ic, x, y, c, h, z) in enumerate(GESTES):
        im = Image.open(f"{PROP}/fonds/gestes/{n}.jpg").convert("RGB")
        if z: a, b, e = z; w, q = im.size; im = im.crop((int(a * w), int(b * q), int((a + e) * w), int((b + e) * q))); x, y = (x / W - a) / e * W, (y / H - b) / e * H; im = im.point(lambda v: min(255, int(v * 1.5)))
        t = Toile(im.resize((W, H), Image.LANCZOS)); b1a(t, x, y, mot, ic, c, h); l = t.larg(TYPES[k], corps(26, 600)); t._c(lambda d: d.rectangle([0, (H - 46) * S, (l + 36) * S, H * S], fill=NUIT + (235,))); t.texte(18, H - 24, TYPES[k], corps(26, 600), LILAS, "lm"); r.append(t.fini())
    pl = Image.new("RGB", (W * 3 + 24, H * 3 + 24), NUIT); [pl.paste(q, (i % 3 * (W + 12), i // 3 * (H + 12))) for i, q in enumerate(r)]; pl.save(f"{OUT}/Bulle_1a_gestes.jpg", quality=89)
# ---------------------------------------------------------------- interfaces
CRISTAL = (540, 330)
def scene_bulle(): return Image.open(PROP + "/fonds/gestes/S3_2_4.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
def anneau_charge(t, x, y, c, f): t.arc(x, y, 15, 0, 360, f, 5); t.arc(x, y, 15, -90, 130, c, 5)
PASSER = "Maintenir la gâchette : passer"; TEMPLE = lambda s=.3: fond("temple_terre", s)
def f5():      # Epure : la 1 sans ses ornements. Plaque mate, un seul coin coupe, l'or ne sert qu'a dire ou l'on est
    F = (24, 18, 34, 240); G = (176, 166, 190)
    def plaque(t, x0, y0, x1, y1, c=34): p = [(x0, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1), (x0, y1)]; t.poly([(x, y + 12) for x, y in p], (0, 0, 0, 150), flou=16); t.poly(p, F)
    def ligne(t, x0, x1, y, m, v, f=34): v and (t.poly([(x0, y - 36), (x1, y - 36), (x1, y + 36), (x0, y + 36)], (255, 255, 255, 22)), t.poly([(x0, y - 36), (x0 + 6, y - 36), (x0 + 6, y + 36), (x0, y + 36)], DORE)); t.texte(x0 + 48, y - 1, m, corps(f, 600 if v else 400), IVOIRE if v else G, "lm")
    a = Toile(TEMPLE()); plaque(a, 290, 140, 710, 590); a.texte(338, 212, "Pause", corps(50, 300), IVOIRE, "lm"); [ligne(a, 290, 710, 325 + 84 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 640, 335)
    b = Toile(TEMPLE()); plaque(b, 50, 110, 950, 640); b.texte(98, 176, "Choisir une scène", corps(46, 300), IVOIRE, "lm")
    for k, (n, m, _) in enumerate(SCENES): x = 98 + 204 * k; v = k == 1; b.image(vignette(k), x, 236, 192, 250 if v else 230); v and b.poly([(x, 486), (x + 192, 486), (x + 192, 492), (x, 492)], DORE); b.texte(x, 522, m, corps(23, 600 if v else 400), IVOIRE if v else G, "lm")
    b.texte(98, 594, "Retour", corps(28), G, "lm"); rayon(b, 420, 380)
    c = Toile(noir()); plaque(c, 180, 110, 820, 640); c.texte(238, 182, "Un jeu contemplatif", corps(46, 300), IVOIRE, "lm"); I.message(c, 262, corps(27), 36, 238, "lm"); ligne(c, 180, 820, 560, "Compris", True)
    d = Toile(noir()); d.texte(190, 318, "Le temple ancien", corps(72, 300), IVOIRE, "lm"); d.texte(194, 250, "Scène 1 / 4", corps(28), DORE, "lm"); d.texte(194, 396, "Zone 1 : le parvis", corps(32), G, "lm"); [d.poly([(194 + 80 * k, 460), (264 + 80 * k, 460), (264 + 80 * k, 465), (194 + 80 * k, 465)], DORE if k == 0 else (72, 62, 88)) for k in range(4)]
    e = Toile(fond("place")); plaque(e, 110, 550, 890, 705); e.image(portrait(), 690, 464, 190, 241); e.texte(150, 590, DIT[0], corps(28, 600), DORE, "lm"); e.texte(238, 591, DIT[1], corps(22), G, "lm"); [e.texte(150, 632 + 38 * k, m, corps(31), a="lm") for k, m in enumerate(DIT[2:])]
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(610, 170), (x, y)], DORE); plaque(g, 580, 100, 920, 170, 18); icone(g, 620, 135, 21, "saisir", DORE); g.texte(656, 134, "Prendre le cristal", corps(30, 500), a="lm"); plaque(g, 50, 655, 480, 715, 16); anneau_charge(g, 88, 685, DORE, (80, 70, 96)); g.texte(118, 684, PASSER, corps(24), a="lm"); return a, b, c, d, e, g
def f6():      # Suspendu : chaque choix est une petite plaque au bout d'un fil ; la plaque visee descend et s'eclaire
    def pend(t, cx, cy, w, h, v, haut=0, fils=2):
        for x in ((cx - w * .36, cx + w * .36) if fils == 2 else (cx,)): t.ligne([(x + (x - cx) * .06, haut), (x, cy - h / 2)], (0, 0, 0, 120), 6, 3); t.ligne([(x + (x - cx) * .06, haut), (x, cy - h / 2)], DORE, 2)
        r = lambda d, dy, f: d.rounded_rectangle([(cx - w / 2) * S, (cy - h / 2 + dy) * S, (cx + w / 2) * S, (cy + h / 2 + dy) * S], 9 * S, fill=f); t._c(lambda d: r(d, 10, (0, 0, 0, 170)), 9); t._c(lambda d: r(d, 0, (246, 236, 214, 255) if v else (40, 30, 56, 250))); [t.rond(x, cy - h / 2 + 9, 4, DORE) for x in ((cx - w * .36, cx + w * .36) if fils == 2 else (cx,))]
    a = Toile(TEMPLE()); pend(a, 500, 150, 210, 74, False); a.texte(500, 152, "Pause", corps(38, 300)); P = ((270, 400), (500, 330), (745, 375))
    for (x, y), m, v, w in zip(((500, 460), (235, 320), (765, 350)), PAUSE, (True, False, False), (270, 260, 290)): pend(a, x, y, w, 92, v); a.texte(x, y + 2, m, corps(34, 600 if v else 400), ENCRE if v else IVOIRE)
    rayon(a, 560, 480)
    b = Toile(TEMPLE()); b.texte(500, 70, "Choisir une scène", corps(42, 300), ombre=6)
    for k, (n, m, _) in enumerate(SCENES): v = k == 1; x = 140 + 240 * k; y = (330, 410, 300, 350)[k]; pend(b, x, y, 216, 270, v); b.image(vignette(k), x - 96, y - 112, 192, 180); b.texte(x, y + 101, m, corps(25, 600 if v else 400), ENCRE if v else IVOIRE)
    pend(b, 140, 640, 150, 58, False, 465, 1); b.texte(140, 641, "Retour", corps(26)); rayon(b, 420, 430)
    c = Toile(noir()); pend(c, 500, 300, 640, 400, False); c.texte(500, 160, "Un jeu contemplatif", corps(42, 300)); I.message(c, 232, corps(27), 36); pend(c, 500, 600, 230, 82, True, 500); c.texte(500, 602, "Compris", corps(34, 600), ENCRE)
    d = Toile(noir()); pend(d, 500, 350, 620, 190, True); d.texte(500, 322, "Le temple ancien", corps(60, 400), ENCRE); d.texte(500, 392, "Scène 1 / 4     Zone 1 : le parvis", corps(28), (104, 84, 130)); [(d.ligne([(380 + 80 * k, 445), (380 + 80 * k, 520 if k == 0 else 490)], DORE, 2), d.rond(380 + 80 * k, 526 if k == 0 else 494, 11 if k == 0 else 7, DORE if k == 0 else (84, 72, 104))) for k in range(4)]
    e = Toile(fond("place")); e._c(lambda q: q.rounded_rectangle([110 * S, 552 * S, 890 * S, 705 * S], 10 * S, fill=(40, 30, 56, 245))); [e.ligne([(x, 0), (x, 552)], DORE + (130,), 1.6) for x in (150, 660)]; e.image(portrait(), 690, 464, 190, 241); e.texte(150, 590, DIT[0], corps(28, 600), DORE, "lm"); e.texte(238, 591, DIT[1], corps(22), LILAS, "lm"); [e.texte(150, 632 + 38 * k, m, corps(31), a="lm") for k, m in enumerate(DIT[2:])]
    g = Toile(scene_bulle()); x, y = CRISTAL; pend(g, 690, 150, 340, 72, True, 0, 2); fil(g, [(600, 186), (x, y)], DORE); icone(g, 556, 151, 21, "saisir", (126, 78, 190)); g.texte(590, 150, "Prendre le cristal", corps(30, 600), ENCRE, "lm"); pend(g, 255, 685, 420, 58, False, 560); anneau_charge(g, 80, 686, DORE, (84, 72, 104)); g.texte(110, 685, PASSER, corps(24), a="lm"); return a, b, c, d, e, g
def f7():      # Carnet : les menus sont les pages du carnet de voyage ; on entoure au crayon ce que l'on choisit
    ENC = (52, 40, 70); ROUGE = (128, 62, 200)
    def page(t, x0, y0, x1, y1, rot=0, lignes=True, cuir=True):
        w, h = int((x1 - x0) * S), int((y1 - y0) * S); rg = np.random.default_rng(3); n = ndg(rg.standard_normal((h // 4 + 1, w // 4 + 1)), 3); n = np.asarray(Image.fromarray(n).resize((w, h))); c = np.clip(np.array([240, 228, 200])[None, None] + n[..., None] * 42, 0, 255); im = Image.fromarray(np.dstack([c, np.full((h, w), 255)]).astype(np.uint8), "RGBA"); d = ImageDraw.Draw(im)
        if lignes: [d.line([0, y, w, y], fill=(150, 130, 170, 70), width=S) for y in range(int(96 * S), h, 42 * S)]
        im = im.rotate(rot, Image.BICUBIC, expand=True); X, Y = int((x0 + x1) / 2 * S - im.width / 2), int((y0 + y1) / 2 * S - im.height / 2); o = Image.new("RGBA", t.im.size); o.paste((0, 0, 0, 190), (X + 6, Y + 16), im); t.im.alpha_composite(o.filter(ImageFilter.GaussianBlur(20)))
        if cuir: o = Image.new("RGBA", (w + 32 * S, h + 26 * S), (88, 54, 40, 255)).rotate(rot, Image.BICUBIC, expand=True); t.im.alpha_composite(o, (max(0, int((x0 + x1) / 2 * S - o.width / 2)), max(0, int((y0 + y1) / 2 * S - o.height / 2))))
        t.im.alpha_composite(im, (X, Y)); t.d = ImageDraw.Draw(t.im, "RGBA")
    def entoure(t, x, y, a, b): rg = np.random.default_rng(int(x + y)); p = [(x + (a + 5 * math.sin(u * .7)) * math.cos(u), y + (b + 4 * math.cos(u * .9)) * math.sin(u) - u * .9) for u in np.linspace(-2.4, 4.7, 70)]; t.ligne(p, ROUGE, 4)
    def photo(t, k, x, y, w, h, rot): im = Image.new("RGBA", (int(w * S), int(h * S)), (250, 246, 236, 255)); v = vignette(k); q = (int((w - 16) * S), int((h - 42) * S)); r = max(q[0] / v.width, q[1] / v.height); v = v.resize((int(v.width * r) + 1, int(v.height * r) + 1)); im.paste(v.crop(((v.width - q[0]) // 2, 0, (v.width - q[0]) // 2 + q[0], q[1])), (8 * S, 8 * S)); im = im.rotate(rot, Image.BICUBIC, expand=True); o = Image.new("RGBA", t.im.size); o.paste((0, 0, 0, 120), (int(x * S) + 4, int(y * S) + 8), im); t.im.alpha_composite(o.filter(ImageFilter.GaussianBlur(7))); t.im.alpha_composite(im, (int(x * S), int(y * S))); t.d = ImageDraw.Draw(t.im, "RGBA")
    a = Toile(TEMPLE()); page(a, 300, 90, 700, 640); a.texte(360, 158, "Pause", manuscrit(64), ENC, "lm"); [a.texte(372, 292 + 104 * k, m, manuscrit(50), ENC, "lm") for k, m in enumerate(PAUSE)]; entoure(a, 458, 290, 120, 42); rayon(a, 590, 310)
    b = Toile(TEMPLE()); page(b, 60, 60, 940, 680, 0, False); b.texte(500, 112, "Choisir une scène", manuscrit(54), ENC); b.ligne([(500, 160), (500, 680)], (150, 120, 100, 90), 2)
    for k, (n, m, _) in enumerate(SCENES): x, y = 110 + k % 2 * 425, 158 + k // 2 * 246; photo(b, k, x + 30, y, 285, 190, (-2, 1.5, 1.2, -1.6)[k]); b.texte(x + 176, y + 219, m, manuscrit(38), ENC)
    entoure(b, 711, 377, 84, 29); rayon(b, 770, 300)
    c = Toile(noir()); page(c, 180, 60, 820, 690); c.texte(500, 125, "Un jeu contemplatif", manuscrit(58), ENC); [c.texte(500, 212 + 42 * k, m, manuscrit(37, 600), ENC) for k, m in enumerate(MESSAGE)]; c.texte(500, 578, "Compris", manuscrit(56), ENC); entoure(c, 500, 578, 118, 44)
    d = Toile(noir()); page(d, 210, 210, 790, 540, -2, False, False); d.texte(500, 284, "Scène 1 / 4", manuscrit(36, 500), (120, 92, 150)); d.texte(500, 362, "Le temple ancien", manuscrit(80), ENC); d.ligne([(330, 410), (480, 414), (668, 406)], ROUGE, 4); d.texte(500, 460, "Zone 1 : le parvis", manuscrit(42, 600), ENC)
    e = Toile(fond("place")); page(e, 110, 545, 890, 708, 0, False, False); e.image(portrait(), 690, 467, 190, 241); e.texte(150, 582, DIT[0], manuscrit(42), ROUGE, "lm"); e.texte(162 + e.larg(DIT[0], manuscrit(42)), 585, DIT[1], manuscrit(29, 500), (120, 92, 150), "lm"); [e.texte(150, 626 + 40 * k, m, corps(31, 500), ENC, "lm") for k, m in enumerate(DIT[2:])]
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(606, 150), (x, y)], (246, 236, 214)); page(g, 590, 92, 955, 172, 0, False, False); icone(g, 630, 132, 22, "saisir", ROUGE); g.texte(662, 131, "Prendre le cristal", manuscrit(42), ENC, "lm"); page(g, 50, 655, 505, 715, 0, False, False); anneau_charge(g, 88, 685, ROUGE, (200, 184, 190)); g.texte(118, 684, PASSER, manuscrit(34), ENC, "lm"); return a, b, c, d, e, g
from scipy.ndimage import gaussian_filter as ndg
TERRES = [(190, 118, 66), (36, 104, 100), (62, 62, 92), (176, 112, 176)]      # une couche par scene : sable, cite, lune, air
def f8():      # Strates : chaque scene est une couche de terrain ; tous les menus sont des couches empilees
    def onde(k, y, x0, x1, amp=7): return [(x, y + amp * math.sin(x / 83 + k * 2.1) + amp * .5 * math.sin(x / 31 + k)) for x in np.linspace(x0, x1, 60)]
    def couche_(t, k, x0, x1, y0, y1, c, amp=7): t.poly([(x, y - 4) for x, y in onde(k, y0, x0, x1, amp)] + [(x, y) for x, y in onde(k, y0, x0, x1, amp)][::-1], (0, 0, 0, 120), flou=6); t.poly(onde(k, y0, x0, x1, amp) + onde(k + 1, y1, x0, x1, amp)[::-1], c); t.ligne(onde(k, y0 + 2, x0, x1, amp), tuple(min(255, int(v * 1.35)) for v in c[:3]), 3)
    a = Toile(TEMPLE())
    for k, (m, c) in enumerate(zip(["Pause"] + PAUSE, [NUIT] + TERRES[:3])): v = k == 1; q = 50 if v else 0; couche_(a, k, 260 - q, 740 + q, 130 + 120 * k, 130 + 120 * (k + 1), c + (250,)); a.texte(310 - q / 2, 192 + 120 * k, m, corps(46 if k == 0 else 40 if v else 34, 300 if k == 0 else 600 if v else 400), IVOIRE, "lm")
    rayon(a, 610, 325)
    b = Toile(TEMPLE()); ys = [110, 215, 430, 535, 640]; b.texte(80, 62, "Choisir une scène", corps(42, 300), a="lm", ombre=6)
    for k, (n, m, f) in enumerate(SCENES):
        v = k == 1; y0, y1 = ys[k], ys[k + 1]; couche_(b, k, 60, 940, y0, y1, TERRES[k] + (255,))
        im = vignette(k); w = 880 if v else 420; x0 = 940 - w; z = Image.new("L", b.im.size); ImageDraw.Draw(z).polygon([(x * S, y * S) for x, y in onde(k, y0 + 4, 60, 940) + onde(k + 1, y1, 60, 940)[::-1]], fill=255); r = max(w * S / im.width, (y1 - y0 + 24) * S / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS); cy = int((im.height - (y1 - y0 + 24) * S) * .62); pl = Image.new("RGBA", b.im.size); pl.paste(im.crop((0, cy, int(w * S), cy + int((y1 - y0 + 24) * S))), (int(x0 * S), int((y0 - 12) * S))); xx = np.arange(b.im.width) / S; deg = np.clip((xx - x0) / (260 if v else 200), .0, 1); deg = np.maximum(deg, 0) * 255; pl.putalpha(Image.fromarray((np.asarray(z).astype(float) / 255 * deg[None]).astype(np.uint8))); b.im.alpha_composite(pl); b.d = ImageDraw.Draw(b.im, "RGBA"); b.texte(100, (y0 + y1) / 2 + (30 if v else 0), m, corps(50 if v else 34, 600 if v else 400), a="lm", ombre=3 if v else 0)
    b.texte(80, 694, "Retour", corps(28), a="lm", ombre=5); rayon(b, 620, 345)
    c = Toile(noir()); c.texte(200, 130, "Un jeu contemplatif", corps(50, 300), IVOIRE, "lm"); I.message(c, 212, corps(28), 38, 200, "lm"); couche_(c, 0, 0, 1000, 475, 590, TERRES[0] + (255,)); c.texte(200, 536, "Compris", corps(44, 600), a="lm"); [couche_(c, k, 0, 1000, 590 + 54 * (k - 1), 590 + 54 * k, tuple(int(v * .55) for v in TERRES[k]) + (255,)) for k in (1, 2, 3)]
    d = Toile(noir()); couche_(d, 0, 0, 1000, 190, 440, TERRES[0] + (255,), 10); d.texte(150, 262, "Scène 1 / 4", corps(28), a="lm"); d.texte(146, 322, "Le temple ancien", corps(72, 400), a="lm"); d.texte(150, 386, "Zone 1 : le parvis", corps(31), a="lm"); [couche_(d, k, 0, 1000, 440 + 46 * (k - 1), 440 + 46 * k, tuple(int(v * .5) for v in TERRES[k]) + (255,), 10 - 2 * k) for k in (1, 2, 3)]
    e = Toile(fond("place")); couche_(e, 1, 0, 1000, 560, 760, (22, 62, 62, 245)); couche_(e, 1, 0, 1000, 548, 562, TERRES[1] + (255,)); e.image(portrait(), 720, 460, 230, 290); e.texte(90, 606, DIT[0], corps(30, 600), (150, 224, 210), "lm"); e.texte(184, 607, DIT[1], corps(23), (178, 206, 200), "lm"); [e.texte(90, 652 + 42 * k, m, corps(33), a="lm") for k, m in enumerate(DIT[2:])]
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(610, 172), (x, y)], IVOIRE); couche_(g, 2, 575, 935, 100, 172, TERRES[2] + (255,), 3); icone(g, 614, 137, 21, "saisir", IVOIRE); g.texte(648, 136, "Prendre le cristal", corps(30, 600), a="lm"); couche_(g, 1, 40, 480, 655, 716, (30, 28, 46, 245), 3); anneau_charge(g, 80, 686, IVOIRE, (96, 92, 124)); g.texte(110, 685, PASSER, corps(24), a="lm"); return a, b, c, d, e, g
def f9():      # Clair : plaques d'ivoire arrondies, encre violette ; le contraire de l'ecran sombre
    IV = (246, 240, 228, 244); GR = (116, 100, 138)
    def plaque(t, x0, y0, x1, y1, r=30, c=IV): t._c(lambda d: d.rounded_rectangle([x0 * S, (y0 + 12) * S, x1 * S, (y1 + 12) * S], r * S, fill=(20, 8, 30, 130)), 16); t._c(lambda d: d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=c))
    def bouton(t, x0, x1, y, m, v): v and t._c(lambda d: d.rounded_rectangle([x0 * S, (y - 38) * S, x1 * S, (y + 38) * S], 22 * S, fill=(112, 66, 196, 255))); t.texte((x0 + x1) / 2, y - 2, m, corps(34, 600 if v else 500), IVOIRE if v else ENCRE)
    a = Toile(TEMPLE(.15)); plaque(a, 300, 130, 700, 590); a.texte(500, 196, "Pause", corps(46, 600), ENCRE); [bouton(a, 330, 670, 305 + 92 * k, m, k == 0) for k, m in enumerate(PAUSE)]; a.ligne([(350, 443), (650, 443)], (200, 188, 204, 255), 1.5); rayon(a, 620, 320)
    b = Toile(TEMPLE(.15)); plaque(b, 90, 70, 910, 680); b.texte(140, 126, "Choisir une scène", corps(42, 600), ENCRE, "lm"); b.texte(860, 127, "Retour", corps(28), GR, "rm")
    for k, (n, m, _) in enumerate(SCENES): x, y, v = 130 + k % 2 * 378, 178 + k // 2 * 246, k == 1; v and b._c(lambda d: d.rounded_rectangle([(x - 10) * S, (y - 10) * S, (x + 372) * S, (y + 228) * S], 24 * S, fill=(112, 66, 196, 255))); b.image(vignette(k), x, y, 362, 172, ("rounded_rectangle", lambda w, h: [0, 0, w - 1, h - 1, ][:4])); b.texte(x + 12, y + 198, m, corps(28, 600), IVOIRE if v else ENCRE, "lm")
    rayon(b, 730, 320)
    c = Toile(noir()); plaque(c, 190, 90, 810, 660, 30, (226, 218, 204, 255)); c.texte(500, 158, "Un jeu contemplatif", corps(44, 600), ENCRE); [c.texte(500, 238 + 37 * k, m, corps(28, 500), ENCRE) for k, m in enumerate(MESSAGE)]; bouton(c, 380, 620, 566, "Compris", True)
    d = Toile(noir()); plaque(d, 200, 250, 800, 480, 34, (226, 218, 204, 255)); d.texte(500, 300, "Scène 1 / 4", corps(27, 500), GR); d.texte(500, 360, "Le temple ancien", corps(58, 600), ENCRE); d.texte(500, 428, "Zone 1 : le parvis", corps(30, 500), ENCRE); [d.rond(440 + 40 * k, 530, 9 if k == 0 else 6, (226, 218, 204) if k == 0 else (84, 74, 100)) for k in range(4)]
    e = Toile(fond("place")); plaque(e, 110, 548, 890, 706); e.image(portrait(), 680, 465, 190, 241); e.texte(154, 588, DIT[0], corps(28, 600), (112, 66, 196), "lm"); e.texte(242, 589, DIT[1], corps(22, 500), GR, "lm"); [e.texte(154, 630 + 38 * k, m, corps(31, 500), ENCRE, "lm") for k, m in enumerate(DIT[2:])]
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(620, 168), (x, y)], IV[:3]); plaque(g, 580, 98, 924, 170, 24); icone(g, 620, 134, 21, "saisir", (112, 66, 196)); g.texte(652, 133, "Prendre le cristal", corps(30, 600), ENCRE, "lm"); plaque(g, 50, 655, 480, 715, 22); anneau_charge(g, 88, 685, (112, 66, 196), (206, 194, 210)); g.texte(118, 684, PASSER, corps(24, 500), ENCRE, "lm"); return a, b, c, d, e, g
def signe(t, x, y, r, k, c, e=6, lueur=None):      # ecriture du peuple disparu : arcs ouverts, points et barres
    def trace(col, ep, fl=0):
        A = lambda R, a, b, dx=0, dy=0: t.arc(x + dx * r, y + dy * r, R * r, a, b, col, ep, fl); L = lambda *p: t.ligne([(x + q * r, y + w * r) for q, w in p], col, ep, fl); P = lambda q, w, R=.13: t.rond(x + q * r, y + w * r, R * r + (ep / 4 if fl else 0), col, flou=fl)
        [lambda: (A(1, -140, 140), P(0, 0, .17)), lambda: (A(1, 40, 320), A(.5, -130, 130)), lambda: (A(1, -60, 240), L((0, -.42), (0, .55))), lambda: (A(1, 30, 330), L((-.28, -.3), (.45, -.3)), L((-.28, 0), (.45, 0)), L((-.28, .3), (.45, .3))), lambda: (A(1, 190, 350), A(1, 10, 170), P(0, 0, .17)), lambda: (A(1, 100, 430), A(.55, -80, 190), P(0, .0, .10)), lambda: (A(1, 200, 520), L((-.5, .15), (.5, .15)))][k % 7]()
    if lueur: trace(lueur, e * 3, 10)
    trace(c, e)
def f10():      # Signes : l'ecriture du peuple disparu devient l'interface ; chaque signe se traduit dessous
    def voile(t, x0, y0, x1, y1, a=205): t.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (10, 6, 18, a), flou=38)
    LU = (160, 96, 255, 255); PALE = (206, 194, 220)
    a = Toile(TEMPLE()); voile(a, 60, 190, 940, 590); a.texte(500, 160, "Pause", corps(44, 300), ombre=5)
    for k, m in enumerate(PAUSE): x = 205 + 295 * k; v = k == 0; signe(a, x, 360, 82, (0, 5, 3)[k], IVOIRE if v else PALE, 9 if v else 6, LU if v else None); a.texte(x, 505, m, corps(34, 600 if v else 400), IVOIRE if v else PALE, ombre=4)
    rayon(a, 262, 400)
    b = Toile(TEMPLE()); b.texte(500, 80, "Choisir une scène", corps(44, 300), ombre=5)
    for k, (n, m, _) in enumerate(SCENES): x = 20 + 244 * k; v = k == 1; im = vignette(k); im = im if v else Image.blend(im, Image.new("RGB", im.size, (20, 12, 30)), .55); b.image(im, x, 140, 228, 430); signe(b, x + 114, 340, 66, k + 1, IVOIRE if v else PALE, 8, LU if v else None); b.texte(x + 114, 604, m, corps(27, 600 if v else 400), ombre=5)
    signe(b, 72, 690, 20, 6, IVOIRE, 3.5); b.texte(110, 689, "Retour", corps(28), a="lm", ombre=5); rayon(b, 430, 440)
    c = Toile(noir()); [signe(c, 140 + 120 * k, 96, 30, k, (92, 72, 130), 3.5) for k in range(7)]; c.texte(500, 188, "Un jeu contemplatif", corps(48, 300)); I.message(c, 262, corps(28), 37); signe(c, 500, 570, 54, 0, IVOIRE, 7, LU); c.texte(500, 672, "Compris", corps(34, 600))
    d = Toile(noir()); signe(d, 500, 270, 130, 1, IVOIRE, 11, LU); d.texte(500, 478, "Le temple ancien", corps(58, 300)); d.texte(500, 540, "Scène 1 / 4     Zone 1 : le parvis", corps(28), LILAS); [signe(d, 410 + 60 * k, 630, 15, k + 1, IVOIRE if k == 0 else (92, 76, 120), 3) for k in range(4)]
    e = Toile(fond("place")); voile(e, 100, 560, 900, 730, 240); e.image(portrait(), 700, 464, 190, 241); [signe(e, 166 + 44 * k, 540, 15, q, (186, 150, 255), 3.2) for k, q in enumerate((3, 1, 5, 0, 4, 2, 6, 3, 1))]; e.texte(150, 590, DIT[0], corps(30, 600), a="lm", ombre=4); e.texte(246, 591, DIT[1], corps(22), LILAS, "lm", 3); [e.texte(150, 634 + 40 * k, m, corps(32), a="lm", ombre=4) for k, m in enumerate(DIT[2:])]
    g = Toile(scene_bulle()); x, y = CRISTAL; voile(g, 585, 85, 930, 175, 215); fil(g, [(606, 166), (x, y)], (196, 156, 255)); signe(g, 628, 130, 31, 3, (196, 156, 255), 3); icone(g, 628, 130, 15, "saisir", IVOIRE); g.rond(628, 130, 24, (16, 10, 26, 255)); icone(g, 628, 130, 17, "saisir", IVOIRE); g.texte(672, 129, "Prendre le cristal", corps(31, 600), a="lm", ombre=4); voile(g, 50, 655, 480, 715, 220); signe(g, 88, 685, 17, 1, (196, 156, 255), 4); g.texte(120, 684, PASSER, corps(25), a="lm", ombre=4); return a, b, c, d, e, g
FAMILLES = [("5", "Épuré", "la 1 sans ornement : plaque mate, l'or ne montre que le choix", f5), ("6", "Suspendu", "des plaques au bout de fils ; celle que l'on vise s'éclaire", f6), ("7", "Carnet", "les pages du carnet de voyage ; on entoure son choix", f7), ("8", "Strates", "une couche de terrain par scène, empilées", f8), ("9", "Clair", "plaques d'ivoire, encre violette", f9), ("10", "Signes", "l'écriture du peuple disparu, traduite dessous", f10)]
def famille(k):
    if k < 0: return gestes()
    n, a, b, f = FAMILLES[k]; c = f(); t = Toile(Image.new("RGB", (W * 3 + 24, 110), NUIT)); m = f"Interface {n}. {a}"; t.texte(28, 55, m, corps(52, 500), IVOIRE, "lm"); t.texte(64 + t.larg(m, corps(52, 500)), 60, b, corps(32), LILAS, "lm"); pl = Image.new("RGB", (W * 3 + 24, 110 + H * 2 + 12), NUIT); pl.paste(t.fini(W * 3 + 24, 110), (0, 0)); [pl.paste(q.fini(), (i % 3 * (W + 12), 110 + i // 3 * (H + 12))) for i, q in enumerate(c)]; pl.save(f"{OUT}/Interface_{n}_{a.replace('É', 'E').replace('é', 'e')}.jpg", quality=89)
if __name__ == "__main__":
    import sys
    from multiprocessing import Pool
    faire = [int(q) for q in sys.argv[1:]] or range(-1, 6)
    with Pool(3) as p: p.map(famille, faire, 1)
