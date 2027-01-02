# Propositions, tour 2 : bulles d'action et interface complete, dans quatre familles coherentes. Usage : python3 propositions_interface.py
#   tour_2/Bulles.jpg : huit bulles qui montrent ce qu'elles designent ; tour_2/Interface_1..4.jpg : menus, message, annonce, dialogue, bulle
#   Polices libres (OFL) : Marcellus pour les titres, Jost pour le reste, dans propositions/polices
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
import propositions_styles as V
ICI = os.path.dirname(os.path.abspath(__file__)); PROP = os.path.join(ICI, "..", "propositions"); OUT = PROP + "/tour_2"; PORTRAITS = os.path.join(ICI, "../../../unity/jeu-contemplatif-eva/Assets/EVA/Textures/Portrait_Ilvane.png")
OR = (240, 186, 92); IVOIRE = (255, 246, 226); LILAS = (206, 184, 244); VIOLET = (150, 92, 255); NUIT = (20, 13, 32); PIERRE = (44, 36, 58); W, H, S = 1000, 750, 2
def titre(t): return ImageFont.truetype(PROP + "/polices/marcellus_Marcellus-Regular.ttf", t * S)
def corps(t, gras=500): f = ImageFont.truetype(PROP + "/polices/jost_Jost.ttf", t * S); f.set_variation_by_axes([gras]); return f
class Toile:      # coordonnees en pixels de la case finale ; dessin au double
    def __init__(s, im): s.im = im.convert("RGBA").resize((im.width * S, im.height * S), Image.LANCZOS); s.d = ImageDraw.Draw(s.im, "RGBA")
    def _c(s, f, flou=0):      # dessin transparent compose au-dessus
        g = Image.new("RGBA", s.im.size); f(ImageDraw.Draw(g)); s.im.alpha_composite(g.filter(ImageFilter.GaussianBlur(flou * S)) if flou else g); s.d = ImageDraw.Draw(s.im, "RGBA")
    def poly(s, p, fond=None, bord=None, e=2, flou=0):
        q = [(x * S, y * S) for x, y in p]
        def f(d):
            if fond: d.polygon(q, fill=fond)
            if bord: d.line(q + [q[0], q[1]], fill=bord, width=int(e * S), joint="curve")
        s._c(f, flou)
    def ligne(s, p, c, e=2, flou=0): s._c(lambda d: d.line([(x * S, y * S) for x, y in p], fill=c, width=int(e * S), joint="curve"), flou)
    def rond(s, x, y, r, fond=None, bord=None, e=2, flou=0): s._c(lambda d: d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fond, outline=bord, width=int(e * S)), flou)
    def ovale(s, x, y, a, b, rot, bord, e=3, flou=0, de=0, a_=360): s.ligne([(x + a * math.cos(u) * math.cos(rot) - b * math.sin(u) * math.sin(rot), y + a * math.cos(u) * math.sin(rot) + b * math.sin(u) * math.cos(rot)) for u in np.radians(np.linspace(de, a_, 90))], bord, e, flou)
    def arc(s, x, y, r, de, a, c, e=3, flou=0): s._c(lambda d: d.arc([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], de, a, fill=c, width=int(e * S)), flou)
    def texte(s, x, y, t, f, c=IVOIRE, a="mm", ombre=0):
        if ombre: s._c(lambda d: d.text((x * S, y * S), t, font=f, fill=(0, 0, 0, 255), anchor=a, stroke_width=ombre * S), 4)
        s.d.text((x * S, y * S), t, font=f, fill=c, anchor=a)
    def larg(s, t, f): return s.d.textlength(t, font=f) / S
    def losange(s, x, y, r, c): s.poly([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], c)
    def main(s, x, y, r, c): V.icone(s.d, x * S, y * S, r * S, c)
    def image(s, im, x, y, w, h, masque=None):      # remplit le cadre ; masque : dessin blanc sur noir
        k = max(w / im.width, h / im.height); im = im.convert("RGBA").resize((int(im.width * k * S) + 1, int(im.height * k * S) + 1), Image.LANCZOS); cx, cy = (im.width - w * S) // 2, (im.height - h * S) // 2; im = im.crop((int(cx), int(cy), int(cx) + int(w * S), int(cy) + int(h * S)))
        if masque: m = Image.new("L", im.size); ImageDraw.Draw(m).__getattribute__(masque[0])(masque[1](im.width, im.height), fill=255); im.putalpha(Image.fromarray((np.asarray(m).astype(float) * np.asarray(im)[..., 3] / 255).astype(np.uint8)))
        s.im.alpha_composite(im, (int(x * S), int(y * S))); s.d = ImageDraw.Draw(s.im, "RGBA")
    def fini(s, w=W, h=H): return s.im.convert("RGB").resize((w, h), Image.LANCZOS)
def coupe(x0, y0, x1, y1, c): return [(x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c)]
def dalle(t, x0, y0, x1, y1, c=22, grain=True, e=3):      # pierre sombre, coins coupes, filet d'or
    t.poly(coupe(x0, y0 + 8, x1, y1 + 8, c), (0, 0, 0, 170), flou=12); t.poly(coupe(x0, y0, x1, y1, c), PIERRE + (246,))
    if grain:
        a, b, q, r = (int(v * S) for v in (x0, y0, x1, y1)); rg = np.random.default_rng(5); n = nd.gaussian_filter(rg.standard_normal((r - b, q - a)), 3) * 3 + nd.gaussian_filter(rg.standard_normal((r - b, q - a)), 22) * 20; m = Image.new("L", (q - a, r - b)); ImageDraw.Draw(m).polygon([((x - x0) * S, (y - y0) * S) for x, y in coupe(x0, y0, x1, y1, c)], fill=255); g = np.zeros((r - b, q - a, 4), np.uint8); g[..., :3] = np.where(n[..., None] > 0, 255, 0); g[..., 3] = np.clip(np.abs(n) * 9, 0, 26) * (np.asarray(m) > 0); t.im.alpha_composite(Image.fromarray(g, "RGBA"), (a, b)); t.d = ImageDraw.Draw(t.im, "RGBA")
    t.poly(coupe(x0, y0, x1, y1, c), None, OR + (255,), e)
    if grain: t.poly(coupe(x0 + 10, y0 + 10, x1 - 10, y1 - 10, c - 4), None, OR + (90,), 1.3)
# ---------------------------------------------------------------- les huit bulles. (x, y) : objet ; (a, b) : demi-axes de son contour a l'ecran
MOT = "Poser la main"; ROT = .12
def cartouche(t, cx, cy, mot=MOT, h=58, f=None):
    f = f or corps(30, 600); l = t.larg(mot, f) + 112; x0, x1 = cx - l / 2, cx + l / 2; dalle(t, x0, cy - h / 2, x1, cy + h / 2, 13, False); t.ligne([(x0 + 62, cy - h / 2 + 11), (x0 + 62, cy + h / 2 - 11)], OR + (190,), 1.6); t.main(x0 + 33, cy - 2, 19, OR); t.texte((x0 + 62 + x1) / 2, cy - 1, mot, f); return x0, x1
def b1a(t, x, y, a, b):      # fil : part du cartouche, rejoint l'anneau qui cerne l'objet
    t.ovale(x, y, a + 9, b + 9, ROT, (0, 0, 0, 150), 8, 4); t.ovale(x, y, a + 9, b + 9, ROT, OR, 3.4); X, Y = x + a * .55, y - b - 120; t.ligne([(x + 8, y - b - 9), (X - 60, Y + 29)], (0, 0, 0, 150), 8, 4); t.ligne([(x + 8, y - b - 9), (X - 60, Y + 29)], OR, 3.4); t.losange(x + 8, y - b - 9, 8, OR); cartouche(t, X, Y)
def b1b(t, x, y, a, b):      # pointe : le cartouche se pose juste au-dessus et descend en pointe jusqu'a l'objet
    Y = y - b - 74; cartouche(t, x, Y); t.poly([(x - 17, Y + 28), (x + 17, Y + 28), (x, y - b * .62)], PIERRE + (250,)); t.ligne([(x - 17, Y + 29), (x, y - b * .62), (x + 17, Y + 29)], OR, 3); t.losange(x, y - b * .62 + 2, 7, OR)
def b1c(t, x, y, a, b):      # equerres : quatre coins d'or encadrent l'objet
    r, q = a + 20, b + 20
    for i in (-1, 1):
        for j in (-1, 1): p = [(x + i * r, y + j * (q - 24)), (x + i * r, y + j * (q - 8)), (x + i * (r - 8), y + j * q), (x + i * (r - 24), y + j * q)]; t.ligne(p, (0, 0, 0, 170), 10, 4); t.ligne(p, OR, 4.5)
    cartouche(t, x, y - q - 48)
def b1d(t, x, y, a, b):      # faisceau : le cartouche eclaire l'objet
    Y = y - b - 125; g = Image.new("RGBA", t.im.size); n = 26
    for k in range(n): u = k / n; d = ImageDraw.Draw(g); l0, l1 = 26 + (a - 20) * u, 26 + (a - 20) * (u + 1 / n); ya, yb = Y + 29 + (y + b * .6 - Y - 29) * u, Y + 29 + (y + b * .6 - Y - 29) * (u + 1 / n); d.polygon([((x - l0) * S, ya * S), ((x + l0) * S, ya * S), ((x + l1) * S, yb * S), ((x - l1) * S, yb * S)], fill=(255, 214, 130, int(150 * (1 - u) ** .8)))
    t.im.alpha_composite(g.filter(ImageFilter.GaussianBlur(5))); t.d = ImageDraw.Draw(t.im, "RGBA"); t.ovale(x, y, a + 4, b + 4, ROT, (255, 220, 140, 235), 5, 3); t.ovale(x, y, a + 4, b + 4, ROT, (255, 236, 180), 2); cartouche(t, x, Y)
def arc_texte(t, x, y, r, mot, f, c, centre=-90, ombre=True):
    tot = sum(t.larg(k, f) for k in mot); a = math.radians(centre) - tot / r / 2
    for k in mot:
        l = t.larg(k, f); a += l / r / 2; g = Image.new("RGBA", (90 * S, 90 * S)); ImageDraw.Draw(g).text((45 * S, 45 * S), k, font=f, fill=c, anchor="mm", stroke_width=3 * S if ombre else 0, stroke_fill=NUIT); g = g.rotate(-math.degrees(a) - 90, Image.BICUBIC); t.im.alpha_composite(g, (int((x + math.cos(a) * r - 45) * S), int((y + math.sin(a) * r - 45) * S))); a += l / r / 2
    t.d = ImageDraw.Draw(t.im, "RGBA")
def b6(t, x, y, a, b):      # anneau grave : l'objet est au centre, le mot tourne autour de lui
    r = a + 34; t.arc(x, y, r, 0, 360, (16, 10, 26, 225), 46, 0); t.arc(x, y, r, 0, 360, OR, 3); t.arc(x, y, r - 43, 0, 360, OR, 2.4); arc_texte(t, x, y, r - 22, MOT, corps(28, 600), IVOIRE, ombre=False); t.main(x, y + r - 24, 15, OR)
    for u in (22, 48, 132, 158): t.losange(x + (r - 22) * math.cos(math.radians(u)), y + (r - 22) * math.sin(math.radians(u)), 5, VIOLET)
def b7(t, x, y, a, b):      # fanion : une hampe plantee dans l'objet, la toile porte le mot
    X, Y = x - 6, y - b - 158; f = corps(30, 600); l = t.larg(MOT, f) + 96; t.ovale(x, y, a + 5, b + 5, ROT, OR, 2.5); t.ligne([(X, Y - 14), (X, y - b * .45)], (0, 0, 0, 150), 10, 4); t.ligne([(X, Y - 14), (X, y - b * .45)], OR, 5); t.losange(X, Y - 20, 10, OR); t.losange(X, y - b * .45, 8, OR); p = [(X + 3, Y), (X + l, Y + 3), (X + l - 26, Y + 33), (X + l, Y + 63), (X + 3, Y + 66)]; t.poly([(q + 4, r + 8) for q, r in p], (0, 0, 0, 150), flou=8); t.poly(p, (74, 34, 112, 250)); t.ligne([(X + 3, Y + 7), (X + l - 8, Y + 9)], OR, 2); t.ligne([(X + 3, Y + 58), (X + l - 8, Y + 56)], OR, 2); t.main(X + 34, Y + 31, 17, OR); t.texte(X + 62, Y + 32, MOT, f, a="lm")
def b8(t, x, y, a, b):      # fil tendu : pas de fond, un seul trait continu ceint l'objet et souligne le mot
    f = corps(36, 600); X, Y = x + a + 20, y - b - 92; l = t.larg(MOT, f); u = math.radians(-52); px = x + (a + 9) * math.cos(u) * math.cos(ROT) - (b + 9) * math.sin(u) * math.sin(ROT); py = y + (a + 9) * math.cos(u) * math.sin(ROT) + (b + 9) * math.sin(u) * math.cos(ROT)
    for c, e, fl in (((0, 0, 0, 200), 10, 5), (IVOIRE + (255,), 3.2, 0)): t.ovale(x, y, a + 9, b + 9, ROT, c, e, fl, -52, 308); t.ligne([(px, py), (X, Y), (X + l + 8, Y)], c, e, fl)
    t.texte(X + 4, Y - 7, MOT, f, a="ls", ombre=6)
def b9(t, x, y, a, b):      # contour : l'objet lui-meme s'allume, l'icone et le mot restent petits a cote
    for e, fl, c in ((26, 12, VIOLET + (255,)), (12, 4, (196, 150, 255, 255)), (4, 0, (250, 240, 255, 255))): t.ovale(x, y, a + 2, b + 2, ROT, c, e, fl)
    X = x + a + 48; f = corps(29, 600); l = t.larg(MOT, f); t.poly([(X - 20, y - 24), (X + l + 24, y - 24), (X + l + 24, y + 24), (X - 20, y + 24), (X - 36, y)], NUIT + (232,), VIOLET + (255,), 2.5); t.texte(X - 4, y - 1, MOT, f, a="lm")
BULLES = [("1a", "Cartouche + fil", "un fil d'or le relie à l'anneau qui cerne l'objet", b1a), ("1b", "Cartouche + pointe", "la pointe touche l'objet", b1b), ("1c", "Cartouche + équerres", "quatre coins d'or encadrent l'objet", b1c), ("1d", "Cartouche + faisceau", "le cartouche éclaire l'objet", b1d), ("6", "Anneau gravé", "l'objet est au centre, le mot l'entoure", b6), ("7", "Fanion", "une hampe plantée dans l'objet", b7), ("8", "Fil tendu", "un seul trait ceint l'objet et souligne le mot", b8), ("9", "Contour", "l'objet s'allume, le mot reste à côté", b9)]
def pupitre(): return Image.open(PROP + "/fonds/pupitre.jpg").convert("RGB").crop((640, 195, 1280, 675)).resize((W, H), Image.LANCZOS)
CIBLE = ((970 - 640) * W / 640, (466 - 195) * H / 480, 74, 68); CIBLE = (CIBLE[0] + 6, CIBLE[1] + 7, 76, 70)
def etiquette(t, a, b): l = max(t.larg(a, corps(34, 700)), t.larg(b, corps(23))); t._c(lambda d: d.rounded_rectangle([14 * S, 14 * S, (50 + l) * S, 92 * S], 10 * S, fill=NUIT + (255,))); t.texte(32, 39, a, corps(34, 700), a="lm"); t.texte(32, 71, b, corps(23), LILAS, "lm")
def planche(cases, nom, col): r = -(-len(cases) // col); pl = Image.new("RGB", ((W + 12) * col - 12, (H + 12) * r - 12), NUIT); [pl.paste(c, (i % col * (W + 12), i // col * (H + 12))) for i, c in enumerate(cases)]; pl.save(f"{OUT}/{nom}.jpg", quality=89)
def bulles():
    c = []
    for n, a, b, f in BULLES: t = Toile(pupitre()); f(t, *CIBLE); etiquette(t, f"{n}. {a}", b); c.append(t.fini())
    planche(c, "Bulles", 2)
# ---------------------------------------------------------------- l'interface
SCENES = [("1", "Le temple ancien", "temple_terre"), ("2", "La cité", "cite"), ("3", "La lune", "lune"), ("4", "Le temple des airs", "temple_air")]; PAUSE = ["Reprendre", "Recommencer", "Choisir une scène"]
MESSAGE = ["Pour avancer, il suffit de passer", "de scène en scène avec les téléporteurs.", "", "Tout le reste est facultatif :", "des gestes pour s'amuser, ou pour", "comprendre tous les détails de l'histoire."]; DIT = ("Ilvane", "l'Ingénieure", "Nos aînés ont traversé l'anneau.", "Nous avons bâti cette ville.")
def fond(n, sombre=.0):
    im = Image.open(f"{PROP}/fonds/{n}.jpg").convert("RGB"); k = max(W / im.width, H / im.height); im = im.resize((int(im.width * k) + 1, int(im.height * k) + 1), Image.LANCZOS); x = (im.width - W) // 2; y = (im.height - H) // 2; im = im.crop((x, y, x + W, y + H)); return Image.blend(im, Image.new("RGB", im.size, (12, 7, 20)), sombre)
def noir(): return Image.new("RGB", (W, H), (5, 3, 9))
def vignette(k): im = Image.open(f"{PROP}/fonds/{SCENES[k][2]}.jpg").convert("RGB"); w, h = im.size; return im.crop((int(w * .1), int(h * .05), int(w * .9), int(h * .66)))
def rayon(t, x, y): t.ligne([(x + 205, H + 10), (x, y)], (255, 255, 255, 110), 2.5); t.rond(x, y, 7, IVOIRE + (255,))
def message(t, y, f=None, pas=34, x=W / 2, a="mm"): [t.texte(x, y + k * pas, l, f or corps(26), IVOIRE, a, 0) for k, l in enumerate(MESSAGE)]
def portrait(): im = Image.open(PORTRAITS).convert("RGBA"); return im.crop((0, 0, im.width // 2, im.height // 2))      # planche de quatre visages : le premier
def f1():      # Cartouche : dalles de pierre sombre, or, coins coupes ; le choix vise s'emplit de violet
    def bouton(t, x0, y0, x1, y1, m, vise, f=None): t.poly(coupe(x0, y0, x1, y1, 11), (104, 62, 190, 255) if vise else (62, 51, 82, 255), OR + (255,) if vise else OR + (110,), 2.6 if vise else 1.5); t.texte((x0 + x1) / 2, (y0 + y1) / 2 - 1, m, f or corps(31, 600)); vise and [t.losange(x, (y0 + y1) / 2, 7, OR) for x in (x0 + 24, x1 - 24)]
    def entete(t, y, m, l=150): t.texte(W / 2, y, m, titre(46), OR); [t.ligne([(W / 2 + i * 16, y + 40), (W / 2 + i * l, y + 40)], OR + (170,), 1.6) for i in (-1, 1)]; t.losange(W / 2, y + 40, 6, OR)
    a = Toile(fond("temple_terre", .25)); dalle(a, 280, 130, 720, 590); entete(a, 190, "Pause"); [bouton(a, 325, 265 + k * 98, 675, 340 + k * 98, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 610, 322)
    b = Toile(fond("temple_terre", .25)); dalle(b, 130, 60, 870, 690); entete(b, 112, "Choisir une scène", 230)
    for k, (n, m, _) in enumerate(SCENES): x, y, v = 168 + k % 2 * 342, 176 + k // 2 * 216, k == 1; b.poly(coupe(x, y, x + 322, y + 200, 14), (104, 62, 190, 255) if v else (62, 51, 82, 255)); b.image(vignette(k), x + 8, y + 8, 306, 138, ("polygon", lambda w, h: coupe(0, 0, w - 1, h - 1, 20))); b.poly(coupe(x, y, x + 322, y + 200, 14), None, OR + (255 if v else 110,), 3 if v else 1.5); b.texte(x + 161, y + 171, f"{n}. {m}", corps(27, 600))
    bouton(b, 410, 618, 590, 668, "Retour", False, corps(25, 600)); rayon(b, 760, 330)
    c = Toile(noir()); dalle(c, 190, 110, 810, 640); entete(c, 170, "Un jeu contemplatif", 240); message(c, 262); bouton(c, 365, 520, 635, 595, "Compris", True)
    d = Toile(noir()); dalle(d, 190, 255, 810, 495); d.texte(500, 306, "Scène 1 / 4", corps(27), LILAS); d.texte(500, 366, "Le temple ancien", titre(62), OR); d.texte(500, 438, "Zone 1 : le parvis", corps(31)); [d.losange(450 + 33 * k, 530, 8 if k else 11, OR if k == 0 else (90, 76, 116)) for k in range(4)]
    e = Toile(fond("place")); dalle(e, 110, 540, 890, 700); e.image(portrait(), 690, 455, 190, 241); e.texte(150, 578, DIT[0], titre(31), OR, "lm"); e.texte(262, 581, DIT[1], corps(22), LILAS, "lm"); [e.texte(150, 620 + 40 * k, m, corps(31), a="lm") for k, m in enumerate(DIT[2:])]
    g = Toile(pupitre()); b1a(g, *CIBLE); dalle(g, 50, 655, 480, 715, 13, False); g.rond(86, 685, 15, None, (100, 84, 130, 255), 5); g.arc(86, 685, 15, -90, 130, OR, 5); g.texte(116, 684, "Maintenir la gâchette : passer", corps(24), a="lm"); return a, b, c, d, e, g
def f2():      # Anneau : tout est rond, comme les portails et les teleporteurs
    def disque(t, x, y, r): t.rond(x, y + 8, r, (0, 0, 0, 170), flou=14); t.rond(x, y, r, (24, 16, 38, 238), OR + (255,), 3); t.rond(x, y, r - 11, None, OR + (90,), 1.3)
    def runes(t, x, y, r, n, de=0, a=360):
        for k in range(n): u = math.radians(de + (a - de) * k / n); t.arc(x + r * math.cos(u), y + r * math.sin(u), 7, math.degrees(u) + 40 * (k % 3), math.degrees(u) + 220 + 30 * (k % 4), OR + (190,), 2)
    def jeton(t, x, y, r, vise): t.rond(x, y, r, (104, 62, 190, 255) if vise else (50, 38, 74, 255), OR + (255 if vise else 130,), 3.5 if vise else 2); vise and t.arc(x, y, r + 9, -90, 170, (236, 220, 255), 4)
    a = Toile(fond("temple_terre", .25)); disque(a, 500, 365, 300); runes(a, 500, 365, 273, 36); a.texte(500, 190, "Pause", titre(50), OR)
    for k, (x, y) in enumerate(((500, 335), (345, 405), (655, 405))): jeton(a, x, y, 62, k == 0)
    a.poly([(482, 305), (482, 365), (530, 335)], IVOIRE); a.arc(345, 405, 27, -60, 230, IVOIRE, 6); a.poly([(347, 365), (347, 395), (371, 380)], IVOIRE); [a.rond(642 + 26 * i, 392 + 26 * j, 9, IVOIRE) for i in (0, 1) for j in (0, 1)]; a.texte(500, 426, "Reprendre", corps(31, 600)); a.texte(352, 496, "Recommencer", corps(25)); a.texte(648, 492, "Choisir", corps(25)); a.texte(648, 522, "une scène", corps(25)); rayon(a, 520, 375)
    b = Toile(fond("temple_terre", .25)); b.poly([(0, 190), (W, 190), (W, 560), (0, 560)], (14, 8, 24, 190), flou=40); b.texte(500, 130, "Choisir une scène", titre(50), OR, ombre=5); b.ligne([(60, 350), (940, 350)], OR, 3)
    for k, (n, m, _) in enumerate(SCENES): x = 140 + 240 * k; r = 106 if k == 1 else 90; b.rond(x, 350, r + 6, NUIT); b.image(vignette(k), x - r, 350 - r, 2 * r, 2 * r, ("ellipse", lambda w, h: [0, 0, w - 1, h - 1])); b.rond(x, 350, r + 3, None, OR + (255,), 5 if k == 1 else 2.5); k == 1 and b.arc(x, 350, r + 15, -90, 190, (222, 196, 255), 5); b.texte(x, 490, n, titre(32), OR, ombre=4); b.texte(x, 526, m, corps(26, 600), ombre=5)
    disque(b, 500, 640, 42); b.ligne([(511, 622), (492, 640), (511, 658)], IVOIRE, 5); rayon(b, 420, 385)
    c = Toile(noir()); disque(c, 500, 375, 345); runes(c, 500, 375, 318, 44); c.texte(500, 168, "Un jeu contemplatif", titre(42), OR); message(c, 246, corps(25), 33); jeton(c, 500, 530, 52, True); c.ligne([(478, 530), (494, 547), (524, 512)], IVOIRE, 6); c.texte(500, 612, "Compris", corps(28, 600))
    d = Toile(noir()); d.arc(500, 375, 285, 0, 360, OR + (110,), 2); [d.arc(500, 375, 285, -86 + 90 * k, -4 + 90 * k, OR if k == 0 else (86, 70, 116), 9) for k in range(4)]; runes(d, 500, 375, 252, 40); d.texte(500, 290, "Scène 1 / 4", corps(28), LILAS); d.texte(500, 360, "Le temple ancien", titre(50), OR); d.texte(500, 432, "Zone 1 : le parvis", corps(31))
    e = Toile(fond("place")); e.poly([(190, 560), (900, 560), (900, 690), (190, 690)], (14, 8, 24, 235), flou=16); e.rond(170, 615, 104, NUIT + (255,)); e.image(portrait(), 74, 519, 192, 192, ("ellipse", lambda w, h: [0, 0, w - 1, h - 1])); e.rond(170, 615, 106, None, OR, 4); e.arc(170, 615, 116, -60, 60, (186, 140, 255), 4); e.texte(310, 578, DIT[0], titre(31), OR, "lm"); e.texte(422, 581, DIT[1], corps(22), LILAS, "lm"); [e.texte(310, 622 + 40 * k, m, corps(31), a="lm", ombre=3) for k, m in enumerate(DIT[2:])]
    g = Toile(pupitre()); b6(g, *CIBLE); disque(g, 100, 655, 46); g.arc(100, 655, 46, -90, 130, (200, 160, 255), 7); g.texte(100, 654, "Passer", corps(21, 600)); return a, b, c, d, e, g
def f3():      # Tenture : toiles violettes brodees, suspendues a une barre, comme les bannieres de la cite
    def toile(t, x0, y0, x1, y1, p=40, c=(70, 32, 106), bas=True):
        q = [(x0, y0), (x1, y0), (x1, y1 - (p if bas else 0)), ((x0 + x1) / 2, y1), (x0, y1 - (p if bas else 0))]; t.poly([(x + 5, y + 12) for x, y in q], (0, 0, 0, 170), flou=12); t.poly(q, c + (252,)); m = Image.new("L", t.im.size); ImageDraw.Draw(m).polygon([(x * S, y * S) for x, y in q], fill=255); xx = np.arange(t.im.width); pli = np.sin((xx / S - x0) / (x1 - x0) * 6.28 * 3.5); g = np.zeros((t.im.height, t.im.width, 4), np.uint8); g[..., :3] = np.where(pli > 0, 255, 0)[None, :, None]; g[..., 3] = (np.abs(pli) * 20)[None] * (np.asarray(m) > 0); t.im.alpha_composite(Image.fromarray(g, "RGBA")); t.d = ImageDraw.Draw(t.im, "RGBA"); i = 11; t.poly([(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i - (p if bas else 0)), ((x0 + x1) / 2, y1 - i * 1.2), (x0 + i, y1 - i - (p if bas else 0))], None, OR + (230,), 2.2); t.ligne([(x0 - 24, y0), (x1 + 24, y0)], OR, 9); [t.losange(x, y0, 12, OR) for x in (x0 - 24, x1 + 24)]
    def ligne(t, y, m, vise, x0=335, x1=665): vise and t.poly([(x0 - 14, y - 34), (x1 + 14, y - 34), (x1 - 4, y), (x1 + 14, y + 34), (x0 - 14, y + 34), (x0 + 4, y)], OR + (255,)); t.texte(500, y - 1, m, corps(32, 600), (46, 20, 66) if vise else IVOIRE)
    a = Toile(fond("temple_terre", .25)); toile(a, 300, 110, 700, 650, 60); a.texte(500, 180, "Pause", titre(50), OR); [ligne(a, 290 + 92 * k, m, k == 0) for k, m in enumerate(PAUSE)]; a.losange(500, 565, 15, OR); rayon(a, 610, 308)
    b = Toile(fond("temple_terre", .25)); b.texte(500, 75, "Choisir une scène", titre(50), OR, ombre=5)
    for k, (n, m, _) in enumerate(SCENES): x = 42 + 236 * k; v = k == 1; y = 150; toile(b, x, y, x + 208, 560 + (36 if v else 0), 44, (112, 60, 176) if v else (70, 32, 106)); b.image(vignette(k), x + 22, y + 24, 164, 190, ("rectangle", lambda w, h: [0, 0, w, h])); b.poly([(x + 22, y + 24), (x + 186, y + 24), (x + 186, y + 214), (x + 22, y + 214)], None, OR, 2); b.texte(x + 104, y + 250, n, titre(38), OR); mots = m.split(" "); L = [m] if len(m) < 10 else [" ".join(mots[:2]), " ".join(mots[2:])]; [b.texte(x + 104, y + 292 + 32 * i, q, corps(27, 600)) for i, q in enumerate(L)]
    b.texte(500, 668, "Retour", corps(29, 600), ombre=5); b.ligne([(455, 690), (545, 690)], OR, 2); rayon(b, 420, 420)
    c = Toile(noir()); toile(c, 190, 85, 810, 690, 60); c.texte(500, 155, "Un jeu contemplatif", titre(46), OR); message(c, 232); ligne(c, 500, "Compris", True, 400, 600)
    d = Toile(noir()); toile(d, 250, 170, 750, 590, 70); d.texte(500, 232, "Scène 1 / 4", corps(28), LILAS); d.texte(500, 300, "Le temple ancien", titre(54), OR); d.texte(500, 374, "Zone 1 : le parvis", corps(31)); [d.losange(451 + 33 * k, 450, 11 if k == 0 else 8, OR if k == 0 else (120, 80, 156)) for k in range(4)]
    e = Toile(fond("place")); toile(e, 110, 545, 890, 705, 0, bas=False); e.image(portrait(), 690, 458, 190, 241); e.texte(150, 588, DIT[0], titre(31), OR, "lm"); e.texte(262, 591, DIT[1], corps(22), LILAS, "lm"); [e.texte(150, 629 + 38 * k, m, corps(31), a="lm") for k, m in enumerate(DIT[2:])]
    g = Toile(pupitre()); b7(g, *CIBLE); g.poly([(50, 655), (470, 655), (448, 685), (470, 715), (50, 715)], (74, 34, 112, 250), OR + (255,), 2); g.rond(86, 685, 15, None, (130, 90, 170, 255), 5); g.arc(86, 685, 15, -90, 130, OR, 5); g.texte(116, 684, "Maintenir la gâchette : passer", corps(23), a="lm"); return a, b, c, d, e, g
def f4():      # Fil : presque rien. Un seul trait clair relie tout ; aucun panneau
    def voile(t, x0, y0, x1, y1, a=200): t.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], (10, 6, 18, a), flou=34)
    def noeud(t, x, y, vise): t.rond(x, y, 13 if vise else 8, (150, 92, 255, 255) if vise else NUIT + (255,), IVOIRE, 3); vise and t.rond(x, y, 22, None, (190, 150, 255, 220), 2.5)
    a = Toile(fond("temple_terre", .25)); voile(a, 290, 110, 760, 600); a.texte(372, 180, "Pause", titre(54), IVOIRE, "lm", 4); a.ligne([(780, 226), (340, 226), (340, 520)], IVOIRE, 3); [(noeud(a, 340, 300 + 100 * k, k == 0), a.texte(385, 299 + 100 * k, m, corps(36 if k == 0 else 32, 600 if k == 0 else 400), IVOIRE if k == 0 else (220, 208, 240), "lm", 4)) for k, m in enumerate(PAUSE)]; a.ligne([(385, 330), (562, 330)], (176, 124, 255), 4); rayon(a, 575, 305)
    b = Toile(fond("temple_terre", .25)); voile(b, 20, 90, 980, 600); b.texte(70, 130, "Choisir une scène", titre(50), IVOIRE, "lm", 4); p = [(150, 330), (383, 270), (616, 330), (850, 270)]; b.ligne([(0, 380)] + [(x, y + 110) for x, y in p] + [(W, 420)], IVOIRE, 3)
    for k, (n, m, _) in enumerate(SCENES): x, y = p[k]; v = k == 1; b.image(vignette(k), x - 104, y - 72, 208, 144); b.poly([(x - 104, y - 72), (x + 104, y - 72), (x + 104, y + 72), (x - 104, y + 72)], None, (190, 150, 255, 255) if v else IVOIRE + (150,), 5 if v else 1.5); b.ligne([(x, y + 72), (x, y + 110)], IVOIRE, 3); noeud(b, x, y + 110, v); b.texte(x, y + 158, f"{n}. {m}", corps(27, 600), ombre=5)
    b.ligne([(104, 650), (72, 650)], IVOIRE, 3); b.ligne([(84, 638), (72, 650), (84, 662)], IVOIRE, 3); b.texte(120, 649, "Retour", corps(30), a="lm", ombre=4); rayon(b, 420, 310)
    c = Toile(noir()); c.texte(210, 140, "Un jeu contemplatif", titre(50), IVOIRE, "lm"); c.ligne([(820, 186), (170, 186), (170, 560)], IVOIRE, 3); message(c, 244, corps(28), 38, 210, "lm"); noeud(c, 170, 560, True); c.texte(212, 559, "Compris", corps(36, 600), a="lm"); c.ligne([(212, 590), (342, 590)], (176, 124, 255), 4)
    d = Toile(noir()); d.texte(500, 300, "Le temple ancien", titre(66), IVOIRE); d.ligne([(150, 375), (850, 375)], IVOIRE, 3); [noeud(d, 290 + 140 * k, 375, k == 0) for k in range(4)]; d.texte(500, 232, "Scène 1 / 4", corps(28), LILAS); d.texte(500, 440, "Zone 1 : le parvis", corps(32))
    e = Toile(fond("place")); voile(e, 120, 545, 880, 720, 235); e.image(portrait(), 700, 470, 190, 236); e.texte(150, 575, DIT[0], titre(33), IVOIRE, "lm", 3); e.texte(268, 578, DIT[1], corps(22), LILAS, "lm", 3); e.ligne([(150, 604), (700, 604)], IVOIRE, 2.5); [e.texte(150, 636 + 40 * k, m, corps(32), a="lm", ombre=4) for k, m in enumerate(DIT[2:])]
    g = Toile(pupitre()); b8(g, *CIBLE); voile(g, 60, 660, 440, 715, 190); g.texte(64, 676, "Maintenir la gâchette : passer", corps(25), a="lm", ombre=4); g.ligne([(64, 702), (410, 702)], (120, 104, 150), 3); g.ligne([(64, 702), (250, 702)], (190, 150, 255), 5); return a, b, c, d, e, g
FAMILLES = [("1", "Cartouche", "pierre sombre, or, coins coupés — avec les bulles 1a à 1d", f1), ("2", "Anneau", "tout est rond, comme les portails — avec la bulle 6", f2), ("3", "Tenture", "toiles brodées, comme les bannières de la cité — avec la bulle 7", f3), ("4", "Fil", "aucun panneau, un trait relie tout — avec la bulle 8", f4)]
def famille(k):
    if k < 0: return bulles()
    n, a, b, f = FAMILLES[k]; c = f(); t = Toile(Image.new("RGB", (W * 3 + 24, 110), NUIT)); t.texte(28, 55, f"Interface {n}. {a}", titre(52), OR, "lm"); t.texte(60 + t.larg(f"Interface {n}. {a}", titre(52)), 60, b, corps(32), LILAS, "lm"); pl = Image.new("RGB", (W * 3 + 24, 110 + H * 2 + 12), NUIT); pl.paste(t.fini(W * 3 + 24, 110), (0, 0)); [pl.paste(q.fini(), (i % 3 * (W + 12), 110 + i // 3 * (H + 12))) for i, q in enumerate(c)]; pl.save(f"{OUT}/Interface_{n}_{a}.jpg", quality=89)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(3) as p: p.map(famille, range(-1, 4), 1)
