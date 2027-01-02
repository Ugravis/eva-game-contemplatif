# Tire des panoramas quatre vues larges pour l'accueil, et l'image de partage. Usage : python3 vues.py
import os, numpy as np
from PIL import Image, ImageDraw, ImageFont
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../public")
def vue(nom, lacet, tangage, ouverture, w, h):
    a = np.asarray(Image.open(f"{P}/360/{nom}.webp").convert("RGB")).astype(np.float32); H, W = a.shape[:2]; k = np.tan(np.radians(ouverture) / 2); x, y = np.meshgrid(np.linspace(-k, k, w), np.linspace(k * h / w, -k * h / w, h)); z = np.ones_like(x); n = np.sqrt(x * x + y * y + 1); x, y, z = x / n, y / n, z / n
    c, s = np.cos(tangage), np.sin(tangage); y, z = y * c + z * s, z * c - y * s; c, s = np.cos(lacet), np.sin(lacet); x, z = x * c + z * s, z * c - x * s
    u = (np.arctan2(x, z) / 2 / np.pi + .5) * W - .5; v = np.clip((.5 - np.arcsin(np.clip(y, -1, 1)) / np.pi) * H - .5, 0, H - 1.001); i, j = np.floor(u).astype(int), v.astype(int); s, t = (u - i)[..., None], (v - j)[..., None]
    return Image.fromarray(((a[j, i % W] * (1 - s) + a[j, (i + 1) % W] * s) * (1 - t) + (a[j + 1, i % W] * (1 - s) + a[j + 1, (i + 1) % W] * s) * t).clip(0, 255).astype(np.uint8))
if __name__ == "__main__":
    for f, *r in [("temple", "parvis", -.15, .2, 84), ("cite", "place", -.05, .18, 92), ("lune", "commandes", -.9, .1, 80), ("airs", "promontoire", -.6, .18, 88)]: vue(*r, 1800, 860).save(f"{P}/images/vue_{f}.webp", quality=76, method=5)
    im = vue("balcon", .0, .2, 82, 1200, 630); v = Image.new("RGB", im.size, (13, 7, 32)); m = Image.linear_gradient("L").resize(im.size); im = Image.composite(v, im, m.point(lambda q: int(q * .8))); d = ImageDraw.Draw(im); d.text((60, 400), "Outrevoix", font=ImageFont.truetype(os.environ.get("FORUM", ""), 170), fill=(253, 245, 255)); im.save(f"{P}/images/partage.jpg", quality=84)
