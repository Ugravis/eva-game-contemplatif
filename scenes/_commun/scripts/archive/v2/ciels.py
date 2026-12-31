# Ciels 360 peints (equirectangulaire 4096x2048, orientation Blender). Usage : python3 ciels.py [s2|s3|s4]
import sys, os, numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
W = int(os.environ.get("CIEL_L", 4096)); H = W // 2   # CIEL_L=2048 pour un apercu rapide
u = (np.arange(W) + .5) / W; v = 1 - (np.arange(H) + .5) / H
A = (-(u - .5) * 2 * np.pi)[None, :].astype(np.float32) + np.zeros((H, 1), np.float32)   # azimut, 0 = +X, pi/2 = +Y
E = ((v - .5) * np.pi)[:, None].astype(np.float32) + np.zeros((1, W), np.float32)
D = np.stack([np.cos(E) * np.cos(A), np.cos(E) * np.sin(A), np.sin(E)], -1)

def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def vn(p, seed):
    g = np.random.default_rng(seed).random((32, 32, 32), dtype=np.float32); i = np.floor(p).astype(np.int32); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                w = (f[..., 0] if a else 1 - f[..., 0]) * (f[..., 1] if b else 1 - f[..., 1]) * (f[..., 2] if c else 1 - f[..., 2])
                r = r + w * g[(i[..., 0] + a) % 32, (i[..., 1] + b) % 32, (i[..., 2] + c) % 32]
    return r
def fbm(p, seed, o=5):
    r = 0; s = 0
    for k in range(o): r = r + vn(p * 2**k + 7.3 * k, seed + k) * .5**k; s += .5**k
    return r / s
def mix(a, b, t): return a + (b - a) * t[..., None]
def C(*c): return np.array(c, np.float32)
def grad(x, stops):
    xs = [s[0] for s in stops]; return np.stack([np.interp(x, xs, [s[1][i] for s in stops]) for i in range(3)], -1).astype(np.float32)
def nrm(*d): d = np.array(d, np.float32); return d / np.linalg.norm(d)
def az(seed, f, o=5):  # profil d'horizon 1D sans couture
    a = A[0]; p = np.stack([np.cos(a) * f, np.sin(a) * f, a * 0 + seed * 1.7], -1); return fbm(p, seed, o)
def save(sc, name, img):
    d = os.path.join(R, sc, "360"); os.makedirs(d, exist_ok=True)
    Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(os.path.join(d, name), quality=92); print(name)
def clouds(scale, lo, hi, seed, steps=6):
    z = np.maximum(D[..., 2], .03); p = np.stack([D[..., 0] / (z + .16), D[..., 1] / (z + .16), z * 0 + seed], -1) * scale
    w = fbm(p * .6, seed + 20, 3); n = fbm(p + w[..., None] * 1.4, seed); m = ss(lo, hi, n); return np.round(m * steps) / steps * .6 + m * .4, n

def s2():
    sun = nrm(-.8, -.35, .42); c = D @ sun; e = E / (np.pi / 2)
    img = grad(e, [(-1, (.46, .40, .44)), (-.03, (.72, .56, .50)), (0, (.98, .78, .58)), (.10, (.95, .74, .60)), (.26, (.68, .66, .72)), (.55, (.36, .47, .66)), (1, (.20, .30, .52))])
    img = mix(img, C(1, .82, .52), .75 * ss(.4, 1, c) * ss(.75, .0, e)); img = mix(img, C(1, .95, .80), ss(.9965, .9985, c))
    m, n = clouds(1.5, .50, .70, 3); lit = ss(-.3, 1, c); col = mix(np.broadcast_to(C(.80, .60, .62), img.shape), C(1, .88, .68), lit); col = mix(col, C(.58, .50, .60), ss(.60, .80, n) * .55)
    img = mix(img, col, m * ss(.02, .16, e) * .85)
    # lune pale au nord, destination de la scene 3
    mo = nrm(.34, .84, .52); q = np.arccos(np.clip(D @ mo, -1, 1)) / .105; g = fbm(D * 26, 60, 4); mc = .93 - .16 * np.round(ss(.42, .62, g) * 3) / 3
    img = mix(img, np.stack([mc, mc * .96, mc * .93], -1), ss(1.0, .985, q) * (.62 + .2 * ss(-.4, .5, (D - mo) @ nrm(-1, -.2, .1) / .105)))
    # plans lointains : montagnes, puis plaine et ville
    for k, (h, f, col) in enumerate([(.085, 3.0, (.74, .62, .66)), (.060, 5.0, (.62, .52, .60)), (.030, 8.0, (.52, .45, .54))]):
        p = (.25 + az(70 + k * 9, f)) * h; img = mix(img, C(*col) * (1 + .22 * ss(-.4, 1, c))[..., None], ss(-.0006, .0006, p[None, :] - E))
    g = np.random.default_rng(5); sil = np.zeros(W)
    for i in range(520): x = g.integers(0, W); w = g.integers(3, 15); sil[x:x + w] = np.maximum(sil[x:x + w], g.uniform(.004, .030) * (1 + (g.random() < .06)))
    img = mix(img, C(.50, .42, .52), ss(-.0005, .0005, sil[None, :] - E)); li = (np.random.default_rng(6).random((H // 4, W // 4)) < .05).repeat(4, 0).repeat(4, 1); img = mix(img, C(1, .76, .42), (li & (sil[None, :] > E + .002) & (E > -.01)) * .7)
    img = mix(img, C(.60, .50, .54), ss(0, -.02, E) * .8 * ss(-.9, 0, e)); save("amaurot_scene-2", "S2_ciel_360_v1.jpg", img)

PD = nrm(.30, .86, .56); PR = .30      # planete d'origine : direction, rayon apparent
def frame(d): ex = np.cross(d, np.array([0, 0, 1.])); ex /= np.linalg.norm(ex); return ex, np.cross(ex, d)
def disc(d, rad): ex, ey = frame(d); X = (D @ ex) / rad; Y = (D @ ey) / rad; r = np.sqrt(X * X + Y * Y); r[(D @ d) < 0] = 99; return X, Y, r
IMPACT = (.06, -.16)                   # point ou le rai de la machine perce la planete (repris dans scene3.py)
def poly(X, Y, P, w0, w1):
    """distance a une ligne brisee, divisee par sa demi-largeur locale"""
    out = np.full(X.shape, 99., np.float32); m = len(P) - 1
    for i in range(m):
        (ax, ay), (bx, by) = P[i], P[i + 1]; dx, dy = bx - ax, by - ay; t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1); q = np.hypot(X - ax - t * dx, Y - ay - t * dy); out = np.minimum(out, q / (w0 + (w1 - w0) * (i + t) / m))
    return out
def zig(a, b, n, amp, seed):
    g = np.random.default_rng(seed); a, b = np.array(a), np.array(b); d = b - a; nn = np.array([-d[1], d[0]]); return [tuple(a + d * t + nn * (0 if k in (0, n) else g.uniform(-amp, amp))) for k, t in enumerate(np.linspace(0, 1, n + 1))]
def s3():
    sun = nrm(-.72, -.30, .45); e = E / (np.pi / 2)
    img = grad(e, [(-1, (.10, .10, .13)), (0, (.105, .085, .16)), (.25, (.050, .042, .095)), (1, (.018, .016, .042))])
    b = np.exp(-((D @ nrm(.6, -.3, .74)) / .20) ** 2); n = fbm(D * 4, 80, 6); img = img + (b * ss(.38, .78, n))[..., None] * C(.17, .12, .28)
    g = np.random.default_rng(9)
    for i in range(5200):
        z = g.uniform(0, 1); a = g.uniform(0, W); y = int((.5 - np.arcsin(z) / np.pi) * H); x = int(a); s = g.random() ** 6; r = 1 if s < .5 else 2; w = max(1, int(r / max(.12, np.sqrt(1 - z * z))))
        img[max(0, y):y + r, x:x + w] += (.18 + .8 * s) * np.array([.9 + .1 * g.random(), .88, 1.0], np.float32)
    # nebuleuse d'or en anneau : la ou fuient les arches, annonce la scene 4
    nd = nrm(-.52, .62, .60); X, Y, r = disc(nd, .17); q = np.exp(-((r - .75) / .22) ** 2) * ss(.25, .75, fbm(D * 9, 82, 5)); img = img + q[..., None] * C(.62, .42, .16) + (np.exp(-(r / .55) ** 2) * .22)[..., None] * C(.8, .6, .9)
    # planete d'origine, percee par la machine : la fissure part du point d'impact
    X, Y, r = disc(PD, PR); nz = np.sqrt(np.clip(1 - r * r, 0, 1)); P3 = np.stack([X, Y, nz], -1); land = fbm(P3 * 2.2 + 4, 90, 6); cl = fbm(P3 * np.array([2.2, 5, 2.2]) + 9, 95, 5)
    pc = mix(np.broadcast_to(C(.16, .30, .47), img.shape), C(.52, .46, .36), ss(.52, .54, land)); pc = mix(pc, C(.86, .88, .92), np.round(ss(.52, .70, cl) * 4) / 4 * .9)
    li = np.clip(X * -.62 + Y * .30 + nz * .72, 0, 1); pc = pc * (.05 + 1.0 * np.round(li * 9) / 9)[..., None]
    dc = np.full(X.shape, 99., np.float32); K = r < 1.3; ix, iy = IMPACT
    for a, n_, amp, w0, w1, sd in (((.34, 1.03), 9, .10, .075, .085, 3), ((-.05, -1.02), 7, .10, .060, .016, 5), ((-.62, .30), 5, .16, .034, .003, 7), ((.80, -.42), 6, .13, .038, .003, 8), ((-.55, -.55), 5, .14, .026, .003, 11), ((.72, .38), 5, .14, .024, .003, 13)): dc[K] = np.minimum(dc[K], poly(X[K], Y[K], zig((ix, iy), a, n_, amp, sd), w0, w1))
    pc = mix(pc, C(.36, .16, .74), .75 * np.exp(-dc * .35)); pc = mix(pc, C(.86, .74, 1.), ss(1.05, .75, dc)); di = np.hypot(X - ix, Y - iy); pc = mix(pc, C(.10, .06, .16), .55 * ss(.30, .16, di) * ss(.75, 1.2, dc)); pc = mix(pc, C(.97, .92, 1.), ss(.13, .10, di + .035 * (fbm(D * 60, 98, 3) - .5)))
    img = mix(img, pc, ss(1.0, .993, r)); img = img + (np.exp(-np.maximum(r - 1, 0) * 11) * (r >= .993) * .5)[..., None] * C(.30, .36, .66); img = img + (.55 * np.exp(-(di / .20) ** 2) + .25 * np.exp(-(di / .42) ** 2))[..., None] * C(.62, .40, 1.)
    for i in range(60):   # eclats arraches a la planete, au sommet de la fissure
        yy = g.uniform(.80, 1.75); xx = .34 + g.normal(0, .05 + .24 * max(0, yy - .85)); s = g.uniform(.008, .040) * (1.5 - .55 * yy); a = g.uniform(0, 3.1); qx = (X - xx) * np.cos(a) + (Y - yy) * np.sin(a); qy = -(X - xx) * np.sin(a) + (Y - yy) * np.cos(a)
        img = mix(img, C(.42, .38, .46) * g.uniform(.6, 1.3), ((np.abs(qx) + np.abs(qy) * .7) < s) * (r < 5) * 1.)
    def dot(d, rad, col, k):
        d = d / np.linalg.norm(d); x = int((.5 - np.arctan2(d[1], d[0]) / (2 * np.pi)) * W); y = int((.5 - np.arcsin(d[2]) / np.pi) * H); m = 14; ys = slice(max(0, y - m), y + m); xs = slice(max(0, x - m), x + m); q = np.arccos(np.clip(D[ys, xs] @ d.astype(np.float32), -1, 1)); img[ys, xs] += (k * np.exp(-(q / rad) ** 2))[..., None] * col
    ex, ey = frame(PD); p0 = PD - ex * PR * .98 + ey * .10 * PR      # les arches : un fil de lumieres, de la planete a la nebuleuse
    for i in range(74): t = (i / 73) ** 1.25; q = p0 * (1 - t) + nd * t + np.array([0, 0, .16]) * np.sin(np.pi * t) + g.normal(0, .006 + .010 * np.sin(np.pi * t), 3); dot(q, .0030 - .0012 * t, C(1, .84, .55), 1.1 - .55 * t)
    # soleil double : etoile blanche et compagne violette, reliees par un fil de matiere
    q = np.arccos(np.clip(D @ sun, -1, 1)); img = img + (.55 * np.exp(-q / .055))[..., None] * C(1, .88, .72); img = mix(img, C(1, .97, .90), ss(.036, .032, q)); sx, sy = frame(sun); c2 = nrm(*(sun + sx * .105 + sy * .045)); q2 = np.arccos(np.clip(D @ c2, -1, 1)); X, Y, r = disc(sun, .114); img = img + (.55 * np.exp(-(poly(X, Y, [(.30, .06), (.55, .36), (.92, .40)], .05, .02) / 1.) ** 2) * (r < 3))[..., None] * C(.8, .55, 1.); img = img + (.6 * np.exp(-q2 / .022))[..., None] * C(.62, .45, 1.); img = mix(img, C(.86, .78, 1.), ss(.0125, .0105, q2))
    def ball(d, rad, tex, night=.05):
        X, Y, r = disc(d, rad); nz = np.sqrt(np.clip(1 - r * r, 0, 1)); fx, fy = frame(d); L = np.array([sun @ fx, sun @ fy, -(sun @ d) * .6 + .35]); L /= np.linalg.norm(L); li = np.clip(X * L[0] + Y * L[1] + nz * L[2], 0, 1); return X, Y, r, tex(X, Y, nz) * (night + np.round(li * 9) / 9)[..., None]
    # geante annelee
    d = nrm(.80, -.52, .36); bands = lambda X, Y, nz: grad(np.clip(.5 + .5 * (Y * .93 + X * .36) + .05 * (fbm(np.stack([X * 2, Y * 7, nz], -1), 110, 4) - .5), 0, 1), [(0, (.36, .27, .46)), (.22, (.62, .47, .50)), (.36, (.82, .66, .52)), (.46, (.58, .42, .50)), (.56, (.90, .76, .60)), (.70, (.66, .50, .56)), (.84, (.80, .66, .62)), (1, (.40, .32, .50))])
    X, Y, r, pc = ball(d, .145, bands); u = X * .93 - Y * .36; v = (X * .36 + Y * .93) / .24; rr = np.hypot(u, v); ring = ss(1.35, 1.38, rr) * ss(2.25, 2.20, rr) * (.45 + .55 * ss(.35, .6, np.interp(rr, np.linspace(1.3, 2.3, 40), np.random.default_rng(2).random(40)))) * (r < 6); rc = C(.80, .70, .66); back = v > 0
    img = mix(img, rc, ring * back * .8); img = mix(img, pc, ss(1.0, .985, r)); img = mix(img, rc, ring * ~back * .85)
    # monde mort : une premiere machine, brisee elle aussi
    d = nrm(-.90, .10, .30); X, Y, r, pc = ball(d, .062, lambda X, Y, nz: mix(np.broadcast_to(C(.46, .36, .36), X.shape + (3,)), C(.26, .20, .23), ss(.42, .58, fbm(np.stack([X, Y, nz], -1) * 3, 115, 5)))); K = r < 1.2; q = np.full(X.shape, 99., np.float32)
    for a, sd in (((.5, .9), 1), ((-.4, -.95), 2), ((.95, -.2), 4), ((-.8, .5), 6)): q[K] = np.minimum(q[K], poly(X[K], Y[K], zig((.05, .02), a, 6, .14, sd), .05, .02))
    img = mix(img, mix(pc, C(.05, .035, .06), ss(1.1, .7, q)), ss(1.0, .97, r)); th = np.degrees(np.arctan2(Y, X)) % 360; arc = ((th > 15) & (th < 95)) | ((th > 120) & (th < 230)) | ((th > 262) & (th < 300)); img = mix(img, C(.62, .50, .40), ss(.055, .035, np.abs(r - 1.55)) * arc)
    # lunes soeurs, dont l'une est en miettes
    for d, rd in ((nrm(.10, -.90, .52), .030), (nrm(.24, -.88, .60), .016)): X, Y, r, pc = ball(d, rd, lambda X, Y, nz: np.broadcast_to(C(.66, .63, .68), X.shape + (3,)) * (.75 + .5 * fbm(np.stack([X, Y, nz], -1) * 4, 117, 4))[..., None]); img = mix(img, pc, ss(1.0, .95, r))
    for i in range(70): t = g.uniform(0, 1); dot(nrm(.24 + .55 * t, -.88 + .06 * t, .60 + .02 * np.sin(t * 3)) + g.normal(0, .004 + .010 * t, 3), g.uniform(.0008, .0024) * (1.3 - t), C(.66, .62, .70), .8)
    for j, (h, f, col) in enumerate([(.075, 4.0, (.17, .165, .20)), (.045, 7.0, (.25, .245, .27))]):
        p = (.15 + az(100 + j * 7, f)) * h; lit = ss(-.6, .9, D @ sun); img = mix(img, C(*col) * (.6 + .7 * lit)[..., None], ss(-.0006, .0006, p[None, :] - E))
    save("mare-la-mentorum_scene-3", "S3_ciel_360_v2.jpg", img)

def s4():
    """crepuscule d'or et de violet : gloire concentrique derriere l'anneau (+Y), etoiles en plein jour, mer de nuages doree"""
    hd = nrm(0, .97, .20); sun = nrm(-.45, .75, .42); c = D @ hd; e = E / (np.pi / 2); gh = np.arccos(np.clip(c, -1, 1))
    img = grad(e, [(-1, (.46, .36, .60)), (0, (1., .84, .58)), (.06, (1., .79, .55)), (.17, (.93, .62, .58)), (.34, (.62, .42, .66)), (.60, (.34, .25, .56)), (1, (.17, .13, .38))])
    img = mix(img, C(1, .86, .55), .85 * ss(1.25, .12, gh) ** 1.5); img = mix(img, C(1, .97, .84), .9 * ss(.42, .02, gh))
    g = np.random.default_rng(17); hi = ss(.22, .55, e) * ss(.5, 1.1, gh)
    for i in range(2600):
        z = g.uniform(.25, 1); x = int(g.uniform(0, W)); y = int((.5 - np.arcsin(z) / np.pi) * H); s = g.random() ** 5; r = 1 if s < .4 else 2; w = max(1, int(r / max(.12, np.sqrt(1 - z * z)))); img[y:y + r, x:x + w] += (.12 + .75 * s) * hi[y, x] * np.array([1, .92, .85], np.float32)
    fx, fy = frame(hd); ang = np.arctan2(D @ fy, D @ fx); ray = fbm(np.stack([np.cos(ang) * 5, np.sin(ang) * 5, ang * 0], -1), 160, 4); ry = np.round(ss(.44, .66, ray) * 5) / 5; img = img + (ry * ss(1.5, .25, gh) * ss(.06, .30, gh) * .17)[..., None] * C(1, .82, .50)
    for R_, w, k in ((.40, .010, .55), (.52, .005, .40), (.70, .013, .34), (.92, .006, .26), (1.18, .016, .18)): img = img + (k * np.exp(-((gh - R_) / w) ** 2) * ss(-.02, .10, E))[..., None] * C(1, .86, .56)
    v = fbm(np.stack([D[..., 0] * 2.6, D[..., 1] * 2.6, D[..., 2] * .35], -1), 170, 5); f = fbm(np.stack([D[..., 0] * 16, D[..., 1] * 16, D[..., 2] * .8], -1), 175, 3); veil = np.exp(-((v - .5) / .035) ** 2) * (.45 + .55 * f) * ss(.12, .30, e) * ss(.95, .5, e); img = img + (veil * .34)[..., None] * mix(np.broadcast_to(C(.72, .42, 1.), img.shape), C(1, .78, .42), ss(.6, .25, e))
    m, n = clouds(.95, .54, .76, 13, 5); img = mix(img, mix(np.broadcast_to(C(.86, .60, .78), img.shape), C(1, .88, .66), ss(1.7, .3, gh)), m * ss(.08, .30, e) * .50)
    z = np.minimum(D[..., 2], -.004); p = np.stack([D[..., 0] / -z, D[..., 1] / -z, z * 0], -1); far = 1 / (1 + .035 * np.hypot(p[..., 0], p[..., 1]))
    h = fbm(p * .55, 120, 6); h2 = fbm(p * .55 + sun * .22, 120, 6); sh = np.clip((h - h2) * 7 + .5, 0, 1); sh = np.round(sh * 6) / 6 * .5 + sh * .5
    cs = mix(np.broadcast_to(C(.50, .38, .66), img.shape), C(1, .84, .62), sh * .72 + .28 * ss(.3, .7, h)); cs = mix(np.broadcast_to(C(1, .84, .62), img.shape), cs, far); cs = mix(cs, C(1, .90, .64), .6 * ss(1.0, .1, gh)); img = mix(img, cs, ss(.0005, -.0005, E))
    for j, (hh, f, col, sd, th) in enumerate([(.24, 3.2, (.74, .55, .70), 130, .50), (.13, 6.0, (.62, .46, .66), 141, .52)]):   # hautes chaines au-dessus des nuages
        q = az(sd, f, 6); keep = ss(.10, .55, np.abs(np.arctan2(D[0, :, 0], D[0, :, 1]))); pr = np.maximum(q - th, -.05) * hh * 6 * keep; snow = ss(.35, .8, E / np.maximum(pr[None, :], .01)) * (fbm(D * 22, 180 + j, 4) > .47)
        mc = mix(np.broadcast_to(C(*col), img.shape), C(1, .86, .70), .55 * snow); mc = mix(mc, C(1, .83, .60), .75 * ss(.05, 0, E) + .25 * ss(1.4, .4, gh)); img = mix(img, mc, ss(-.0006, .0006, pr[None, :] - E) * (E > -.001))
    b = (.012 + .035 * az(150, 14.0)); img = mix(img, C(1, .87, .66), ss(-.002, .002, b[None, :] - E) * ss(-.03, -.005, E))
    save("temple-air-colonnes-lances-scene_4", "S4_ciel_360_v2.jpg", img)

if __name__ == "__main__":
    for a in sys.argv[1:] or ["s2", "s3", "s4"]: globals()[a]()
