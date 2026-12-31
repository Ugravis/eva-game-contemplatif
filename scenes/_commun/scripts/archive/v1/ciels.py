# Ciels 360 peints (equirectangulaire 4096x2048, orientation Blender). Usage : python3 ciels.py [s2|s3|s4]
import sys, os, numpy as np
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
W, H = 4096, 2048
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

def s3():
    sun = nrm(-.72, -.30, .45); e = E / (np.pi / 2)
    img = grad(e, [(-1, (.10, .10, .13)), (0, (.105, .085, .16)), (.25, (.050, .042, .095)), (1, (.018, .016, .042))])
    b = np.exp(-((D @ nrm(.6, -.3, .74)) / .20) ** 2); n = fbm(D * 4, 80, 6); img = img + (b * ss(.38, .78, n))[..., None] * C(.17, .12, .28)
    g = np.random.default_rng(9)
    for i in range(5200):
        z = g.uniform(0, 1); a = g.uniform(0, W); y = int((.5 - np.arcsin(z) / np.pi) * H); x = int(a); s = g.random() ** 6; r = 1 if s < .5 else 2; w = max(1, int(r / max(.12, np.sqrt(1 - z * z))))
        img[max(0, y):y + r, x:x + w] += (.18 + .8 * s) * np.array([.9 + .1 * g.random(), .88, 1.0], np.float32)
    # planete d'origine, fendue
    pd = nrm(.30, .86, .56); rad = .30; up = np.array([0, 0, 1.]); ex = np.cross(pd, up); ex /= np.linalg.norm(ex); ey = np.cross(ex, pd); X = (D @ ex) / rad; Y = (D @ ey) / rad; r = np.sqrt(X * X + Y * Y); r[(D @ pd) < 0] = 9
    crackx = .22 + .13 * np.interp(Y, np.linspace(-1.1, 1.1, 15), np.random.default_rng(3).uniform(-1, 1, 15)); wd = .012 + .085 * ss(-.75, .95, Y); dc = np.abs(X - crackx) / wd
    nz = np.sqrt(np.clip(1 - r * r, 0, 1)); P3 = np.stack([X, Y, nz], -1); land = fbm(P3 * 2.2 + 4, 90, 6); cl = fbm(P3 * np.array([2.2, 5, 2.2]) + 9, 95, 5)
    pc = mix(np.broadcast_to(C(.16, .30, .47), img.shape), C(.52, .46, .36), ss(.52, .54, land)); pc = mix(pc, C(.86, .88, .92), np.round(ss(.52, .70, cl) * 4) / 4 * .9)
    li = np.clip(X * -.62 + Y * .30 + nz * .72, 0, 1); pc = pc * (.05 + 1.0 * np.round(li * 9) / 9)[..., None]; pc = mix(pc, C(.36, .16, .74), .75 * np.exp(-dc * .35)); pc = mix(pc, C(.86, .74, 1.), ss(1.05, .75, dc))
    k = ss(1.0, .993, r); img = mix(img, pc, k); img = img + (np.exp(-np.maximum(r - 1, 0) * 11) * (r >= .993) * .5)[..., None] * C(.30, .36, .66)
    for i in range(46):   # eclats arraches a la planete
        yy = g.uniform(.55, 1.55); xx = crackx[0, 0] * 0 + .25 + g.normal(0, .06 + .22 * max(0, yy - .75)); s = g.uniform(.008, .030) * (1.4 - .5 * yy); a = g.uniform(0, 3.1); qx = (X - xx) * np.cos(a) + (Y - yy) * np.sin(a); qy = -(X - xx) * np.sin(a) + (Y - yy) * np.cos(a)
        img = mix(img, C(.42, .38, .46) * g.uniform(.6, 1.3), ((np.abs(qx) * 1.0 + np.abs(qy) * .7) < s) * (r < 5) * 1.)
    for j, (h, f, col) in enumerate([(.075, 4.0, (.17, .165, .20)), (.045, 7.0, (.25, .245, .27))]):
        p = (.15 + az(100 + j * 7, f)) * h; lit = ss(-.6, .9, D @ sun); img = mix(img, C(*col) * (.6 + .7 * lit)[..., None], ss(-.0006, .0006, p[None, :] - E))
    save("mare-la-mentorum_scene-3", "S3_ciel_360_v1.jpg", img)

def s4():
    sun = nrm(-.75, .45, .30); c = D @ sun; e = E / (np.pi / 2)
    img = grad(e, [(-1, (.62, .70, .82)), (0, (.98, .90, .80)), (.07, (.97, .89, .82)), (.22, (.76, .83, .90)), (.55, (.46, .64, .84)), (1, (.27, .46, .74))])
    img = mix(img, C(1, .93, .76), .8 * ss(.45, 1, c) * ss(.8, 0, e)); img = mix(img, C(1, 1, .95), ss(.9962, .9985, c))
    m, n = clouds(.95, .56, .78, 13, 5); img = mix(img, np.broadcast_to(C(1, .97, .93), img.shape), m * ss(.08, .30, e) * .55)
    # mer de nuages : bourrelets par plans jusqu'a l'horizon
    z = np.minimum(D[..., 2], -.004); p = np.stack([D[..., 0] / -z, D[..., 1] / -z, z * 0], -1); far = 1 / (1 + .035 * np.hypot(p[..., 0], p[..., 1]))
    h = fbm(p * .55, 120, 6); h2 = fbm(p * .55 + sun * .22, 120, 6); sh = np.clip((h - h2) * 7 + .5, 0, 1); sh = np.round(sh * 6) / 6 * .5 + sh * .5
    cs = mix(np.broadcast_to(C(.62, .70, .84), img.shape), C(1, .95, .88), sh * .75 + .25 * ss(.3, .7, h)); cs = mix(np.broadcast_to(C(.97, .90, .84), img.shape), cs, far); cs = mix(cs, C(1, .92, .78), .5 * ss(.3, 1, c))
    img = mix(img, cs, ss(.0005, -.0005, E))
    for j, (hh, f, col, sd) in enumerate([(.075, 4.0, (.78, .78, .85), 130), (.055, 6.0, (.70, .72, .82), 141)]):   # sommets emergeants
        q = az(sd, f); pr = np.maximum(q - .53, -.05) * hh * 6; img = mix(img, mix(np.broadcast_to(C(*col), img.shape), C(1, .92, .84), .45 * ss(-.2, 1, c) + .5 * ss(.012, 0, E)), ss(-.0006, .0006, pr[None, :] - E) * (E > -.001))
    b = (.012 + .035 * az(150, 14.0)); img = mix(img, C(.99, .94, .89), ss(-.002, .002, b[None, :] - E) * ss(-.03, -.005, E))
    save("temple-air-colonnes-lances-scene_4", "S4_ciel_360_v1.jpg", img)

if __name__ == "__main__":
    for a in sys.argv[1:] or ["s2", "s3", "s4"]: globals()[a]()
