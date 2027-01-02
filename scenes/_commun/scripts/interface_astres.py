# Interface « Astres » (proposition 22) : menus, annonces, dialogues, bulles. Usage : python3 interface_astres.py [ciels dialogue astres gestes plans rouleau]
#   Interface_Ciel_Menu, _Scenes, _Message, _Annonce : 1280 x 800, fond de brume ; 1200 x 750 unites de dessin, origine au centre
#   Interface_Orbites_ (memes noms) et Interface_Etoiles : plans separes, pour la profondeur
#   Interface_Dialogue : plaque a bords nets et disque du portrait ; _Etoiles et _Orbite : plans separes ; 680 x 276 unites
#   Interface_Astres   : 2 x 2 cases : planete, planete visee, halo, anneau
#   Interface_Mondes   : 2 x 2 cases : les quatre scenes, posees sur une sphere
#   Interface_Plans    : 4 cases de 512 x 640, dessins de l'architecte (scene 2)
#   Interface_Rouleau  : 1380 x 882, le premier grand anneau d'Ilvane, dessine sur une nappe (scene 2, plan a derouler)
#   Interface_Gestes   : 4 x 4 cases : une planete et une icone par geste (ordre : ICONES)
import os, math, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, "../textures"); PROP = os.path.join(ICI, "../propositions"); UNITY = os.path.join(ICI, "../../../unity/jeu-contemplatif-eva/Assets/EVA/Textures")
NUIT, VIO, ORB = (20, 10, 48), (150, 84, 255), (232, 200, 150); AMBRE = ((244, 172, 84), (150, 70, 40)); MAUVE, TERNE, VIF = ((120, 74, 190), (40, 20, 84)), ((120, 84, 176), (40, 20, 84)), ((176, 118, 250), (52, 24, 110)); K = 2
ICONES = ["paume", "index", "tape", "saisir", "tourner", "lire", "oeil", "pas", "jumelles", "passer"]; CODES = dict(paume=0xe298, index=0xe29a, tape=0xec90, tourner=0xe094, oeil=0xe220, pas=0xea88, lire=0xe8f2, jumelles=0xea64)
MONDES = ["temple_terre", "cite", "lune", "temple_air"]


class Ciel:
    """Dessin en unites, origine au centre, y vers le haut ; suréchantillonne, puis reduit a la taille de l'image."""
    def __init__(s, l, h, w): s.l, s.h, s.w = l, h, w; s.k = w / l * K; s.im = Image.new("RGBA", (round(l * s.k), round(h * s.k)), NUIT + (0,)); s.r = np.random.default_rng(8)
    def p(s, x, y): return (s.l / 2 + x) * s.k, (s.h / 2 - y) * s.k
    def calque(s, f, flou=0, fond=(0, 0, 0)):
        g = Image.new("RGBA", s.im.size, tuple(fond) + (0,)); f(ImageDraw.Draw(g)); s.im.alpha_composite(g.filter(ImageFilter.GaussianBlur(flou * s.k)) if flou else g)
    def boite(s, x, y, a, b): X, Y = s.p(x, y); return [X - a * s.k, Y - b * s.k, X + a * s.k, Y + b * s.k]
    def brume(s, x, y, a, b, n=110):
        s.calque(lambda d: d.ellipse(s.boite(x, y, a, b), fill=(22, 11, 52, 246)), 20, (22, 11, 52)); s.calque(lambda d: d.ellipse(s.boite(x - a * .17, y + b * .2, a * .52, b * .55), fill=(84, 40, 150, 90)), 48, (84, 40, 150)); s.etoiles(n, lambda: (lambda u, v: (x + a * v * math.cos(u), y + b * v * math.sin(u)))(s.r.uniform(0, 6.28), s.r.uniform(.42, .88) ** .5))
    def etoiles(s, n, ou):
        for _ in range(n): x, y = ou(); q = s.r.choice([1., 1.3, 1.9]); s.calque(lambda d: d.ellipse(s.boite(x, y, q, q), fill=(255, 240, 255, int(s.r.uniform(110, 235)))), 0, (255, 240, 255))
    def orbite(s, x, y, a, b, e=2.2, al=170, rot=0.):
        u = np.radians(np.linspace(0, 360, 300)); q = [s.p(x + a * math.cos(t) * math.cos(rot) - b * math.sin(t) * math.sin(rot), y + a * math.cos(t) * math.sin(rot) + b * math.sin(t) * math.cos(rot)) for t in u]
        s.calque(lambda d: d.line(q, fill=VIO + (110,), width=round((e + 4) * s.k), joint="curve"), 4, VIO); s.calque(lambda d: d.line(q, fill=ORB + (al,), width=round(e * s.k), joint="curve"), 0, ORB)
    def astre(s, x, y, r, tons, graine=1): m = sphere(round(2 * r * s.k), tons, graine); X, Y = s.p(x - r, y + r); s.im.alpha_composite(m, (round(X), round(Y))) if X >= 0 and Y >= 0 and X + m.width <= s.im.width and Y + m.height <= s.im.height else s.im.paste(Image.alpha_composite(s.im.crop((round(X), round(Y), round(X) + m.width, round(Y) + m.height)), m), (round(X), round(Y)))
    def estomper(s, cote, bas=0):      # les orbites s'effacent avant le bord de l'image au lieu d'etre coupees net
        h, w = s.im.height, s.im.width; x = np.minimum(np.arange(w), np.arange(w)[::-1]) / (cote * s.k); y = np.arange(h)[::-1] / (bas * s.k) if bas else np.ones(h); m = np.clip(x, 0, 1)[None] * np.clip(y, 0, 1)[:, None]; s.im.putalpha(Image.fromarray((np.asarray(s.im.getchannel("A")) * m * m * (3 - 2 * m)).astype(np.uint8)))
    def sauver(s, nom): enregistrer(s.im.resize((s.w, round(s.h * s.w / s.l)), Image.LANCZOS), nom)


def sphere(n, tons, graine=1, vue=None):
    """Planete en volume : bandes larges, ou la vue d'une scene posee sur la sphere ; lisere violet."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); u, v = (x + .5) / n * 2 - 1, (y + .5) / n * 2 - 1; q = np.sqrt(u * u + v * v); z = np.sqrt(np.clip(1 - q * q, 0, 1)); l = np.clip(-.5 * u - .55 * v + .67 * z, 0, 1)
    if vue is None: k = .5 + .5 * np.sin(v * 7 + u * 1.5 + graine + .8 * np.sin(u * 4 + graine * 2)); k = (np.round(k * 3) / 3)[..., None]; a, b = (np.array(t, np.float32) for t in tons); c = a * k + (a * .62 + b * .38) * (1 - k); c = c * (.34 + .86 * l)[..., None]
    else: h = vue.shape[0]; g = .62 + .38 * (1 - z); j = lambda t: np.clip((t * g + 1) / 2 * (h - 1), 0, h - 1).astype(int); c = vue[j(v), j(u)] * (.5 + .68 * l)[..., None]
    f = ((1 - z) ** 3)[..., None]; c = c * (1 - f * .6) + np.array([196, 140, 255], np.float32) * f * .6; return Image.fromarray(np.dstack([np.clip(c, 0, 255), np.clip((1 - q) * n / 2 + .5, 0, 1) * 255]).astype(np.uint8), "RGBA")


def enregistrer(im, nom):
    for d in (OUT, UNITY): im.save(f"{d}/{nom}.png", optimize=True)
    print(nom, im.size)


# ---------------------------------------------------------------- les fonds. Memes reperes que Menu.cs et Bandeau.cs
def ciels():
    """Chaque fond est fait de trois plans, places a des profondeurs differentes dans le jeu : etoiles au loin, brume, puis orbites et planetes."""
    f = lambda: Ciel(1200, 750, 1280)
    e = f(); e.etoiles(210, lambda: (lambda u, v: (470 * v * math.cos(u), 285 * v * math.sin(u)))(e.r.uniform(0, 6.28), e.r.uniform(.02, .9) ** .5)); e.sauver("Interface_Etoiles")
    a = f(); a.brume(20, 0, 455, 312, 30); a.sauver("Interface_Ciel_Menu"); a = f(); [a.orbite(-210, -15, r, r, al=v) for r, v in ((92, 90), (150, 120), (212, 220))]; a.astre(-210, -15, 52, AMBRE, 3); a.sauver("Interface_Orbites_Menu")
    b = f(); b.calque(lambda q: q.ellipse(b.boite(0, -95, 535, 190), fill=(22, 11, 52, 246)), 20, (22, 11, 52)); b.brume(0, 0, 520, 312, 36); b.estomper(110); b.sauver("Interface_Ciel_Scenes"); b = f(); b.orbite(0, -525, 760, 560, 2.5); b.orbite(0, -525, 840, 690, 1.5, 80); b.estomper(110); b.sauver("Interface_Orbites_Scenes")
    c = f(); c.brume(0, 0, 470, 318, 26); c.sauver("Interface_Ciel_Message"); c = f(); c.orbite(0, 0, 470, 330, rot=.06); c.astre(-385, 175, 44, AMBRE, 3); c.astre(402, -150, 30, MAUVE, 2); c.sauver("Interface_Orbites_Message")
    d = f(); d.brume(0, 20, 500, 300, 40); d.estomper(110, 60); d.sauver("Interface_Ciel_Annonce"); d = f(); [d.orbite(0, -255, *q) for q in ((300, 170, 3, 220), (390, 208, 2, 130), (640, 490, 2, 90))]; d.astre(0, -255, 78, AMBRE, 3); [d.astre(300 * math.cos(math.radians(t)), -255 + 170 * math.sin(math.radians(t)), 17, ((96, 74, 130), (40, 20, 84)), q) for q, t in enumerate((148, 112, 68, 32))]; d.estomper(110, 60); d.sauver("Interface_Orbites_Annonce")


def dialogue():
    """Plaque des figures : bords nets, aucun flou. Trois plans, pour la profondeur : plaque, etoiles, orbite. Repere du dessin : centre de l'image."""
    f = lambda: Ciel(680, 276, 1020); CX = 193
    t = f(); X0, Y0 = t.p(-334, 84); X1, Y1 = t.p(CX, -106); t.calque(lambda d: d.rounded_rectangle([X0, Y0, X1, Y1], 54 * t.k, fill=(24, 12, 56, 255), corners=(True, False, False, True)), 0, (24, 12, 56)); t.calque(lambda d: d.ellipse(t.boite(CX, 3, 120, 120), fill=(92, 52, 164, 255)), 0, (92, 52, 164)); t.sauver("Interface_Dialogue")
    e = f(); [e.etoiles(n, lambda: (e.r.uniform(x0, x1), e.r.uniform(y0, y1))) for n, x0, x1, y0, y1 in ((8, -280, 50, 70, 74), (7, -280, 60, -96, -91), (4, 20, 60, 36, 62), (3, -322, -312, -60, 40))]; e.sauver("Interface_Dialogue_Etoiles")      # jamais sous le nom ni sous le texte
    o = f(); u = np.radians(np.linspace(0, 360, 200)); o.calque(lambda d: d.line([o.p(CX + 138 * math.cos(q), 3 + 128 * math.sin(q)) for q in u], fill=ORB + (255,), width=round(2.6 * o.k), joint="curve"), 0, ORB); o.astre(70, 62, 15, AMBRE, 3); o.sauver("Interface_Dialogue_Orbite")


def astres():
    n = 512; im = Image.new("RGBA", (2 * n, 2 * n), VIO + (0,)); r = round(n * .47); [im.alpha_composite(sphere(2 * r, q, g), (i * n + n // 2 - r, n // 2 - r)) for i, (q, g) in enumerate(((TERNE, 2), (VIF, 1)))]
    y, x = np.mgrid[:n, :n]; q = np.hypot(x - n / 2 + .5, y - n / 2 + .5) / (n / 2); R = .6; f = np.where(q < R, 1, np.exp(-((q - R) / .09)) * .75 + np.exp(-((q - R) / .022)) * .25) * np.clip((1 - q) / .12, 0, 1); h = np.full((n, n, 4), 255, np.uint8); h[..., :3] = (188, 120, 255); h[..., 3] = np.clip(f, 0, 1) * 255; im.paste(Image.fromarray(h), (0, n))      # halo : la planete fait .6 de la case
    g = Image.new("RGBA", (n * 3, n * 3), ORB + (0,)); u = np.radians(np.linspace(-8, 188, 200)); a, b, t = n * 1.42, n * .31, .28; ImageDraw.Draw(g).line([(n * 1.5 + a * math.cos(v) * math.cos(t) + b * math.sin(v) * math.sin(t), n * 1.5 - a * math.cos(v) * math.sin(t) + b * math.sin(v) * math.cos(t)) for v in u], fill=ORB + (255,), width=36, joint="curve"); im.paste(g.resize((n, n), Image.LANCZOS), (n, n)); enregistrer(im, "Interface_Astres")
    im = Image.new("RGBA", (2 * n, 2 * n), (40, 24, 80, 0))
    for k, nom in enumerate(MONDES):
        v = Image.open(f"{PROP}/fonds/{nom}.jpg").convert("RGB"); w, h = v.size; v = v.crop((int(w * .1), int(h * .05), int(w * .9), int(h * .66))); h = v.height; v = v.crop(((v.width - h) // 2, 0, (v.width + h) // 2, h)).resize((n, n), Image.LANCZOS); im.alpha_composite(sphere(2 * r, None, vue=np.asarray(v, np.float32)), (k % 2 * n + n // 2 - r, k // 2 * n + n // 2 - r))
    enregistrer(im, "Interface_Mondes")


def gestes():
    n = 256; im = Image.new("RGBA", (4 * n, 4 * n), (70, 40, 120, 0)); r = round(n * .47)
    for k, nom in enumerate(ICONES):
        c = Image.new("RGBA", (n, n), (70, 40, 120, 0)); c.alpha_composite(sphere(2 * r, AMBRE if nom == "passer" else ((132, 82, 210), (52, 26, 104)), 3 if nom == "passer" else 1), (n // 2 - r, n // 2 - r)); q = n * 2; m = Image.new("L", (q, q)); d = ImageDraw.Draw(m)
        if nom == "saisir":      # une paume qui porte un objet
            s = int(q * .60); z = Image.new("L", (s, s)); e = ImageDraw.Draw(z); e.text((s / 2, s / 2), chr(0xea4e), font=ImageFont.truetype(PROP + "/polices/Phosphor-Bold.ttf", s), fill=255, anchor="mm"); e.rectangle([0, 0, s, s * .44], fill=0); e.rectangle([s * .53, 0, s, s * .575], fill=0); u, v, w = s * .60, s * .27, s * .20; e.polygon([(u, v - w), (u + w * .8, v), (u, v + w), (u - w * .8, v)], fill=255); m.paste(z, ((q - s) // 2, (q - s) // 2))
        elif nom != "passer": d.text((q / 2, q / 2), chr(CODES[nom]), font=ImageFont.truetype(PROP + "/polices/Phosphor-Fill.ttf", int(q * .58)), fill=255, anchor="mm")
        o = Image.new("RGBA", (q, q), (30, 12, 64, 255)); o.putalpha(m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .7))); i = Image.new("RGBA", (q, q), (255, 250, 255, 255)); i.putalpha(m)
        for w in (o, i): c.alpha_composite(w.resize((n, n), Image.LANCZOS))
        im.paste(c, (k % 4 * n, k // 4 * n))
    enregistrer(im, "Interface_Gestes")


def plans():
    """Quatre dessins de l'architecte, en blanc : la ville vue d'en haut, une tour et ses fenetres, une note, le trait vers la lune. Unity les teinte."""
    w, h, q = 512, 640, 2; im = Image.new("RGBA", (4 * w, h), (255, 255, 255, 0)); r = np.random.default_rng(4)
    def signe(d, x, y, t, e): a = int(r.integers(0, 4)) * 90 + 35; d.arc([x - t, y - t, x + t, y + t], a, a + 290, fill=255, width=e); (r.random() < .5) and d.ellipse([x - t * .22, y - t * .22, x + t * .22, y + t * .22], fill=255)
    def ville(d, W, H):
        cx, cy = W * .5, H * .56; [d.arc([cx - R, cy - R, cx + R, cy + R], a, a + 318, fill=255, width=7) for R, a in ((70, 20), (150, 80), (235, 200), (330, 130), (430, 40))]
        for k in range(14): a = k * math.pi / 7 + .2; u, v = (70, 430) if k % 2 else (150, 330); d.line([cx + math.cos(a) * u, cy + math.sin(a) * u, cx + math.cos(a) * v, cy + math.sin(a) * v], fill=255, width=4)
        for k in range(110):
            a, R = r.uniform(0, 6.28), (110, 192, 282, 380)[k % 4]; x, y, t = cx + math.cos(a) * R, cy + math.sin(a) * R, r.uniform(9, 19); d.rectangle([x - t, y - t * .7, x + t, y + t * .7], outline=255, width=3)
        d.ellipse([cx - 46, 26, cx + 46, 118], outline=255, width=9); d.line([cx, 118, cx, cy - 430], fill=255, width=4); [signe(d, 90 + k * 44, H - 46, 15, 5) for k in range(9)]
    def tour(d, W, H):
        x0, x1, y0, y1 = W * .30, W * .70, H * .20, H * .90; d.rectangle([x0, y0, x1, y1], outline=255, width=7); d.arc([x0, y0 - (x1 - x0) / 2, x1, y0 + (x1 - x0) / 2], 180, 360, fill=255, width=7); d.line([W * .5, y0 - (x1 - x0) / 2, W * .5, H * .03], fill=255, width=6); d.line([W * .1, y1, W * .9, y1], fill=255, width=6)
        for j in range(13):
            for i in range(5):
                x, y = x0 + (i + .5) * (x1 - x0) / 5, y0 + (j + .6) * (y1 - y0) / 13.4; b = [x - 20, y - 22, x + 20, y + 22]; d.rounded_rectangle(b, 18, outline=255, width=4, corners=(True, True, False, False)); d.ellipse([x - 8, y - 6, x + 8, y + 10], fill=255)
        [d.line([x1 + 24, y0 + k * 110, x1 + 90, y0 + k * 110], fill=255, width=4) for k in range(9)]; [signe(d, x1 + 126, y0 + k * 110, 14, 5) for k in range(9)]
    def note(d, W, H):
        d.rounded_rectangle([W * .08, H * .16, W * .92, H * .84], 30, outline=255, width=8); [signe(d, W * .18 + k * W * .107, H * (.32 + .17 * j), 32, 9) for j in range(3) for k in range((7, 6, 4)[j])]; d.line([W * .16, H * .76, W * .62, H * .74], fill=255, width=9)
    def lune(d, W, H):
        d.ellipse([W * .60, H * .06, W * .88, H * .06 + W * .28], outline=255, width=10); d.ellipse([W * .68, H * .06 + W * .07, W * .76, H * .06 + W * .15], outline=255, width=6); d.arc([W * .22 - 60, H * .80 - 60, W * .22 + 60, H * .80 + 60], 300, 240, fill=255, width=10)
        for k in range(9): x = W * .08 + k * W * .085; t = 30 + 22 * (k * 5 % 4); d.rectangle([x, H * .90 - t, x + W * .06, H * .90], outline=255, width=6)
        a, b = (W * .24, H * .74), (W * .67, H * .25); [d.line([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[0] + (b[0] - a[0]) * (t + .055), a[1] + (b[1] - a[1]) * (t + .055)], fill=255, width=12) for t in np.linspace(0, .94, 11)]; [signe(d, W * .62 + k * 74, H * .62, 27, 9) for k in range(4)]
    for k, f in enumerate((ville, tour, note, lune)):
        m = Image.new("L", (w * q, h * q)); f(ImageDraw.Draw(m), w * q, h * q); m = ImageChops.lighter(m, m.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * .9))).resize((w, h), Image.LANCZOS); c = Image.new("RGBA", (w, h), (255, 255, 255, 255)); c.putalpha(m); im.paste(c, (k * w, 0))
    enregistrer(im, "Interface_Plans")


def rouleau():
    """Nappe de lin, encre brune, tache de vin : un anneau dessine en une soiree, avec ses mesures et les gens de la table pour l'echelle."""
    W, H, q = 1380, 882, 2; r = np.random.default_rng(12); w, h = W * q, H * q; y, x = np.mgrid[0:h, 0:w].astype(np.float32); g = np.array(Image.fromarray((r.random((h // 24, w // 24)) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    f = .93 + .05 * g + .022 * np.sin(x * math.pi / 4) * np.sin(y * math.pi / 4) - .10 * np.clip((np.maximum(abs(x / w - .5), abs(y / h - .5)) - .42) / .08, 0, 1); im = Image.fromarray(np.clip(np.array([222, 199, 158], np.float32) * f[..., None], 0, 255).astype(np.uint8)).convert("RGBA")
    def encre(c, al, flou, d_): m = Image.new("L", (w, h)); d_(ImageDraw.Draw(m)); m = m.filter(ImageFilter.GaussianBlur(flou)) if flou else m; z = Image.new("RGBA", (w, h), c + (0,)); z.putalpha(m.point(lambda v: int(v * al))); im.alpha_composite(z)
    def main_(d, pts, e):      # trait a la main : il tremble un peu et change d'epaisseur
        for a, b in zip(pts, pts[1:]): n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 14)); p = [(a[0] + (b[0] - a[0]) * t + r.normal(0, 1.1), a[1] + (b[1] - a[1]) * t + r.normal(0, 1.1)) for t in np.linspace(0, 1, n)]; d.line(p, fill=255, width=max(1, round(e * r.uniform(.8, 1.2))), joint="curve")
    arc = lambda cx, cy, R, a, b, e=1.: [(cx + R * e * math.cos(t), cy + R * math.sin(t)) for t in np.radians(np.linspace(a, b, 90))]
    def signe(d, X, Y, t, e): a = int(r.integers(0, 4)) * 90 + 35; main_(d, arc(X, Y, t, a, a + 290), e); (r.random() < .5) and d.ellipse([X - t * .22, Y - t * .22, X + t * .22, Y + t * .22], fill=255)
    encre((112, 26, 52), .46, 5, lambda d: (d.ellipse([w * .47 - 170, h * .49 - 170, w * .47 + 170, h * .49 + 170], outline=255, width=28), d.ellipse([w * .47 - 142, h * .49 - 146, w * .47 + 138, h * .49 + 140], fill=62), [d.ellipse([X, Y, X + t, Y + t], fill=200) for X, Y, t in ((w * .565, h * .62, 34), (w * .60, h * .66, 20), (w * .80, h * .80, 24), (w * .385, h * .68, 16))]))
    cx, cy = w * .45, h * .47
    def dessin(d):
        for R, e, a in ((610, 11, 96), (560, 6, 100), (470, 5, 84)): main_(d, arc(cx, cy, R, a, a + 352), e)
        for k in range(24): t = math.radians(k * 15 + 4); main_(d, [(cx + math.cos(t) * 560, cy + math.sin(t) * 560), (cx + math.cos(t) * 610, cy + math.sin(t) * 610)], 5); k % 3 == 0 and main_(d, [(cx + math.cos(t) * 470, cy + math.sin(t) * 470), (cx + math.cos(t) * 560, cy + math.sin(t) * 560)], 4)
        main_(d, [(cx - 760, cy + 690), (cx + 800, cy + 684)], 8); [main_(d, [(cx + s * 250, cy + 560), (cx + s * 330, cy + 690)], 9) for s in (-1, 1)]; [main_(d, [(cx + s * 120, cy + 604), (cx + s * 130, cy + 690)], 7) for s in (-1, 1)]
        for X, k in ((-640, 1.), (-590, .82), (-520, 1.05)): X += cx; Y = cy + 688; d.ellipse([X - 11 * k, Y - 92 * k, X + 11 * k, Y - 70 * k], fill=255); main_(d, [(X, Y - 70 * k), (X, Y - 30 * k), (X - 12, Y)], 6); main_(d, [(X, Y - 30 * k), (X + 12, Y)], 6); main_(d, [(X - 20, Y - 40 * k), (X, Y - 62 * k), (X + 22, Y - 78 * k)], 5)      # trois convives, bras leves
        main_(d, [(cx - 610, cy - 690), (cx + 610, cy - 690)], 4); [main_(d, [(cx + s * 610, cy - 712), (cx + s * 610, cy - 668)], 5) for s in (-1, 1)]; [signe(d, cx - 70 + k * 70, cy - 738, 22, 6) for k in range(3)]
        for j in range(5): [signe(d, w * .80 + k * 74, h * .12 + j * 92, 25, 6) for k in range((6, 5, 6, 3, 5)[j])]
        main_(d, [(w * .79, h * .12 + 395), (w * .955, h * .12 + 388)], 7); main_(d, [(w * .795, h * .17), (cx + 590, cy - 190)], 4)
    encre((62, 34, 26), .88, 1.2, dessin)
    encre((112, 52, 196), .95, 2, lambda d: (main_(d, arc(cx, cy, 515, 20, 372), 15), [main_(d, [(cx + math.cos(t) * 60, cy + math.sin(t) * 60), (cx + math.cos(t) * 400, cy + math.sin(t) * 400)], 4) for t in np.radians(np.arange(0, 360, 45))], d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=255)))
    encre((90, 60, 40), .20, 9, lambda d: [d.line([(w * k, 0), (w * k + 6, h)], fill=255, width=14) for k in (.25, .5, .75)]); enregistrer(im.convert("RGB").resize((W, H), Image.LANCZOS), "Interface_Rouleau")


if __name__ == "__main__":
    import sys; [globals()[f]() for f in sys.argv[1:] or ("ciels", "dialogue", "astres", "gestes", "plans", "rouleau")]
