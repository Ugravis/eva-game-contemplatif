# Propositions, tour 4 : six interfaces parties de la 9 (Clair), avec plus de caractere. Usage : python3 propositions_interface_4.py [numeros 0..5]
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import propositions_interface as I, propositions_interface_3 as T3
from propositions_interface import Toile, corps, titre, W, H, S, IVOIRE, NUIT, LILAS, SCENES, PAUSE, MESSAGE, DIT, PROP, fond, noir, vignette, rayon, portrait
from propositions_interface_3 import icone, fil, scene_bulle, anneau_charge, CRISTAL, PASSER, TEMPLE
OUT = PROP + "/tour_4"; IV = (247, 241, 230); ENC = (42, 26, 66); VIO = (112, 66, 196); GR = (122, 106, 144); CORAIL = (238, 128, 98); rg = np.random.default_rng(5)
# ---------------------------------------------------------------- outils : une forme est un masque plein cadre, rempli d'une couleur ou d'un degrade
def vide(t): return Image.new("L", t.im.size, 0)
def forme(t, f): m = vide(t); f(ImageDraw.Draw(m)); return m
def rr(t, x0, y0, x1, y1, r, coins=(1, 1, 1, 1)): return forme(t, lambda d: d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=255, corners=tuple(bool(c) for c in coins)))
def poly(t, p): return forme(t, lambda d: d.polygon([(x * S, y * S) for x, y in p], fill=255))
def disq(t, x, y, r): return forme(t, lambda d: d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=255))
def degrade(t, boite, c0, c1, angle=90, c2=None):
    x0, y0, x1, y1 = (v * S for v in boite); yy, xx = np.mgrid[0:t.im.height, 0:t.im.width].astype(np.float32); u = math.radians(angle); k = ((xx - (x0 + x1) / 2) * math.cos(u) / (x1 - x0) + (yy - (y0 + y1) / 2) * math.sin(u) / (y1 - y0)) + .5; k = np.clip(k, 0, 1)[..., None]; A, B = np.array(c0, np.float32), np.array(c1, np.float32)
    c = A * (1 - k) + B * k if c2 is None else np.where(k < .5, A * (1 - 2 * k) + B * 2 * k, B * (2 - 2 * k) + np.array(c2, np.float32) * (2 * k - 1)); return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB")
def remplir(t, m, c, a=1., ombre=.5, dy=12, flou=14):
    if ombre: o = Image.new("RGBA", t.im.size, (18, 6, 30, 255)); o.putalpha(ImageChops.offset(m, 0, dy * S).filter(ImageFilter.GaussianBlur(flou * S)).point(lambda v: int(v * ombre))); t.im.alpha_composite(o)
    n = Image.new("RGB", t.im.size, c) if isinstance(c, tuple) else c; n = n.convert("RGBA"); n.putalpha(m.point(lambda v: int(v * a))); t.im.alpha_composite(n); t.d = ImageDraw.Draw(t.im, "RGBA")
def photo(t, k, m, boite, voile=None):
    x0, y0, x1, y1 = boite; im = vignette(k) if isinstance(k, int) else k; w, h = (x1 - x0) * S, (y1 - y0) * S; r = max(w / im.width, h / im.height); im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS); im = im.crop((int((im.width - w) / 2), int((im.height - h) / 2), int((im.width + w) / 2), int((im.height + h) / 2))); n = Image.new("RGB", t.im.size); n.paste(im, (int(x0 * S), int(y0 * S)))
    if voile: n = Image.blend(n, Image.new("RGB", n.size, voile[:3]), voile[3])
    remplir(t, m, n, 1, 0)
def message(t, y, c, x=500, a="mm", f=27, pas=37): [t.texte(x, y + k * pas, m, corps(f, 500), c, a) for k, m in enumerate(MESSAGE)]
def dit(t, x, y, cn, ct, cm, p=33): t.texte(x, y, DIT[0], corps(29, 600), cn, "lm"); t.texte(x + t.larg(DIT[0], corps(29, 600)) + 12, y + 1, DIT[1], corps(22, 500), ct, "lm"); [t.texte(x, y + 41 + 39 * k, m, corps(p - 2, 500), cm, "lm") for k, m in enumerate(DIT[2:])]
def coller(t, im, x, y): t.im.alpha_composite(im, (int(x * S), int(y * S))); t.d = ImageDraw.Draw(t.im, "RGBA")
def figure(t, x, y, h, m=None):
    im = portrait(); k = h * S / im.height; im = im.resize((int(im.width * k), int(h * S)), Image.LANCZOS)
    if m is None: return coller(t, im, x, y)
    n = Image.new("RGBA", t.im.size); n.paste(im, (int(x * S), int(y * S))); n.putalpha(ImageChops.multiply(n.getchannel("A"), m)); t.im.alpha_composite(n); t.d = ImageDraw.Draw(t.im, "RGBA")
# ---------------------------------------------------------------- 11. Reflet
def lames(m, y0, y1, amp=26, pas=11, bas=.16, graine=3):      # brise une forme en lames vers le bas, comme les habitants
    a = np.asarray(m).copy(); g = np.random.default_rng(graine); y0, y1, pas = int(y0 * S), int(y1 * S), pas * S
    for k, y in enumerate(range(y0, y1, pas)):
        f = (y - y0) / max(1, y1 - y0); e = int(pas * (1 - (1 - bas) * f ** .8)); dx = int((math.sin(k * 1.3) * .6 + g.normal(0, .55)) * amp * S * f ** 1.1); b = np.roll(a[y:y + pas], dx, 1).copy(); b[e:] = 0; a[y:y + pas] = b
    a[y1 + pas:] = np.where(a[y1 + pas:] > 0, 0, 0) if y1 * 1 < a.shape[0] - pas else a[y1 + pas:]; return Image.fromarray(a)
def f11():
    def plaque(t, x0, y0, x1, y1, b=86, r=14, c=IV, g=3): remplir(t, lames(rr(t, x0, y0, x1, y1, r, (1, 1, 0, 0)), y1 - b, y1, 24, 11, .16, g), c, .97, .35)
    def choix(t, x0, x1, y, m, v): v and remplir(t, rr(t, x0, y - 38, x1, y + 38, 10), degrade(t, (x0, y - 38, x1, y + 38), VIO, (150, 92, 226), 0), 1, 0); t.texte(x0 + 30, y - 2, m, corps(35, 600 if v else 500), IVOIRE if v else ENC, "lm")
    a = Toile(TEMPLE(.15)); plaque(a, 285, 110, 715, 640, 120); a.texte(345, 178, "Pause", corps(54, 600), ENC, "lm"); [choix(a, 315, 685, 280 + 88 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 640, 295)
    b = Toile(TEMPLE(.15)); b.texte(60, 90, "Choisir une scène", corps(48, 600), IVOIRE, "lm", 5)
    for k, (n, m, _) in enumerate(SCENES): x = 55 + 226 * k; v = k == 1; y0 = 150 if v else 172; photo(b, k, lames(rr(b, x, y0, x + 212, 560, 12, (1, 1, 0, 0)), 420, 560, 15, 10, .14, k + 2), (x, y0, x + 212, 560), None if v else (28, 14, 44, .32)); remplir(b, rr(b, x, 574, x + 212, 624, 10), VIO if v else IV, 1, .3); b.texte(x + 106, 598, m, corps(25, 600), IVOIRE if v else ENC)
    b.texte(60, 682, "Retour", corps(28, 600), IVOIRE, "lm", 4); rayon(b, 420, 400)
    c = Toile(noir()); plaque(c, 180, 70, 820, 690, 90, 14, (230, 222, 208)); c.texte(235, 140, "Un jeu contemplatif", corps(50, 600), ENC, "lm"); message(c, 218, ENC, 235, "lm", 28, 38); choix(c, 235, 520, 530, "Compris", True)
    d = Toile(noir()); mot = Toile(noir()); mot.im = Image.new("RGBA", d.im.size); mot.d = ImageDraw.Draw(mot.im); mot.texte(500, 300, "Le temple ancien", corps(86, 600), IVOIRE); d.im.alpha_composite(mot.im); al = np.asarray(mot.im.getchannel("A")); ymir = 352 * S; r = np.zeros_like(al); h = 130 * S; r[ymir:ymir + h] = al[ymir - h:ymir][::-1]; m = lames(Image.fromarray(r), 352, 470, 24, 8, .3, 9); remplir(d, m, degrade(d, (0, 352, 1000, 470), (196, 168, 255), (70, 40, 120)), .85, 0); d.texte(500, 212, "Scène 1 / 4", corps(30, 500), LILAS); d.texte(500, 530, "Zone 1 : le parvis", corps(33, 500), IVOIRE)
    e = Toile(fond("place")); plaque(e, 110, 535, 890, 735, 46, 14); figure(e, 646, 448, 232, forme(e, lambda q: q.rectangle([0, 0, W * S, 686 * S], fill=255))); dit(e, 150, 574, VIO, GR, ENC)
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(620, 160), (x, y)], IV); plaque(g, 580, 90, 930, 184, 24, 10); icone(g, 620, 126, 21, "saisir", VIO); g.texte(652, 125, "Prendre le cristal", corps(31, 600), ENC, "lm"); plaque(g, 50, 645, 480, 728, 20, 10, IV, 5); anneau_charge(g, 88, 677, VIO, (206, 194, 210)); g.texte(118, 676, PASSER, corps(25, 500), ENC, "lm"); return a, b, c, d, e, g
# ---------------------------------------------------------------- 12. Nacre
def f12():
    def nacre(t, b): x0, y0, x1, y1 = (v * S for v in b); yy, xx = np.mgrid[0:t.im.height, 0:t.im.width].astype(np.float32); u, v = (xx - x0) / (x1 - x0), (yy - y0) / max(y1 - y0, 200 * S); k = .5 + .5 * np.sin(2.4 * u + 2.9 * v + .9 * np.sin(3.1 * v - 1.7 * u)); q = .5 + .5 * np.sin(3.6 * u - 2.2 * v + 1.3); c = np.array([252, 244, 234])[None, None] * (1 - k[..., None]) + np.array([226, 204, 246])[None, None] * k[..., None]; c = c * (1 - .42 * q[..., None]) + np.array([255, 214, 200])[None, None] * .42 * q[..., None]; return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8), "RGB")
    def coque(t, x0, y0, x1, y1, R=74, r=18): return ImageChops.darker(rr(t, x0, y0, x1, y1, R, (1, 0, 1, 0)), rr(t, x0, y0, x1, y1, r)) if R > r else rr(t, x0, y0, x1, y1, r)
    def plaque(t, x0, y0, x1, y1, R=74): m = coque(t, x0, y0, x1, y1, R); remplir(t, m, nacre(t, (x0, y0, x1, y1)), .98, .42); b = ImageChops.subtract(m, ImageChops.offset(m, 3 * S, 4 * S)); remplir(t, b, (255, 255, 255), .9, 0)
    def choix(t, x0, x1, y, m, v): v and remplir(t, coque(t, x0, y - 39, x1, y + 39, 36, 10), degrade(t, (x0, y - 39, x1, y + 39), (104, 58, 196), (226, 110, 150), 0), 1, .25, 6, 8); t.texte((x0 + x1) / 2, y - 2, m, corps(34, 600 if v else 500), (255, 255, 255) if v else ENC)
    a = Toile(TEMPLE(.15)); plaque(a, 290, 110, 710, 620); a.texte(500, 186, "Pause", corps(52, 400), ENC); [choix(a, 325, 675, 300 + 96 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 620, 318)
    b = Toile(TEMPLE(.15)); plaque(b, 50, 80, 950, 680); b.texte(140, 140, "Choisir une scène", corps(44, 400), ENC, "lm"); b.texte(900, 141, "Retour", corps(28, 500), GR, "rm")
    for k, (n, m, _) in enumerate(SCENES): x = 90 + 208 * k; v = k == 1; B = (x, 200, x + 196, 560); v and remplir(b, coque(b, x - 8, 192, x + 204, 636, 60, 16), degrade(b, (x, 192, x + 204, 636), (104, 58, 196), (226, 110, 150), 90), 1, .3); photo(b, k, coque(b, *B, 52, 12), B); b.texte(x + 98, 597, m, corps(24, 600), (255, 255, 255) if v else ENC)
    rayon(b, 420, 420); c = Toile(noir()); plaque(c, 180, 80, 820, 670); c.texte(500, 156, "Un jeu contemplatif", corps(48, 400), ENC); message(c, 238, ENC, f=28, pas=38); choix(c, 370, 630, 560, "Compris", True)
    d = Toile(noir()); plaque(d, 170, 220, 830, 520, 110); d.texte(500, 284, "Scène 1 / 4", corps(28, 500), GR); d.texte(500, 358, "Le temple ancien", corps(70, 400), ENC); d.texte(500, 440, "Zone 1 : le parvis", corps(32, 500), ENC)
    e = Toile(fond("place")); plaque(e, 110, 545, 890, 708, 60); figure(e, 636, 462, 245); dit(e, 172, 584, VIO, GR, ENC)
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(630, 168), (x, y)], (244, 226, 244)); plaque(g, 580, 94, 940, 170, 36); icone(g, 626, 132, 21, "saisir", VIO); g.texte(660, 131, "Prendre le cristal", corps(31, 600), ENC, "lm"); plaque(g, 50, 652, 500, 716, 30); anneau_charge(g, 96, 684, VIO, (206, 190, 216)); g.texte(126, 683, PASSER, corps(25, 500), ENC, "lm"); return a, b, c, d, e, g
# ---------------------------------------------------------------- 13. Crepuscule
def f13():
    C0, C1, C2 = (48, 24, 104), (150, 62, 150), (246, 140, 96)
    def plaque(t, x0, y0, x1, y1, r=26, an=70, a=.95): remplir(t, rr(t, x0, y0, x1, y1, r), degrade(t, (x0, y0, x1, y1), C0, C1, an, C2), a, .5)
    def choix(t, x0, x1, y, m, v, c=True): v and remplir(t, rr(t, x0, y - 39, x1, y + 39, 18), (255, 248, 238), 1, .25, 6, 8); t.texte(x0 + 30, y - 2, m, corps(36, 600 if v else 500), C0 if v else (255, 246, 236), "lm")
    a = Toile(TEMPLE(.1)); plaque(a, 280, 100, 720, 630); a.texte(330, 190, "Pause", corps(66, 300), IVOIRE, "lm"); [choix(a, 300, 700, 330 + 96 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 620, 345)
    b = Toile(TEMPLE(.1)); plaque(b, 50, 70, 950, 680, 26, 40); b.texte(95, 140, "Choisir une scène", corps(54, 300), IVOIRE, "lm"); b.texte(905, 142, "Retour", corps(28, 500), IVOIRE, "rm")
    for k, (n, m, _) in enumerate(SCENES): x = 90 + 208 * k; v = k == 1; v and remplir(b, rr(b, x - 9, 201, x + 205, 644, 22), (255, 248, 238), 1, .35); photo(b, k, rr(b, x, 210, x + 196, 570, 15), (x, 210, x + 196, 570)); b.texte(x + 98, 606, m, corps(24, 600), C0 if v else IVOIRE)
    rayon(b, 420, 420); c = Toile(noir()); plaque(c, 180, 80, 820, 670); c.texte(232, 164, "Un jeu contemplatif", corps(56, 300), IVOIRE, "lm"); message(c, 248, IVOIRE, 232, "lm", 28, 38); choix(c, 232, 470, 566, "Compris", True)
    d = Toile(noir()); m = vide(d); ImageDraw.Draw(m).text((500 * S, 350 * S), "Le temple ancien", font=corps(112, 600), fill=255, anchor="mm"); remplir(d, m, degrade(d, (90, 300, 910, 410), (176, 120, 255), (236, 110, 160), 20, (255, 176, 110)), 1, 0); d.texte(500, 240, "Scène 1 / 4", corps(30, 500), LILAS); d.texte(500, 460, "Zone 1 : le parvis", corps(34, 500), IVOIRE)
    e = Toile(fond("place")); plaque(e, 110, 540, 890, 708, 26, 10); figure(e, 640, 454, 240); dit(e, 152, 580, (255, 206, 150), (232, 208, 244), IVOIRE)
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(620, 168), (x, y)], (255, 190, 140)); plaque(g, 578, 96, 930, 170, 18, 8); icone(g, 618, 133, 21, "saisir", IVOIRE); g.texte(652, 132, "Prendre le cristal", corps(31, 600), IVOIRE, "lm"); plaque(g, 50, 652, 490, 716, 16, 8); anneau_charge(g, 90, 684, IVOIRE, (150, 100, 170)); g.texte(120, 683, PASSER, corps(25, 500), IVOIRE, "lm"); return a, b, c, d, e, g
# ---------------------------------------------------------------- 14. Arche
def f14():
    def arche(t, x0, y0, x1, y1): R = (x1 - x0) / 2; return forme(t, lambda d: (d.ellipse([x0 * S, y0 * S, x1 * S, (y0 + 2 * R) * S], fill=255), d.rectangle([x0 * S, (y0 + R) * S, x1 * S, y1 * S], fill=255)))
    def choix(t, x0, x1, y, m, v): v and remplir(t, rr(t, x0, y - 38, x1, y + 38, 38), VIO, 1, 0); t.texte((x0 + x1) / 2, y - 2, m, corps(33, 600 if v else 500), IVOIRE if v else ENC)
    a = Toile(TEMPLE(.15)); remplir(a, arche(a, 272, 38, 728, 690), (206, 186, 232), .95, .45); remplir(a, arche(a, 292, 62, 708, 690), IV, 1, 0); a.texte(500, 200, "Pause", corps(58, 500), ENC); [choix(a, 325, 675, 340 + 96 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 620, 358)
    b = Toile(TEMPLE(.3)); b.texte(500, 70, "Choisir une scène", corps(46, 600), IVOIRE, ombre=5)
    for k, (n, m, _) in enumerate(SCENES): x = 34 + 238 * k; v = k == 1; u = 22 if v else 0; remplir(b, arche(b, x, 150 - u, x + 218, 640), VIO if v else IV, 1, .45); photo(b, k, arche(b, x + 11, 161 - u, x + 207, 560), (x + 11, 161 - u, x + 207, 560)); b.texte(x + 109, 599, m, corps(25, 600), IVOIRE if v else ENC)
    b.texte(500, 696, "Retour", corps(28, 600), IVOIRE, ombre=5); rayon(b, 420, 420)
    c = Toile(noir()); remplir(c, arche(c, 140, 20, 860, 750), (88, 62, 130), 1, 0); remplir(c, arche(c, 164, 48, 836, 750), (232, 224, 210), 1, 0); c.texte(500, 178, "Un jeu contemplatif", corps(44, 600), ENC); message(c, 268, ENC, f=28, pas=39); choix(c, 370, 630, 590, "Compris", True)
    d = Toile(noir()); photo(d, 0, arche(d, 345, 60, 655, 430), (345, 60, 655, 430)); [d.arc(500, 215, 155 + 16 * q, 180, 360, (150, 110, 214, 200 - 60 * q), 3) for q in (1, 2, 3)]; d.texte(500, 510, "Le temple ancien", corps(68, 600), IVOIRE); d.texte(500, 584, "Scène 1 / 4     Zone 1 : le parvis", corps(30, 500), LILAS)
    e = Toile(fond("place")); remplir(e, rr(e, 110, 552, 890, 708, 24), IV, .98, .45); m = arche(e, 664, 446, 866, 708); remplir(e, m, VIO, 1, .3); figure(e, 670, 470, 238, m); dit(e, 152, 590, VIO, GR, ENC)
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(632, 170), (x, y)], IV); remplir(g, rr(g, 590, 104, 940, 172, 34), IV, 1, .45); remplir(g, arche(g, 590, 78, 664, 172), VIO, 1, .2); icone(g, 627, 128, 23, "saisir", IVOIRE); g.texte(682, 137, "Prendre le cristal", corps(30, 600), ENC, "lm"); remplir(g, rr(g, 50, 655, 500, 715, 30), IV, 1, .4); anneau_charge(g, 88, 685, VIO, (206, 194, 210)); g.texte(118, 684, PASSER, corps(25, 500), ENC, "lm"); return a, b, c, d, e, g
# ---------------------------------------------------------------- 15. Disque
def f15():
    def choix(t, x0, x1, y, m, v, ic=None): v and remplir(t, rr(t, x0, y - 38, x1, y + 38, 38), (228, 212, 248), 1, 0); t.rond(x0 + 38, y, 24 if v else 9, VIO if v else (196, 180, 214)); v and t.poly([(x0 + 31, y - 11), (x0 + 31, y + 11), (x0 + 50, y)], IVOIRE); t.texte(x0 + 82, y - 2, m, corps(34, 600 if v else 500), ENC, "lm")
    a = Toile(TEMPLE(.15)); remplir(a, rr(a, 330, 140, 870, 610, 36), IV, .98, .45); remplir(a, disq(a, 320, 375, 190), degrade(a, (130, 185, 510, 565), (88, 44, 176), (172, 104, 232), 60), 1, .5); a.texte(306, 370, "Pause", corps(74, 600), IVOIRE); [choix(a, 490 if k != 1 else 520, 830, 275 + 98 * k, m, k == 0) for k, m in enumerate(["Reprendre", "Recommencer", "Autre scène"])]; rayon(a, 740, 290)
    b = Toile(TEMPLE(.3)); remplir(b, rr(b, 0, 250, 1000, 560, 0), IV, .97, .45); remplir(b, disq(b, 400, 380, 236), VIO, 1, .5); photo(b, 1, disq(b, 400, 380, 220), (180, 160, 620, 600)); b.texte(500, 74, "Choisir une scène", corps(46, 600), IVOIRE, ombre=5)
    for k, x in ((0, 112), (2, 728), (3, 896)): photo(b, k, disq(b, x, 380, 74), (x - 74, 306, x + 74, 454)); b.texte(x, 488, SCENES[k][1].replace("Le temple", "Temple"), corps(23, 600), ENC)
    remplir(b, rr(b, 320, 556, 480, 612, 28), VIO, 1, .3); b.texte(400, 582, "La cité", corps(31, 600), IVOIRE); b.texte(500, 694, "Retour", corps(28, 600), IVOIRE, ombre=5); rayon(b, 470, 430)
    c = Toile(noir()); remplir(c, rr(c, 260, 80, 940, 670, 36), (232, 224, 210), 1, 0); remplir(c, disq(c, 210, 220, 170), degrade(c, (40, 50, 380, 390), (88, 44, 176), (172, 104, 232), 60), 1, .4); icone(c, 210, 220, 78, "oeil", IVOIRE); c.texte(408, 150, "Un jeu", corps(52, 600), ENC, "lm"); c.texte(408, 208, "contemplatif", corps(52, 600), ENC, "lm"); message(c, 318, ENC, 402, "lm", 28, 38); choix(c, 640, 900, 608, "Compris", True)
    d = Toile(noir()); photo(d, 0, disq(d, 300, 375, 230), (70, 145, 530, 605)); m = disq(d, 470, 375, 150); d.texte(440, 345, "Le temple", corps(92, 600), IVOIRE, "lm", 6); d.texte(440, 440, "ancien", corps(92, 600), IVOIRE, "lm", 6); d.texte(446, 266, "Scène 1 / 4", corps(30, 500), LILAS, "lm", 5); d.texte(446, 524, "Zone 1 : le parvis", corps(32, 500), IVOIRE, "lm", 5)
    e = Toile(fond("place")); remplir(e, rr(e, 190, 558, 900, 706, 40), IV, .98, .45); m = disq(e, 190, 612, 122); remplir(e, m, degrade(e, (68, 490, 312, 734), (88, 44, 176), (172, 104, 232), 60), 1, .5); figure(e, 92, 506, 236, m); dit(e, 342, 592, VIO, GR, ENC)
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(616, 160), (x, y)], (214, 186, 250)); remplir(g, rr(g, 600, 102, 926, 168, 33), IV, 1, .45); remplir(g, disq(g, 606, 135, 48), degrade(g, (558, 87, 654, 183), (88, 44, 176), (172, 104, 232), 60), 1, .4); icone(g, 606, 133, 27, "saisir", IVOIRE); g.texte(670, 134, "Prendre le cristal", corps(30, 600), ENC, "lm"); remplir(g, rr(g, 80, 655, 490, 715, 30), IV, 1, .4); remplir(g, disq(g, 86, 685, 38), VIO, 1, .3); anneau_charge(g, 86, 685, IVOIRE, (150, 110, 214)); g.texte(138, 684, PASSER, corps(25, 500), ENC, "lm"); return a, b, c, d, e, g
# ---------------------------------------------------------------- 16. Bicolore
def f16():
    def duo(t, x0, y0, x1, y1, xc, p=46, c=IV, gche=VIO): remplir(t, rr(t, x0, y0, x1, y1, 6), c, .99, .5); remplir(t, ImageChops.darker(rr(t, x0, y0, x1, y1, 6), poly(t, [(x0, y0), (xc + p, y0), (xc - p, y1), (x0, y1)])), gche, 1, 0)
    def choix(t, x0, x1, y, m, v): v and remplir(t, poly(t, [(x0 + 12, y - 38), (x1, y - 38), (x1 - 12, y + 38), (x0 - 12, y + 38)]), CORAIL, 1, 0); t.texte(x0 + 26, y - 2, m, corps(35, 600 if v else 500), ENC, "lm")
    a = Toile(TEMPLE(.15)); duo(a, 130, 150, 870, 600, 410); a.texte(178, 235, "Pause", corps(78, 600), IVOIRE, "lm"); a.texte(180, 540, "Temple ancien", corps(24, 500), (222, 204, 250), "lm"); [choix(a, 480 - 14 * k, 830, 275 + 100 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 740, 292)
    b = Toile(TEMPLE(.15)); remplir(b, rr(b, 0, 110, 1000, 650, 0), IV, 1, .5); xs = [0, 150, 620, 770, 1000]; xs = [0, 190, 620, 810, 1000]; b.texte(40, 62, "Choisir une scène", corps(46, 600), IVOIRE, "lm", 5); b.texte(960, 64, "Retour", corps(28, 600), IVOIRE, "rm", 4)
    for k, (n, m, _) in enumerate(SCENES):
        v = k == 1; p = 40; l, r = xs[k], xs[k + 1]; q = [(l + (p if k else 0), 110), (r + (p if k < 3 else 0) - 6, 110), (r - (p if k < 3 else 0) - 6, 650), (l - (p if k else 0), 650)]; mm = poly(b, q); photo(b, k, mm, (l - 40, 110, r + 40, 650), None if v else (70, 36, 130, .62))
        if v: remplir(b, ImageChops.darker(mm, rr(b, 0, 560, 1000, 650, 0)), CORAIL, 1, 0); b.texte(l + 20, 604, "2. La cité", corps(44, 600), ENC, "lm")
        else: [b.texte((l + r) / 2 - (22 if k < 3 else 10), 560 + 34 * j, w, corps(27, 600), IVOIRE) for j, w in enumerate({0: ["1. Temple", "ancien"], 2: ["3. Lune"], 3: ["4. Temple", "des airs"]}[k])]
    rayon(b, 480, 420)
    c = Toile(noir()); duo(c, 60, 90, 940, 660, 330, 50, (232, 224, 210)); [c.texte(100, 190 + 62 * k, m, corps(50, 600), IVOIRE, "lm") for k, m in enumerate(("Un jeu", "contem-", "platif"))]; [c.texte(410 - 4 * k, 180 + 38 * k, m, corps(26, 500), ENC, "lm") for k, m in enumerate(MESSAGE)]; choix(c, 400, 660, 570, "Compris", True)
    d = Toile(noir()); photo(d, 0, poly(d, [(560, 0), (1000, 0), (1000, 750), (420, 750)]), (420, 0, 1000, 750)); remplir(d, poly(d, [(0, 0), (560, 0), (420, 750), (0, 750)]), (62, 32, 118), 1, 0); remplir(d, poly(d, [(560, 0), (574, 0), (434, 750), (420, 750)]), CORAIL, 1, 0); d.texte(66, 250, "Scène 1 / 4", corps(30, 500), LILAS, "lm"); d.texte(62, 322, "Le temple", corps(76, 600), IVOIRE, "lm"); d.texte(62, 402, "ancien", corps(76, 600), IVOIRE, "lm"); d.texte(66, 484, "Zone 1 : le parvis", corps(32, 500), IVOIRE, "lm")
    e = Toile(fond("place")); remplir(e, rr(e, 110, 552, 890, 706, 6), IV, .99, .5); m = ImageChops.darker(rr(e, 110, 552, 890, 706, 6), poly(e, [(690, 552), (890, 552), (890, 706), (650, 706)])); remplir(e, m, VIO, 1, 0); figure(e, 646, 466, 240, ImageChops.add(forme(e, lambda q: q.rectangle([0, 0, 890 * S, 552 * S], fill=255)), rr(e, 110, 552, 890, 706, 6))); dit(e, 150, 590, VIO, GR, ENC)
    g = Toile(scene_bulle()); x, y = CRISTAL; fil(g, [(620, 168), (x, y)], CORAIL); duo(g, 580, 98, 940, 170, 652, 9); icone(g, 614, 134, 22, "saisir", IVOIRE); g.texte(678, 133, "Prendre le cristal", corps(30, 600), ENC, "lm"); duo(g, 50, 655, 500, 715, 116, 8); anneau_charge(g, 80, 685, CORAIL, (150, 110, 214)); g.texte(140, 684, PASSER, corps(25, 500), ENC, "lm"); return a, b, c, d, e, g
FAMILLES = [("11", "Reflet", "ivoire net en haut, brisé en lames en bas, comme les habitants", f11), ("12", "Nacre", "plaques nacrées, coins inégaux", f12), ("13", "Crépuscule", "dégradé du ciel de la cité, grands titres fins", f13), ("14", "Arche", "ivoire et violet, en forme de portes", f14), ("15", "Disque", "un grand disque violet mord sur la plaque", f15), ("16", "Bicolore", "coupe oblique, violet, ivoire et corail", f16)]
def famille(k):
    n, a, b, f = FAMILLES[k]; c = f(); t = Toile(Image.new("RGB", (W * 3 + 24, 110), NUIT)); m = f"Interface {n}. {a}"; t.texte(28, 55, m, corps(52, 500), IVOIRE, "lm"); t.texte(64 + t.larg(m, corps(52, 500)), 60, b, corps(32), LILAS, "lm"); pl = Image.new("RGB", (W * 3 + 24, 110 + H * 2 + 12), NUIT); pl.paste(t.fini(W * 3 + 24, 110), (0, 0)); [pl.paste(q.fini(), (i % 3 * (W + 12), 110 + i // 3 * (H + 12))) for i, q in enumerate(c)]; pl.save(f"{OUT}/Interface_{n}_{a.replace('é', 'e')}.jpg", quality=89)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(2) as p: p.map(famille, [int(q) for q in sys.argv[1:]] or range(6), 1)
