# Propositions de styles, a choisir avant toute mise en oeuvre. Usage : python3 propositions_styles.py <fond_place.jpg> <fond_bulle.jpg>
#   Personnages_*.jpg : les memes habitants, dans six styles, poses sur une vraie vue de la place
#   Bulles.jpg : six bulles d'interaction sur un vrai pupitre de la lune
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
from scipy import ndimage as nd
import passants as P
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, "..", "propositions", "personnages_bulles"); FS = "/System/Library/Fonts/Supplemental/"
police = lambda t, gras=False: ImageFont.truetype(FS + ("Arial Bold.ttf" if gras else "Arial.ttf"), t)
rng = np.random.default_rng(4)
def bruit(h, w, e): b = nd.gaussian_filter(rng.standard_normal((h, w)), e); return b / max(1e-6, np.abs(b).max())
# ---------------------------------------------------------------- Personnages
def figure(qui, vue, f=None, geste=None, haut=900, yeux=True, miroir=False):
    im = Image.new("RGBA", (haut // 2, haut)); J = P.geste(geste, f or 0) if geste else P.marche(f or 0); D = P.Dessin(im, 0, 0, haut // 2, haut, vue, P.H[qui][0], miroir); P.habitant(D, P.H[qui], J, yeux); D.fini(); return im
def champs(im):
    a = np.asarray(im).astype(float) / 255; return a[..., :3], a[..., 3]
def image(rgb, a): return Image.fromarray((np.clip(np.dstack([rgb, a]), 0, 1) * 255).astype(np.uint8), "RGBA")
def aretes(rgb, a, seuil=.06):
    """limites entre aplats : la ou la couleur change d'un coup"""
    lis = nd.median_filter(rgb, size=(3, 3, 1)); g = sum(np.hypot(nd.sobel(lis[..., k], 0), nd.sobel(lis[..., k], 1)) for k in range(3)); return (g > seuil * 8) & (a > .5)
def contour(a, r): return np.clip(nd.gaussian_filter((nd.distance_transform_edt(a < .5) < r).astype(float), .8), 0, 1)
def volume(a, e=22):
    """relief doux tire de la silhouette : la lumiere vient d'en haut a gauche"""
    h = nd.gaussian_filter(np.minimum(nd.distance_transform_edt(a > .5), e) / e, 5); gy, gx = np.gradient(h); return np.clip(-(gx * .8 + gy * 1.0) * -16, -1, 1)
def couche(dessous, a_d, dessus, a_h): a = a_h + a_d * (1 - a_h); return (dessus * a_h[..., None] + dessous * (a_d * (1 - a_h))[..., None]) / np.maximum(a, 1e-4)[..., None], a
def vif(rgb, k=1.25): l = rgb.mean(2, keepdims=True); return np.clip(l + (rgb - l) * k, 0, 1)
def peau(rgb, h): yy = np.arange(h)[:, None]; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]; return nd.binary_closing(np.any([np.abs(rgb - np.array(c) * f / 255).sum(2) < .05 for c in P.PEAU for f in (1, .92, .8, .62)], axis=0), iterations=2)
def actuel(im): return im
def papier(im):      # decoupage : feuilles superposees, tranche claire, ombre portee entre les feuilles
    rgb, a = champs(im); h, w = a.shape; ar = aretes(rgb, a); d = nd.gaussian_filter(ar.astype(float), 3); ombre = np.roll(np.roll(d, 5, 0), 5, 1); clair = np.roll(np.roll(d, -2, 0), -2, 1)
    q = vif(rgb); fibre = 1 + .10 * bruit(h, w, 1.1) + .09 * bruit(h, w, 14); c = np.clip(q * 1.10 + .03, 0, 1) * fibre[..., None] * (1 - .75 * np.clip(ombre * 1.6, 0, 1))[..., None] + (clair * .28)[..., None]
    bord = contour(a, 9); return image(*couche(np.ones_like(rgb) * np.array([.97, .93, .84]) * fibre[..., None], bord, c, a))
def encre(im):      # estampe : cerne sombre, hachures dans l'ombre, trois tons
    rgb, a = champs(im); h, w = a.shape; l = rgb.mean(2); hsv = vif(rgb, 1.15); tr = nd.gaussian_filter(nd.binary_dilation(aretes(rgb, a), iterations=2).astype(float), .8); v = volume(a); yy, xx = np.mgrid[0:h, 0:w]
    hach = ((xx + yy + 3 * bruit(h, w, 6)) % 13 < 4.2) & (v < -.10) | ((xx - yy) % 13 < 3.6) & (v < -.45); nuit = np.array([.11, .07, .17]); c = np.clip(.18 + hsv * .98, 0, 1); c = np.where(hach[..., None], nuit, c); c = c * (1 - tr[..., None]) + nuit * tr[..., None]; return image(*couche(np.ones_like(rgb) * nuit, contour(a, 7), c, a))
def fresque(im):      # comme les fresques du temple : aplats profonds, filets d'or, motifs d'arcs
    rgb, a = champs(im); h, w = a.shape; l = rgb.mean(2); pal = np.array([[.16, .09, .27], [.37, .19, .52], [.62, .30, .26], [.84, .60, .30], [.95, .87, .70]]); k = np.clip((l * 1.25 * 4.6).astype(int), 0, 4); c = pal[k]; c = c * .72 + rgb * .28; pp = peau(rgb, h); c = np.where(pp[..., None], rgb * np.array([1.12, .96, .88]), c); k = np.where(pp, 4, k); or_ = np.array([.97, .76, .34])
    tr = nd.gaussian_filter(nd.binary_dilation(aretes(rgb, a, .05), iterations=1).astype(float), .7); yy, xx = np.mgrid[0:h, 0:w]; X = (xx + (yy // 34 % 2) * 17) % 34 - 17; Y = yy % 34 - 17; r = np.hypot(X, Y); motif = (np.abs(r - 9) < 1.5) & (X + Y * .6 < 5) & (k <= 2) & (yy > h * .30) & (nd.distance_transform_edt(~aretes(rgb, a, .05)) > 5); c = np.where(motif[..., None], c * .45 + or_ * .55, c)
    c = c * (1 + .12 * bruit(h, w, 3))[..., None]; c = c * (1 - tr[..., None]) + or_ * tr[..., None]; return image(*couche(np.ones_like(rgb) * or_, contour(a, 5), c, a))
def ombre(im):      # theatre d'ombres : presque noir, lisere de lumiere, motifs perces
    rgb, a = champs(im); h, w = a.shape; d = nd.distance_transform_edt(a > .5); base = np.array([.10, .06, .17]); v = np.linspace(0, 1, h)[:, None]; c = base[None, None] * (1 + .9 * (1 - v))[..., None] + np.zeros_like(rgb); ar = aretes(rgb, a, .05); tr = nd.gaussian_filter(ar.astype(float), 1.0); t = rgb / np.maximum(rgb.max(2, keepdims=True), .2); c = c + t * (tr * .95)[..., None]
    lis = np.exp(-d / 3.2) * np.clip(.35 + .9 * np.clip(volume(a), 0, 1) + .25, 0, 1); c = c + np.array([1., .72, .42]) * lis[..., None] * .95; yy, xx = np.mgrid[0:h, 0:w]; X = (xx + (yy // 40 % 2) * 20) % 40 - 20; Y = yy % 40 - 20; los = (np.abs(X) + np.abs(Y) < 5) & (d > 16) & (yy > h * .52) & (yy < h * .90); c = np.where(los[..., None], np.array([1., .80, .46]), c); return image(c, a)
def facettes(im):      # memes facettes que le decor : la silhouette est taillee en triangles eclaires
    rgb, a = champs(im); h, w = a.shape; from_ = np.argwhere(a > .5); n = 420; pts = from_[rng.choice(len(from_), n, replace=False)].astype(float); ar = np.argwhere(aretes(rgb, a)); pts = np.vstack([pts, ar[rng.choice(len(ar), min(260, len(ar)), replace=False)]])
    from scipy.spatial import Delaunay
    te = Delaunay(pts); yy, xx = np.mgrid[0:h, 0:w]; s = te.find_simplex(np.c_[yy.ravel(), xx.ravel()]).reshape(h, w); m = s.max() + 1; ok = (a > .5) & (s >= 0); cpt = np.bincount(s[ok], minlength=m); col = np.stack([np.bincount(s[ok], rgb[..., k][ok], m) / np.maximum(cpt, 1) for k in range(3)], 1); v = volume(a, 40); vo = np.bincount(s[ok], v[ok], m) / np.maximum(cpt, 1); al = rng.uniform(-.09, .09, m); c = np.where((s >= 0)[..., None], col[np.maximum(s, 0)] * (1.04 + .42 * vo + al)[np.maximum(s, 0)][..., None], rgb)
    chaud = np.array([1.06, 1., .93]); visage = np.zeros((h, w), bool); c = c * chaud; l = rgb.mean(2); fin = (l < .24) & (yy < h * .22); c = np.where(fin[..., None], rgb, c); return image(c, a)
def peint(im):      # peinture : touches larges, lumiere du soir, bords nets
    rgb, a = champs(im); h, w = a.shape; plein = rgb.copy(); i = nd.distance_transform_edt(a < .5, return_distances=False, return_indices=True); plein = rgb[i[0], i[1]]; dx = bruit(h, w, 7) * 11; dy = bruit(h, w, 7) * 11; yy, xx = np.mgrid[0:h, 0:w].astype(float); c = np.stack([nd.map_coordinates(nd.gaussian_filter(plein[..., k], 1.5), [yy + dy, xx + dx], order=1, mode="nearest") for k in range(3)], 2); tete = np.clip((h * .215 - yy) / 14, 0, 1)[..., None]; c = c * (1 - tete) + plein * tete
    poil = nd.gaussian_filter(rng.standard_normal((h, w)), (9, 1.4)); poil /= np.abs(poil).max(); v = volume(a, 34); c = c * (1 + .24 * poil)[..., None]; chaud = np.array([1., .74, .45]); froid = np.array([.30, .20, .48]); c = c * (1 - .42 * np.clip(-v, 0, 1))[..., None] + froid * (.26 * np.clip(-v, 0, 1))[..., None] + chaud * (.34 * np.clip(v, 0, 1))[..., None]; return image(c, a)
STYLES = [("0. Actuel", "aplats sans contour", actuel), ("A. Papier découpé", "feuilles superposées, tranche claire, ombres", papier), ("B. Estampe", "contour à l'encre, hachures", encre), ("C. Fresque vivante", "filets d'or, motifs d'arcs, comme sur les murs du temple", fresque), ("D. Théâtre d'ombres", "presque noir, liseré de lumière, motifs percés", ombre), ("E. Facettes", "taillés comme le décor low poly", facettes), ("F. Peinture", "touches larges, lumière du soir", peint)]
GROUPE = [(1, .55, None, .12, 690, .18, False), (3, -.5, None, .62, 655, .37, False), (4, .2, None, .30, 640, .545, False), (6, .35, "parle", .15, 700, .72, True), (7, -.6, "ecoute", .4, 690, .86, True)]
def personnages(fond):
    f = Image.open(fond).convert("RGB"); petites = []
    for titre, note, st in STYLES:
        im = f.copy().convert("RGBA")
        for q, vue, g, t, haut, x, mi in GROUPE:
            p = figure(q, vue, t, g, 1000, miroir=mi); p = st(p).resize((haut // 2, haut), Image.LANCZOS); X = int(x * im.width - haut / 4); Y = 938 - haut; s = Image.new("RGBA", im.size); ImageDraw.Draw(s).ellipse([X + haut * .10, 938 - 26, X + haut * .42, 938 + 8], fill=(20, 10, 30, 120)); im.alpha_composite(s.filter(ImageFilter.GaussianBlur(7))); im.alpha_composite(p, (X, Y))
        d = ImageDraw.Draw(im); d.rounded_rectangle([24, 22, 46 + max(d.textlength(titre, police(44, True)), d.textlength(note, police(27))) + 22, 124], 14, fill=(18, 11, 30, 255)); d.text((46, 32), titre, font=police(44, True), fill=(255, 246, 226)); d.text((46, 84), note, font=police(27), fill=(206, 184, 244)); im = im.convert("RGB"); im.save(f"{OUT}/Personnages_{titre[0]}.jpg", quality=88); petites.append(im)
    W, H = 1000, 625; pl = Image.new("RGB", (W * 2 + 12, (H + 12) * 3 - 12), (18, 11, 30)); [pl.paste(p.resize((W, H), Image.LANCZOS), (i % 2 * (W + 12), i // 2 * (H + 12))) for i, p in enumerate(petites[1:])]; pl.save(f"{OUT}/Personnages_Comparatif.jpg", quality=88)
# ---------------------------------------------------------------- Bulles
V = (176, 104, 255); ORB = (240, 186, 92); NUIT = (22, 14, 36)
def icone(d, x, y, r, c, e=4):      # main posee
    for k, (a, l) in enumerate(((-150, .78), (-112, .98), (-90, 1.04), (-68, .98), (-28, .80))): u = math.radians(a); d.line([x + math.cos(u) * r * .22, y + r * .25 + math.sin(u) * r * .22, x + math.cos(u) * r * l, y + r * .25 + math.sin(u) * r * l], fill=c, width=int(r * .24)); X, Y = x + math.cos(u) * r * l, y + r * .25 + math.sin(u) * r * l; d.ellipse([X - r * .12, Y - r * .12, X + r * .12, Y + r * .12], fill=c)
    d.ellipse([x - r * .44, y - r * .10, x + r * .44, y + r * .72], fill=c)
def bulles(fond):
    f = Image.open(fond).convert("RGB"); w, h = 1000, 625; f = f.crop((500, 120, 1300, 620)).resize((w, h), Image.LANCZOS); S = 2; T = "Poser la main"; cases = []
    px, py = 560, 300
    def halo(im, tr, e=12): g = Image.new("RGBA", im.size); tr(ImageDraw.Draw(g)); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(e)))
    def b0(im, d): d.rounded_rectangle([px * S - 230, py * S - 210, px * S + 230, py * S - 110], 50, fill=NUIT + (225,), outline=(235, 225, 250, 255), width=4); d.polygon([(px * S - 16, py * S - 112), (px * S + 16, py * S - 112), (px * S, py * S - 84)], fill=(235, 225, 250, 255)); d.text((px * S, py * S - 160), T, font=police(50), fill="white", anchor="mm")
    def b1(im, d):
        x0, y0, x1, y1 = px * S - 300, py * S - 236, px * S + 300, py * S - 96; halo(im, lambda g: g.rectangle([x0, y0, x1, y1], fill=(0, 0, 0, 150)), 16); d.polygon([(x0 + 26, y0), (x1 - 26, y0), (x1, y0 + 26), (x1, y1 - 26), (x1 - 26, y1), (x0 + 26, y1), (x0, y1 - 26), (x0, y0 + 26)], fill=(44, 34, 58, 245), outline=ORB + (255,), width=5); d.line([x0 + 140, y0 + 24, x0 + 140, y1 - 24], fill=ORB + (190,), width=3); icone(d, x0 + 72, (y0 + y1) / 2 - 2, 40, ORB); d.text(((x0 + 140 + x1) / 2, (y0 + y1) / 2), T, font=police(54, True), fill=(255, 246, 226), anchor="mm")
    def b2(im, d): cx, cy = px * S, py * S - 190; halo(im, lambda g: g.ellipse([cx - 100, cy - 100, cx + 100, cy + 100], fill=V + (150,)), 22); d.ellipse([cx - 82, cy - 82, cx + 82, cy + 82], fill=NUIT + (240,), outline=V + (255,), width=7); d.arc([cx - 102, cy - 102, cx + 102, cy + 102], -90, 150, fill=(238, 222, 255, 255), width=8); icone(d, cx, cy - 4, 50, (250, 244, 255)); d.text((cx, cy + 148), "", font=police(40), fill="white", anchor="mm")
    def b3(im, d):
        x, y = px * S, py * S; X, Y = x + 120, y - 250; halo(im, lambda g: g.text((X + 20, Y - 8), T, font=police(62), fill=(0, 0, 0, 255), anchor="ls", stroke_width=10), 9); d.line([x, y - 70, X, Y, X + 430, Y], fill=(222, 196, 255, 255), width=5, joint="curve"); d.ellipse([x - 13, y - 83, x + 13, y - 57], outline=(238, 222, 255, 255), width=5); d.text((X + 20, Y - 12), T, font=police(62), fill="white", anchor="ls")
    def b4(im, d):
        cx, cy = px * S, py * S - 176; halo(im, lambda g: g.rounded_rectangle([cx - 250, cy - 50, cx + 250, cy + 66], 10, fill=(0, 0, 0, 170)), 14); rg = np.random.default_rng(2); haut = [(cx - 252 + k * 21, cy - 62 + rg.uniform(-4, 4)) for k in range(25)]; bas = [(cx + 252 - k * 21, cy + 58 + rg.uniform(-4, 4)) for k in range(25)]; d.polygon(haut + bas, fill=(240, 226, 194, 255)); d.line([cx - 222, cy - 44, cx + 222, cy - 44], fill=(150, 104, 62, 255), width=3); d.line([cx - 222, cy + 40, cx + 222, cy + 40], fill=(150, 104, 62, 255), width=3); d.polygon([(cx - 15, cy + 56), (cx + 15, cy + 56), (cx, cy + 84)], fill=(240, 226, 194, 255)); d.text((cx, cy - 2), T, font=ImageFont.truetype(FS + "Georgia.ttf", 52), fill=(58, 36, 30, 255), anchor="mm")
    def b5(im, d):
        cx, cy, R = px * S, py * S - 10, 250; halo(im, lambda g: g.arc([cx - R, cy - R, cx + R, cy + R], 205, 335, fill=V + (255,), width=26), 14); d.arc([cx - R, cy - R, cx + R, cy + R], 200, 340, fill=(232, 212, 255, 255), width=5); ft = police(56, True); tot = sum(d.textlength(c, ft) for c in T); a = -math.pi / 2 - tot / (R + 46) / 2
        for c in T:
            l = d.textlength(c, ft); a += l / (R + 46) / 2; g = Image.new("RGBA", (120, 120)); ImageDraw.Draw(g).text((60, 60), c, font=ft, fill=(255, 250, 255, 255), anchor="mm", stroke_width=4, stroke_fill=NUIT + (255,)); g = g.rotate(-math.degrees(a) - 90, Image.BICUBIC); im.alpha_composite(g, (int(cx + math.cos(a) * (R + 46)) - 60, int(cy + math.sin(a) * (R + 46)) - 60)); a += l / (R + 46) / 2
    noms = [("0. Actuelle", "pastille sombre", b0), ("1. Cartouche", "pierre, or, icône du geste", b1), ("2. Médaillon", "icône seule ; le texte ne vient qu'en insistant", b2), ("3. Fil", "trait qui part de l'objet, texte sans fond", b3), ("4. Étiquette", "papier, comme dans un carnet de voyage", b4), ("5. Arc", "texte en arc, comme l'écriture des anneaux", b5)]
    for t, n, fn in noms:
        im = f.resize((w * S, h * S), Image.LANCZOS).convert("RGBA"); d = ImageDraw.Draw(im); fn(im, d); d = ImageDraw.Draw(im); l = max(d.textlength(t, police(56, True)), d.textlength(n, police(36))); d.rounded_rectangle([30, 28, 90 + l, 160], 18, fill=(18, 11, 30, 255)); d.text((60, 40), t, font=police(56, True), fill=(255, 246, 226)); d.text((60, 108), n, font=police(36), fill=(206, 184, 244)); cases.append(im.convert("RGB").resize((w, h), Image.LANCZOS))
    pl = Image.new("RGB", (w * 2 + 12, (h + 12) * 3 - 12), (18, 11, 30)); [pl.paste(p, (i % 2 * (w + 12), i // 2 * (h + 12))) for i, p in enumerate(cases)]; pl.save(f"{OUT}/Bulles.jpg", quality=90)
if __name__ == "__main__": personnages(sys.argv[1]); bulles(sys.argv[2])
