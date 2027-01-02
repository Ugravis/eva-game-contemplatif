# Noms et icones du jeu, tour 1. Usage : python3 propositions_icones.py [A B C D E F planche]
# Ecrit Icone_*.png (1024 x 1024, sans texte ni transparence) et 0_Comparatif.jpg dans propositions/noms_icones_1/
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
ICI = os.path.dirname(os.path.abspath(__file__)); PROP = os.path.join(ICI, "../propositions"); OUT = os.path.join(PROP, "noms_icones_1")
N, S = 1024, 2048
VIO, CLAIR, AMBRE, SABLE, PIERRE, NUIT = (158, 84, 255), (226, 186, 255), (255, 186, 92), (226, 168, 104), (214, 190, 170), (18, 9, 44)
CHOIX = {
    "A": ("Avant l'écho", "Ici, la réponse a commencé avant la question.", "L'anneau brisé, et l'appel en son centre"),
    "B": ("La Quatrième Note", "Trois notes appellent, la quatrième répond.", "Trois cristaux violets, un quatrième ambré"),
    "C": ("Naëm", "Le nom de la première à avoir entendu l'appel.", "L'Écoutante, yeux fermés"),
    "D": ("Il y a quelqu'un ?", "La toute première phrase, celle qui lance tout.", "Une silhouette seule devant l'anneau"),
    "E": ("Le Cercle ouvert", "Le signe du peuple ancien : un anneau qui attend.", "Le signe gravé dans la pierre du temple"),
    "F": ("Ceux qui écoutent", "Un peuple entier, tourné vers une seule voix.", "La foule, sous l'étoile de l'appel"),
}


def degrade(*tons):
    y = np.linspace(0, 1, S); t = [a for a, _ in tons]; c = np.stack([np.interp(y, t, [k[i] for _, k in tons]) for i in range(3)], -1)
    return Image.fromarray(np.repeat(c[:, None], S, 1).astype(np.uint8))


def lueur(im, x, y, r, ton, force=1.):
    v, u = np.mgrid[:S, :S]; q = np.clip(1 - np.hypot(u - x * S, v - y * S) / (r * S), 0, 1) ** 2 * force
    return ImageChops.screen(im, Image.fromarray((q[..., None] * np.array(ton)).clip(0, 255).astype(np.uint8)))


def etoiles(im, n, graine, bas=1.):
    r = np.random.default_rng(graine); d = ImageDraw.Draw(im)
    for _ in range(n): x, y, q = r.uniform(0, S), r.uniform(0, S * bas), r.choice([2, 3, 5]); d.ellipse([x - q, y - q, x + q, y + q], fill=(235, 222, 255))


def disque(im, x, y, r, ton): ImageDraw.Draw(im).ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=ton)


class Scene:
    """Petit rendu a facettes : faces planes triees par distance. Les faces lumineuses gardent leur occlusion dans le halo."""
    def __init__(s, oeil, cible, champ, soleil=(-.5, .7, .6), jour=(255, 226, 190), ombre=(74, 46, 128)):
        s.o = np.array(oeil, float); f = np.array(cible, float) - s.o; f /= np.linalg.norm(f); d = np.cross(f, (0, 1, 0)); d /= np.linalg.norm(d)
        s.m = np.array([d, np.cross(d, f), f]); s.z = .5 / math.tan(math.radians(champ / 2)); s.l = np.array(soleil, float) / np.linalg.norm(soleil); s.j, s.b = np.array(jour) / 255, np.array(ombre) / 255; s.f = []
    def face(s, q, ton, centre, lum=False, biais=0., brume=None):
        q = np.array(q, float); n = np.cross(q[1] - q[0], q[2] - q[0]); g = np.linalg.norm(n)
        if g < 1e-9: return
        n /= g; c = q.mean(0); n = n if n @ (c - np.array(centre)) >= 0 else -n
        if n @ (s.o - c) <= 0: return
        p = (q - s.o) @ s.m.T
        if p[:, 2].min() < .05: return
        t = np.array(ton, float)
        if not lum: k = max(0, n @ s.l); t = t * (s.b * .62 + s.j * k * .95)
        prof = np.linalg.norm(s.o - c)
        if brume: a = np.clip((prof - brume[0]) / (brume[1] - brume[0]), 0, 1); t = t * (1 - a) + np.array(brume[2]) * a
        s.f.append((prof - biais, [((.5 + x / z * s.z) * S, (.5 - y / z * s.z) * S) for x, y, z in p], tuple(int(v) for v in t.clip(0, 255)), lum))
    def solide(s, faces, ton, **k): c = np.mean([p for f in faces for p in f], 0); [s.face(f, ton, c, **k) for f in faces]
    def rendre(s, fond, halo=1.):
        im = fond.copy(); g = Image.new("RGB", im.size); a, b = ImageDraw.Draw(im), ImageDraw.Draw(g)
        for _, p, t, lum in sorted(s.f, key=lambda f: -f[0]): a.polygon(p, fill=t, outline=t); b.polygon(p, fill=t if lum else (0, 0, 0))
        for r, k in ((16, .9), (54, .8), (150, .7)): im = ImageChops.screen(im, g.filter(ImageFilter.GaussianBlur(r)).point(lambda v, k=k: min(255, int(v * k * halo * (1 + r / 60)))))
        return im

    def bloc(s, a0, a1, r0, r1, z0, z1, ton, m=np.eye(3), t=(0, 0, 0), **k):
        P = lambda a, r, z: m @ np.array([r * math.cos(a), r * math.sin(a), z]) + np.array(t); p = [[P(a, r, z) for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1))] for a in (a0, a1)]
        s.solide([p[0], p[1]] + [[p[0][i], p[0][(i + 1) % 4], p[1][(i + 1) % 4], p[1][i]] for i in range(4)], ton, **k)
    def anneau(s, debut, fin, r, e, prof, ton, blocs, graine=1, inlay=.0, **k):
        """Blocs de pierre irreguliers et fil violet en facade, d'un angle a l'autre (degres)."""
        g = np.random.default_rng(graine); pas = (fin - debut) / blocs
        for i in range(blocs):
            a, b = math.radians(debut + i * pas + .5), math.radians(debut + (i + 1) * pas - .5); h = g.uniform(-.05, .09) * e * 2; v = g.uniform(.86, 1.08); q = (a + b) / 2
            for c, d in ((a, q), (q, b)): s.bloc(c, d, r, r + e + h, -prof, prof, np.array(ton) * v, **k); inlay and s.bloc(c, d, r + e * .36, r + e * .36 + inlay, prof, prof + .03, VIO, lum=True, biais=.6, **k)
    def cristal(s, x, y, z, h, l, ton, lum=False, tour=.3, n=6, **k):
        """Prisme a deux pointes ; lumineux : chaque facette garde sa propre teinte."""
        P = lambda i, c, v: (x + l * c * math.cos(i * 2 * math.pi / n + tour), y + v * h, z + l * c * math.sin(i * 2 * math.pi / n + tour)); pf = [(0, 0), (1, .24), (.9, .7), (0, 1)]; c = (x, y + h / 2, z)
        for i in range(n):
            for j in range(3):
                q = [P(i, *pf[j]), P(i + 1, *pf[j]), P(i + 1, *pf[j + 1]), P(i, *pf[j + 1])]; q = q[1:] if j == 0 else q[:3] if j == 2 else q; w = .52 + .48 * (.5 + .5 * math.cos(i * 2.1 + j * 1.3)) if lum else 1; s.face(q, np.array(ton) * w, c, lum=lum, **k)
    def tour(s, x, y, z, profil, ton, n=8, ech=1., aplat=1., rot=.2, **k):
        """Forme tournee : profil = (rayon, hauteur)."""
        P = lambda i, r, v: (x + ech * r * math.cos(i * 2 * math.pi / n + rot), y + ech * v, z + ech * aplat * r * math.sin(i * 2 * math.pi / n + rot))
        for (r0, v0), (r1, v1) in zip(profil, profil[1:]):
            for i in range(n): q = [P(i, r0, v0), P(i + 1, r0, v0), P(i + 1, r1, v1), P(i, r1, v1)]; s.face(q if r0 and r1 else q[:3] if r0 else q[1:], ton, (x, y + ech * (v0 + v1) / 2 - .3 * (v0 == v1), z), **k)
    def silhouette(s, x, y, z, t):
        """Un adulte debout, de dos : jambes ecartees, veste, bras le long du corps."""
        for c in (-1, 1): s.tour(x + c * .085, y, z, [(.05, 0), (.06, .25), (.078, .5)], t, n=6); s.tour(x + c * .172, y + .42, z, [(.028, 0), (.036, .22), (.042, .42), (.02, .5)], t, n=6)
        s.tour(x, y + .42, z, [(.155, 0), (.135, .2), (.185, .44), (.15, .51), (.045, .545), (.045, .6)], t, n=8, aplat=.6, biais=.1); s.tour(x, y + .99, z, [(0, 0), (.07, .03), (.088, .11), (.07, .2), (0, .225)], t, n=8)
    def sol(s, h, ton, x0, x1, z0, z1, n=34, **k):
        X, Z = np.linspace(x0, x1, n), np.linspace(z0, z1, n); g = np.random.default_rng(4); X2 = X[None] + g.uniform(-.3, .3, (n, n)) * (X[1] - X[0]); Z2 = Z[:, None] + g.uniform(-.3, .3, (n, n)) * (Z[1] - Z[0]); P = lambda i, j: (X2[i, j], h(X2[i, j], Z2[i, j]), Z2[i, j])
        for i in range(n - 1):
            for j in range(n - 1):
                for q in ([P(i, j), P(i, j + 1), P(i + 1, j)], [P(i + 1, j), P(i, j + 1), P(i + 1, j + 1)]): s.face(q, ton, np.mean(q, 0) - (0, 9, 0), biais=-.8, **k)


DRAPE = [(.0, 0), (.50, 0), (.44, .5), (.34, 1.15), (.36, 1.5), (.30, 1.72), (.11, 1.84), (.12, 1.9), (.19, 2.02), (.2, 2.18), (.13, 2.34), (0, 2.38)]


def A():
    f = lueur(degrade((0, (16, 8, 42)), (.6, (46, 20, 98)), (1, (92, 42, 150))), .5, .5, .62, (96, 46, 190)); etoiles(f, 130, 3)
    s = Scene((-1.5, -.9, 8.2), (0, 0, 0), 36); s.anneau(74, 394, 1.62, .62, .36, SABLE, 15, 5, inlay=.13)
    g = np.random.default_rng(6)      # eclats dans la breche
    for a, r, q in ((40, 2.35, .15), (52, 1.75, .11), (62, 2.3, .17), (57, 2.75, .08), (45, 1.45, .07)): s.cristal(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)) - q, g.uniform(-.2, .3), q * 2, q, SABLE, tour=g.uniform(0, 3), n=5)
    im = s.rendre(f); im = lueur(im, .5, .5, .24, (255, 150, 70), .9)
    c = Scene((-1.5, -.9, 8.2), (0, 0, 0), 36); c.cristal(0, -.62, 0, 1.24, .34, (255, 176, 84), lum=True); return c.rendre(im, .42)


def B():
    f = lueur(degrade((0, (14, 8, 40)), (.7, (52, 24, 110)), (1, (30, 14, 70))), .5, .62, .7, (92, 44, 180)); etoiles(f, 90, 9, .6)
    s = Scene((0, 1.3, 9), (0, .25, 0), 36)
    for i, (x, y, h) in enumerate(((-2.0, -1.55, 1.5), (-.72, -1.3, 2.1), (.6, -1.05, 2.7), (1.95, -.75, 3.3))):
        s.tour(x, y - 1.3, 0, [(.62, 0), (.56, .9), (.66, .98), (.66, 1.16), (0, 1.16)], (150, 124, 176), n=6); s.cristal(x, y + .02, 0, h, .46, (255, 168, 66) if i == 3 else (170, 92, 255), lum=True, tour=.25 + i * .5)
    return s.rendre(lueur(f, .80, .33, .42, (255, 140, 60), .55), .34)


def C():
    """Le portrait du jeu, yeux fermes : elle ecoute. Pas de disque derriere la tete : il ferait image pieuse."""
    import interface; interface.K = 4; p = interface.naem(yeux=False, large=S)
    f = degrade((0, (40, 20, 92)), (.55, (150, 76, 168)), (1, (255, 160, 120))); etoiles(f, 60, 2, .5); f = lueur(f, .5, .43, .7, (190, 110, 200), .7)
    im = f.convert("RGBA"); im.alpha_composite(p); im = im.convert("RGB"); return lueur(im, .5, .905, .34, (150, 84, 255), .8)


def D():
    f = lueur(degrade((0, (48, 24, 96)), (.4, (164, 78, 128)), (.66, (255, 168, 96)), (1, (255, 190, 120))), .5, .5, .5, (190, 90, 60), .7); etoiles(f, 60, 5, .3)
    s = Scene((0, .75, 9), (0, 1.5, 0), 40, soleil=(-.8, .45, .35)); s.sol(lambda x, z: .16 * math.sin(x * 1.1 + z * .6) + .1 * math.sin(z * 1.9) - .12 + .03 * x * x * (z < 1), SABLE, -8, 8, -5, 7.5, 40, brume=(9, 16, (240, 150, 100)))
    s.anneau(-40, 258, 1.75, .56, .36, (196, 132, 92), 14, 8, inlay=.12, t=(0, 1.72, -1)); s.silhouette(0, -.08, 2.6, (64, 34, 92)); return s.rendre(f)


def bruit(n, graine):
    r = np.random.default_rng(graine); t = np.zeros((n, n))
    for o, a in ((4, 1), (9, .6), (22, .35), (60, .2), (200, .12)): t += a * np.asarray(Image.fromarray(r.normal(size=(o, o)).astype(np.float32)).resize((n, n), Image.BICUBIC))
    return t


def E():
    v, u = np.mgrid[:S, :S] / S - .5; q = np.hypot(u, v); a = np.degrees(np.arctan2(-v, u)) % 360
    def arc(r, e, ouvert, large):      # distance au trait, bouts ronds ; ouvert : angle de la breche
        d = np.abs(q - r); hors = np.abs((a - ouvert + 180) % 360 - 180) < large
        for t in (ouvert - large, ouvert + large): w = np.hypot(u - r * math.cos(math.radians(t)), v + r * math.sin(math.radians(t))); d = np.where(hors, np.minimum(w, np.where(t < ouvert, 9, d)), d) if t < ouvert else np.where(hors, np.minimum(d, w), d)
        return d / e
    creux = np.minimum(arc(.315, .046, 42, 27), arc(.165, .030, 222, 34)); b = bruit(S, 7); g = np.random.default_rng(12); pts = g.uniform(-.6, .6, (46, 2)); pente = g.normal(0, .20, (46, 2))
    k = np.argmin(((u[..., None] - pts[:, 0]) ** 2 + (v[..., None] - pts[:, 1]) ** 2).astype(np.float32), -1); H = np.clip((creux - .55) / .45, 0, 1) * .020 + b * .0011; gy, gx = np.gradient(H * S); nx, ny = -gx + pente[k, 0], -gy + pente[k, 1]; m = np.sqrt(nx ** 2 + ny ** 2 + 1)
    l = np.clip((-.52 * nx - .58 * ny + .63) / m, 0, 1); c = (np.array(SABLE) * (.96 + .05 * b[..., None])) * (np.array([.30, .19, .36]) + np.array([.98, .86, .74]) * l[..., None]); c *= (1 - .75 * np.clip(q - .38, 0, 1))[..., None]
    im = Image.fromarray(c.clip(0, 255).astype(np.uint8)); f = np.clip((.66 - creux) / .06, 0, 1)[..., None]; coeur = np.clip(1 - creux / .6, 0, 1)[..., None]; e = np.array(VIO) * (1 - coeur) + np.array(CLAIR) * coeur
    im = Image.fromarray((np.asarray(im) * (1 - f) + e * f).astype(np.uint8)); h = Image.fromarray((np.array(VIO) * f).astype(np.uint8)); x, y = .5 + .315 * math.cos(math.radians(42)), .5 - .315 * math.sin(math.radians(42)); disque(im, x, y, .046, (255, 214, 140)); disque(h, x, y, .046, (255, 150, 60))
    for r, w in ((14, .7), (60, .8), (150, .7)): im = ImageChops.screen(im, h.filter(ImageFilter.GaussianBlur(r)).point(lambda t, w=w: int(t * w)))
    return im


def F():
    """Une foule vue de dos, chales releves, tournee vers l'etoile. Silhouette de Naem, de rang en rang."""
    import interface; interface.K = 2; m = interface.naem(visage=False, large=1024).getchannel("A").crop((0, 60, 1024, 1024))
    f = degrade((0, (16, 12, 52)), (.45, (70, 42, 138)), (.75, (190, 110, 190)), (1, (255, 180, 140))); etoiles(f, 120, 11, .5); f = lueur(f, .5, .24, .7, (150, 84, 255), 1.)
    for taille, y, pas, dec, ton in ((.19, .535, .19, .095, (140, 88, 180)), (.29, .575, .28, 0, (94, 54, 146)), (.43, .655, .46, .23, (46, 24, 90))):
        n = int(taille * S); q = m.resize((n, int(n * 964 / 1024)), Image.LANCZOS); e = np.asarray(q, float) / 255; u = max(3, n // 60); haut = e * np.clip(1 - np.roll(e, u, 0), 0, 1); haut[:u] = e[:u]
        g = np.linspace(1, .72, e.shape[0])[:, None, None]; c = np.ones((*e.shape, 3)) * np.array(ton) * g; pli = np.ones(e.shape); pli[:, n // 2:] = .84; c *= pli[..., None]; c = c * (1 - haut[..., None] * .8) + np.array((226, 170, 255)) * haut[..., None] * .8; im = Image.fromarray(c.clip(0, 255).astype(np.uint8))
        for i in range(-4, 5):
            x = .5 + i * pas + dec; h = .012 * math.sin(i * 2.7 + taille * 9); f.paste(im, (int((x - taille / 2) * S), int((y + h) * S)), q)
            for k, l in ((0, 1.), (.5, .84)): X = int((x - taille / 2) * S) + int(k * n); ImageDraw.Draw(f).rectangle([X, min(S, int((y + h) * S) + q.height - 2), X + n // 2, S], fill=tuple(int(v * .72 * l) for v in ton))
    c = Scene((0, 0, 9), (0, 0, 0), 36); c.cristal(0, .75, 0, 1.75, .42, (186, 112, 255), lum=True); return c.rendre(f, .75)


def planche():
    L, H = 2400, 2010; im = Image.new("RGB", (L, H), (18, 11, 34)); d = ImageDraw.Draw(im); P = lambda t, n="forum_Forum-Regular": ImageFont.truetype(f"{PROP}/polices/{n}.ttf", t)
    d.text((60, 42), "Noms et icônes du jeu", font=P(76), fill=(250, 240, 255)); d.text((60, 130), "Icônes et noms peuvent se combiner librement.", font=P(36), fill=(196, 170, 236))
    for i, (k, (nom, sens, img)) in enumerate(CHOIX.items()):
        x, y, n = 60 + i % 3 * 780, 220 + i // 3 * 895, 560; c = Image.open(f"{OUT}/Icone_{k}.png"); px = x
        for t in (n, 96, 48):
            m = Image.new("L", (t * 4, t * 4)); ImageDraw.Draw(m).rounded_rectangle([0, 0, t * 4 - 1, t * 4 - 1], t * .88, fill=255); im.paste(c.resize((t, t), Image.LANCZOS), (px, y + n - t), m.resize((t, t), Image.LANCZOS)); px = x + n + 26; n0 = n; n = n if t != 96 else n - 122
        d.text((x, y + 582), f"{k}.  {nom}", font=P(62), fill=(255, 250, 255)); d.text((x, y + 668), sens, font=P(33), fill=(226, 210, 248)); d.text((x, y + 714), img, font=P(29), fill=(236, 196, 140))
    im.save(f"{OUT}/0_Comparatif.jpg", quality=92)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in sys.argv[1:] or [*CHOIX, "planche"]:
        if k == "planche": planche()
        else: globals()[k]().resize((N, N), Image.LANCZOS).save(f"{OUT}/Icone_{k}.png", optimize=True)
        print(k, flush=True)
