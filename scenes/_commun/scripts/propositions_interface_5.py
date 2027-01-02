# Propositions, tour 5 : six interfaces fantastiques, faites des matieres du jeu (pierre, cristal, faille, fresque, bronze, astres).
# Usage : python3 propositions_interface_5.py [numeros 0..5]     Textures : celles du jeu (scenes/_commun/textures)
import math, os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont
from scipy import ndimage as nd
from propositions_interface import Toile, W, H, S, IVOIRE, NUIT, LILAS, SCENES, PAUSE, MESSAGE, DIT, PROP, ICI, corps, fond, noir, vignette, rayon
from propositions_interface_3 import icone, fil, scene_bulle, anneau_charge, CRISTAL, PASSER, TEMPLE
from propositions_interface_4 import forme, poly, disq, rr, remplir, photo, figure, vide
OUT = PROP + "/tour_5"; TEX = os.path.join(ICI, "../textures/")
ENCRE = (48, 28, 40); CLAIR = (252, 240, 255); VIO = (150, 84, 255); AMBRE = (255, 196, 98)
FICHIERS = dict(philo="philosopher_Philosopher-Bold", philor="philosopher_Philosopher-Regular", alm="almendra_Almendra-Bold", forum="forum_Forum-Regular", ale="alegreya_Alegreya")


# ---------------------------------------------------------------- outils
def P(nom, t, gras=600):
    f = ImageFont.truetype(f"{PROP}/polices/{FICHIERS[nom]}.ttf", int(t * S))
    if nom == "ale": f.set_variation_by_axes([gras])
    return f


def matiere(nom, couleur, echelle=420, contraste=1., decal=0):
    """Texture du jeu repetee plein cadre, ramenee a une couleur moyenne."""
    im = Image.open(TEX + nom + ".png").convert("RGB").resize((echelle * S, echelle * S), Image.LANCZOS)
    a = np.asarray(im, np.float32); a = np.roll(a / a.mean((0, 1)), (decal * 97, decal * 61), (0, 1)); a = 1 + (a - 1) * contraste
    a = np.tile(a, (-(-H // echelle), -(-W // echelle), 1))[:H * S, :W * S]
    return a * np.array(couleur, np.float32)


def poser(t, rgb, alpha):
    im = np.dstack([np.clip(rgb, 0, 255), np.clip(alpha, 0, 1) * 255]).astype(np.uint8)
    t.im.alpha_composite(Image.fromarray(im, "RGBA")); t.d = ImageDraw.Draw(t.im, "RGBA")


def relief(t, m, tex, biseau=9, force=.5, ombre=.6, halo=None):
    """Plaque taillee dans une matiere : chanfrein eclaire par le haut a gauche, ombre portee, halo facultatif."""
    if halo: lueur(t, m, halo, 16, 1.5)
    if ombre: remplir(t, m, (0, 0, 0), 0, ombre, 9, 11)
    b = m.getbbox(); g = 4; x0, y0, x1, y1 = max(b[0] - g, 0), max(b[1] - g, 0), b[2] + g, b[3] + g
    a = np.asarray(m, np.float32)[y0:y1, x0:x1] / 255; d = np.pad(a, 1)
    h = np.clip(nd.distance_transform_edt(d > .5)[1:-1, 1:-1] / (biseau * S), 0, 1); h = nd.gaussian_filter(h, 1.1 * S)
    gy, gx = np.gradient(h); k = 1 + force * biseau * S * (gy * .85 + gx * .5)
    n = np.zeros((t.im.height, t.im.width, 3), np.float32); al = np.zeros(n.shape[:2], np.float32)
    n[y0:y1, x0:x1] = tex[y0:y1, x0:x1] * k[:a.shape[0], :a.shape[1], None]; al[y0:y1, x0:x1] = a; poser(t, n, al)


def lueur(t, m, c=VIO, r=12, f=1.):
    for q, e in ((r, .9), (r * .35, .8)):
        a = m.filter(ImageFilter.GaussianBlur(q * S)).point(lambda v: min(255, int(v * f * e * 1.25))); n = Image.new("RGBA", t.im.size, c + (255,)); n.putalpha(a); t.im.alpha_composite(n)
    t.d = ImageDraw.Draw(t.im, "RGBA")


def mot(t, x, y, m, f, a="mm"): z = vide(t); ImageDraw.Draw(z).text((x * S, y * S), m, font=f, fill=255, anchor=a); return z


def grave(t, x, y, m, f, c=ENCRE, a="mm", clair=(255, 244, 222, 150)):      # lettres creusees : un bord eclaire en bas
    t.d.text((x * S + 2, y * S + 3), m, font=f, fill=clair, anchor=a); t.d.text((x * S, y * S), m, font=f, fill=c, anchor=a)


def brille(t, x, y, m, f, c=CLAIR, a="mm", g=VIO, r=9, force=1.): z = mot(t, x, y, m, f, a); lueur(t, z, g, r, force); remplir(t, z, c, 1, 0)


def bruit(h, w, e, graine): r = np.random.default_rng(graine); n = nd.zoom(r.standard_normal((int(h / e) + 4, int(w / e) + 4)), e, order=1)[:h, :w]; return n


def casser(pts, pas=34, amp=5, graine=1):
    """Contour ebreche : chaque cote est coupe en petits pans irreguliers."""
    r = np.random.default_rng(graine); q = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        l = math.hypot(x1 - x0, y1 - y0); n = max(1, int(l / pas)); nx, ny = (y1 - y0) / l, -(x1 - x0) / l; u = np.linspace(0, 1, n + 1)[:-1]
        for k, v in enumerate(u):
            v = v + (r.uniform(-.3, .3) / n if k else 0); e = -abs(r.normal(0, amp)) * (2.1 if r.random() < .16 else 1) if k else 0
            q.append((x0 + (x1 - x0) * v + nx * e, y0 + (y1 - y0) * v + ny * e))
    return q


def rect(x0, y0, x1, y1, c=14): return [(x0 + c, y0), (x1 - c * .7, y0), (x1, y0 + c), (x1, y1 - c * 1.3), (x1 - c, y1), (x0 + c * 1.2, y1), (x0, y1 - c * .8), (x0, y0 + c)]


def lignes(t, L, x, y, pas, f, ecrire, a="mm"): [m and ecrire(t, x, y + pas * k, m, f, a=a) for k, m in enumerate(L)]


def passer(t, x, y, f, c, ecrire, c1, c2): anneau_charge(t, x, y, c1, c2); ecrire(t, x + 30, y - 1, PASSER, f, c, "lm")


def nom(t, x, y, f1, f2, c1, c2, ecrire): ecrire(t, x, y, DIT[0], f1, c1, "lm"); ecrire(t, x + t.larg(DIT[0], f1) + 14, y + 2, DIT[1], f2, c2, "lm")


# ---------------------------------------------------------------- 17. Dalle : pierre du temple, brisee, tenue par la lumiere
def f17():
    T = matiere("S1_Pierre", (214, 178, 128), 420, 1.5); TC = matiere("S1_Pierre", (232, 204, 166), 420, 1.5, 3); f = lambda k: P("philo", k)

    def dalle(t, x0, x1, ys, graine=1, vise=-1, jeu=9, tex=T):
        """Une dalle, cassee aux hauteurs ys. La lumiere passe dans les cassures ; le morceau vise avance."""
        r = np.random.default_rng(graine); n = 7; fx = np.linspace(x0, x1, n); fissures = [[(x, y + (0 if k in (0, len(ys) - 1) else r.uniform(-8, 8))) for x in fx] for k, y in enumerate(ys)]; M = []
        for k in range(len(ys) - 1):
            h = [(x, y + (jeu / 2 if k else 0)) for x, y in fissures[k]]; b = [(x, y - (jeu / 2 if k < len(ys) - 2 else 0)) for x, y in fissures[k + 1]]; dx = r.uniform(-7, 7)
            c = 15; h[0] = (h[0][0] + (c if k == 0 else 3), h[0][1]); h[-1] = (h[-1][0] - (c * 1.6 if k == 0 else 4), h[-1][1]); b[0] = (b[0][0] + (c * 1.4 if k == len(ys) - 2 else 4), b[0][1]); b[-1] = (b[-1][0] - (c if k == len(ys) - 2 else 2), b[-1][1])
            cg, cd = [(x0 - r.uniform(0, 5), h[0][1] + 20)], [(x1 + r.uniform(0, 5), b[-1][1] - 20)]; M.append(poly(t, [(x + dx, y) for x, y in casser(h + cd + b[::-1] + cg, 40, 1.6, graine + k)]))
        if len(M) > 1:
            z = poly(t, [(x0 + 24, ys[0] + 40), (x1 - 24, ys[0] + 40), (x1 - 24, ys[-1] - 40), (x0 + 24, ys[-1] - 40)]); remplir(t, z, (0, 0, 0), 0, .6, 10, 14); lueur(t, z, VIO, 9, .9); remplir(t, z, (206, 164, 255), 1, 0)
        for k, m in enumerate(M): relief(t, m, TC if k == vise else tex, 8, .55, .25 if len(M) > 1 else .6, VIO if k == vise else None)

    def choix(t, x, y, m, v, k=36): brille(t, x, y, m, f(k + 2), (92, 30, 190), g=(190, 130, 255), r=7) if v else grave(t, x, y, m, f(k))
    a = Toile(TEMPLE(.2)); dalle(a, 290, 710, [90, 232, 336, 440, 560], 4, 1); grave(a, 500, 164, "Pause", f(60)); [choix(a, 500, y, m, k == 0) for k, (y, m) in enumerate(zip((284, 388, 496), PAUSE))]; rayon(a, 640, 302)
    b = Toile(TEMPLE(.2)); dalle(b, 245, 755, [30, 112], 9); grave(b, 500, 70, "Choisir une scène", f(42))
    for k, (_, m, _) in enumerate(SCENES):
        x = 44 + 232 * k; v = k == 1; y = 142 if v else 160; dalle(b, x, x + 216, [y, 522, 612], 20 + k, 1 if v else -1); z = poly(b, casser(rect(x + 20, y + 20, x + 196, 500, 10), 40, 2, k)); photo(b, k, z, (x + 20, y + 20, x + 196, 500), None if v else (60, 40, 30, .25)); choix(b, x + 108, 566, m, v, 24)
    dalle(b, 400, 600, [650, 716], 31); grave(b, 500, 682, "Retour", f(28)); rayon(b, 420, 400)
    c = Toile(noir()); dalle(c, 170, 830, [56, 180, 530, 650], 12, 2); grave(c, 500, 120, "Un jeu contemplatif", f(50)); lignes(c, MESSAGE, 500, 238, 48, f(30), grave); choix(c, 500, 592, "Compris", True)
    d = Toile(noir()); dalle(d, 130, 870, [215, 292, 424, 500], 15, 1); grave(d, 500, 256, "Scène 1 / 4", f(28)); brille(d, 500, 356, "Le temple ancien", f(76), (92, 30, 190), g=(190, 130, 255), r=8); grave(d, 500, 462, "Zone 1 : le parvis", f(32))
    e = Toile(fond("place")); dalle(e, 110, 890, [542, 606, 720], 18); figure(e, 650, 466, 238, forme(e, lambda q: q.rectangle([0, 0, W * S, 704 * S], fill=255))); nom(e, 148, 574, f(34), f(24), (96, 36, 180), ENCRE, lambda t, x, y, m, g, c, a: grave(t, x, y, m, g, c, a)); lignes(e, DIT[2:], 148, 642, 42, f(33), grave, "lm")
    g = Toile(scene_bulle()); fil(g, [(640, 168), CRISTAL], (206, 164, 255)); dalle(g, 556, 650, [90, 176], 5); dalle(g, 658, 964, [90, 176], 6); icone(g, 603, 133, 27, "saisir", (104, 40, 200)); grave(g, 811, 132, "Prendre le cristal", f(32)); dalle(g, 46, 500, [646, 720], 7); passer(g, 88, 683, f(26), ENCRE, lambda t, x, y, m, q, c, a: grave(t, x, y, m, q, c, a), (116, 50, 220), (170, 138, 104)); return a, b, c, d, e, g


# ---------------------------------------------------------------- 18. Cristal : une gemme a facettes, sans contour
def f18():
    f = lambda k: P("philo", k); SOMBRE, AMB = ((58, 26, 112), (196, 142, 255)), ((224, 142, 40), (255, 226, 150))

    def gemme(t, x0, y0, x1, y1, c=46, bord=30, tons=SOMBRE, graine=1, al=.97, halo=None, pointe=0):
        r = np.random.default_rng(graine); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; j = lambda k=.5: r.uniform(-k, k) * c
        ext = [(x0 + c * 1.1, y0), (mx + j(1.2), y0 - pointe), (x1 - c * 1.3, y0 + 2), (x1 - 2, y0 + c), (x1 + pointe * .5, my + j(.8)), (x1, y1 - c * 1.2), (x1 - c, y1), (mx + j(1.2), y1 + pointe), (x0 + c * 1.4, y1 - 2), (x0, y1 - c), (x0 - pointe * .5, my + j(.8)), (x0 + 2, y0 + c * 1.2)]
        w, h = x1 - x0, y1 - y0; kx, ky = 1 - 2 * bord / w, 1 - 2 * bord / h; inte = [(mx + (x - mx) * kx, my + (y - my) * ky) for x, y in ext]; A, B = (np.array(q, np.float32) for q in tons); M = poly(t, ext)
        if halo: lueur(t, M, halo, 15, 1.3)
        remplir(t, M, (0, 0, 0), 0, .6, 10, 13); n = Image.new("RGB", t.im.size, tuple(int(v) for v in A)); dd = ImageDraw.Draw(n); q = len(ext); ton = lambda u: tuple(int(v) for v in A * (1 - u) + B * u); px = lambda P_: [(x * S, y * S) for x, y in P_]
        for k in range(q):      # couronne : chaque pan prend la lumiere selon son orientation
            e0, e1, i0, i1 = ext[k], ext[(k + 1) % q], inte[k], inte[(k + 1) % q]; nx, ny = (e0[0] + e1[0]) / 2 - mx, (e0[1] + e1[1]) / 2 - my; l = math.hypot(nx / w, ny / h); base = .5 - .5 * (ny / h * .8 + nx / w * .5) / l
            dd.polygon(px([e0, e1, i1]), fill=ton(np.clip(base + r.uniform(-.14, .14), 0, 1))); dd.polygon(px([e0, i1, i0]), fill=ton(np.clip(base + r.uniform(-.2, .1), 0, 1)))
        dd.polygon(px(inte), fill=ton(.10 if tons is SOMBRE else .62))      # table : calme, pour lire
        for u, l in ((.18, .13), (.47, .07), (.74, .17)): xa, xb = inte[0][0] + (inte[2][0] - inte[0][0]) * u, inte[0][0] + (inte[2][0] - inte[0][0]) * (u + l); z = Image.new("L", t.im.size, 0); ImageDraw.Draw(z).polygon(px([(xa + h * .22, y0), (xb + h * .22, y0), (xb - h * .22, y1), (xa - h * .22, y1)]), fill=255); n.paste(Image.new("RGB", n.size, ton(.18 if tons is SOMBRE else .74)), mask=ImageChops.darker(z, poly(t, inte)))
        remplir(t, M, n, al, 0)

    def choix(t, x0, x1, y, m, v, k=35): v and gemme(t, x0, y - 42, x1, y + 42, 22, 13, AMB, 7, 1, (255, 180, 80)); t.texte((x0 + x1) / 2, y - 2, m, f(k), (70, 30, 20) if v else CLAIR)
    a = Toile(TEMPLE(.2)); gemme(a, 275, 70, 725, 660, 74, 40, graine=3, pointe=14); a.texte(500, 180, "Pause", f(62), CLAIR); [choix(a, 335, 665, 310 + 102 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 630, 328)
    b = Toile(TEMPLE(.2)); gemme(b, 240, 28, 760, 112, 24, 13, graine=5); b.texte(500, 68, "Choisir une scène", f(42), CLAIR)
    for k, (_, m, _) in enumerate(SCENES):
        x = 38 + 234 * k; v = k == 1; y = 138 if v else 160; gemme(b, x, y, x + 222, 620, 42, 19, AMB if v else SOMBRE, 11 + k, 1, (255, 180, 80) if v else None, 8); z = poly(b, [(x + 58, y + 20), (x + 166, y + 20), (x + 202, y + 62), (x + 202, 510), (x + 176, 530), (x + 44, 530), (x + 20, 506), (x + 20, y + 64)]); photo(b, k, z, (x + 20, y + 20, x + 202, 530)); b.texte(x + 111, 565, m, f(24), (70, 30, 20) if v else CLAIR)
    gemme(b, 400, 652, 600, 718, 18, 10, graine=8); b.texte(500, 683, "Retour", f(28), CLAIR); rayon(b, 420, 400)
    c = Toile(noir()); gemme(c, 150, 46, 850, 690, 84, 40, graine=6, pointe=12); c.texte(500, 148, "Un jeu contemplatif", f(50), CLAIR); lignes(c, MESSAGE, 500, 228, 47, f(30), lambda t, x, y, m, q, a: t.texte(x, y, m, q, CLAIR, a)); choix(c, 370, 630, 582, "Compris", True)
    d = Toile(noir()); gemme(d, 110, 190, 890, 540, 90, 40, graine=9, halo=(96, 40, 190), pointe=20); d.texte(500, 274, "Scène 1 / 4", f(28), (255, 214, 140)); d.texte(500, 360, "Le temple ancien", f(76), CLAIR); d.texte(500, 448, "Zone 1 : le parvis", f(32), CLAIR)
    e = Toile(fond("place")); gemme(e, 104, 538, 896, 722, 36, 18, graine=4); figure(e, 640, 462, 240, forme(e, lambda q: q.rectangle([0, 0, W * S, 702 * S], fill=255))); tx = lambda t, x, y, m, q, c=CLAIR, a="lm": t.texte(x, y, m, q, c, a); nom(e, 150, 582, f(33), f(24), (255, 206, 120), LILAS, tx); lignes(e, DIT[2:], 150, 628, 42, f(33), tx, "lm")
    g = Toile(scene_bulle()); fil(g, [(640, 168), CRISTAL], (226, 190, 255)); gemme(g, 570, 88, 956, 176, 26, 13, graine=2); icone(g, 618, 131, 23, "saisir", (255, 206, 120)); tx(g, 656, 130, "Prendre le cristal", f(32)); gemme(g, 44, 646, 506, 722, 22, 11, graine=12); passer(g, 92, 684, f(26), CLAIR, tx, (255, 206, 120), (108, 72, 164)); return a, b, c, d, e, g


# ---------------------------------------------------------------- 19. Faille : l'espace se dechire, le texte est de l'autre cote
def f19():
    f = lambda k: P("forum", k); r = np.random.default_rng(2); hh, ww = H * S, W * S; n = sum(nd.gaussian_filter(r.standard_normal((hh // 4, ww // 4)), q) * q for q in (12, 28, 50)); n = nd.zoom(n, 4, order=1); n = (n - n.min()) / (n.max() - n.min())
    CIEL = np.array([12, 6, 30], np.float32) * (1 - n[..., None]) + np.array([92, 34, 150], np.float32) * (np.clip(n - .38, 0, 1) * 1.15)[..., None]; et = np.zeros((hh, ww), np.float32)
    for _ in range(420): y, x = r.integers(6, hh - 6), r.integers(6, ww - 6); et[y - 1:y + 2, x - 1:x + 2] = max(r.random() ** 3, .12)
    CIEL = CIEL + nd.gaussian_filter(et, .9)[..., None] * 300

    def faille(t, x0, y0, x1, y1, graine=1, p=60, dech=12, eclairs=True):
        """Forme etiree vers deux pointes, bords dechires, lumiere violette sur la dechirure."""
        q = np.random.default_rng(graine); mx = (x0 + x1) / 2; u = np.sort(np.concatenate([np.linspace(0, 1, 15), q.uniform(.03, .97, 12)])); w = (x1 - x0) / 2
        prof = lambda v: w * np.clip(np.minimum(v, 1 - v) * (y1 - y0 + 2 * p) / (p * 1.7), 0, 1) ** .62; ya = y0 - p; L = y1 - y0 + 2 * p
        g = [(mx - prof(v) + q.normal(0, dech) * (.2 < prof(v) / w), ya + v * L) for v in u]; d = [(mx + prof(v) + q.normal(0, dech) * (.2 < prof(v) / w), ya + v * L) for v in u]; m = poly(t, g + d[::-1])
        if eclairs:
            for sx, cote in ((-1, g), (1, d)):
                for k in (6, 13, 20):
                    x, y = cote[k]; z = [(x, y)]
                    for _ in range(q.integers(3, 5)): x += sx * q.uniform(9, 24); y += q.normal(0, 13); z.append((x, y))
                    t.ligne(z, VIO + (220,), 7, 5); t.ligne(z, (226, 196, 255), 2)
        remplir(t, m, (0, 0, 0), 0, .7, 0, 26); lueur(t, m, VIO, 15, 1.2); a = np.asarray(m, np.float32) / 255; di = nd.distance_transform_edt(a > .5) / S; k = np.exp(-di / 13)[..., None] * .95; c = CIEL * (1 - k) + np.array([158, 88, 255], np.float32) * k; k = np.exp(-(di / 3.2) ** 2)[..., None]; poser(t, c * (1 - k) + np.array([248, 232, 255], np.float32) * k, a)

    def choix(t, x, y, m, v, k=39):
        if v: t._c(lambda d: d.ellipse([(x - 190) * S, (y - 23) * S, (x + 190) * S, (y + 27) * S], fill=(150, 76, 255, 210)), 13); brille(t, x, y, m, f(k + 3), (255, 252, 255), g=(190, 120, 255), r=8)
        else: t.texte(x, y, m, f(k), (214, 198, 240))
    tx = lambda t, x, y, m, q, c=CLAIR, a="lm": t.texte(x, y, m, q, c, a)
    a = Toile(TEMPLE(.25)); faille(a, 270, 115, 730, 610, 3, 75); brille(a, 500, 178, "Pause", f(70)); [choix(a, 500, 302 + 96 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 640, 318)
    b = Toile(TEMPLE(.45)); brille(b, 500, 62, "Choisir une scène", f(54))
    for k, (_, m, _) in enumerate(SCENES):
        x = 130 + 247 * k; v = k == 1; w = 112 if v else 92; faille(b, x - w, 190, x + w, 480, 6 + k, 82 if v else 60, 7, False); q = np.asarray(b.im.convert("RGB"), np.float32); z = Image.new("RGB", b.im.size); im = vignette(k); e = max(2 * w * S / im.width, 470 * S / im.height); im = im.resize((int(im.width * e), int(im.height * e)), Image.LANCZOS); z.paste(im, (int(x * S - im.width / 2), int(335 * S - im.height / 2)))
        u = np.linspace(0, 1, 40); L = 290 + 2 * (82 if v else 60); o = 335 - L / 2; pr = lambda s: (w - 13) * np.clip(np.minimum(s, 1 - s) * L / ((82 if v else 60) * 1.7), 0, 1) ** .62; z_ = poly(b, [(x - pr(s), o + 12 + s * (L - 24)) for s in u] + [(x + pr(s), o + 12 + s * (L - 24)) for s in u[::-1]]).filter(ImageFilter.GaussianBlur(5 * S)); remplir(b, z_, z, 1 if v else .8, 0); brille(b, x, 588, m, f(31 if v else 29), CLAIR if v else (222, 208, 246), force=1.5 if v else .5)
    b.texte(500, 690, "Retour", f(33), IVOIRE, ombre=5); rayon(b, 420, 400)
    c = Toile(noir()); faille(c, 120, 110, 880, 640, 5, 80, 14); brille(c, 500, 140, "Un jeu contemplatif", f(54)); lignes(c, MESSAGE, 500, 222, 45, f(33), lambda t, x, y, m, q, a: tx(t, x, y, m, q, CLAIR, a)); choix(c, 500, 570, "Compris", True)
    d = Toile(noir()); faille(d, 90, 285, 910, 440, 12, 130, 11); d.texte(500, 268, "Scène 1 / 4", f(31), (226, 206, 255)); brille(d, 500, 355, "Le temple ancien", f(90)); d.texte(500, 446, "Zone 1 : le parvis", f(36), CLAIR)
    e = Toile(fond("place")); faille(e, 84, 538, 916, 712, 8, 22, 8); figure(e, 640, 466, 240, forme(e, lambda q: q.rectangle([0, 0, W * S, 704 * S], fill=255))); nom(e, 156, 584, f(38), f(28), (206, 164, 255), LILAS, tx); lignes(e, DIT[2:], 156, 630, 42, f(36), tx, "lm")
    g = Toile(scene_bulle()); fil(g, [(640, 168), CRISTAL], (216, 176, 255)); faille(g, 556, 100, 964, 166, 4, 14, 5, False); icone(g, 610, 132, 23, "saisir", (214, 176, 255)); tx(g, 648, 132, "Prendre le cristal", f(36)); faille(g, 40, 656, 510, 710, 9, 13, 4, False); passer(g, 94, 684, f(29), CLAIR, tx, (222, 184, 255), (84, 46, 134)); return a, b, c, d, e, g


# ---------------------------------------------------------------- 20. Fresque : peinte sur un pan d'enduit, comme dans le temple
def f20():
    f = lambda k: P("alm", k); T = matiere("S1_Pierre", (224, 190, 138), 520, 1.1); BRUN, OCRE, ROUGE, PV = (66, 34, 30), (206, 138, 52), (150, 62, 40), (104, 64, 170); FR = Image.open(TEX + "S1_Fresques.png").convert("RGB"); u = FR.width / 400
    us = nd.gaussian_filter(np.random.default_rng(4).standard_normal((H * S, W * S)), 5) * 5 + nd.gaussian_filter(np.random.default_rng(5).standard_normal((H * S, W * S)), 16) * 13; USURE = Image.fromarray(((us < 2.0 * us.std()) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1))
    case = lambda i, j, a=(0, 0, 1, 1): FR.crop(tuple(int(v * u) for v in (i * 134 + 5 + 122 * a[0], j * 200 + 6 + 168 * a[1], i * 134 + 5 + 122 * a[2], j * 200 + 6 + 168 * a[3])))

    def pan(t, x0, y0, x1, y1, graine=1, c=26): m = poly(t, casser(rect(x0, y0, x1, y1, c), 30, 6, graine)); relief(t, m, matiere("S1_Roche", (150, 108, 74), 420), 7, .5, .6); i = poly(t, casser(rect(x0 + 9, y0 + 8, x1 - 9, y1 - 9, c), 24, 6, graine + 40)); relief(t, i, T, 3, .3, 0); return i

    def peint(t, m, c, a=1.): remplir(t, ImageChops.darker(m, USURE), c, a, 0)      # pigment use : l'enduit revient par endroits
    def choix(t, x0, x1, y, m, v, k=39):
        if v: peint(t, poly(t, casser([(x0, y - 36), (x1, y - 40), (x1 + 6, y + 36), (x0 - 5, y + 39)], 46, 3, 5)), PV); [peint(t, poly(t, casser([(x0 - 3, y + s - 2.5), (x1 + 3, y + s - 2.5), (x1 + 3, y + s + 2.5), (x0 - 3, y + s + 2.5)], 90, .6, 3)), OCRE) for s in (-47, 47)]
        t.texte((x0 + x1) / 2, y - 2, m, f(k), (255, 240, 212) if v else BRUN)
    tx = lambda t, x, y, m, q, c=BRUN, a="lm": t.texte(x, y, m, q, c, a)
    a = Toile(TEMPLE(.15)); pan(a, 265, 30, 735, 722, 2); im = case(1, 0, (0, .08, 1, .72)); photo(a, im, poly(a, casser([(298, 62), (702, 62), (702, 232), (298, 232)], 40, 3, 3)), (298, 62, 702, 232)); a.texte(500, 290, "Pause", f(64), ROUGE); [choix(a, 320, 680, 392 + 104 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 640, 408)
    b = Toile(TEMPLE(.15)); pan(b, 28, 24, 972, 728, 6, 34); b.texte(500, 84, "Choisir une scène", f(54), ROUGE)
    for k, (_, m, _) in enumerate(SCENES):
        x = 66 + 220 * k; v = k == 1; im = ImageEnhance.Color(vignette(k)).enhance(1.15).filter(ImageFilter.ModeFilter(13)).quantize(14).convert("RGB"); im = Image.blend(im, Image.new("RGB", im.size, (226, 176, 112)), .2); z = poly(b, casser([(x, 142), (x + 208, 142), (x + 208, 532), (x, 532)], 40, 4, k)); v and peint(b, poly(b, casser([(x - 10, 132), (x + 218, 132), (x + 218, 628), (x - 10, 628)], 40, 3, 9)), PV); q = vide(b); q.paste(ImageChops.darker(z, USURE)); photo(b, im, q, (x, 142, x + 208, 532)); b.texte(x + 104, 578, m, f(28), (255, 240, 212) if v else BRUN)
    b.texte(500, 680, "Retour", f(34), BRUN); rayon(b, 420, 400)
    c = Toile(noir()); pan(c, 120, 24, 880, 726, 8, 34); photo(c, case(0, 1, (.02, .0, .98, .5)), poly(c, casser([(156, 58), (844, 58), (844, 176), (156, 176)], 40, 3, 3)), (156, 58, 844, 176)); c.texte(500, 226, "Un jeu contemplatif", f(54), ROUGE); lignes(c, MESSAGE, 500, 296, 47, f(33), lambda t, x, y, m, q, a: tx(t, x, y, m, q, BRUN, a)); choix(c, 370, 630, 632, "Compris", True)
    d = Toile(noir()); pan(d, 90, 90, 910, 660, 11, 40); photo(d, case(0, 0, (0, .56, 1, .83)), poly(d, casser([(126, 124), (874, 124), (874, 388), (126, 388)], 40, 4, 3)), (126, 124, 874, 388)); d.texte(500, 438, "Scène 1 / 4", f(32), PV); d.texte(500, 512, "Le temple ancien", f(84), ROUGE); d.texte(500, 594, "Zone 1 : le parvis", f(37), BRUN)
    e = Toile(fond("place")); pan(e, 100, 536, 900, 728, 14); peint(e, poly(e, casser([(652, 562), (872, 562), (872, 704), (652, 704)], 30, 3, 6)), PV); figure(e, 644, 462, 246, forme(e, lambda q: q.rectangle([0, 0, W * S, 704 * S], fill=255))); nom(e, 148, 582, f(38), f(27), ROUGE, PV, tx); lignes(e, DIT[2:], 148, 630, 42, f(34), tx, "lm")
    g = Toile(scene_bulle()); fil(g, [(640, 168), CRISTAL], (236, 196, 132)); pan(g, 556, 82, 962, 182, 3, 16); peint(g, disq(g, 612, 132, 32), PV); icone(g, 612, 130, 20, "saisir", (255, 236, 204)); tx(g, 658, 131, "Prendre le cristal", f(36)); pan(g, 40, 642, 528, 726, 5, 14); passer(g, 90, 685, f(29), BRUN, tx, PV, (196, 152, 100)); return a, b, c, d, e, g


# ---------------------------------------------------------------- 21. Bronze : machine antique, la lumiere violette coule dans ses rainures
def f21():
    f = lambda k: P("philo", k * 1.12); g_ = lambda k: P("philo", k); T = matiere("S1_Metal", (98, 74, 52), 360, 1.5); n = bruit(H * S, W * S, 46, 7); n = np.clip(nd.gaussian_filter(n, 9) * .9 - .25, 0, .55)[..., None]; T = T * (1 - n) + matiere("S1_Roche", (62, 112, 96), 380, 1.2) * n; TC = matiere("S1_Metal", (212, 152, 76), 360, 1.4)

    def corne(t, x0, y0, x1, y1, c=40):      # flancs creuses et quatre cornes, comme le grand anneau de la cite
        h = y1 - y0; w = x1 - x0; cr = min(c * .55, h * .16); u = np.linspace(0, 1, 30); b = 4 * u * (1 - u); p = [(x0 + w * v, y0 + cr * k ** .6) for v, k in zip(u, b)] + [(x1 - cr * k ** .6, y0 + h * v) for v, k in zip(u, b)] + [(x1 - w * v, y1 - cr * k ** .6) for v, k in zip(u, b)] + [(x0 + cr * k ** .6, y1 - h * v) for v, k in zip(u, b)]; return p

    def plaque(t, x0, y0, x1, y1, c=40, rain=17, vif=1.):
        p = corne(t, x0, y0, x1, y1, c); relief(t, poly(t, p), T, 9, .8, .65); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; kx, ky = 1 - 2 * rain / (x1 - x0), 1 - 2 * rain / (y1 - y0); q = [(mx + (x - mx) * kx, my + (y - my) * ky) for x, y in p]; q += q[:1]; t.ligne(q, (16, 8, 22, 255), 7); t.ligne(q, VIO + (int(255 * vif),), 6, 4); t.ligne(q, (206, 160, 255), 2.6)

    def choix(t, x0, x1, y, m, v, k=33): relief(t, poly(t, corne(t, x0, y - 40, x1, y + 40, 20)), TC if v else T * .62, 6, .8, .4, VIO if v else None); grave(t, (x0 + x1) / 2, y - 2, m, g_(k), (52, 24, 20) if v else (240, 214, 170), clair=(255, 230, 170, 150) if v else (0, 0, 0, 0))
    OR_ = (246, 206, 140); tx = lambda t, x, y, m, q, c=(250, 232, 204), a="lm": t.texte(x, y, m, q, c, a)
    a = Toile(TEMPLE(.2)); plaque(a, 262, 50, 738, 690, 60); a.texte(500, 160, "Pause", f(54), OR_); [choix(a, 322, 678, 290 + 106 * k, m, k == 0) for k, m in enumerate(PAUSE)]; rayon(a, 640, 308)
    b = Toile(TEMPLE(.2)); plaque(b, 20, 20, 980, 730, 60); b.texte(500, 102, "Choisir une scène", f(42), OR_)
    for k, (_, m, _) in enumerate(SCENES): x = 78 + 214 * k; v = k == 1; relief(b, poly(b, corne(b, x, 152, x + 202, 618, 18)), TC if v else T * .62, 7, .8, .4, VIO if v else None); photo(b, k, poly(b, corne(b, x + 14, 168, x + 188, 536, 18)), (x + 14, 168, x + 188, 536)); b.texte(x + 101, 572, m, g_(23), (52, 24, 20) if v else OR_)
    b.texte(500, 664, "Retour", g_(30), OR_); rayon(b, 420, 400)
    c = Toile(noir()); plaque(c, 130, 40, 870, 710, 60); c.texte(500, 138, "Un jeu contemplatif", f(42), OR_); lignes(c, MESSAGE, 500, 220, 46, g_(30), lambda t, x, y, m, q, a: tx(t, x, y, m, q, a=a)); choix(c, 370, 630, 578, "Compris", True)
    d = Toile(noir()); plaque(d, 90, 190, 910, 560, 70, 20); d.texte(500, 274, "Scène 1 / 4", g_(28), LILAS); d.texte(500, 360, "Le temple ancien", f(62), OR_); d.texte(500, 446, "Zone 1 : le parvis", g_(32), (250, 232, 204))
    e = Toile(fond("place")); plaque(e, 96, 530, 904, 730, 34, 13); figure(e, 646, 462, 240, forme(e, lambda q: q.rectangle([0, 0, W * S, 700 * S], fill=255))); nom(e, 154, 584, f(29), g_(24), OR_, LILAS, tx); lignes(e, DIT[2:], 154, 628, 41, g_(32), tx, "lm")
    g = Toile(scene_bulle()); fil(g, [(640, 172), CRISTAL], OR_); plaque(g, 548, 78, 966, 184, 20, 10); icone(g, 606, 129, 23, "saisir", OR_); tx(g, 646, 130, "Prendre le cristal", g_(31)); plaque(g, 36, 638, 514, 730, 18, 9); passer(g, 90, 684, g_(25), (250, 232, 204), tx, (206, 160, 255), (52, 38, 34)); return a, b, c, d, e, g


# ---------------------------------------------------------------- 22. Astres : une carte du ciel, chaque choix est un monde
def f22():
    f = lambda k: P("forum", k); r = np.random.default_rng(8); ORB = (232, 200, 150)

    def voute(t, x, y, a, b, fort=.94, n=70):      # un morceau de nuit aux bords de brume, seme d'etoiles
        t._c(lambda d: d.ellipse([(x - a) * S, (y - b) * S, (x + a) * S, (y + b) * S], fill=(22, 11, 52, int(255 * fort))), 20); t._c(lambda d: d.ellipse([(x - a * .7) * S, (y - b * .75) * S, (x + a * .35) * S, (y + b * .35) * S], fill=(84, 40, 150, 90)), 48)
        for _ in range(n): u, v = r.uniform(0, 6.28), r.uniform(.42, .9) ** .5; t.rond(x + a * v * math.cos(u), y + b * v * math.sin(u), r.choice([.8, 1.1, 1.7]), (255, 240, 255, int(r.uniform(90, 230))))

    def orbite(t, x, y, a, b, rot, e=2., al=170): t.ovale(x, y, a, b, rot, VIO + (110,), e + 4, 4); t.ovale(x, y, a, b, rot, ORB + (al,), e)

    def monde(t, x, y, q, c0=(120, 74, 190), c1=(40, 20, 84), vise=False, image=None, graine=1):
        """Planete en volume : une lumiere, des bandes larges, ou la vue d'une scene posee sur la sphere."""
        m = disq(t, x, y, q); vise and lueur(t, m, (188, 120, 255), 14, 1.5); yy, xx = np.mgrid[0:t.im.height, 0:t.im.width].astype(np.float32); u, v = (xx / S - x) / q, (yy / S - y) / q; z = np.sqrt(np.clip(1 - u * u - v * v, 0, 1)); l = np.clip(-.5 * u - .55 * v + .67 * z, 0, 1)
        if image is None: k = .5 + .5 * np.sin(v * 7 + u * 1.5 + graine + .8 * np.sin(u * 4 + graine * 2)); k = np.round(k * 3)[..., None] / 3; c = np.array(c0, np.float32) * k + (np.array(c0, np.float32) * .62 + np.array(c1, np.float32) * .38) * (1 - k)
        else: im = image; h = min(im.size); im = np.asarray(im.crop(((im.width - h) // 2, (im.height - h) // 2, (im.width + h) // 2, (im.height + h) // 2)), np.float32); g = .62 + .38 * (1 - z); c = im[np.clip(((v * g + 1) / 2 * (h - 1)), 0, h - 1).astype(int), np.clip(((u * g + 1) / 2 * (h - 1)), 0, h - 1).astype(int)]
        k = (.34 + .86 * l if image is None else .5 + .68 * l)[..., None]; bord = (np.clip(1 - z, 0, 1) ** 3)[..., None]; poser(t, c * k * (1 - bord * .6) + np.array([196, 140, 255], np.float32) * bord * .6, np.asarray(m, np.float32) / 255)

    AMBR = ((244, 172, 84), (150, 70, 40)); tx = lambda t, x, y, m, q, c=CLAIR, a="lm": t.texte(x, y, m, q, c, a, 3)
    a = Toile(TEMPLE(.3)); voute(a, 500, 372, 372, 318, .95, 110); cx, cy = 290, 390; [orbite(a, cx, cy, q, q, 0, al=v) for q, v in ((92, 90), (150, 120), (212, 220))]; monde(a, cx, cy, 52, *AMBR, graine=3); brille(a, 500, 128, "Pause", f(66), g=VIO)
    for k, (m, q, an) in enumerate(zip(PAUSE, (212, 212, 212), (-29, 0, 29))): x, y = cx + q * math.cos(math.radians(an)), cy + q * math.sin(math.radians(an)); v = k == 0; monde(a, x, y, 33 if v else 22, vise=v, graine=k + 1, c0=(176, 118, 250) if v else (120, 84, 176)); brille(a, cx + 268, y, m, f(43 if v else 36), (255, 250, 255) if v else (222, 208, 244), "lm", force=1.3 if v else .2)
    rayon(a, 760, 312)
    b = Toile(TEMPLE(.3)); voute(b, 500, 372, 560, 330, .95, 150); brille(b, 500, 90, "Choisir une scène", f(54), g=VIO); orbite(b, 500, 900, 760, 560, 0, 2.5); orbite(b, 500, 900, 840, 690, 0, 1.5, 80); P4 = [(140, 412), (372, 342), (640, 348), (868, 418)]
    for k, (_, m, _) in enumerate(SCENES): x, y = P4[k]; v = k == 1; q = 118 if v else 88; monde(b, x, y, q, image=vignette(k), vise=v); v and b.ovale(x, y, q * 1.38, q * .30, -.28, ORB, 4, 0, -8, 188); brille(b, x, y + q + 42, m, f(38 if v else 31), (255, 250, 255) if v else (226, 214, 246), force=1.3 if v else .2)
    tx(b, 500, 668, "Retour", f(34), a="mm"); rayon(b, 420, 380)
    c = Toile(noir()); voute(c, 500, 375, 470, 350, 1, 130); orbite(c, 500, 375, 455, 335, -.08, 2); monde(c, 128, 210, 44, *AMBR, graine=3); monde(c, 890, 500, 30, graine=2); brille(c, 500, 140, "Un jeu contemplatif", f(56), g=VIO); lignes(c, MESSAGE, 500, 222, 46, f(34), lambda t, x, y, m, q, a: tx(t, x, y, m, q, a=a)); monde(c, 410, 580, 33, (176, 118, 250), vise=True); brille(c, 462, 580, "Compris", f(43), (255, 250, 255), "lm", force=1.3)
    d = Toile(noir()); voute(d, 500, 375, 490, 330, .9, 170); [orbite(d, 500, 760, *q) for q in ((300, 250, 0, 3, 220), (390, 315, 0, 2, 150), (640, 620, 0, 2, 110))]; monde(d, 500, 770, 150, *AMBR, graine=3); d.texte(500, 210, "Scène 1 / 4", f(33), ORB); brille(d, 500, 300, "Le temple ancien", f(92), g=VIO); d.texte(500, 392, "Zone 1 : le parvis", f(37), CLAIR); monde(d, 500, 510, 30, (176, 118, 250), vise=True); [monde(d, 500 + s * x, y, 15, (96, 74, 130), graine=q) for s, x, y, q in ((1, 260, 525, 2), (-1, 260, 525, 3), (1, 425, 296, 4))]
    e = Toile(fond("place")); e._c(lambda q: q.rounded_rectangle([96 * S, 548 * S, 900 * S, 724 * S], 70 * S, fill=(20, 10, 48, 246)), 9); [e.rond(r.uniform(120, 880), r.uniform(560, 712), r.choice([.8, 1.2, 1.7]), (255, 240, 255, 170)) for _ in range(46)]; e.ovale(776, 612, 142, 130, 0, VIO + (150,), 7, 5); m = disq(e, 776, 612, 122); remplir(e, m, (92, 52, 164), 1, 0); figure(e, 666, 494, 244, m); e.ovale(776, 612, 142, 130, 0, ORB, 2.5); monde(e, 650, 556, 15, *AMBR, graine=3); nom(e, 148, 584, f(38), f(28), ORB, LILAS, tx); lignes(e, DIT[2:], 148, 631, 43, f(36), tx, "lm")
    g = Toile(scene_bulle()); fil(g, [(622, 166), CRISTAL], ORB); g._c(lambda q: q.rounded_rectangle([576 * S, 96 * S, 956 * S, 170 * S], 36 * S, fill=(20, 10, 48, 246)), 5); monde(g, 600, 133, 46, (150, 96, 226)); icone(g, 600, 131, 25, "saisir", (255, 246, 255)); g.ovale(600, 133, 62, 15, -.35, ORB, 3, 0, -6, 186); tx(g, 672, 132, "Prendre le cristal", f(36)); g._c(lambda q: q.rounded_rectangle([50 * S, 652 * S, 510 * S, 716 * S], 32 * S, fill=(20, 10, 48, 246)), 5); g.ovale(92, 684, 22, 22, 0, ORB + (130,), 2); g.arc(92, 684, 22, -90, 130, ORB, 4); u = math.radians(130); monde(g, 92 + 22 * math.cos(u), 684 + 22 * math.sin(u), 8, (190, 130, 255)); monde(g, 92, 684, 9, *AMBR); tx(g, 130, 683, PASSER, f(29)); return a, b, c, d, e, g


FAMILLES = [("17", "Dalle", "pierre du temple, brisée, tenue par la lumière", f17), ("18", "Cristal", "une gemme taillée ; le choix visé devient ambre", f18), ("19", "Faille", "l'espace se déchire, le texte est de l'autre côté", f19), ("20", "Fresque", "peinte sur un pan d'enduit, comme dans le temple", f20), ("21", "Bronze", "machine antique, la lumière coule dans ses rainures", f21), ("22", "Astres", "une carte du ciel, chaque choix est un monde", f22)]
def famille(k):
    n, a, b, f = FAMILLES[k]; c = f(); t = Toile(Image.new("RGB", (W * 3 + 24, 110), NUIT)); m = f"Interface {n}. {a}"; t.texte(28, 55, m, P("philo", 52), IVOIRE, "lm"); t.texte(64 + t.larg(m, P("philo", 52)), 60, b, corps(32), LILAS, "lm"); pl = Image.new("RGB", (W * 3 + 24, 110 + H * 2 + 12), NUIT); pl.paste(t.fini(W * 3 + 24, 110), (0, 0)); [pl.paste(q.fini(), (i % 3 * (W + 12), 110 + i // 3 * (H + 12))) for i, q in enumerate(c)]; pl.save(f"{OUT}/Interface_{n}_{a}.jpg", quality=89); print(n, "fait", flush=True)
if __name__ == "__main__":
    from multiprocessing import Pool
    with Pool(2) as p: p.map(famille, [int(q) for q in sys.argv[1:]] or range(6), 1)
