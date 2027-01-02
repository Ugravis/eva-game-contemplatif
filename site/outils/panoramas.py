# Assemble les six faces de chaque lieu (Unity, menu « EVA / Panoramas pour le site ») en une image a 360 degres. Usage : python3 panoramas.py
import glob, os, numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(ICI, "../../unity/jeu-contemplatif-eva/Temp/panoramas"); OUT = os.path.join(ICI, "../public/360"); W, H = 4096, 2048
lon, lat = np.meshgrid((np.arange(W) + .5) / W * 2 * np.pi - np.pi, np.pi / 2 - (np.arange(H) + .5) / H * np.pi); x, y, z = np.cos(lat) * np.sin(lon), np.sin(lat), np.cos(lat) * np.cos(lon); a = np.abs(np.stack([x, y, z]))
# face : test, puis u (vers la droite) et v (vers le haut) divises par la profondeur
F = [(z, x, y), (x, -z, y), (-z, -x, y), (-x, z, y), (y, x, -z), (-y, x, z)]
for p in sorted(glob.glob(SRC + "/*_0.png")):
    nom = os.path.basename(p)[:-6]
    if os.path.exists(f"{OUT}/{nom}.webp") and os.path.getmtime(f"{OUT}/{nom}.webp") > os.path.getmtime(p): continue
    im = np.zeros((H, W, 3), np.float32); m = a.max(0)
    for k, (d, u, v) in enumerate(F):
        q = (d >= m - 1e-9); f = np.asarray(Image.open(f"{SRC}/{nom}_{k}.png").convert("RGB"), np.float32); n = f.shape[0]; U = np.clip((u[q] / d[q] + 1) / 2 * n - .5, 0, n - 1.001); V = np.clip((1 - v[q] / d[q]) / 2 * n - .5, 0, n - 1.001); i, j = U.astype(int), V.astype(int); s, t = (U - i)[:, None], (V - j)[:, None]
        im[q] = (f[j, i] * (1 - s) + f[j, i + 1] * s) * (1 - t) + (f[j + 1, i] * (1 - s) + f[j + 1, i + 1] * s) * t
    r = Image.fromarray(np.clip(im + .5, 0, 255).astype(np.uint8)); r.save(f"{OUT}/{nom}.webp", quality=74, method=5); h = r.resize((1600, 800), Image.LANCZOS).crop((400, 190, 1200, 640)); h.save(f"{OUT}/{nom}_vignette.webp", quality=78); print(nom, os.path.getsize(f"{OUT}/{nom}.webp") // 1024, "Ko")
