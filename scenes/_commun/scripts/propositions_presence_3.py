# Propositions, tour 3 : suite des habitants « là sans être là », dans la lignee de J et N (gardes). Usage : python3 propositions_presence_3.py [lettres]
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
import propositions_styles as V, propositions_presence as Q
OUT = Q.PROP + "/tour_3"; OR = Q.OR; rampe = Q.rampe; rng = np.random.default_rng(11)
def base(im): rgb, a = V.champs(im); h, w = a.shape; yy, xx, v = Q.grille(a); return rgb, a, h, w, yy, xx, v
def plein(rgb, a): i = nd.distance_transform_edt(a < .5, return_distances=False, return_indices=True); return rgb[i[0], i[1]]
def melange(c, al, cc, aa, k): return c * (1 - k[..., None]) + cc * k[..., None], al * (1 - k) + aa * k
def peint_tisse(im, gen=None):      # J en haut, N en bas : la peinture s'arrete, la trame continue
    rgb, a, h, w, yy, xx, v = base(im); cj, aj = V.champs(Q.inacheve(im)); cn, an = V.champs(Q.tissage(im)); b = V.bruit(h, w, 16); k = np.clip((v + .05 * b - .36) / .09, 0, 1); dore = ((xx // 7) % 3 == 0)[..., None]; cn = np.where(dore, cn * .25 + OR * .75, cn * 1.08); c, al = melange(cj, aj, cn, an, k); tete = np.clip((.19 - v) / .01, 0, 1) * a; bord = np.clip(1 - np.abs(nd.distance_transform_edt(a > .5) - 2) / 2.5, 0, 1); ct = rgb * 1.04 * (1 - bord[..., None]) + OR * bord[..., None]; return V.image(*melange(c, al, ct, a, tete))      # visage sans cernes d'or
def broderie(im, gen=None):      # points de fil serres sur le buste, puis rien que le contour pique d'or
    rgb, a, h, w, yy, xx, v = base(im); S = 2; src = V.vif(plein(rgb, a), 1.25); g = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(g)
    for y in range(0, h, 7):
        for x in range((y // 7 % 2) * 4, w, 8):
            if a[y, x] < .5: continue
            vv = v[y, x]
            if rng.random() < rampe(vv, .36, .74) ** .8 or vv < .175: continue
            c = src[y, x]; t = .5 + 2.4 * ((c[0] * 3 + c[1] * 5 + c[2] * 7) % 1); l = 8.5; X, Y = x + rng.normal(0, .8), y + rng.normal(0, .8); u, n = math.cos(t) * l, math.sin(t) * l; f = rng.uniform(.80, 1.20)
            for e, ff, o in ((8, f * .62, 1.2), (5, f, 0)): d.line([(X - u) * S, (Y - n + o) * S, (X + u) * S, (Y + n + o) * S], fill=tuple((np.clip(c * ff, 0, 1) * 255).astype(int)) + (255,), width=e)
    c, al = V.champs(g.resize((w, h), Image.LANCZOS)); ar = Q.traits(im, 1); pique = ((xx + yy) % 20 < 13) | ((xx - yy) % 20 < 6); tr = ar * np.where(v < .19, 1, pique); al = al * (nd.gaussian_filter(a, 1) > .3); c, al = V.couche(c, al, np.ones_like(rgb) * OR, tr * (1 - .25 * rampe(v, .8, 1.))); tete = np.clip((.19 - v) / .01, 0, 1) * a; toile = 1 - .13 * ((xx % 5 < 2) ^ (yy % 5 < 2)); ct = rgb * toile[..., None] * (1 - ar[..., None]) + OR * ar[..., None]; return V.image(*melange(c, al, ct, a, tete))
def aquarelle(im, gen=None):      # lavis : le pigment s'amasse au bord, le bas est dilue
    rgb, a, h, w, yy, xx, v = base(im); dx, dy = V.bruit(h, w, 12) * 9, V.bruit(h, w, 12) * 9; p = V.vif(plein(rgb, a), 1.45); co = [yy + dy, xx + dx]; c = np.stack([nd.map_coordinates(nd.gaussian_filter(p[..., k], 2.2), co, order=1, mode="nearest") for k in range(3)], 2); m = np.clip(nd.map_coordinates(nd.gaussian_filter(a, 1.5), co, order=1) * 1.6 - .3, 0, 1)
    d = nd.distance_transform_edt(m > .5); bord = np.exp(-d / 4.5); ta = V.bruit(h, w, 26) + .5 * V.bruit(h, w, 7); au = nd.gaussian_filter(np.abs(nd.sobel(np.round(ta * 3) / 3, 0)) + np.abs(nd.sobel(np.round(ta * 3) / 3, 1)), 1) * .16; grain = V.bruit(h, w, 1.2); f = rampe(v, .38, 1.02); dens = .90 - .16 * ta + .07 * grain - f * (.72 + .5 * ta); c = c * (1.16 - .48 * bord - .30 * au + .10 * ta)[..., None]; c = c + np.array([.10, .09, .07]) * (1 - f)[..., None] * .6; al = m * np.clip(dens + bord * .30 * (1 - .55 * f), 0, .97)
    goutte = np.zeros((h, w))
    for x0 in np.where(a[int(h * .72)] > .5)[0][::23]: L = rng.uniform(.10, .27) * h; y0 = int(h * .70); q = np.clip(1 - np.abs(xx - x0 - 2 * np.sin(yy / 30)) / 2.6, 0, 1) * ((yy > y0) & (yy < y0 + L)); goutte = np.maximum(goutte, q * .6)
    al = np.maximum(al, goutte); tr = Q.traits(im, 1) * (.8 - .8 * rampe(v + .12 * ta, .30, .62)) * (v > .185); c = c * (1 - tr[..., None]) + np.array([.16, .09, .24]) * tr[..., None]; tete = np.clip((.19 - v) / .02, 0, 1) * np.clip(rampe(a, .2, .9), 0, 1); c = c * (1 - tete[..., None]) + rgb * (1.10 - .25 * bord + .12 * ta)[..., None] * tete[..., None]; return V.image(np.clip(c, 0, 1), np.maximum(np.maximum(al, tr * a * .9), tete * .96))
def pastel(im, gen=None):      # craie : des hachures de couleur, de plus en plus rares, sans contour
    rgb, a, h, w, yy, xx, v = base(im); n = rng.standard_normal((h, w)); th = math.radians(28); r = nd.rotate(nd.gaussian_filter(rng.standard_normal((h * 2, h * 2)), (15, 1.5)), 28, reshape=False, order=1)[h // 2:h // 2 + h, h // 2:h // 2 + w]; r /= r.std(); grain = nd.gaussian_filter(n, .9); grain /= grain.std(); p = V.vif(plein(rgb, a), 1.5); deb = nd.gaussian_filter(a, 5); s = -1.45 + 2.9 * rampe(v, .22, 1.06) ** 1.1 + 1.5 * (1 - np.clip(deb * 1.15, 0, 1)); k = np.clip((r - s) * 2.2, 0, 1) * np.clip(1.15 + .42 * grain, 0, 1) * (deb > .12); c = p * (1.10 + .17 * r + .05 * grain)[..., None] + .05; vol = V.volume(a, 34); c = c * (1 + .20 * vol)[..., None]; tete = np.clip((.19 - v) / .04, 0, 1); al = k * (1 - tete) + a * tete * np.clip(1.02 + .16 * grain, 0, 1); ct = rgb * 1.1 * (1 + .09 * r + .05 * grain)[..., None]; c = c * (1 - tete[..., None]) + ct * tete[..., None]; return V.image(c, al)
def voile(im, gen=None):      # etoffe legere sans personne dedans : plis, transparence, ourlet qui flotte
    rgb, a, h, w, yy, xx, v = base(im); f = rampe(v, .22, 1.02); dx = np.sin(yy / 62 + xx / 90) * 20 * f ** 1.5; p = V.vif(nd.gaussian_filter(plein(rgb, a), (3, 1.2, 0)), 1.35); c = np.stack([nd.map_coordinates(p[..., k], [yy, xx + dx], order=1, mode="nearest") for k in range(3)], 2); m = nd.map_coordinates(nd.gaussian_filter(a, 1), [yy, xx + dx], order=1)
    pli = .5 + .5 * np.sin((xx + dx) / 7.5 + 2.2 * np.sin(yy / 130) + 3 * V.bruit(h, w, 40)); pli2 = .5 + .5 * np.sin((xx + dx) / 17 + yy / 210); q = .6 * pli + .4 * pli2; c = c * (.72 + .62 * q)[..., None] + .05; bord = np.exp(-nd.distance_transform_edt(m > .5) / 3.5); al = m * np.clip((.97 - .62 * f) * (.58 + .55 * q) + .38 * bord * (1 - .5 * f), 0, .97); ourlet = .93 + .05 * np.sin(xx / 21) + .02 * np.sin(xx / 8); al *= np.clip((ourlet - v) / .05, 0, 1); tete = np.clip((.19 - v) / .035, 0, 1); return V.image(*melange(c, al, rgb, a * .97, tete))
def reflet(im, gen=None):      # comme vu dans une eau qui bouge : net au visage, brise en lames vers le bas
    rgb, a, h, w, yy, xx, v = base(im); f = rampe(v, .24, 1.); ph = yy / (7.5 - 2.5 * f); tr = np.floor(ph); u = ph - tr; rg = np.random.default_rng(5); dec = rg.normal(0, 1, int(tr.max()) + 2)[tr.astype(int)]; dx = (np.sin(tr * .83) * 9 + dec * 13) * f ** 1.4; p = V.vif(plein(rgb, a), 1.3); co = [yy, xx + dx]; c = np.stack([nd.map_coordinates(p[..., k], co, order=1, mode="nearest") for k in range(3)], 2); larg = nd.map_coordinates(nd.gaussian_filter(a, (1, 1 + 0)), co, order=1); ep = .5 - .34 * f; lame = np.clip((ep + .02 - np.abs(u - .5) + .16 * (larg - .5)) * 9, 0, 1); lame = np.where(f < .04, 1, lame); c = c * (1.02 + .28 * f * (1 - 2 * np.abs(u - .5)))[..., None]; c = c + np.array([.30, .24, .36]) * (f * np.clip(1 - np.abs(u - .28) * 9, 0, 1) * .6)[..., None]; return V.image(c, np.clip(larg, 0, 1) * lame * (1 - .30 * f))
def lames(im, gen=None):      # decoupe en lattes peintes, a des profondeurs differentes : entier de face, il s'ouvre quand on tourne autour
    fa = V.facettes(im); rgb, a = V.champs(fa); h, w = a.shape; yy, xx, v = Q.grille(a); p0, _ = V.champs(im); rgb = np.where((v < .19)[..., None], p0, rgb); pas = 25; out = Image.new("RGBA", (w, h)); rg = np.random.default_rng(9); n = w // pas
    for k in sorted(range(n), key=lambda q: abs(q - n / 2), reverse=True):
        x0 = k * pas; t = (k - n / 2); tr = np.zeros((h, w, 4), np.uint8); z = rg.uniform(-1, 1); coupe = rg.normal(.94, .09); dy = int(z * 7); e = pas - 2; b = a[:, x0:x0 + e] * (v[:, x0:x0 + e] < coupe) * (v[:, x0:x0 + e] > .195)
        if b.max() < .3: continue
        vv = v[:, x0:x0 + e]; c = rgb[:, x0:x0 + e] * (1.04 + .10 * z); haut = vv < .20; o = Image.fromarray((np.clip(np.dstack([c, b]), 0, 1) * 255).astype(np.uint8), "RGBA"); som = Image.fromarray((np.clip(np.dstack([c * .45, b]), 0, 1) * 255).astype(np.uint8), "RGBA"); X = int(x0 + t * 3.4); Y = dy; couche_ = Image.new("RGBA", (w, h)); [couche_.paste(som, (X + 4, Y), som) for _ in (0,)]; couche_.paste(o, (X, Y), o); out.alpha_composite(couche_)
    return Image.alpha_composite(out, V.image(rgb, a * (v < .205)))      # le visage reste d'un seul tenant
def facettes_vides(im, gen=None):      # le E sans contour : des facettes manquent, de plus en plus nombreuses
    rgb, a, h, w, yy, xx, v = base(im); S = 2; g = Image.new("RGBA", (w * S, h * S)); d = ImageDraw.Draw(g); vol = V.volume(a, 40); b = V.bruit(h, w, 34); viv = V.vif(rgb, 1.2)
    for t in Q.triangles(im, 150, 110, 24):
        m = t.mean(0).astype(int); vv = v[m[0], m[1]]; k = rampe(vv + .16 * b[m[0], m[1]] + rng.uniform(-.16, .16), .30, 1.02)
        if k > .62: continue
        z = viv[m[0] - 4:m[0] + 5, m[1] - 4:m[1] + 5].reshape(-1, 3); c = np.median(z, 0) * (1.05 + .48 * vol[m[0], m[1]] + rng.uniform(-.13, .13)); al = 255 if k < .20 else int(255 * (1 - (k - .20) * 1.7)); P = [((p[1] + np.sign(p[1] - m[1]) * .4) * S, (p[0] + np.sign(p[0] - m[0]) * .4) * S) for p in t]; d.polygon(P, fill=tuple((np.clip(c, 0, 1) * 255).astype(int)) + (al,))
    c, al = V.champs(g.resize((w, h), Image.LANCZOS)); tete = np.clip((.19 - v) / .02, 0, 1); return V.image(*melange(c, al, rgb, a, tete))
STYLES = [("J", "Inachevé", "gardé du tour 2", Q.inacheve), ("N", "Tissage", "gardé du tour 2", Q.tissage), ("O", "Peint, puis tissé", "J + N : la peinture s'arrête, les fils continuent", peint_tisse), ("P", "Broderie", "buste brodé serré, puis seul le contour piqué d'or", broderie), ("Q", "Aquarelle", "lavis qui se dilue vers le bas", aquarelle), ("R", "Pastel", "hachures de craie, de plus en plus rares", pastel),
          ("S", "Voile", "une étoffe légère, presque personne dedans", voile), ("T", "Reflet", "comme vu dans une eau qui bouge", reflet), ("U", "Lattes", "découpé en lattes ; il s'ouvre quand on tourne autour", lames), ("V", "Facettes manquantes", "le E sans contour, qui se vide", facettes_vides)]
def style(k):
    l, t, n, st = STYLES[k]; im = Image.open(Q.PROP + "/fonds/place.jpg").convert("RGBA"); [Q.poser(im, st, q, vue, g, tt, haut, x, mi) for q, vue, g, tt, haut, x, mi in V.GROUPE]; Q.etiquette(im, f"{l}. {t}", n); im.convert("RGB").save(f"{OUT}/Presence_{l}.jpg", quality=89)
if __name__ == "__main__":
    from multiprocessing import Pool
    faire = [i for i, s in enumerate(STYLES) if not sys.argv[1:] or s[0] in sys.argv[1:]]
    with Pool(3) as p: p.map(style, faire, 1)
    Q.OUT = OUT; Q.planche([Image.open(f"{OUT}/Presence_{s[0]}.jpg") for s in STYLES], "Presence_Comparatif")
