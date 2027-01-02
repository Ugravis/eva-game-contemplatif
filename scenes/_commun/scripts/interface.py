# Images de l'interface, communes a toutes les scenes, et photo a saisir de la capsule. Usage : python3 interface.py
#   Interface_Signes   : 16 signes de la civilisation (4 x 4 cases), blancs sur fond transparent
#   Interface_Panneau  : cadre du panneau des figures, 1024 x 288
#   Interface_Menu     : fond du menu ; Interface_Annonce : annonce de scene et de zone ; Interface_Nuage : bouffee douce des particules
#   Portrait_Naem      : 2 x 2 cases : repos, bouche ouverte, yeux fermes, silhouette sans visage (ames anonymes)
#   Portrait_Ilvane, Portrait_Teour : memes cases ; Portrait_Ame : ame anonyme, une seule image
#   Interface_Lune, Interface_Fissure : voir ciels_details.py
#   S1_Photo           : recto a gauche, verso a droite
#   S1_Sortie          : panneau « SORTIE » de la capsule
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from textures import OUT, FILM, glyph, noise
K = 3; FS = "/System/Library/Fonts/Supplemental/"
ombre = lambda c, f=.74: tuple(int(max(0, min(255, v * f))) for v in c)
def sauve(im, nom, bord=(0, 0, 0)):
    """la couleur des pixels transparents est remplie, sinon un lisere apparait sur les bords"""
    A = np.asarray(im).copy()
    if A.shape[2] == 4: A[A[..., 3] < 4, :3] = bord
    Image.fromarray(A).save(os.path.join(OUT, nom + ".png"), optimize=True); print(nom)

def signes():
    n = 128; im = Image.new("RGBA", (n * 4 * K, n * 4 * K), (255, 255, 255, 0)); d = ImageDraw.Draw(im)
    for i in range(16): glyph(d, (i % 4 + .5) * n * K, (i // 4 + .5) * n * K, 36 * K, 700 + i, (255, 255, 255, 255), 8 * K)
    sauve(im.resize((n * 4, n * 4), Image.LANCZOS), "Interface_Signes", (255, 255, 255))

def panneau(w=1024, h=288, nom="Interface_Panneau"):
    W, H = w * K, h * K; m = 26 * K; r = 20 * K
    f = Image.new("L", (W, H)); ImageDraw.Draw(f).rounded_rectangle([m, m, W - m, H - m], r, fill=242)
    im = Image.new("RGBA", (W, H), (15, 10, 24, 0)); im.putalpha(f); d = ImageDraw.Draw(im); vi = (164, 120, 255, 255)
    c = 15 * K; e = 3 * K; b = 20 * K      # le lisere s'arrete avant chaque coin, ou un anneau ouvert prend sa place
    for y in (m, H - m): d.line([m + b, y, W - m - b, y], fill=vi, width=e)
    for x in (m, W - m): d.line([x, m + b, x, H - m - b], fill=vi, width=e)
    for x, y, a in ((m, m, 45), (W - m, m, 135), (W - m, H - m, 225), (m, H - m, 315)):
        d.ellipse([x - b, y - b, x + b, y + b], fill=(15, 10, 24, 0)); d.arc([x - c, y - c, x + c, y + c], a + 38, a + 322, fill=vi, width=e + K); d.ellipse([x - 4 * K, y - 4 * K, x + 4 * K, y + 4 * K], fill=vi)
    sauve(im.resize((w, h), Image.LANCZOS), nom, (15, 10, 24))

def menu():
    """fond du menu, meme cadre que le panneau des figures"""
    panneau(1024, 904, "Interface_Menu")

def annonce():
    """annonce de scene et de zone, sur le noir, meme cadre"""
    panneau(1024, 360, "Interface_Annonce")

def bandeau():
    """annonce de scene, comme au theatre : bande sombre a bouts fendus, double lisere violet, un anneau ouvert a chaque bout"""
    w, h = 1024, 160; W, H = w * K, h * K; f = Image.new("L", (W, H)); d = ImageDraw.Draw(f); x, y, c = 10 * K, 22 * K, 46 * K
    forme = lambda e: [(x + e * 2.2, y + e), (W - x - e * 2.2, y + e), (W - x - c - e, H / 2), (W - x - e * 2.2, H - y - e), (x + e * 2.2, H - y - e), (x + c + e, H / 2)]
    d.polygon(forme(0), fill=238); im = Image.new("RGBA", (W, H), (22, 11, 40, 0)); im.putalpha(f); d = ImageDraw.Draw(im); vi, pale = (164, 120, 255, 255), (112, 78, 190, 255)
    for e, l, v in ((7 * K, 3 * K, vi), (14 * K, K, pale)): p = forme(e); d.line(p + p[:2], fill=v, width=l, joint="curve")
    for s in (0, 1):
        q = 104 * K if s == 0 else W - 104 * K; r = 20 * K; d.arc([q - r, H / 2 - r, q + r, H / 2 + r], 218 if s else 38, 542 if s else 362, fill=vi, width=4 * K); d.ellipse([q - 5 * K, H / 2 - 5 * K, q + 5 * K, H / 2 + 5 * K], fill=vi)
    sauve(im.resize((w, h), Image.LANCZOS), "Interface_Bandeau", (22, 11, 40))

def nuage():
    """bouffee douce : poudre, vapeur, poussiere"""
    n = 128; y, x = np.mgrid[:n, :n] / (n - 1) * 2 - 1; r = np.sqrt(x * x + y * y); a = np.clip(1 - r, 0, 1) ** 1.5 * (.75 + .5 * noise(n, 5, 3))
    im = np.full((n, n, 4), 255, np.uint8); im[..., 3] = np.clip(a * 235, 0, 255); sauve(Image.fromarray(im), "Interface_Nuage", (255, 255, 255))

def courbe(p, n=14):
    """contour ferme et lisse passant par les points donnes"""
    p = np.array(p, float); r = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.arange(n) / n: r.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return r

def naem(bouche=False, yeux=True, visage=True, large=512):
    """Naem, l'Ecoutante : agee, calme, tournee vers le texte. Aplats, moitie droite dans l'ombre, comme les habitants de la cite"""
    n = 512; S = n * K; im = Image.new("RGBA", (S, S)); k_ = lambda P: [(x * K, y * K) for x, y in P]
    peau, chale, robe, chev, etole = (158, 108, 80), (52, 92, 108), (212, 184, 142), (206, 200, 196), (176, 92, 62)
    def forme(P, col, o=None, lisse=True):
        """aplat col ; o : abscisses (haut, bas) a droite desquelles l'aplat passe dans l'ombre"""
        P = k_(courbe(P) if lisse else P); ma = Image.new("L", (S, S)); ImageDraw.Draw(ma).polygon(P, fill=255); im.paste(col + (255,), (0, 0), ma)
        if o: z = Image.new("L", (S, S)); ImageDraw.Draw(z).polygon(k_([(o[0], 0), (512, 0), (512, 512), (o[1], 512)]), fill=255); im.paste(ombre(col) + (255,), (0, 0), Image.fromarray(np.minimum(np.asarray(ma), np.asarray(z))))
    d = ImageDraw.Draw(im); trait = lambda P, c, w: d.line(k_(P), fill=c + (255,), width=int(w * K), joint="curve")
    rond = lambda x, y, a, b, c: d.ellipse([(x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K], fill=c + (255,))
    # chale, derriere la tete
    forme([(256, 40), (330, 62), (372, 130), (378, 220), (366, 300), (256, 330), (146, 300), (134, 220), (140, 130), (182, 62)], ombre(chale, .62))
    # epaules et robe
    forme([(256, 330), (352, 338), (436, 372), (476, 440), (490, 540), (22, 540), (36, 440), (76, 372), (160, 338)], robe, (300, 330))
    for x0, x1 in ((112, 92), (166, 156), (352, 366), (408, 430)): trait([(x0, 400), ((x0 + x1) / 2 - 3, 455), (x1, 512)], ombre(robe, 1.10 if x0 < 260 else .62), 5)
    # cou, puis chale pose sur les epaules
    forme([(222, 262), (290, 262), (296, 350), (258, 384), (216, 350)], ombre(peau, .82), (262, 262))
    forme([(150, 236), (128, 316), (62, 374), (34, 452), (96, 446), (176, 420), (238, 440), (246, 396), (206, 344), (178, 296)], chale)
    forme([(362, 236), (384, 316), (450, 374), (478, 452), (416, 446), (336, 420), (266, 440), (264, 396), (306, 344), (334, 296)], ombre(chale))
    trait([(150, 322), (108, 372), (78, 420)], ombre(chale, 1.28), 5); trait([(176, 344), (160, 384), (150, 412)], ombre(chale, 1.28), 4); trait([(366, 330), (408, 380), (436, 424)], ombre(chale, .55), 5)
    for i, (x, y) in enumerate(((66, 440), (108, 434), (150, 420), (192, 416), (322, 416), (364, 420), (404, 434), (446, 440))): glyph(d, x * K, y * K, 8 * K, 40 + i, etole + (255,) if x < 256 else ombre(etole) + (255,), 3 * K)      # broderie
    # visage
    forme([(250, 92), (306, 104), (332, 150), (332, 206), (312, 262), (280, 298), (250, 306), (220, 296), (192, 260), (176, 206), (178, 150), (200, 106)], peau, (296, 268) if visage else None)
    if not visage: d.rectangle([160 * K, 290 * K, 352 * K, 400 * K], fill=(0, 0, 0, 255)); im = Image.fromarray(np.where(np.asarray(im)[..., 3:] > 0, np.array([92, 78, 150, 255], np.uint8), 0).astype(np.uint8)); return im.resize((large, large), Image.LANCZOS)
    ri = ombre(peau, .80); X = -8      # les traits sont decales vers la gauche : le visage regarde le texte
    for x, y in ((204, 184), (278, 184)):
        x += X
        if yeux: d.polygon(k_(courbe([(x - 20, y + 3), (x - 6, y - 5), (x + 10, y - 4), (x + 20, y + 4), (x + 4, y + 8), (x - 10, y + 7)])), fill=(238, 228, 214, 255)); rond(x - 4, y + 2, 7, 6.5, (74, 52, 92)); rond(x - 4, y + 2, 3.5, 3.5, (24, 16, 28)); rond(x - 6, y, 1.8, 1.8, (236, 230, 226)); trait([(x - 21, y + 3), (x - 7, y - 6), (x + 10, y - 5), (x + 21, y + 4)], (58, 36, 32), 5.5)
        else: trait([(x - 20, y), (x - 8, y + 7), (x + 8, y + 7), (x + 20, y + 1)], (58, 36, 32), 5)
        i = 1 if x < 240 else -1; trait([(x - 24 * i, y - 16), (x - 8 * i, y - 23), (x + 10 * i, y - 25), (x + 23 * i, y - 25)], ombre(chev, .84), 7); trait([(x - 14, y + 19), (x + 2, y + 22), (x + 14, y + 18)], ri, 3)
    trait([(226, 130), (246, 127), (266, 131)], ri, 3)
    forme([(236, 176), (246, 180), (250, 214), (246, 228), (222, 228), (216, 219), (228, 208)], ombre(peau, 1.10)); trait([(218, 226), (232, 232), (248, 227)], ombre(peau, .66), 4)      # nez
    trait([(204, 226), (196, 242), (194, 254)], ri, 3); trait([(276, 226), (286, 242), (288, 254)], ombre(peau, .62), 3)
    le = (122, 64, 58)
    # Ton grave, sans colere : les coins des levres ne remontent jamais.
    if bouche: d.polygon(k_(courbe([(216, 262), (228, 254), (240, 256), (252, 254), (264, 262), (253, 269), (240, 271), (227, 269)])), fill=(66, 28, 32, 255)); trait([(213, 263), (228, 254), (240, 256), (252, 254), (267, 263)], le, 4.5); trait([(225, 269), (240, 272), (255, 269)], le, 4.5)
    else: trait([(211, 263), (225, 259), (240, 261), (255, 259), (269, 263)], ombre(le, .8), 4.5); trait([(222, 271), (240, 273), (258, 270)], ombre(peau, .86), 4)
    # marque de l'ecoutante : un anneau ouvert sur le front
    d.arc([(238 - 11) * K, (110 - 11) * K, (238 + 11) * K, (110 + 11) * K], 330, 230, fill=(176, 132, 255, 255), width=int(3.6 * K)); rond(238, 110, 2.6, 2.6, (176, 132, 255))
    # cheveux gris en bandeaux, puis bord du chale
    forme([(248, 74), (206, 84), (174, 122), (166, 190), (176, 236), (184, 188), (196, 146), (222, 112), (244, 92)], chev)
    forme([(248, 74), (300, 82), (336, 122), (344, 190), (334, 238), (326, 188), (312, 146), (284, 110), (254, 92)], ombre(chev))
    trait([(182, 192), (188, 146), (212, 110), (238, 88)], ombre(chev, .80), 3.5); trait([(332, 192), (322, 146), (296, 106), (262, 88)], ombre(chev, .56), 3.5)
    forme([(254, 38), (188, 56), (144, 118), (136, 214), (146, 300), (172, 306), (160, 214), (168, 130), (204, 84), (254, 70)], chale)
    forme([(254, 38), (322, 56), (366, 118), (374, 214), (364, 300), (340, 306), (350, 214), (344, 130), (306, 84), (254, 70)], ombre(chale))
    trait([(151, 262), (150, 200), (158, 128), (194, 72), (244, 54)], ombre(chale, 1.28), 4)
    # le cristal, au bout d'un cordon : la premiere trace de l'appel
    trait([(214, 346), (238, 404), (256, 432)], (74, 52, 42), 4); trait([(298, 346), (274, 404), (256, 432)], (54, 38, 32), 4)
    lu = Image.new("RGBA", (S, S), (150, 96, 255, 0)); g = Image.new("L", (S, S)); ImageDraw.Draw(g).ellipse([(256 - 44) * K, (462 - 44) * K, (256 + 44) * K, (462 + 44) * K], fill=150); lu.putalpha(g.filter(ImageFilter.GaussianBlur(16 * K))); dans = np.asarray(im)[..., 3:].copy(); t = np.asarray(Image.alpha_composite(im, lu)).copy(); t[..., 3:] = dans; im.paste(Image.fromarray(t), (0, 0)); d = ImageDraw.Draw(im)
    for P, c in (([(256, 424), (236, 446), (240, 484), (256, 504)], (196, 158, 255)), ([(256, 424), (276, 446), (272, 484), (256, 504)], (122, 72, 232)), ([(256, 424), (246, 448), (256, 480), (264, 446)], (232, 214, 255))): d.polygon(k_(P), fill=c + (255,))
    return im.resize((large, large), Image.LANCZOS)

def portrait():
    im = Image.new("RGBA", (1024, 1024))
    for i, a in enumerate((dict(), dict(bouche=True), dict(yeux=False), dict(visage=False))): im.paste(naem(**a), (i % 2 * 512, i // 2 * 512))
    sauve(im, "Portrait_Naem", (60, 70, 86))

def toile():
    """feuille vide de 512 px et ses outils : aplat ombre a droite, trait, rond"""
    n = 512; S = n * K; im = Image.new("RGBA", (S, S)); k_ = lambda P: [(x * K, y * K) for x, y in P]; d = ImageDraw.Draw(im)
    def forme(P, col, o=None, lisse=True):
        P = k_(courbe(P) if lisse else P); ma = Image.new("L", (S, S)); ImageDraw.Draw(ma).polygon(P, fill=255); im.paste(col + (255,), (0, 0), ma)
        if o: z = Image.new("L", (S, S)); ImageDraw.Draw(z).polygon(k_([(o[0], 0), (512, 0), (512, 512), (o[1], 512)]), fill=255); im.paste(ombre(col) + (255,), (0, 0), Image.fromarray(np.minimum(np.asarray(ma), np.asarray(z))))
    def halo(x, y, r, c, f=150):      # lueur limitee a ce qui est deja dessine
        g = Image.new("L", (S, S)); ImageDraw.Draw(g).ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=f); lu = Image.new("RGBA", (S, S), c + (0,)); lu.putalpha(g.filter(ImageFilter.GaussianBlur(r * .45 * K))); t = np.asarray(Image.alpha_composite(im, lu)).copy(); t[..., 3] = np.asarray(im)[..., 3]; im.paste(Image.fromarray(t), (0, 0))
    return im, d, forme, (lambda P, c, w: d.line(k_(P), fill=c + (255,), width=int(w * K), joint="curve")), (lambda x, y, a, b, c: d.ellipse([(x - a) * K, (y - b) * K, (x + a) * K, (y + b) * K], fill=c + (255,))), halo

def traits(d, forme, trait, rond, peau, iris, sourcil, yeux, bouche, levre, lourd=0., epais=7):
    """yeux, sourcils, nez, bouche : visage grave, tourne vers le texte. lourd : paupieres qui tombent"""
    ri, X, noir = ombre(peau, .78), -8, (34, 22, 26)
    for x, y in ((204, 184), (278, 184)):
        x += X; i = 1 if x < 240 else -1
        if yeux:
            d.polygon([(u * K, v * K) for u, v in courbe([(x - 20, y + 3), (x - 6, y - 6 + 4 * lourd), (x + 10, y - 5 + 4 * lourd), (x + 20, y + 4), (x + 4, y + 9), (x - 10, y + 8)])], fill=(238, 230, 220, 255)); rond(x - 4, y + 2, 7.5, 7, iris); rond(x - 4, y + 2, 3.6, 3.6, (20, 14, 22)); rond(x - 6, y, 1.8, 1.8, (236, 230, 226)); trait([(x - 21, y + 3), (x - 7, y - 7 + 4 * lourd), (x + 10, y - 6 + 4 * lourd), (x + 21, y + 4)], noir, 5.5)
            if lourd: trait([(x - 18, y - 6), (x - 2, y - 11), (x + 17, y - 5)], ri, 3.5)
        else: trait([(x - 20, y), (x - 8, y + 7), (x + 8, y + 7), (x + 20, y + 1)], noir, 5)
        trait([(x - 24 * i, y - 17 + 3 * lourd), (x - 8 * i, y - 24), (x + 10 * i, y - 27), (x + 23 * i, y - 27)], sourcil, epais); trait([(x - 14, y + 20), (x + 2, y + 23 + 3 * lourd), (x + 14, y + 19)], ri, 3)
    forme([(236, 176), (246, 180), (250, 214), (246, 228), (222, 228), (216, 219), (228, 208)], ombre(peau, 1.12)); trait([(218, 226), (232, 232), (248, 227)], ombre(peau, .62), 4)
    if bouche: d.polygon([(u * K, v * K) for u, v in courbe([(214, 262), (228, 253), (240, 255), (252, 253), (266, 262), (253, 270), (240, 272), (227, 270)])], fill=(56, 24, 28, 255)); trait([(211, 263), (228, 253), (240, 255), (252, 253), (269, 263)], levre, 5); trait([(225, 270), (240, 273), (255, 270)], levre, 5)
    else: trait([(211, 264), (225, 259), (240, 261), (255, 259), (269, 264)], ombre(levre, .8), 5); trait([(222, 272), (240, 274), (258, 271)], ombre(peau, .84), 4)

def ilvane(bouche=False, yeux=True):
    """Ilvane, l'Ingenieure : peau sombre, chignon noir, tunique rouille, col de laiton, lunettes de travail sur le front, compas sur la poitrine"""
    im, d, forme, trait, rond, halo = toile(); peau, tun, or_, chev, cuir = (128, 82, 58), (150, 66, 48), (214, 168, 84), (38, 28, 32), (92, 58, 42)
    forme([(300, 20), (350, 34), (366, 80), (338, 118), (290, 112), (272, 66)], chev, (322, 316)); trait([(290, 96), (318, 108), (346, 98)], or_, 8)      # chignon haut
    forme([(256, 330), (350, 336), (438, 370), (480, 440), (492, 540), (20, 540), (32, 440), (74, 370), (162, 336)], tun, (300, 330))
    for x0, x1, o in ((104, 90, 1.16), (150, 146, 1.12), (372, 384, .60), (420, 440, .58)): trait([(x0, 404), ((x0 + x1) / 2 - 3, 458), (x1, 512)], ombre(tun, o), 5)
    forme([(222, 262), (290, 262), (298, 352), (258, 384), (214, 352)], ombre(peau, .80), (262, 262))
    forme([(150, 338), (196, 372), (256, 396), (256, 438), (176, 412), (120, 372)], or_); forme([(362, 338), (316, 372), (256, 396), (256, 438), (336, 412), (392, 372)], ombre(or_))      # col de laiton
    for x, y in ((158, 372), (196, 398), (236, 414), (276, 414), (316, 398), (354, 372)): rond(x, y, 5.5, 5.5, ombre(or_, .62 if x < 256 else .46))
    trait([(74, 372), (150, 440), (214, 512)], cuir, 15); trait([(70, 372), (146, 438), (208, 512)], ombre(cuir, 1.4), 3)      # baudrier
    forme([(250, 92), (306, 104), (334, 150), (332, 208), (308, 264), (276, 300), (250, 308), (224, 298), (194, 262), (176, 208), (178, 150), (200, 106)], peau, (296, 268))
    forme([(338, 176), (352, 184), (348, 214), (334, 222)], ombre(peau, .70)); rond(342, 230, 5, 5, or_)
    traits(d, forme, trait, rond, peau, (96, 62, 30), chev, yeux, bouche, (104, 48, 46), 0., 8.5); trait([(200, 236), (194, 248)], ombre(peau, .8), 3)
    forme([(250, 62), (196, 74), (168, 118), (164, 178), (176, 200), (182, 156), (204, 122), (250, 112)], chev); forme([(250, 62), (312, 72), (344, 118), (350, 180), (336, 204), (330, 156), (304, 120), (250, 112)], ombre(chev, .7))
    for P in ([(186, 148), (204, 104), (240, 80)], [(206, 118), (232, 94), (262, 82)], [(322, 140), (302, 100), (272, 80)]): trait(P, (74, 58, 62), 3)
    trait([(170, 132), (250, 116), (344, 136)], cuir, 13)      # lunettes relevees
    for x in (210, 282): rond(x, 120, 29, 24, ombre(or_, .9 if x < 250 else .66)); rond(x, 120, 21, 17, (54, 74, 88)); d.polygon([(a * K, b * K) for a, b in ((x - 14, 122), (x - 4, 107), (x + 3, 107), (x - 9, 127))], fill=(150, 184, 196, 255))
    trait([(256, 446), (226, 508)], or_, 7); trait([(256, 446), (286, 508)], ombre(or_), 7); rond(256, 444, 10, 10, ombre(or_, 1.15)); rond(256, 444, 4, 4, (96, 62, 40)); d.arc([(228) * K, 470 * K, 284 * K, 506 * K], 20, 160, fill=ombre(or_, .8) + (255,), width=4 * K)      # compas
    return im.resize((512, 512), Image.LANCZOS)

def teour(bouche=False, yeux=True):
    """Teour, le Veilleur : age, peau pale, barbe grise, capuche gris-bleu, yeux fatigues ; une lanterne l'eclaire d'en bas"""
    im, d, forme, trait, rond, halo = toile(); peau, cape, robe, barbe = (196, 158, 136), (82, 92, 112), (128, 132, 144), (152, 150, 152)
    forme([(256, 22), (344, 50), (396, 130), (404, 236), (384, 330), (256, 352), (128, 330), (108, 236), (116, 130), (168, 50)], ombre(cape, .50))
    forme([(256, 322), (360, 332), (446, 368), (486, 440), (498, 540), (14, 540), (26, 440), (66, 368), (152, 332)], cape, (300, 330)); forme([(216, 352), (296, 352), (326, 540), (186, 540)], robe, (262, 262))
    for x0, x1, o in ((96, 76, 1.2), (146, 138, 1.2), (376, 392, .58), (426, 448, .56)): trait([(x0, 396), ((x0 + x1) / 2 - 4, 455), (x1, 512)], ombre(cape, o), 5)
    forme([(250, 92), (306, 104), (332, 150), (332, 210), (314, 262), (280, 300), (250, 308), (220, 300), (190, 262), (176, 210), (178, 150), (200, 106)], peau, (296, 268))
    forme([(178, 218), (196, 240), (212, 246), (240, 240), (270, 246), (306, 238), (332, 214), (330, 280), (306, 346), (254, 398), (208, 348), (182, 284)], barbe, (292, 262))      # barbe
    for P, o in (([(200, 270), (214, 320), (240, 364)], .84), ([(228, 290), (238, 336), (250, 376)], .84), ([(282, 292), (274, 338), (262, 372)], .60), ([(310, 262), (300, 310), (282, 350)], .58)): trait(P, ombre(barbe, o), 4)
    traits(d, forme, trait, rond, peau, (84, 104, 122), ombre(barbe, .9), yeux, bouche, (122, 78, 74), 1., 9)
    for P in ([(212, 124), (240, 120), (272, 125)], [(216, 138), (242, 135), (268, 139)], [(178, 196), (186, 206), (190, 218)]): trait(P, ombre(peau, .78), 3)
    forme([(206, 236), (240, 230), (274, 236), (286, 252), (262, 246), (240, 244), (218, 246), (194, 252)], ombre(barbe, 1.08))      # moustache
    forme([(254, 20), (176, 44), (120, 122), (106, 230), (124, 336), (168, 344), (152, 240), (162, 148), (202, 92), (254, 74)], cape); forme([(254, 20), (336, 44), (392, 122), (406, 230), (388, 336), (344, 344), (360, 240), (350, 148), (308, 92), (254, 74)], ombre(cape))
    trait([(128, 300), (122, 220), (138, 130), (184, 62), (244, 36)], ombre(cape, 1.3), 4); trait([(160, 344), (200, 372), (256, 384), (312, 372), (352, 344)], ombre(cape, .66), 9)
    halo(112, 470, 130, (255, 190, 96), 150); forme([(84, 424), (140, 424), (148, 436), (76, 436)], (214, 168, 84), None, False); forme([(84, 436), (140, 436), (140, 512), (84, 512)], (255, 222, 146), None, False); rond(112, 474, 16, 22, (255, 250, 220)); [trait([(x, 436), (x, 512)], (150, 108, 50), 5) for x in (84, 140)]; d.arc([92 * K, 398 * K, 132 * K, 446 * K], 180, 360, fill=(150, 108, 50, 255), width=5 * K)
    return im.resize((512, 512), Image.LANCZOS)

def ame():
    """une ame anonyme : capuche claire, visage vide, lueur a la place du coeur"""
    im, d, forme, trait, rond, halo = toile(); drap = (206, 196, 184)
    forme([(256, 330), (356, 340), (440, 376), (480, 444), (492, 540), (20, 540), (32, 444), (72, 376), (156, 340)], drap, (300, 330))
    for x0, x1, o in ((110, 92, .88), (160, 152, .88), (356, 368, .62), (410, 430, .60)): trait([(x0, 400), ((x0 + x1) / 2 - 3, 455), (x1, 512)], ombre(drap, o), 5)
    forme([(256, 30), (338, 56), (384, 130), (390, 232), (366, 330), (256, 384), (146, 330), (122, 232), (128, 130), (174, 56)], drap, (280, 270)); forme([(250, 84), (308, 102), (338, 156), (336, 222), (304, 296), (250, 330), (198, 296), (168, 222), (170, 156), (196, 102)], (92, 78, 150), (296, 262))
    trait([(138, 290), (134, 210), (148, 130), (190, 74), (246, 48)], ombre(drap, 1.18), 4); halo(256, 462, 92, (255, 214, 140), 220); rond(256, 462, 11, 11, (255, 246, 214))
    return im.resize((512, 512), Image.LANCZOS)

def figures():
    for nom, f, poses in (("Portrait_Ilvane", ilvane, (dict(), dict(bouche=True), dict(yeux=False), dict())), ("Portrait_Teour", teour, (dict(), dict(bouche=True), dict(yeux=False), dict())), ("Portrait_Ame", ame, (dict(),) * 4)):
        im = Image.new("RGBA", (1024, 1024))
        for i, a in enumerate(poses): im.paste(f(**a), (i % 2 * 512, i // 2 * 512))
        sauve(im, nom, (60, 60, 76))

def sortie():
    """panneau lumineux au-dessus de la porte de la capsule ; la couleur (rouge puis blanc) est donnee par Unity"""
    im = Image.new("RGB", (512 * K, 160 * K), (0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([14 * K, 14 * K, 498 * K, 146 * K], 14 * K, fill=(120, 120, 120), outline=(255, 255, 255), width=5 * K)
    d.text((256 * K, 80 * K), "SORTIE", font=ImageFont.truetype(FS + "Arial Bold.ttf", 104 * K), fill=(6, 6, 6), anchor="mm"); sauve(im.resize((512, 160), Image.LANCZOS), "S1_Sortie")

def photo():
    im = Image.new("RGB", (1024, 512)); im.paste(Image.open(os.path.join(FILM, "Film_Photo.png")).convert("RGB").resize((512, 512), Image.LANCZOS), (0, 0))
    g = 1 + (noise(512, 2.4, 71) - .5) * .28; v = Image.fromarray((np.clip(np.stack([g * k for k in (.80, .77, .68)], -1), 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(v)
    for t, y in (("Une semaine.", 210), ("Promis ?", 296)):      # ecrit a la main, legerement de travers
        q = Image.new("L", (512, 110)); ImageDraw.Draw(q).text((256, 55), t, font=ImageFont.truetype(FS + "Bradley Hand Bold.ttf", 72), fill=228, anchor="mm"); q = q.rotate(3, Image.BICUBIC); v.paste((38, 40, 66), (0, y - 55), q)
    d.line([(512, 452), (476, 468), (448, 512)], fill=(150, 144, 128), width=2); im.paste(v, (512, 0)); sauve(im, "S1_Photo")

def empreinte():
    """main gravee sur les pierres a presser : contour, rayons courts autour. La couleur est donnee par Unity"""
    n = 512; q = Image.new("L", (n * K, n * K)); d = ImageDraw.Draw(q); D = [((206, 300), (150, 196), 40), ((230, 268), (206, 112), 42), ((262, 262), (262, 88), 44), ((294, 268), (318, 112), 42), ((324, 330), (392, 246), 44)]
    def main(gros, v):
        for a, b, l in D:
            l += gros; d.line([(x * K, y * K) for x, y in (a, b)], v, l * K)
            for x, y in (a, b): d.ellipse([(x - l / 2) * K, (y - l / 2) * K, (x + l / 2) * K, (y + l / 2) * K], fill=v)
        d.rounded_rectangle([(190 - gros / 2) * K, (256 - gros / 2) * K, (336 + gros / 2) * K, (398 + gros / 2) * K], (52 + gros / 2) * K, fill=v)
    main(14, 255); main(-6, 70)
    import math
    for k in range(28):
        a = k * math.tau / 28; r = 226 if k % 7 else 214; d.line([((256 + math.cos(a) * u) * K, (256 + math.sin(a) * u) * K) for u in (r, 244)], 210, 6 * K)
    im = Image.new("RGBA", (n, n), (255, 255, 255, 0)); im.putalpha(q.resize((n, n), Image.LANCZOS)); sauve(im, "Interface_Empreinte", (255, 255, 255))

if __name__ == "__main__":
    tout = dict(signes=signes, panneau=panneau, portrait=portrait, figures=figures, photo=photo, sortie=sortie, empreinte=empreinte, menu=menu, bandeau=bandeau, annonce=annonce, nuage=nuage)
    for nom in sys.argv[1:] or tout: tout[nom]()
