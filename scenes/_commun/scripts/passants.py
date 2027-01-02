# Habitants de la cite : images plates animees (planches d'images). Usage : python3 passants.py
# Un squelette tres simple est pose en 3D puis peint en aplats selon l'angle de vue : la marche reste juste de face, de profil et de dos.
#   Commun_Marche_A / _B : 4 habitants chacune, 10 poses par cycle. 20 colonnes x 10 rangees : colonne = (h % 2) * 10 + pose, rangee = (h // 2) * 5 + vue
#   vues : 0 face, 1 trois quarts face, 2 profil (marche vers la droite), 3 trois quarts dos, 4 dos. Vers la gauche : image retournee.
#   Commun_Gestes : 8 scenes de vie x 16 poses, une rangee par scene (voir GESTES)
#   S3_Figes_A / _B : 4 silhouettes de cendre chacune (voir FIGES), 32 cases par silhouette : vue * 6 + image. Un geste lent, lu en aller-retour
#   S4_Cortege : comme Commun_Marche, 4 ames en marche : lanterne, mains libres, lanterne, offrande
#   S4_Recueil : 8 x 8 cases carrees de 1,94 m, a la suite : 30 cases de prosternation (vue * 6 + pose), puis les trois figures, 10 cases chacune (vue * 2 + image)
# Planches de 4096 pixels : des habitants passent a trois metres du joueur. Une case fait 1,94 m de haut et 0,97 m de large ; les pieds sont a 1,5 % du bas.
#   S5_Salut : ceux qui accueillent le joueur a la fin « rester », de face. 8 personnes x 16 poses, une rangee par personne : du repos au salut, lu dans un sens puis dans l'autre
# Usage : python3 passants.py [S3 | S4 | S2 | S5]
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "textures"); K = 2; PX = 1.94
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
    def __init__(s, im, x, y, w, h, vue, taille, miroir=False): s.tuile = Image.new("RGBA", (w * K, h * K)); s.d = ImageDraw.Draw(s.tuile); s.im = im; s.x, s.y, s.w, s.h = x, y, w, h; s.teinte = None; s.t = vue; s.e = h * K / PX * taille; s.F = []; s.dx = 0; s.m = -1 if miroir else 1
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
        t = s.tuile.resize((s.w, s.h), Image.LANCZOS); t = s.teinte(t) if s.teinte else t; s.im.paste(t, (s.x, s.y))
def main_ouverte(D, q, M_, c1, peau, g):
    """manche qui s'arrete a mi-avant-bras, poignet nu, paume et cinq doigts : lisible de loin, jamais un moignon"""
    q, M_ = np.array(q, float), np.array(M_, float); u = M_ - q; u = u / max(1e-6, np.linalg.norm(u)); v = np.array([u[2], 0, -u[0]]); v = v / max(1e-6, np.linalg.norm(v)) * (-1 if u[2] < 0 else 1); z = .062; om = k_(peau, .86)
    D.os(q + (M_ - q) * .45, M_, .022, .019, peau, z); D.os(q, q + (M_ - q) * .60, .034, .033, c1, z + .002); D.os(q + (M_ - q) * .58, q + (M_ - q) * .64, .0345, .0345, k_(c1, .86), z + .0025)
    P = M_ + u * .026; D.os(M_, P + u * .010, .021, .027, peau, z + .004)
    for i, l in ((-1.5, .040), (-.5, .050), (.5, .048), (1.5, .036)): a = P + v * (i * .0135) + u * .018; D.os(a, a + u * l + v * (i * .006), .0076, .0064, peau, z + .005)
    w = -g if u[2] > 0 else g; a = P + v * (w * .018); D.os(a, a + v * (w * .026) + u * .022, .0090, .0070, om, z + .0045)
def habitant(D, qui, J, yeux=True):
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
        e = (g * .118, ha[1], ha[2] - .025); q = coude(e, M_, .170, .165, J.get('dev', {}).get(g, (g * .5, -1, -.4))); D.os(e, q, .040, .034, c1, .05 if g * -S_(D.t) >= -.2 else -.05)
        if J.get('ouverte'): main_ouverte(D, q, M_, c1, peau, g); continue
        D.os(q, M_, .034, .026, c1, .06 if D.prof(M_) > -.05 else -.05); D.rond(M_, .023, peau if D.prof(M_) > -.09 else k_(peau, .8), .07)
    D.os((0, ha[1], ha[2]), (0, te[1] * .8, te[2] - .05), .030, .030, k_(peau, .8), .021)      # tete
    zt = .10; D.rond(te, .062, peau, zt); D.rond((te[0], te[1], te[2] - .018), .052, peau, zt + .001); fw = np.array([0, 1, 0.])
    if C_(D.t) > -.35: n = np.array(te) + (0, .062, -.006); D.os(np.array(te) + (0, .045, .008), n, .012, .012, k_(peau, .92), zt + .01)
    if C_(D.t) > .3 and yeux:      # yeux, sourcils droits et bouche fermee : visage grave
        for g in (-1, 1): D.rond((te[0] + g * .022, te[1] + .058, te[2] + .010), .0062, (40, 30, 32), zt + .02); D.os((te[0] + g * .012, te[1] + .060, te[2] + .0275), (te[0] + g * .034, te[1] + .054, te[2] + .0215), .0024, .0018, k_(ch, .8), zt + .02)
        D.os((te[0] - .012, te[1] + .060, te[2] - .0300), (te[0] + .012, te[1] + .060, te[2] - .0300), .0022, .0022, k_(peau, .62), zt + .02)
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
# ---- scene 3 : silhouettes de cendre, tournees vers la planete. Chacune refait sans fin son dernier geste, lentement
FIGES = ["bras_bas", "bras_leves", "main_au_front", "mains_jointes", "enfant", "main_au_coeur", "genoux", "console"]
POSES = 6
def fige(nom, f):
    """f de 0 a 1 : du debut a la fin du geste ; la planche est lue dans un sens puis dans l'autre"""
    m = lambda a, b: a + (b - a) * f; M = lambda a, b: tuple(m(x, y) for x, y in zip(a, b)); s = S_(f * PI)
    J = dict(hanche=(m(-.012, .012), 0, .4935), epaules=(m(-.016, .016), .004, .80 + .004 * s), tete=(m(-.018, .018), .010, .914 + .004 * s), pieds=[(.060, .02, .042), (-.060, -.02, .042)], mains=[(.140, .02, .49), (-.140, .02, .49)], traine=m(-.02, .02))
    if nom == "bras_bas": J["mains"] = [M((.145, .00, .49), (.165, .16, .60)), M((-.140, .02, .49), (-.150, .05, .50))]; J["tete"] = (0, m(.022, -.012), m(.904, .918))      # il tend une main vers la planete
    if nom == "bras_leves": J["mains"] = [M((.150, .12, .96), (.290, .04, 1.03)), M((-.290, .04, 1.03), (-.150, .12, .96))]; J["tete"] = (m(-.02, .02), -.004, .916); J["epaules"] = (m(-.022, .022), .004, .80)      # il appelle, a grands gestes
    if nom == "main_au_front": J["mains"][1] = (-.050 + m(-.02, .02), .105, .935); J["tete"] = (m(-.032, .032), .012, .914); J["epaules"] = (m(-.022, .022), .010, .80)      # il cherche, d'un bord a l'autre
    if nom == "mains_jointes": y, z = m(.0, .075), m(.0, -.022); J["epaules"] = (0, .004 + y * .7, .80 + z * .5); J["tete"] = (0, .030 + y, .904 + z); J["mains"] = [(.016, .125 + y * .6, .700 + z), (-.016, .125 + y * .6, .700 + z)]      # il se balance
    if nom == "enfant": J["mains"] = [M((.13, .17, .66), (.12, .25, .98)), (-.12, .02, .50)]; J["tete"] = (0, m(.01, -.014), .916); J["pieds"] = [(.060, .03, .042), (-.060, -.02, m(.042, .062))]; J["hanche"] = (0, .004, m(.486, .500))      # il montre du doigt, sur la pointe des pieds
    if nom == "main_au_coeur": J["mains"] = [(-.030, m(.100, .115), m(.735, .715)), M((-.140, .02, .49), (-.060, .11, .68))]; J["epaules"] = (0, m(.004, .030), m(.802, .792)); J["tete"] = (0, m(.008, .050), m(.914, .894))      # il se replie
    if nom == "console": J["epaules"] = (m(-.05, .05), .085, .785); J["tete"] = (m(-.055, .055), .125, m(.896, .884)); J["mains"] = [M((.120, .30, .590), (.230, .33, .600)), M((-.230, .33, .600), (-.120, .30, .590))]      # ses mains courent sur le pupitre
    return J
def genoux(D, qui, t, s=0., tenue=None):
    """a genoux, t de 0 (buste droit, mains jointes) a 1 (front au sol). Membres en volumes ronds : juste sous tous les angles"""
    c1, c2, peau, ch = qui[2], qui[3], PEAU[qui[4]], qui[5]; m = lambda a, b: a + (b - a) * t; hp = (0, m(-.03, -.16), m(.27, .19) + .003 * s); ang = m(.06, 1.50); L = .325; ha = (0, hp[1] + L * S_(ang), hp[2] + L * C_(ang) - .05 * t); te = (0, ha[1] + .112 * S_(ang * 1.02) + .02 * (1 - t), ha[2] + .112 * C_(ang * 1.15) - .005 * t)
    for g in (1, -1): D.os((g * .060, .09, .070), (g * .060, -.27, .045), .062, .050, k_(c1, .82), -.02); D.os((g * .062, hp[1], hp[2]), (g * .062, .09, .078), .088, .070, k_(c1, .92), -.01)
    D.os(hp, ha, .112, .098, c1); D.os((-.05, hp[1], hp[2]), (-.045, ha[1], ha[2]), .060, .055, k_(c1, 1.12), .012); D.os((0, ha[1] - .02 * S_(ang), ha[2] - .01), (0, ha[1] + .015, ha[2] + .012), .108, .070, c2, .02)
    for g in (1, -1): M_ = (g * m(.016, .115), m(ha[1] + .115, ha[1] + .20), m(ha[2] - .10, .035)); e = (g * .105, ha[1], ha[2] - .015); q = coude(e, M_, .165, .160, (g * .8, -.6, .1)); D.os(e, q, .040, .034, c1, .03); D.os(q, M_, .034, .026, c1, .04); D.rond(M_, .023, peau, .05)
    D.os(ha, (te[0], te[1] * .94 + ha[1] * .06, te[2] * .94 + ha[2] * .06), .030, .030, k_(peau, .8), .021); D.rond(te, .060, peau, .06); col = k_(c1, .80) if qui[6] == "capuche" else ch; u = np.array([0, S_(ang), C_(ang)]); v = np.array([0, C_(ang), -S_(ang)]); b = np.array(te) + u * .012 - v * .016; D.rond(tuple(b), .070 if qui[6] == "capuche" else .064, col, .05); D.rond(tuple(b + u * .020), .056, col, .075)
def cendre(graine, ton=(.60, .57, .62)):
    """aplat de pierre grise : les couleurs ne gardent que leur clarte, avec un grain fin"""
    def f(t):
        A = np.asarray(t).astype(float); y = (A[..., :3] @ np.array([.30, .59, .11])) / 255; g = np.random.default_rng(graine).normal(0, .018, y.shape); v = np.clip(.30 + .78 * y + g, 0, 1); h = np.linspace(1.08, .78, A.shape[0])[:, None]; A[..., :3] = np.clip(v * h, 0, 1)[..., None] * np.array(ton) * 1.5 * 255 * .78; return Image.fromarray(np.clip(A, 0, 255).astype(np.uint8))
    return f
GRIS = [("robe", "capuche"), ("tunique", None), ("robe", "chignon"), ("robe", None), ("tunique", None), ("tunique", "chapeau"), ("robe", "capuche"), ("tunique", None)]
# ---- scene 4 : le cortege. Robes claires, pas lent
AMES = [(1.74, "robe", (226, 212, 186), (196, 150, 92), 1, (70, 54, 48), "capuche", "lanterne"), (1.68, "robe", (214, 196, 176), (176, 128, 150), 0, (150, 140, 134), "chignon", None), (1.78, "robe", (200, 168, 180), (232, 214, 176), 3, (40, 32, 34), None, "lanterne"), (1.70, "robe", (232, 222, 204), (200, 164, 96), 2, (96, 70, 52), "capuche", "offrande")]
FIGURES = [(1.66, "robe", (212, 184, 142), (52, 92, 108), 1, (206, 200, 196), "capuche", None), (1.72, "tunique", (142, 62, 48), (214, 168, 84), 3, (38, 28, 32), "chignon", None), (1.82, "robe", (82, 92, 112), (128, 132, 144), 2, (150, 148, 150), "capuche", "lanterne")]      # Naem, Ilvane, Teour
def pas_lent(f, objet):
    J = marche(f); A = .68      # petits pas, buste un peu penche
    J["pieds"] = [(x, y * A, .042 + (z - .042) * .55) for x, y, z in J["pieds"]]; J["mains"] = [(x, .045 + (y - .045) * .45, z) for x, y, z in J["mains"]]; d = .006 * S_(4 * PI * f)
    if objet == "lanterne": J["mains"][1] = (-.105, .205, .790 + d); J["tete"] = (0, .030, J["tete"][2])
    if objet == "offrande": J["mains"] = [(.060, .215, .690 + d), (-.060, .215, .690 + d)]; J["tete"] = (0, .034, J["tete"][2] - .004)
    return J
def grande_lanterne(D, M_):
    x, y, z = M_; D.os((x, y, z), (x, y, z - .035), .005, .005, CUIR, .06); D.etoffe([((x, y, z - .030), .010, .010), ((x, y, z - .052), .040, .040), ((x, y, z - .060), .040, .040)], OR, .08, False); D.etoffe([((x, y, z - .062), .030, .030), ((x, y, z - .125), .030, .030)], (255, 226, 150), .078, False); D.rond((x, y, z - .094), .021, (255, 250, 218), .09); D.etoffe([((x, y, z - .124), .038, .038), ((x, y, z - .136), .038, .038), ((x, y, z - .150), .012, .012)], OR, .081, False)
def planche_cortege(im):
    xs = [round(i * 204.8) for i in range(21)]; ys = [round(i * 409.6) for i in range(11)]
    for h, qui in enumerate(AMES):
        for vue in range(5):
            for f in range(10):
                c, r = (h % 2) * 10 + f, (h // 2) * 5 + vue; D = Dessin(im, xs[c], ys[r], xs[c + 1] - xs[c], ys[r + 1] - ys[r], vue * PI / 4, qui[0]); J = pas_lent(f / 10, qui[7]); D.dx = (-.045 if qui[7] else 0) * S_(vue * PI / 4); habitant(D, qui[:7] + (None,), J)
                if qui[7] == "lanterne": grande_lanterne(D, J["mains"][1])
                if qui[7] == "offrande": y, z = J["mains"][0][1], J["mains"][0][2]; D.etoffe([((0, y + .01, z + .045), .075, .075), ((0, y + .01, z + .005), .035, .035)], OR, .09, False); D.rond((0, y + .01, z + .050), .030, (255, 236, 190), .085)
                D.fini()
def planche_recueil(im):
    C = 512; place = lambda i: (i % 8 * C, i // 8 * C)
    for vue in range(5):
        for p in range(6): D = Dessin(im, *place(vue * 6 + p), C, C, vue * PI / 4, 1.72); D.dx = -.10 * S_(vue * PI / 4); genoux(D, AMES[1], (1 - C_(PI * p / 5)) / 2); D.fini()
    for k, qui in enumerate(FIGURES):
        for vue in range(5):
            for f in range(2):
                D = Dessin(im, *place(30 + k * 10 + vue * 2 + f), C, C, vue * PI / 4, qui[0]); J = fige(("mains_jointes", "main_au_coeur", "bras_bas")[k], .1 * f); J["tete"] = (0, .012, .912 + .003 * f)
                if k == 2: J["mains"][1] = (-.155, .16, .700)
                habitant(D, qui[:7] + (None,), J)
                if k == 2: grande_lanterne(D, J["mains"][1])
                D.fini()
def planche_figes(k):
    def f_(im):
        for r, nom in enumerate(FIGES):
            if r // 4 != k: continue
            ten, co = GRIS[r]; g = 120 + 14 * (r % 4); qui = (1.20 if nom == "enfant" else 1.66 + .03 * (r % 5), ten, (g, g, g), (g + 42,) * 3, 0, (78, 78, 78), co, None)
            for vue in range(5):
                for f in range(POSES):
                    i = r % 4 * 32 + vue * POSES + f; D = Dessin(im, i % 16 * 256, i // 16 * 512, 256, 512, vue * PI / 4, qui[0]); D.teinte = cendre(r * 5 + vue); q = f / (POSES - 1)
                    if nom == "genoux": D.dx = .04 * S_(vue * PI / 4); genoux(D, qui, .10 + .26 * (1 - C_(PI * q)) / 2, 0)
                    else: D.dx = -.14 * S_(vue * PI / 4) if nom == "console" else 0; habitant(D, qui, fige(nom, (1 - C_(PI * q)) / 2), False)
                    D.fini()
    return f_
# ---- fin « rester » : ils saluent. Naem, Ilvane et Teour d'abord, puis cinq habitants
ACCUEIL = [FIGURES[0], FIGURES[1], FIGURES[2][:7] + (None,), H[1], H[2], H[3], H[5], H[6]]
def salut(k, f):
    """f de 0 (bras le long du corps) a 1. Un sur deux pose la main sur le coeur et s'incline ; les autres levent la paume, a hauteur d'epaule"""
    f = f * f * (3 - 2 * f); m = lambda a, b: a + (b - a) * f; M = lambda a, b: tuple(m(x, y) for x, y in zip(a, b)); c = S_(f * PI); J = dict(hanche=(0, 0, .478), epaules=(0, .01, .80), tete=(0, .036, .912), pieds=[(.062, .03, .042), (-.062, -.02, .042)], mains=[(.140, .05, .49), (-.140, .05, .49)], ouverte=True)
    if k % 2 == 0: J["mains"][0] = M((.140, .05, .49), (-.020, .110, .722)); J["mains"][0] = (J["mains"][0][0] + .05 * c, J["mains"][0][1] + .05 * c, J["mains"][0][2]); J["epaules"] = (0, m(.01, .045), m(.80, .788)); J["tete"] = (0, m(.036, .075), m(.912, .884))
    else: J["mains"][1] = M((-.140, .05, .49), (-.200, .060, .945)); J["dev"] = {-1: M((-.5, -1, -.4), (-1, -.1, -.75))}; J["mains"][1] = (J["mains"][1][0] - .03 * c, J["mains"][1][1] + .07 * c, J["mains"][1][2]); J["tete"] = (0, m(.036, .046), m(.912, .906))
    return J
def planche_salut(im):
    # dx : decale chacun du cote oppose a son geste, pour que le coude leve tienne dans la case
    for k, qui in enumerate(ACCUEIL):
        for f in range(16): D = Dessin(im, f * 256, k * 512, 256, 512, 0, qui[0]); D.dx = .060 if k % 2 else -.012; habitant(D, qui[:7] + (None,), salut(k, f / 15)); D.fini()
if __name__ == "__main__":
    def ferme(im, nom):
        A = np.asarray(im).copy(); A[A[..., 3] < 8, :3] = (110, 90, 100); Image.fromarray(A).save(os.path.join(OUT, nom), optimize=True); print(nom)
    quoi = sys.argv[1:] or ["S2", "S3", "S4", "S5"]
    for s_, nom, f in (("S3", "S3_Figes_A", planche_figes(0)), ("S3", "S3_Figes_B", planche_figes(1)), ("S4", "S4_Cortege", planche_cortege), ("S4", "S4_Recueil", planche_recueil), ("S5", "S5_Salut", planche_salut)):
        if s_ in quoi: im = Image.new("RGBA", (4096, 4096)); f(im); ferme(im, nom + ".png")
    if "S2" not in quoi: sys.exit()
    for t in range(2):
        im = Image.new("RGBA", (4096, 4096)); xs = [round(i * 204.8) for i in range(21)]; ys = [round(i * 409.6) for i in range(11)]
        for h in range(4):
            qui = H[t * 4 + h]
            for vue in range(5):
                for f in range(10): c, r = (h % 2) * 10 + f, (h // 2) * 5 + vue; D = Dessin(im, xs[c], ys[r], xs[c + 1] - xs[c], ys[r + 1] - ys[r], vue * PI / 4, qui[0]); habitant(D, qui, marche(f / 10, qui[7] == "canne", qui[0] < 1.4)); D.fini()
        ferme(im, "Commun_Marche_%s.png" % "AB"[t])
    im = Image.new("RGBA", (4096, 4096)); QG = [H[6], H[0], (1.72, "tunique", (196, 170, 126), (168, 70, 60), 1, (48, 36, 34), "chapeau", None), (1.74, "tunique", (92, 118, 138), (224, 202, 160), 0, (90, 60, 42), None, None), (1.68, "robe", (150, 84, 104), (226, 200, 150), 3, (44, 32, 32), "chignon", None), (1.74, "tunique", (96, 72, 124), (222, 176, 96), 2, (60, 42, 36), "chapeau", None), H[5], (1.62, "robe", (140, 132, 120), (150, 96, 70), 0, (190, 184, 178), None, None)]
    VUE = [PI / 4, PI / 4, 0, PI / 3, PI / 3, PI / 6, PI / 6, PI / 3]
    for r, nom in enumerate(GESTES):
        qui = QG[r][:7] + (None,)
        for f in range(16):
            D = Dessin(im, f * 256, r * 512, 256, 512, VUE[r], qui[0]); J = geste(nom, f / 16); D.dx = {'assis_boit': -.13, 'assis_parle': -.15, 'parle': -.05, 'graines': -.13, 'vendeur': .02}.get(nom, 0); habitant(D, qui, J)
            if J.get("tasse"): x, y, z = J["tasse"]; D.etoffe([((x, y + .02, z + .035), .024, .024), ((x, y + .02, z - .015), .018, .018)], (226, 206, 170), .5, False)
            if J.get("luth"): D.etoffe([((-.030, .125, .655), .028, .03), ((-.060, .125, .615), .066, .03), ((-.080, .125, .555), .082, .03), ((-.085, .125, .500), .050, .03)], (176, 110, 56), .062, False); D.os((-.03, .13, .62), (.205, .15, .715), .013, .011, (110, 70, 44), .063); D.rond((-.070, .14, .570), .020, (70, 44, 34), .064)
            if J.get("graines") is not None and .12 < J["graines"] < .62:
                q = (J["graines"] - .12) / .5; [D.rond((-.12 + .03 * (i % 3 - 1), .27 + .06 * q + .012 * i, .66 - .60 * q * q - .01 * i), .008, (226, 190, 110), .6) for i in range(5)]
            D.fini()
    ferme(im, "Commun_Gestes.png")
