# Propositions, tour 2 : des habitants « là sans être là ». Usage : python3 propositions_presence.py [lettres]
#   tour_2/Presence_*.jpg : les memes habitants dans huit styles ; Presence_Comparatif.jpg ; Presence_Distance.jpg : ce que devient H quand on approche
import os, math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from scipy.spatial import Delaunay
import propositions_styles as V
ICI = os.path.dirname(os.path.abspath(__file__)); PROP = os.path.join(ICI, "..", "propositions"); OUT = PROP + "/tour_2"
OR = np.array([.97, .76, .34]); IVOIRE = np.array([.95, .88, .72]); VIOLET = np.array([.62, .38, 1.])
M = 150      # marge autour de la figure, pour ce qui s'en detache
rng = np.random.default_rng(7)
def marge(im): g = Image.new("RGBA", (im.width + 2 * M, im.height + M)); g.paste(im, (M, M)); return g
def rampe(y, a, b): return np.clip((y - a) / (b - a), 0, 1)
def grille(a): h, w = a.shape; yy, xx = np.mgrid[0:h, 0:w]; ys = np.where(a.max(1) > .5)[0]; return yy, xx, (yy - ys[0]) / (ys[-1] - ys[0])      # v : 0 au sommet du crane, 1 aux pieds
def traits(im, r=1): rgb, a = V.champs(im); t = nd.binary_dilation(V.aretes(rgb, a, .05), iterations=r).astype(float); bord = ((a > .5) & (nd.distance_transform_edt(a > .5) < r + 2.5)); return np.clip(nd.gaussian_filter(np.maximum(t, bord), .7) * 1.2, 0, 1)
def lueur(rgb, a, c, e, f): g = nd.gaussian_filter(a, e) * f; return V.couche(np.ones_like(rgb) * c, np.clip(g, 0, 1), rgb, a)
# ---------------------------------------------------------------- styles
def effacee(im, gen=None):      # la fresque s'ecaille : enduit clair au bord des lacunes, filet d'or seul dans les manques
    rgb, a = V.champs(V.fresque(im)); h, w = a.shape; yy, xx, v = grille(a); b = V.bruit(h, w, 24) + .55 * V.bruit(h, w, 8); s = -.60 + 1.05 * rampe(v, .22, 1.02); garde = nd.gaussian_filter((b > s).astype(float), .8); enduit = nd.gaussian_filter((b > s - .10).astype(float), .8)
    c = rgb * garde[..., None] + IVOIRE * .92 * (1 - garde[..., None]); t = traits(im); al = a * np.maximum(enduit, t * .75); c = np.where((enduit < .5)[..., None], OR, c); return V.image(c, al)
def triangles(im, n, nb, ecart=24):
    rgb, a = V.champs(im); dedans = np.argwhere(a > .5); bord = np.argwhere((a > .5) & (nd.distance_transform_edt(a > .5) < 2)); pts = np.zeros((n + nb, 2)); pts[:nb] = bord[rng.choice(len(bord), nb, replace=False)]; k = nb
    for p in dedans[rng.choice(len(dedans), min(len(dedans), 2500), replace=False)]:
        if k >= n + nb: break
        if (((pts[:k] - p) ** 2).sum(1)).min() > ecart ** 2: pts[k] = p; k += 1
    pts = pts[:k]; return [pts[s] for s in Delaunay(pts).simplices if a[tuple(pts[s].mean(0).astype(int))] > .5]
def eclats(im, gen=None, depart=.36):      # fresque taillee en facettes, jointoyee d'or ; le bas et un cote se detachent
    fr = V.fresque(im); rgb, a = V.champs(fr); h, w = a.shape; yy, xx, v = grille(a); vol = V.volume(a, 40); S = 2; g = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(g); cx = np.average(xx, weights=a)
    for t in triangles(im, 75, 85, 36):
        m = t.mean(0); y, x = int(m[0]), int(m[1]); vv = v[y, x]
        if vv < .175: continue
        k = np.clip((vv - .30) * .75 + (x - cx) / w * 1.5 + rng.uniform(-.22, .22) - .62 + depart, 0, 1); e = 1 - .09 - .55 * k ** 1.2; r = rng.uniform(-1, 1) * k * 1.6; dy, dx = -150 * k ** 1.7 + rng.uniform(-22, 22) * k, 190 * k ** 1.5 * rng.uniform(.4, 1.1)
        if k > .93: continue
        q = (t - m) * e; q = np.c_[q[:, 0] * math.cos(r) - q[:, 1] * math.sin(r), q[:, 0] * math.sin(r) + q[:, 1] * math.cos(r)] + m + [dy, dx]; ry, rx = np.clip(t.mean(0) + (t - m) * .3, 0, [h - 1, w - 1]).astype(int).T; zone = rgb[max(0, y - 5):y + 6, max(0, x - 5):x + 6].reshape(-1, 3); c = np.median(zone, 0) * (1.06 + .40 * vol[y, x] + rng.uniform(-.10, .10)); al = int(255 * (1 - .55 * k))
        P = [(float(p[1]) * S, float(p[0]) * S) for p in q]; d.polygon(P, fill=tuple((np.clip(c, 0, 1) * 255).astype(int)) + (al,)); d.line(P + [P[0]], fill=(236, 178, 80, al), width=3, joint="curve")
    g = g.resize((w, h), Image.LANCZOS); tete = a * (v < .185); return Image.alpha_composite(g, V.image(rgb, tete))
def vitrail(im, gen=None):      # panneaux de verre teinte sertis d'or : on voit la ville au travers
    rgb, a = V.champs(im); h, w = a.shape; yy, xx, v = grille(a); S = 2; g = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(g); viv = V.vif(rgb, 1.7)
    for t in triangles(im, 60, 62):
        m = t.mean(0).astype(int); z = viv[m[0] - 7:m[0] + 8, m[1] - 7:m[1] + 8].reshape(-1, 3); c = np.median(z, 0) * 1.25 + rng.uniform(-.05, .09); P = [(float(p[1]) * S, float(p[0]) * S) for p in t]; d.polygon(P, fill=tuple((np.clip(c, 0, 1) * 255).astype(int)) + (int(rng.uniform(105, 165)),)); d.line(P + [P[0]], fill=(247, 194, 87, 215), width=5, joint="curve")
    c, al = V.champs(g.resize((w, h), Image.LANCZOS)); al = al * (a > .5); tr = traits(im); tete = np.clip((.19 - v) / .02, 0, 1); c = np.where((tr > .4)[..., None], OR, c); al = np.maximum(al, tr * .95 * a); cf, af = V.champs(V.fresque(im)); c = c * (1 - tete[..., None]) + cf * tete[..., None]; al = al * (1 - tete) + af * .88 * tete; return V.image(*lueur(c, al, np.array([1., .80, .5]), 14, .30))
def inacheve(im, gen=None):      # dessin a l'or jamais fini : seuls le visage et le buste ont recu la peinture
    rgb, a = V.champs(im); h, w = a.shape; yy, xx, v = grille(a); cf, af = V.champs(V.fresque(im)); b = V.bruit(h, w, 20); coul = nd.gaussian_filter(rgb, (6, 2, 0)) * 1.15 * (1 + .12 * V.bruit(h, w, 2))[..., None]; tete = v < .19; c = np.where(tete[..., None], cf, coul); coulure = .10 * np.abs(nd.gaussian_filter1d(rng.standard_normal(w), 5)) * 9
    p = np.clip(1 - rampe(v + .10 * b - coulure[None, :] * .5, .33, .50), 0, 1); tr = traits(im, 2); c = c * (1 - tr[..., None]) + OR * tr[..., None]; al = a * np.maximum(p * .96, tr * (1 - .55 * rampe(v, .75, 1.))); return V.image(*lueur(c, al, np.array([.25, .12, .05]), 5, .55))
def poussiere(im, gen=None):      # grains de pigment tenus ensemble par l'habitude, le vent en emporte
    rgb, a = V.champs(im); h, w = a.shape; yy, xx, v = grille(a); viv = np.clip(V.vif(rgb, 1.35) * 1.2 + .05, 0, 1); S = 2; g = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(g); pts = np.argwhere(a > .5); pts = pts[rng.choice(len(pts), 15000)]
    for y, x in pts:
        vv = v[y, x]; k = rampe(vv, .25, 1.05)
        if rng.random() < k * .62: continue
        vent = max(0, rng.random() - (1 - .30 * k)) * 3.2; X = x + vent * 190 * rng.random() + rng.normal(0, 1.5); Y = y - vent * 110 * rng.random(); r = rng.uniform(2.2, 5.6) * (1 - .35 * vent); c = viv[y, x] if rng.random() > .07 else OR; d.ellipse([X * S - r, Y * S - r, X * S + r, Y * S + r], fill=tuple((np.clip(c * rng.uniform(.85, 1.12), 0, 1) * 255).astype(int)) + (245,))
    c, al = V.champs(g.resize((w, h), Image.LANCZOS)); tete = np.clip((.20 - v) / .04, 0, 1) * a; return V.image(*V.couche(c, al, np.clip(rgb * 1.08, 0, 1), tete * .93))
def remanence(im, gen):      # plusieurs instants a la fois : les pas d'avant restent, en aplats, derriere le present
    out = Image.new("RGBA", im.size)
    for k, (df, dx, al, c) in enumerate(((-.42, -96, .30, VIOLET * .9), (-.28, -62, .42, np.array([.78, .40, .62])), (-.14, -30, .58, np.array([.96, .62, .34])))):
        g = gen(df); rgb, a = V.champs(g); t = traits(g); cc = np.ones_like(rgb) * c * (1 - .35 * t[..., None]) + IVOIRE * .35 * t[..., None]; out.alpha_composite(Image.fromarray(np.roll(np.asarray(V.image(cc, a * al)), dx, 1), "RGBA"))
    rgb, a = V.champs(V.facettes(im)); h, w = a.shape; _, _, v = grille(a); net = np.clip((.19 - v) / .02, 0, 1)[..., None]; rgb = rgb * (1 - net) + V.champs(im)[0] * net; out.alpha_composite(V.image(rgb * 1.05, a * (1 - .45 * rampe(v, .55, 1.)))); return out
CIEL = None
def fenetre(im, gen=None):      # la silhouette ouvre sur un autre temps : ciel du temple des airs a l'interieur
    global CIEL
    rgb, a = V.champs(im); h, w = a.shape; yy, xx, v = grille(a)
    if CIEL is None: CIEL = np.asarray(Image.open(PROP + "/fonds/temple_air.jpg").convert("RGB").crop((420, 0, 1100, 560)).resize((w, h), Image.LANCZOS)).astype(float) / 255
    c = V.vif(CIEL, 1.15) * (.72 + .38 * v)[..., None]; c = c * .80 + rgb.mean(2, keepdims=True) * np.array([.75, .55, 1.]) * .24; et = nd.gaussian_filter((rng.random((h, w)) > .9988).astype(float), 1.1) * 7; c = c + (et * (1 - v))[..., None]; tete = np.clip((.19 - v) / .05, 0, 1)[..., None]; c = c * (1 - .62 * tete) + rgb * .62 * tete; tr = traits(im); ombre = np.clip(np.roll(nd.gaussian_filter(1 - a, 9), (7, 7), (0, 1)), 0, 1); c = c * (1 - .55 * ombre)[..., None]; c = c * (1 - .9 * tr[..., None]) + np.array([1., .84, .50]) * .9 * tr[..., None]; return V.image(*lueur(np.clip(c, 0, 1), a, np.array([1., .72, .42]), 10, .5))
def tissage(im, gen=None):      # une tapisserie dont la trame se defait : fils verticaux, longueurs inegales
    rgb, a = V.champs(im); h, w = a.shape; yy, xx, v = grille(a); pas = 7; rg = np.random.default_rng(3); nbf = w // pas + 1; fin = np.clip(rg.normal(.93, .11, nbf), .55, 1.12); teinte = rg.uniform(.80, 1.16, nbf); dore = rg.random(nbf) < .12; ph = rg.uniform(0, 6.3, nbf); amp = rampe(v, .40, 1.1) ** 1.6 * 9; idx = np.clip(xx // pas, 0, nbf - 1); dx = np.sin(yy / 46 + ph[idx]) * amp; X = xx + dx; n = np.clip((X // pas).astype(int), 0, nbf - 1); u = X % pas - pas / 2 + .5; larg = 3.3 - 1.9 * rampe(v, .30, .95)
    src = np.clip(n * pas + pas // 2, 0, w - 1); viv = V.vif(rgb, 1.25) * 1.1; c = viv[yy, src]; av = a[yy, src]; c = np.where(dore[n][..., None], c * .25 + OR * .75, c * teinte[n][..., None]) * (1 - .05 * (u / 1.7) ** 2)[..., None]; trame = (yy % 9 < 3) * (1 - rampe(v, .25, .62)); c = c * (1 - .20 * trame)[..., None]; fil = np.clip(larg - np.abs(u) + .5, 0, 1) * (v < fin[n]); al = av * np.maximum(fil, (1 - rampe(v, .20, .45)) * .8); tete = np.clip((.19 - v) / .03, 0, 1); c = c * (1 - tete[..., None]) + rgb * (1 - .10 * (yy % 9 < 3))[..., None] * tete[..., None]; al = al * (1 - tete) + a * tete; return V.image(c, al)
STYLES = [("G", "Fresque effacée", "le C, mais la peinture s'écaille ; l'or reste", effacee), ("H", "Fresque en éclats", "C + E : facettes peintes, jointées d'or, qui se détachent", eclats), ("I", "Vitrail", "verre teinté serti d'or, on voit au travers", vitrail), ("J", "Inachevé", "dessin à l'or, seul le haut a été peint", inacheve),
          ("K", "Pigments", "grains de couleur, le vent en emporte", poussiere), ("L", "Rémanence", "le E, suivi de ses instants passés", remanence), ("M", "Fenêtre", "la silhouette ouvre sur le ciel d'un autre temps", fenetre), ("N", "Tissage", "tapisserie qui se défait, fil à fil", tissage)]
def poser(im, st, q, vue, g, t, haut, x, mi, sol=938, **k):
    gen = lambda df=0: marge(V.figure(q, vue, (t + df) % 1, g, 1000, miroir=mi)); p = st(gen(), gen, **k); e = haut / 1000; p = p.resize((int(p.width * e), int(p.height * e)), Image.LANCZOS); cx = x * im.width; o = Image.new("RGBA", im.size); ImageDraw.Draw(o).ellipse([cx - haut * .15, sol - 22, cx + haut * .15, sol + 6], fill=(20, 10, 30, 70)); im.alpha_composite(o.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(p, (int(cx - p.width / 2), int(sol - p.height)))
def etiquette(im, t, n): d = ImageDraw.Draw(im); d.rounded_rectangle([24, 22, 68 + max(d.textlength(t, V.police(44, True)), d.textlength(n, V.police(27))), 124], 14, fill=(18, 11, 30, 255)); d.text((46, 32), t, font=V.police(44, True), fill=(255, 246, 226)); d.text((46, 84), n, font=V.police(27), fill=(206, 184, 244))
def planche(ims, nom, col=2, W=1000, H=625): r = -(-len(ims) // col); pl = Image.new("RGB", (W * col + 12 * (col - 1), (H + 12) * r - 12), (18, 11, 30)); [pl.paste(p.resize((W, H), Image.LANCZOS), (i % col * (W + 12), i // col * (H + 12))) for i, p in enumerate(ims)]; pl.save(f"{OUT}/{nom}.jpg", quality=89)
def style(k):
    l, t, n, st = STYLES[k]; im = Image.open(PROP + "/fonds/place.jpg").convert("RGBA"); [poser(im, st, q, vue, g, tt, haut, x, mi) for q, vue, g, tt, haut, x, mi in V.GROUPE]; etiquette(im, f"{l}. {t}", n); im.convert("RGB").save(f"{OUT}/Presence_{l}.jpg", quality=88)
def distance():
    im = Image.open(PROP + "/fonds/place.jpg").convert("RGBA")
    for x, dep, haut, mot in ((.17, .10, 520, "De loin : entier"), (.46, .45, 700, "À portée de voix : il s'effrite"), (.80, .98, 860, "À portée de main : il s'en va")):
        poser(im, eclats, 4, .2, None, .30, haut, x, False, 900 if haut < 600 else 940, depart=dep); d = ImageDraw.Draw(im); l = d.textlength(mot, V.police(30, True)); d.rounded_rectangle([x * 1600 - l / 2 - 16, 948, x * 1600 + l / 2 + 16, 994], 10, fill=(18, 11, 30, 255)); d.text((x * 1600, 971), mot, font=V.police(30, True), fill=(255, 246, 226), anchor="mm")
    etiquette(im, "H, selon la distance", "même principe possible pour G, I, K et N"); im.convert("RGB").save(f"{OUT}/Presence_Distance.jpg", quality=88)
def tache(k): return distance() if k == len(STYLES) else style(k)
if __name__ == "__main__":
    from multiprocessing import Pool
    faire = [next(i for i, s in enumerate(STYLES + [("D",)]) if s[0] == l) for l in sys.argv[1:]] or list(range(len(STYLES) + 1))
    with Pool(3) as p: p.map(tache, faire, 1)
    planche([Image.open(f"{OUT}/Presence_{s[0]}.jpg") for s in STYLES], "Presence_Comparatif")
