# Montage de la maquette du film du crash (version 2, 50 s) : images de film_crash.py, son de film_sons.py, textes lettre par lettre.
# python3 film_montage.py dossier_images son.wav sortie.mp4        (Pillow et ffmpeg)
# Avec « jeu » en plus : la meme video sans texte ni bande noire, pour Unity, qui ecrit les textes lui-meme.
# Image 2,39:1 dans un cadre 16:9 noir. Les textes sont sous l'image, comme dans le jeu ; le film definitif sera livre sans texte.
import sys, os, subprocess
JEU = "jeu" in sys.argv[4:]
from PIL import Image, ImageDraw, ImageFont
IMG, SON, OUT = sys.argv[1:4]; IPS, N = 30, 1500; W, H = 1280, 720; HF = Image.open(os.path.join(IMG, "f_0001.jpg")).height; Y0 = 60
ORANGE, BLANC = (255, 140, 52), (238, 236, 232)
TEXTES = [(1.6, ORANGE, "RETOUR : NON RENSEIGNÉ."), (7., BLANC, "On verra sur place."), (13.2, ORANGE, "DÉPART."), (23.6, ORANGE, "DÉRIVE. ANNÉE INCONNUE."), (33.4, BLANC, "Non, non, non…")]
PLANS = [(0, "1A"), (5.2, "1B"), (10, "1C"), (12.6, "2"), (17, "3A"), (21.5, "3B"), (26, "3C"), (30, "4A"), (32.6, "4B"), (36.2, "4C"), (40, "5A"), (43.4, "5B"), (46, "5C")]
def police(t): return ImageFont.truetype("/System/Library/Fonts/Avenir Next.ttc", t, index=5)
def heures(t0, txt):
    """instant d'apparition de chaque lettre : 25 par seconde, courte pause apres la ponctuation"""
    r, t = [], t0
    for c in txt: r.append(t); t += .04 + (.18 if c in ",.:…" else 0)
    return r
LETTRES = [(heures(t, x), c, x) for t, c, x in TEXTES]; P1, P2 = police(28), police(13)
def bandeau(i):
    t = i / IPS; im = Image.new("RGB", (W, H - Y0 - HF)); d = ImageDraw.Draw(im)
    for h, c, x in LETTRES:
        if h[0] <= t < h[-1] + 1.5 + .03 * len(x): d.text(((W - d.textlength(x, font=P1)) / 2, 34), x[:sum(q <= t for q in h)], font=P1, fill=c)      # ligne calculee a l'avance
    d.text((18, H - Y0 - HF - 26), f"MAQUETTE 2   plan {[n for a, n in PLANS if a <= t + 1e-6][-1]}   {t:04.1f} s", font=P2, fill=(92, 88, 100)); return im.tobytes()
# etalonnage : noirs denses, halo, bords assombris, grain ; noir net a 49,9 s
F = f"[0:v]format=gbrp,split[a][b];[b]curves=all='0/0 0.5/0 1/0.75',gblur=sigma=20[h];[a][h]blend=all_mode=screen,curves=all='0/0 0.18/0.12 0.5/0.49 1/0.97',vignette=angle=0.62,format=yuv444p,noise=c0s=9:c0f=t+u,drawbox=color=black:t=fill:enable='gte(n,{N - 3})',pad={W}:{Y0 + HF}:0:{Y0}:black[f];[1:v]format=yuv444p[t];[f][t]vstack,format=yuv420p[v]"
if JEU:
    G = F.split(",pad=")[0] + ",crop=trunc(iw/2)*2:trunc(ih/2)*2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v]"
    sys.exit(subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(IPS), "-start_number", "1", "-i", os.path.join(IMG, "f_%04d.jpg"), "-i", SON, "-filter_complex", G, "-map", "[v]", "-map", "1:a", "-frames:v", str(N), "-c:v", "libx264", "-crf", "19", "-preset", "medium", "-g", "30", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", OUT]).returncode)
p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-framerate", str(IPS), "-start_number", "1", "-i", os.path.join(IMG, "f_%04d.jpg"), "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H - Y0 - HF}", "-r", str(IPS), "-i", "-", "-i", SON, "-filter_complex", F, "-map", "[v]", "-map", "2:a", "-frames:v", str(N), "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(bandeau(i))
p.stdin.close(); sys.exit(p.wait())
