# Les memes astres que dans les ciels, repeints en tres fin pour les longues-vues, avec des details que l'oeil nu ne voit pas. Usage : python3 ciels_details.py [lune|surface|planete|globe]
#   Interface_Lune     : lune de la scene 2, 14 degres de large, premier chantier sur son sol
#   Interface_Fissure  : planete de la scene 3, 40 degres de large, villes eteintes et fond de la fissure
#   S3_Planete         : peau de la planete de la scene 3, en volume dans Unity (remplace Interface_Fissure)
#   Maquette_Lune      : la lune en carte du monde (360 x 180), pour la petite lune de la maquette
# Meme direction, memes formules que ciels.py : l'image se pose exactement sur l'astre du ciel. Le reste est transparent.
import os, sys; os.environ["CIEL_L"] = "64"
import numpy as np, ciels as c
from PIL import Image
from ciels import C, ss, mix, fbm, nrm, frame, zig, poly
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures")

def carre(d, degres, n):
    """directions d'une image carree, tangente au ciel, centree sur d ; ligne 0 en haut"""
    ex, ey = frame(d); t = np.tan(np.radians(degres / 2)); k = ((np.arange(n) + .5) / n * 2 - 1) * t; x, y = np.meshgrid(k, -k); D = d + x[..., None] * ex + y[..., None] * ey; c.D = (D / np.linalg.norm(D, axis=-1, keepdims=True)).astype(np.float32); return c.D, ex, ey
def sauve(rgb, a, nom):
    A = (np.clip(np.concatenate([rgb, np.broadcast_to(a[..., None], rgb.shape[:2] + (1,))], -1), 0, 1) * 255).astype(np.uint8); Image.fromarray(A).save(os.path.join(OUT, nom + ".png"), optimize=True); print(nom, A.shape)
def rect(X, Y, x0, x1, y0, y1, f): return ss(-f, f, X - x0) * ss(f, -f, X - x1) * ss(-f, f, Y - y0) * ss(f, -f, Y - y1)
def crateres(X, Y, n, graine, petit, grand):
    """creux et rebords eclaires, aplatis vers le bord du disque"""
    g = np.random.default_rng(graine); o = np.zeros(X.shape, np.float32)
    for _ in range(n):
        a, u = g.uniform(0, 6.28), g.uniform(0, .93) ** .5; x, y = u * np.cos(a), u * np.sin(a); r = petit * (grand / petit) ** (g.random() ** 2.5); e = max(.30, np.sqrt(1 - u * u)); dx, dy = X - x, Y - y; p = (dx * np.cos(a) + dy * np.sin(a)) / (r * e); q = (-dx * np.sin(a) + dy * np.cos(a)) / r; d = np.hypot(p, q); K = d < 1.4; l = (dx * .55 - dy * .6) / r
        o[K] += (-.20 * ss(1, .8, d) + .26 * ss(.34, .0, np.abs(d - 1)) * np.clip(l, -.5, 1) - .16 * ss(1, .6, d) * np.clip(-l, 0, 1))[K]
    return o

def lune():
    d = nrm(.34, .84, .52); D, ex, ey = carre(d, 14, 1024); q = np.arccos(np.clip(D @ d, -1, 1)) / .105; X, Y = (D @ ex) / .105, (D @ ey) / .105; f = .0035
    g = fbm(D * 26, 60, 4); m = .93 - .16 * np.round(ss(.42, .62, g) * 3) / 3; m = m - .07 * np.round(fbm(D * 110, 64, 4) * 5) / 5 + .03 + .75 * crateres(X, Y, 130, 12, .012, .105); im = np.stack([m, m * .96, m * .93], -1)
    # Le chantier : une piste, des toits, un grand anneau encore ouvert entre ses grues.
    cx, cy, R = -.10, .04, .235; r = np.hypot(X - cx, Y - cy); a = np.degrees(np.arctan2(Y - cy, X - cx)) % 360; sol = -.20; om = C(.33, .27, .36)
    im = mix(im, C(.60, .55, .58), ss(1.03, .97, np.hypot((X - cx) / .50, (Y - sol) / .085))); im = mix(im, om, .55 * ss(1.02, .92, np.hypot((X - cx - .13) / .30, (Y - sol + .018) / .030)))
    la = np.clip(ss(150, 147, a) + ss(195, 198, a), 0, 1); im = mix(im, C(.55, .44, .42), la * ss(.030, .026, np.abs(r - R))); im = mix(im, C(.88, .66, .36), la * ss(.018, .014, np.abs(r - R - .006))); im = mix(im, C(.66, .36, 1.), la * ss(.0065, .004, np.abs(r - R + .026)))
    for x, h in ((-.43, .36), (-.27, .52), (.12, .47), (.25, .30)):
        im = mix(im, om, rect(X, Y, x - .006, x + .006, sol, sol + h, f)); im = mix(im, om, rect(X, Y, x - .05, x + .11, sol + h - .012, sol + h, f)); im = mix(im, om, rect(X, Y, x + .095, x + .099, sol + h - .11, sol + h, f)); im = mix(im, C(1, .78, .42), ss(.013, .007, np.hypot(X - x, Y - sol - h - .010)))
    for i in range(17): x = -.52 + i * .05; h = .030 + (i * 7 % 5) * .011; im = mix(im, C(.45, .39, .46), rect(X, Y, x, x + .038, sol - .012, sol + h, f)); im = mix(im, C(1, .84, .50), rect(X, Y, x + .014, x + .023, sol + h * .35, sol + h * .35 + .011, f))
    sauve(im, ss(1.0, .985, q) * .96, "Interface_Lune")

def surface():
    """Peau de la planete en volume : sans ombre ni fissure, vue de face (X, Y du disque), debordant un peu du bord"""
    x = ((np.arange(2048) + .5) / 2048 * 2 - 1).astype(np.float32); X, Y = np.meshgrid(x, -x); k = np.maximum(1, np.hypot(X, Y) / .999); X, Y = X / k, Y / k; r = np.hypot(X, Y); nz = np.sqrt(np.clip(1 - r * r, 0, 1)); P3 = np.stack([X, Y, nz], -1); land = fbm(P3 * 2.2 + 4, 90, 9); cl = fbm(P3 * np.array([2.2, 5, 2.2], np.float32) + 9, 95, 8); fin = fbm(P3 * 30, 97, 4)
    terre = ss(.525, .535, land); pc = mix(np.broadcast_to(C(.16, .30, .47), P3.shape) * (.92 + .16 * fin[..., None]), C(.52, .46, .36), terre); pc = pc * (1 - .22 * np.round(ss(.45, .62, fin) * 3)[..., None] / 3 * terre[..., None])
    # Villes eteintes : rues en anneaux et pates de maisons, la ou il y a de la terre. Pas une lumiere.
    g = np.random.default_rng(21); K = np.argwhere((terre > .95) & (r < .86)); n = 0; faites = []
    for _ in range(4000):
        y, x = K[g.integers(len(K))]; cx, cy = X[y, x], Y[y, x]
        if n >= 26 or any(np.hypot(cx - a, cy - b) < .11 for a, b in faites): continue
        faites.append((cx, cy)); n += 1; s = g.uniform(.030, .055); j = int(s * 2048 / 2.4); ys, xs = slice(max(0, y - j), y + j), slice(max(0, x - j), x + j); x_, y_ = X[ys, xs] - cx, Y[ys, xs] - cy; d = np.hypot(x_, y_); a = np.arctan2(y_, x_); t = pc[ys, xs] * 1.; zone = ss(s, s * .8, d + .010 * (fin[ys, xs] - .5)) * terre[ys, xs]
        rue = np.maximum(ss(.0016, .0006, np.abs((d % (s / 4.2)) - s / 8.4)), ss(.0014, .0005, np.abs(np.sin(a * 4)) * d / 4)); bloc_ = np.random.default_rng(n).random((64, 64))[(y_ * 260).astype(int) % 64, (x_ * 260).astype(int) % 64]; t = mix(t, C(.30, .29, .34) * (.75 + .6 * bloc_[..., None]), zone * .85); pc[ys, xs] = mix(t, C(.13, .12, .17), zone * rue)
    pc = mix(pc, C(.86, .88, .92), np.round(ss(.52, .70, cl) * 6) / 6 * .9)
    Image.fromarray((np.clip(pc, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "S3_Planete.png"), optimize=True); print("S3_Planete")

def planete():
    D, ex, ey = carre(c.PD, 40, 2048); X, Y, r = c.disc(c.PD, c.PR); nz = np.sqrt(np.clip(1 - r * r, 0, 1)); P3 = np.stack([X, Y, nz], -1); land = fbm(P3 * 2.2 + 4, 90, 9); cl = fbm(P3 * np.array([2.2, 5, 2.2], np.float32) + 9, 95, 8); fin = fbm(P3 * 30, 97, 4)
    terre = ss(.525, .535, land); pc = mix(np.broadcast_to(C(.16, .30, .47), P3.shape) * (.92 + .16 * fin[..., None]), C(.52, .46, .36), terre); pc = pc * (1 - .22 * np.round(ss(.45, .62, fin) * 3)[..., None] / 3 * terre[..., None])
    # Villes eteintes : rues en anneaux et pates de maisons, la ou il y a de la terre. Pas une lumiere.
    g = np.random.default_rng(21); K = np.argwhere((terre > .95) & (r < .86)); n = 0; faites = []
    for _ in range(4000):
        y, x = K[g.integers(len(K))]; cx, cy = X[y, x], Y[y, x]
        if n >= 26 or any(np.hypot(cx - a, cy - b) < .11 for a, b in faites): continue
        faites.append((cx, cy)); n += 1; s = g.uniform(.030, .055); j = int(s * 2048 / 2.4); ys, xs = slice(max(0, y - j), y + j), slice(max(0, x - j), x + j); x_, y_ = X[ys, xs] - cx, Y[ys, xs] - cy; d = np.hypot(x_, y_); a = np.arctan2(y_, x_); t = pc[ys, xs] * 1.; zone = ss(s, s * .8, d + .010 * (fin[ys, xs] - .5)) * terre[ys, xs]
        rue = np.maximum(ss(.0016, .0006, np.abs((d % (s / 4.2)) - s / 8.4)), ss(.0014, .0005, np.abs(np.sin(a * 4)) * d / 4)); bloc_ = np.random.default_rng(n).random((64, 64))[(y_ * 260).astype(int) % 64, (x_ * 260).astype(int) % 64]; t = mix(t, C(.30, .29, .34) * (.75 + .6 * bloc_[..., None]), zone * .85); pc[ys, xs] = mix(t, C(.13, .12, .17), zone * rue)
    pc = mix(pc, C(.86, .88, .92), np.round(ss(.52, .70, cl) * 6) / 6 * .9); li = np.clip(X * -.62 + Y * .30 + nz * .72, 0, 1); pc = pc * (.05 + 1.0 * np.round(li * 9) / 9)[..., None]
    dc = np.full(X.shape, 99., np.float32); K = r < 1.3; ix, iy = c.IMPACT; x_, y_ = X[K] + .012 * (fin[K] - .5), Y[K] + .012 * (cl[K] - .5)
    for a, n_, amp, w0, w1, sd in (((.34, 1.03), 9, .10, .075, .085, 3), ((-.05, -1.02), 7, .10, .060, .016, 5), ((-.62, .30), 5, .16, .034, .003, 7), ((.80, -.42), 6, .13, .038, .003, 8), ((-.55, -.55), 5, .14, .026, .003, 11), ((.72, .38), 5, .14, .024, .003, 13)): dc[K] = np.minimum(dc[K], poly(x_, y_, zig((ix, iy), a, n_, amp, sd), w0, w1))
    di = np.hypot(X - ix, Y - iy); pc = mix(pc, C(.36, .16, .74), .75 * np.exp(-dc * .35)); pc = mix(pc, C(.07, .05, .12), ss(1.22, 1.10, dc) * ss(1.0, 1.06, dc)); coeur = mix(np.broadcast_to(C(.56, .36, .92), P3.shape), C(.95, .88, 1.), ss(.85, .25, dc + .5 * (fin - .5))); pc = mix(pc, coeur, ss(1.05, .98, dc))
    pc = mix(pc, C(.10, .06, .16), .55 * ss(.30, .16, di) * ss(.75, 1.2, dc)); pc = mix(pc, C(.97, .92, 1.), ss(.13, .10, di + .035 * (fbm(D * 60, 98, 5) - .5))); pc = pc + (.45 * np.exp(-(di / .20) ** 2) + .2 * np.exp(-(di / .42) ** 2))[..., None] * C(.62, .40, 1.)
    al = ss(1.0, .995, r); g = np.random.default_rng(33)
    for _ in range(90):      # eclats, avec une face claire et une face sombre
        yy = g.uniform(.88, 1.13); xx = .34 + g.normal(0, .05 + .24 * max(0, yy - .85)); s = g.uniform(.006, .030); a = g.uniform(0, 3.1); qx = (X - xx) * np.cos(a) + (Y - yy) * np.sin(a); qy = -(X - xx) * np.sin(a) + (Y - yy) * np.cos(a); m = ss(s * 1.08, s * .95, np.abs(qx) + np.abs(qy) * .7); pc = mix(pc, C(.46, .42, .50) * g.uniform(.7, 1.2), m * (qx > 0)); pc = mix(pc, C(.22, .19, .28), m * (qx <= 0)); al = np.maximum(al, m)
    sauve(pc, al, "Interface_Fissure")

def globe():
    w, h = 512, 256; a = (np.arange(w) + .5) / w * 2 * np.pi; e = (.5 - (np.arange(h) + .5) / h) * np.pi; D = np.stack([np.cos(e)[:, None] * np.cos(a), np.cos(e)[:, None] * np.sin(a), np.sin(e)[:, None] * np.ones(w)], -1).astype(np.float32)
    m = .86 - .26 * np.round(ss(.42, .60, fbm(D * 2.7 + 2, 60, 5)) * 3) / 3; g = np.random.default_rng(4)
    for _ in range(46):
        v = g.normal(size=3); v /= np.linalg.norm(v); r = .05 * 4.5 ** (g.random() ** 2); d = np.arccos(np.clip(D @ v.astype(np.float32), -1, 1)) / r; m = m - .20 * ss(1, .8, d) + .16 * ss(.30, 0, np.abs(d - 1.05))
    Image.fromarray((np.clip(np.stack([m, m * .96, m * .97], -1), 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "Maquette_Lune.png"), optimize=True); print("Maquette_Lune")

if __name__ == "__main__":
    for n in sys.argv[1:] or ("lune", "planete", "globe"): globals()[n]()
