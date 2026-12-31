# Habitants de la cite : images plates animees (planches d'images). Usage : python3 passants.py
# Un squelette tres simple est pose en 3D puis peint en aplats selon l'angle de vue : la marche reste juste de face, de profil et de dos.
#   Commun_Marche_A / _B : 4 habitants chacune, 10 poses par cycle. 20 colonnes x 10 rangees : colonne = (h % 2) * 10 + pose, rangee = (h // 2) * 5 + vue
#   vues : 0 face, 1 trois quarts face, 2 profil (marche vers la droite), 3 trois quarts dos, 4 dos. Vers la gauche : image retournee.
#   Commun_Gestes : 8 scenes de vie x 16 poses, une rangee par scene (voir GESTES)
# Une case fait 1,94 m de haut et 0,97 m de large ; les pieds sont a 1,5 % du bas.
import os, math
import numpy as np
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"); K = 3; PX = 1.94
S_, C_, PI = math.sin, math.cos, math.pi
PEAU = [(206, 152, 116), (150, 102, 74), (226, 178, 144), (112, 74, 56)]; CUIR = (74, 52, 42); OR = (214, 168, 84)
# taille, tenue, vetement, etole, peau, cheveux, coiffe, objet
H = [(1.70, "robe", (112, 62, 128), (222, 176, 110), 0, (58, 42, 40), "capuche", None), (1.78, "tunique", (70, 106, 128), (216, 200, 164), 1, (48, 36, 34), None, "livre"), (1.74, "tunique", (190, 142, 88), (112, 70, 58), 2, (120, 78, 48), "chapeau", "hotte"), (1.66, "robe", (176, 84, 66), (232, 206, 160), 1, (60, 40, 34), "chignon", "panier"),
     (1.63, "robe", (196, 182, 158), (124, 92, 140), 2, (176, 168, 162), None, "canne"), (1.20, "tunique", (206, 158, 76), (120, 78, 116), 0, (70, 44, 34), None, None), (1.76, "robe", (84, 112, 88), (226, 196, 126), 3, (36, 28, 30), "chapeau", None), (1.72, "tunique", (150, 70, 76), (226, 204, 170), 3, (40, 30, 30), "chignon", "lanterne")]
k_ = lambda c, f: tuple(int(max(0, min(255, v * f))) for v in c)
def coude(a, b, l0, l1, dev):
    """articulation entre a et b, pliee du cote de dev"""
    a, b, dev = (np.array(v, float) for v in (a, b, dev)); d = b - a; L = max(1e-6, np.linalg.norm(d)); u = d / L; L = min(L, l0 + l1 - 1e-4); x = (l0 * l0 - l1 * l1 + L * L) / (2 * L); y = math.sqrt(max(0, l0 * l0 - x * x)); q = dev - u * dev.dot(u); q = q / max(1e-6, np.linalg.norm(q)); return a + u * x + q * y
class Dessin:
    def __init__(s, im, x, y, w, h, vue, taille, miroir=False): s.tuile = Image.new("RGBA", (w * K, h * K)); s.d = ImageDraw.Draw(s.tuile); s.im = im; s.x, s.y, s.w, s.h = x, y, w, h; s.t = vue; s.e = h * K / PX * taille; s.F = []; s.dx = 0; s.m = -1 if miroir else 1
    def p(s, v): X, Y, Z = v; return (s.w * K / 2 + s.m * s.e * (s.dx + X * C_(s.t) + Y * S_(s.t)), s.h * K * .985 - s.e * Z)
    def prof(s, v): return v[1] * C_(s.t) - v[0] * S_(s.t)
    def ajoute(s, z, f): s.F.append((z, len(s.F), f))
    def os(s, a, b, r0, r1, col, z=0.):
        """membre : capsule effilee, ombree si elle est en arriere"""
        za = (s.prof(a) + s.prof(b)) / 2; c = k_(col, .74 if za < -.02 else 1.)
        def f():
            p, q = np.array(s.p(a)), np.array(s.p(b)); n = q - p; n = np.array([-n[1], n[0]]) / max(1e-6, math.hypot(*n)); R0, R1 = r0 * s.e, r1 * s.e; s.d.polygon([tuple(p + n * R0), tuple(q + n * R1), tuple(q - n * R1), tuple(p - n * R0)], fill=c); [s.d.ellipse([u[0] - R, u[1] - R, u[0] + R, u[1] + R], fill=c) for u, R in ((p, R0), (q, R1))]
        s.ajoute(za + z, f)
    def rond(s, a, r, col, z=0.):
        def f(): x, y = s.p(a); R = r * s.e; s.d.ellipse([x - R, y - R, x + R, y + R], fill=col)
        s.ajoute(s.prof(a) + z, f)
    def forme(s, pts, col, z): s.ajoute(z, lambda: s.d.polygon([s.p(q) for q in pts], fill=col))
    def etoffe(s, secs, col, z=0., plis=True):
        """vetement : sections (centre, demi-largeur, demi-profondeur) vues sous l'angle courant ; cote droit dans l'ombre, pli clair"""
        def f():
            L, R, M, N = [], [], [], []
            for c, a, b in secs: x, y = s.p(c); w = math.hypot(a * C_(s.t), b * S_(s.t)) * s.e; L.append((x - w, y)); R.append((x + w, y)); M.append((x + w * .22, y)); N.append((x - w * .42, y))
            s.d.polygon(L + R[::-1], fill=col); s.d.polygon(M + R[::-1], fill=k_(col, .74))
            if plis: s.d.line(N[-3:], fill=k_(col, 1.20), width=max(1, int(.016 * s.e)))
        s.ajoute(z, f)
    def fini(s):
        for _, _, f in sorted(s.F, key=lambda q: (q[0], q[1])): f()
        t = s.tuile.resize((s.w, s.h), Image.LANCZOS); s.im.paste(t, (s.x, s.y))
def habitant(D, qui, J, face=True):
    """J : articulations en fraction de la taille. y vers l'avant, x vers sa gauche"""
    _, tenue, c1, c2, pe, ch, coiffe, obj = qui; peau = PEAU[pe]; hp = J["hanche"]; ha, te = J["epaules"], J["tete"]; pied = J["pieds"]; main = J["mains"]; assis = J.get("assis", False); long = tenue == "robe"
    for g, (P, M_) in ((1, (pied[0], main[0])), (-1, (pied[1], main[1]))):      # jambes
        h_ = (g * .055, hp[1], hp[2]); q = coude(h_, P, .232, .224, (0, 1, .3)); zj = -.02 if assis else -.6; D.os(h_, q, .052, .040, k_(c1, .62) if not long else k_(c1, .85), zj); D.os(q, P, .040, .028, k_(c1, .62) if not long else k_(c1, .75), zj); b = np.array(P) + np.array([0, .075, -.022]); D.os((P[0], P[1] - .015, P[2] - .015), b, .026, .018, CUIR, zj)
    ys = [pied[0][1], pied[1][1]]; ec = (max(ys) - min(ys)) / 2; cy = sum(ys) / 2; lag = J.get("traine", 0)
    if assis: secs = [((0, ha[1], ha[2] + .012), .040, .038), ((0, ha[1], ha[2] - .01), .108, .058), ((0, ha[1] * .8, ha[2] - .08), .118, .074), ((0, hp[1], hp[2] + .10), .092, .066), ((0, hp[1], hp[2] - .03), .110, .100)]
    else:
        z1 = .055 if long else .30; f = 1 if long else .55
        secs = [((0, ha[1], ha[2] + .012), .040, .038), ((0, ha[1], ha[2] - .01), .108, .058), ((0, ha[1] * .8, ha[2] - .08), .118, .074), ((0, hp[1], hp[2] + .10), .088, .064), ((0, hp[1], hp[2] - .02), .108, .080), ((0, cy * f * .5 + hp[1] * .5 + lag * .5, (hp[2] + z1) / 2), .118 + .01 * f, .092 + ec * f * .55), ((0, cy * f + lag, z1), .150 if long else .128, .100 + ec * f * .95)]
    D.etoffe(secs, c1, 0.)
    B = (0, hp[1], hp[2] + .095); D.etoffe([((0, B[1], B[2] + .014), .092, .068), ((0, B[1], B[2] - .014), .094, .070)], OR if long else CUIR, .004, False)      # ceinture
    if tenue and not assis and C_(D.t) > -.3:      # pan d'etole devant
        z1 = .11 if long else .36; y1 = cy * .5 + ec * (.8 if long else .4) + .09; D.forme([(-.030, B[1] + .07, B[2]), (.030, B[1] + .07, B[2]), (.040, y1 + lag, z1), (-.040, y1 + lag, z1)], c2, .006)
    D.etoffe([((0, ha[1], ha[2] + .040), .046, .044), ((0, ha[1], ha[2] + .008), .106, .068), ((0, ha[1], ha[2] - .045), .122, .084)], c2, .02, False)      # col
    for g, M_ in ((1, main[0]), (-1, main[1])):      # bras
        e = (g * .118, ha[1], ha[2] - .025); q = coude(e, M_, .170, .165, (g * .5, -1, -.4)); D.os(e, q, .040, .034, c1, .05 if g * -S_(D.t) >= -.2 else -.05); D.os(q, M_, .034, .026, c1, .06 if D.prof(M_) > -.05 else -.05); D.rond(M_, .023, peau if D.prof(M_) > -.09 else k_(peau, .8), .07)
    D.os((0, ha[1], ha[2]), (0, te[1] * .8, te[2] - .05), .030, .030, k_(peau, .8), .021)      # tete
    zt = .10; D.rond(te, .062, peau, zt); D.rond((te[0], te[1], te[2] - .018), .052, peau, zt + .001); fw = np.array([0, 1, 0.])
    if C_(D.t) > -.35: n = np.array(te) + (0, .062, -.006); D.os(np.array(te) + (0, .045, .008), n, .012, .012, k_(peau, .92), zt + .01)
    if C_(D.t) > .3: [D.rond((te[0] + g * .022, te[1] + .058, te[2] + .010), .0065, (40, 30, 32), zt + .02) for g in (-1, 1)]
    dos = C_(D.t) < -.2
    if coiffe == "capuche":
        col = k_(c1, .80); D.rond((te[0], te[1] - .022, te[2] + .014), .078, col, zt - .01 if not dos else zt + .05); D.etoffe([((0, te[1] - .03, te[2] + .01), .076, .066), ((0, ha[1] - .02, ha[2] + .01), .092, .078)], col, zt - .012 if not dos else zt + .05, False); D.os((te[0], te[1] - .02, te[2] + .070), (te[0], te[1] + .025, te[2] + .062), .020, .016, col, zt + .06)
    else:
        def cheveux():
            x, y = D.p((te[0], te[1] - .008, te[2] + .012)); R = .068 * D.e; r = D.m * S_(D.t) * 26
            if dos: D.d.ellipse([x - R, y - R, x + R, y + R * .9], fill=ch)
            else: D.d.pieslice([x - R, y - R, x + R, y + R], 180 - r - 6, 360 - r + 6, fill=ch)
        D.ajoute(zt + .03, cheveux)
        if coiffe == "chignon": D.rond((te[0], te[1] - .045, te[2] + .070), .030, ch, zt + .031 if C_(D.t) < .5 else zt - .02)
        if coiffe == "chapeau": c = k_(c2, .9); D.etoffe([((te[0], te[1], te[2] + .098), .050, .050), ((te[0], te[1], te[2] + .040), .062, .062)], c, zt + .05, False); D.etoffe([((te[0], te[1], te[2] + .046), .110, .110), ((te[0], te[1], te[2] + .032), .114, .114)], k_(c, .86), zt + .051, False)
    G, Dr = main
    if obj == "panier": x, y, z = Dr; D.etoffe([((x, y, z - .055), .070, .070), ((x, y, z - .120), .052, .052)], (158, 112, 66), D.prof(Dr) + .09, False); D.rond((x + .02, y + .01, z - .050), .030, (200, 92, 50), D.prof(Dr) + .085); D.rond((x - .025, y - .01, z - .050), .028, (128, 138, 66), D.prof(Dr) + .084)
    if obj == "hotte": D.etoffe([((0, ha[1] - .135, ha[2] + .03), .108, .072), ((0, ha[1] - .125, hp[2] + .03), .085, .056)], (146, 100, 62), D.prof((0, -.12, 0)), True); [D.rond((g * .04, ha[1] - .135, ha[2] + .045), .046, c, D.prof((0, -.12, 0)) - .001) for g, c in ((-1, (126, 134, 66)), (1, (196, 150, 74)))]
    if obj == "canne": D.os((Dr[0], Dr[1] + .03, .02), (Dr[0], Dr[1], Dr[2] + .03), .010, .012, CUIR, .05)
    if obj == "livre": x, y, z = G; D.forme([(x, y - .05, z - .06), (x, y + .07, z - .06), (x, y + .07, z + .03), (x, y - .05, z + .03)] if abs(S_(D.t)) > .5 else [(x - .05, y, z - .06), (x + .03, y, z - .06), (x + .03, y, z + .03), (x - .05, y, z + .03)], (88, 62, 116), D.prof(G) + .06)
    if obj == "lanterne": x, y, z = Dr; D.os((x, y, z), (x, y, z - .05), .006, .006, CUIR, .06); D.etoffe([((x, y, z - .05), .012, .012), ((x, y, z - .075), .034, .034), ((x, y, z - .130), .030, .030), ((x, y, z - .150), .016, .016)], OR, .07, False); D.rond((x, y, z - .10), .022, (255, 232, 160), .2)
def marche(f, vieux=False, enfant=False):
    """pose du cycle de marche, f de 0 a 1"""
    p = f * 2 * PI; A = .13 if vieux else .19 if enfant else .155; pieds = []
    for g, q in ((1, p), (-1, p + PI)): pieds.append((g * .050, A * C_(q), .042 + .060 * max(0, -S_(q))))
    b = -.014 * C_(2 * p); hz = .478 + b; pen = .045 if vieux else .015; mains = []
    for g, q in ((1, p + PI), (-1, p)): a = (.30 if vieux else .46) * C_(q); mains.append((g * .135, pen + .30 * S_(a) + .045, .775 + b - .31 * C_(a) + .02))
    if vieux: mains[1] = (-.135, pen + .10 + .05 * C_(p), .50)
    return dict(hanche=(0, 0, hz), epaules=(0, pen, .80 + b), tete=(0, pen * 1.6 + .012, .912 + b), pieds=pieds, mains=mains, traine=-.014 * S_(2 * p))
GESTES = ["parle", "ecoute", "vendeur", "assis_boit", "assis_parle", "musicien", "enfant", "graines"]
def geste(nom, f):
    p = f * 2 * PI; s = S_(p); d = S_(2 * p); J = dict(hanche=(0, 0, .478), epaules=(0, .01, .80 + .004 * d), tete=(0, .025, .912 + .004 * d), pieds=[(.065, .03, .042), (-.065, -.03, .042)], mains=[(.140, .05, .49), (-.140, .05, .49)])
    if nom == "parle": J["mains"] = [(.15, .20 + .03 * d, .68 + .05 * s), (-.16, .19 - .03 * s, .66 + .06 * d)]; J["tete"] = (0, .03 + .010 * d, .912 + .004 * s); J["epaules"] = (0, .015 + .008 * s, .80)
    if nom == "ecoute": J["mains"] = [(.02, .115, .60), (-.045, .125 + .004 * s, .815 + .004 * d)]; J["tete"] = (0, .030 + .012 * max(0, S_(2 * p)), .910 - .008 * max(0, d)); J["hanche"] = (.012 * s, 0, .478)
    if nom == "vendeur": a = max(0, s) ** .7; J["mains"] = [(.16, .22, .56 + .03 * d), (-.19 - .02 * a, .20 - .06 * a, .58 + .40 * a + .03 * S_(4 * p) * a)]; J["epaules"] = (0, .03, .80); J["tete"] = (0, .045, .912 + .006 * a)
    if nom.startswith("assis"): J.update(hanche=(0, 0, .285), epaules=(0, .005, .600), tete=(0, .02, .712), pieds=[(.065, .215, .042), (-.065, .235, .042)], assis=True, mains=[(.12, .20, .345), (-.12, .20, .345)])
    if nom == "assis_boit": a = max(0, S_(p)) ** .6 if s > 0 else 0; J["mains"][1] = (-.12 + .10 * a, .215 - .095 * a, .455 + .225 * a); J["tete"] = (0, .02 - .014 * a, .712 + .004 * a); J["tasse"] = J["mains"][1]
    if nom == "assis_parle": J["mains"] = [(.15, .22 + .02 * s, .50 + .05 * d), (-.15, .21, .48 + .07 * s)]; J["tete"] = (0, .03 + .010 * d, .712)
    if nom == "musicien": J["mains"] = [(.175, .145, .675 + .012 * S_(2 * p + 1)), (-.065 + .010 * S_(4 * p), .135, .555 + .030 * S_(4 * p))]; J["tete"] = (.010 * s, .030, .910 + .006 * d); J["pieds"][1] = (-.065, .06, .042 + .0 * d); J["luth"] = True; J["hanche"] = (.014 * s, 0, .476)
    if nom == "enfant": a = max(0, S_(p)); c = max(0, -S_(p)) * .06; b = .16 * a - c; J.update(hanche=(0, 0, .470 + b), epaules=(0, .01, .79 + b), tete=(0, .02, .902 + b), pieds=[(.075, .02 + .03 * a, .042 + .15 * a), (-.075, -.02 - .04 * a, .042 + .17 * a)], mains=[(.17 + .07 * a, .06, .56 + .38 * a), (-.17 - .07 * a, .06, .56 + .38 * a)])
    if nom == "graines": a = max(0, s); J["epaules"] = (0, .035, .79); J["tete"] = (0, .062, .890); J["mains"] = [(.10, .13, .55), (-.12, .13 + .11 * a, .55 + .12 * a - .05 * max(0, -s))]; J["graines"] = f
    return J
if __name__ == "__main__":
    def ferme(im, nom):
        A = np.asarray(im).copy(); A[A[..., 3] < 8, :3] = (110, 90, 100); Image.fromarray(A).save(os.path.join(OUT, nom), optimize=True); print(nom)
    for t in range(2):
        im = Image.new("RGBA", (2048, 2048)); xs = [round(i * 102.4) for i in range(21)]; ys = [round(i * 204.8) for i in range(11)]
        for h in range(4):
            qui = H[t * 4 + h]
            for vue in range(5):
                for f in range(10): c, r = (h % 2) * 10 + f, (h // 2) * 5 + vue; D = Dessin(im, xs[c], ys[r], xs[c + 1] - xs[c], ys[r + 1] - ys[r], vue * PI / 4, qui[0]); habitant(D, qui, marche(f / 10, qui[7] == "canne", qui[0] < 1.4)); D.fini()
        ferme(im, "Commun_Marche_%s.png" % "AB"[t])
    im = Image.new("RGBA", (2048, 2048)); QG = [H[6], H[0], (1.72, "tunique", (196, 170, 126), (168, 70, 60), 1, (48, 36, 34), "chapeau", None), (1.74, "tunique", (92, 118, 138), (224, 202, 160), 0, (90, 60, 42), None, None), (1.68, "robe", (150, 84, 104), (226, 200, 150), 3, (44, 32, 32), "chignon", None), (1.74, "tunique", (96, 72, 124), (222, 176, 96), 2, (60, 42, 36), "chapeau", None), H[5], (1.62, "robe", (140, 132, 120), (150, 96, 70), 0, (190, 184, 178), None, None)]
    VUE = [PI / 4, PI / 4, 0, PI / 3, PI / 3, PI / 6, PI / 6, PI / 3]
    for r, nom in enumerate(GESTES):
        qui = QG[r][:7] + (None,)
        for f in range(16):
            D = Dessin(im, f * 128, r * 256, 128, 256, VUE[r], qui[0]); J = geste(nom, f / 16); D.dx = {'assis_boit': -.13, 'assis_parle': -.15, 'parle': -.05, 'graines': -.13, 'vendeur': .02}.get(nom, 0); habitant(D, qui, J)
            if J.get("tasse"): x, y, z = J["tasse"]; D.etoffe([((x, y + .02, z + .035), .024, .024), ((x, y + .02, z - .015), .018, .018)], (226, 206, 170), .5, False)
            if J.get("luth"): D.etoffe([((-.030, .125, .655), .028, .03), ((-.060, .125, .615), .066, .03), ((-.080, .125, .555), .082, .03), ((-.085, .125, .500), .050, .03)], (176, 110, 56), .062, False); D.os((-.03, .13, .62), (.205, .15, .715), .013, .011, (110, 70, 44), .063); D.rond((-.070, .14, .570), .020, (70, 44, 34), .064)
            if J.get("graines") is not None and .12 < J["graines"] < .62:
                q = (J["graines"] - .12) / .5; [D.rond((-.12 + .03 * (i % 3 - 1), .27 + .06 * q + .012 * i, .66 - .60 * q * q - .01 * i), .008, (226, 190, 110), .6) for i in range(5)]
            D.fini()
    ferme(im, "Commun_Gestes.png")
