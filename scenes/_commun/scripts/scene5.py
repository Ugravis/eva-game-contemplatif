# Images des deux fins. Usage : python3 scene5.py   (ecrit dans textures/ et dans Unity ; les habitants qui saluent : python3 passants.py S5)
#   S5_Ecrans     : 4 ecrans de la capsule reparee, memes cases que S1_Ecrans (retour, signal / coque, dehors)
#   S5_Facades    : fenetres allumees des immeubles, vues par le hublot. Repetable
#   S5_Gouttes    : gouttes et coulures sur la vitre, blanc sur transparent. Repetable dans les deux sens
#   Ciels/S5_nuit_360 : nuages bas eclaires par la ville, lune voilee, silhouettes au loin. Porte de la capsule : u = .25
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); COM = os.path.join(ICI, "..", "textures"); UNI = os.path.join(ICI, "..", "..", "..", "unity", "jeu-contemplatif-eva", "Assets", "EVA"); R = np.random.default_rng(11)
POLICE = lambda t: ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", t, index=0)
def sauve(im, nom): [im.save(os.path.join(d, nom + ".png"), optimize=True) for d in (COM, os.path.join(UNI, "Textures"))]; print(nom, im.size)
def ecrans():
    K, N = 2, 512; VERT, CLAIR, DOUX = (120, 236, 168), (228, 250, 226), (70, 150, 112); im = Image.new("RGB", (N * 2 * K,) * 2, (5, 20, 17)); d = ImageDraw.Draw(im)
    def case(i, j): x, y = i * N * K, j * N * K; d.rectangle([x + 14 * K, y + 14 * K, x + (N - 14) * K, y + (N - 14) * K], outline=DOUX, width=4 * K); return lambda px, py, s, t, c, a="mm": d.text((x + px * K, y + py * K), s, font=POLICE(t * K), fill=c, anchor=a), x, y
    T, x, y = case(0, 0); T(256, 92, "RETOUR TERRE", 56, VERT); d.line([(x + 40 * K, y + 140 * K), (x + 472 * K, y + 140 * K)], fill=VERT, width=5 * K); T(256, 234, "CONFIRMÉ.", 78, CLAIR); T(256, 350, "DÉRIVE : AUCUNE", 38, DOUX); T(256, 420, "PORTE : FERMÉE", 38, DOUX)
    T, x, y = case(1, 0); T(256, 66, "COQUE", 56, VERT); T(118, 244, "12 / 12", 46, CLAIR); T(118, 300, "INTACTE", 34, VERT); P = [(300, 130), (368, 130), (396, 430), (272, 430)]; d.line([(x + a * K, y + b * K) for a, b in P + P[:1]], fill=VERT, width=5 * K); [d.line([(x + (300 - 28 * q) * K, y + (130 + 300 * q) * K), (x + (368 + 28 * q) * K, y + (130 + 300 * q) * K)], fill=VERT, width=4 * K) for q in (.25, .5, .75)]
    T, x, y = case(0, 1); T(256, 66, "SIGNAL REÇU", 56, VERT); t = np.linspace(0, 1, 260); w = np.sin(t * 74) * (.25 + .75 * np.abs(np.sin(t * 13))) * (.35 + .65 * np.abs(np.sin(t * 5.1 + .6))); d.line([(x + (36 + 440 * a) * K, y + (250 - 78 * b) * K) for a, b in zip(t, w)], fill=CLAIR, width=4 * K, joint="curve"); T(256, 428, "UN APPEL EN ATTENTE", 36, VERT)
    T, x, y = case(1, 1); T(256, 92, "DEHORS", 56, VERT); d.line([(x + 40 * K, y + 140 * K), (x + 472 * K, y + 140 * K)], fill=VERT, width=5 * K); T(256, 216, "NUIT, PLUIE", 54, CLAIR); T(256, 300, "AIR : RESPIRABLE", 38, VERT); T(256, 420, "RADIO : ALLUMÉE", 38, DOUX)
    lueur = im.filter(ImageFilter.GaussianBlur(7 * K)); a = np.asarray(im).astype(float) + .55 * np.asarray(lueur); a[(np.arange(a.shape[0]) // (2 * K)) % 2 == 0] *= .88; sauve(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS), "S5_Ecrans")
def facades():
    n = 512; im = Image.new("RGB", (n, n), (2, 3, 6)); d = ImageDraw.Draw(im); tons = [(255, 196, 112), (255, 214, 150), (236, 170, 96), (176, 204, 236)]
    for i in range(16):
        for j in range(16):
            if R.random() < .46: c = np.array(tons[R.choice(4, p=(.4, .3, .2, .1))]) * R.uniform(.35, 1.); d.rectangle([i * 32 + 8, j * 32 + 7, i * 32 + 23, j * 32 + 24], fill=tuple(c.astype(int)))
    sauve(im, "S5_Facades")
def gouttes():
    n = 512; a = np.zeros((n, n)); Y, X = np.mgrid[0:n, 0:n]
    def goutte(x, y, r, v):
        dx = (X - x + n / 2) % n - n / 2; dy = (Y - y + n / 2) % n - n / 2; q = np.hypot(dx, dy * .82) / r; bord = np.clip(1 - np.abs(q - .8) / .25, 0, 1) * (.35 + .65 * np.clip(dy / r, 0, 1)); eclat = np.clip(1 - np.hypot(dx + r * .3, dy + r * .35) / (r * .28), 0, 1); np.maximum(a, v * np.maximum(bord, eclat), out=a)
    for _ in range(230): goutte(R.uniform(0, n), R.uniform(0, n), R.uniform(2.2, 6.5), R.uniform(.3, .8))
    for _ in range(9):
        x, y, l = R.uniform(0, n), R.uniform(0, n), int(R.uniform(90, 240)); goutte(x, y, 8, 1.)
        for k in range(l): xx = x + 5 * np.sin((y - k) * .05); dx = (X[int(y - k) % n] - xx + n / 2) % n - n / 2; a[int(y - k) % n] = np.maximum(a[int(y - k) % n], .38 * (1 - k / l) * np.clip(1.6 - np.abs(np.abs(dx) - 2.2), 0, 1))
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = (214, 224, 240); im[..., 3] = np.clip(a * 255, 0, 255); sauve(Image.fromarray(im), "S5_Gouttes")
def ciel():
    w, h = 2048, 1024; v = np.linspace(90, -90, h)[:, None]; u = np.linspace(0, 1, w, endpoint=False)[None]
    def brume(n, e): t = R.random((n, n * 2)); t = np.concatenate([t, t[:, :1]], 1); return np.asarray(Image.fromarray((t * 255).astype(np.uint8)).resize((w + w // (n * 2), h), Image.BICUBIC)).astype(float)[:, :w] / 255 * e
    nu = brume(6, .5) + brume(13, .28) + brume(28, .16) + brume(60, .06); bas = np.exp(-np.clip(v, 0, 90) / 16); c = np.zeros((h, w, 3)); nuit, ville = np.array([10, 13, 27.]), np.array([92, 62, 58.])
    c += nuit * (.5 + 1.1 * nu[..., None]) + ville * (bas * (.35 + .75 * nu))[..., None]; az = (u - .262) * 360; az = (az + 180) % 360 - 180; r = np.hypot(az, v - 10.5); c += np.array([150, 168, 205.]) * (np.exp(-r / 7) * (.45 + .6 * nu))[..., None]; c += np.array([235, 238, 245.]) * np.clip((2.0 - r) / .25, 0, 1)[..., None] * (.55 + .35 * nu[..., None])
    im = Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); y0 = h // 2
    for plan, (ton, hm) in enumerate((((26, 24, 38), 74), ((15, 15, 26), 54))):
        x = 0
        while x < w:
            l = int(R.uniform(14, 44)); H = int(hm * R.uniform(.25, 1.) ** 1.5) + 7; d.rectangle([x, y0 - H, min(w, x + l), y0 + 6], fill=ton)
            for a in range(x + 3, min(w, x + l) - 3, 5):
                for b in range(y0 - H + 4, y0, 6):
                    if R.random() < .26: d.rectangle([a, b, a + 1, b + 2], fill=tuple((np.array([255, 196, 120]) * R.uniform(.3, .85)).astype(int)))
            x += l + int(R.uniform(0, 7))
    d.rectangle([0, y0 + 5, w, h], fill=(8, 9, 15)); im.save(os.path.join(UNI, "Ciels", "S5_nuit_360.jpg"), quality=90); print("ciel")
if __name__ == "__main__": ecrans(); facades(); gouttes(); ciel()
