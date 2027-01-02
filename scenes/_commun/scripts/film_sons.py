# Bande-son provisoire du film du crash, entierement synthetisee (aucun service, aucun echantillon exterieur).
# python3 film_sons.py sortie.wav        (numpy). Tempo 60, tonalite de re mineur, comme le reste du jeu.
import sys, wave
import numpy as np
SR, D = 48000, 50.; L = int(SR * D); R = np.random.default_rng(50); PI2 = 2 * np.pi
sec_, rev = np.zeros((L + SR * 8, 2)), {k: np.zeros((L + SR * 8, 2)) for k in ("cabine", "hangar", "couloir")}
def tt(d): return np.arange(int(d * SR)) / SR
def env(x, *p): return np.interp(x, [q[0] for q in p], [q[1] for q in p])
def filtre(s, bas=0, haut=0, pente=4):
    n = len(s); f = np.maximum(np.fft.rfftfreq(n, 1 / SR), .5); H = np.ones_like(f)
    if bas: H /= np.sqrt(1 + (bas / f) ** (2 * pente))
    if haut: H /= np.sqrt(1 + (f / haut) ** (2 * pente))
    return np.fft.irfft(np.fft.rfft(s) * H, n)
def norme(s): return s / (np.abs(s).max() + 1e-9)
def bruit(d, bas, haut, pente=2): return norme(filtre(R.standard_normal(int(d * SR)), bas, haut, pente))
def lent(d, f, a=0., b=1.):      # variation lente et irreguliere entre a et b
    n = max(4, int(d * f) + 4); x = np.linspace(0, n - 1, int(d * SR)); y = R.random(n); i = np.minimum(x.astype(int), n - 2); k = x - i; k = k * k * (3 - 2 * k); return a + (b - a) * (y[i] * (1 - k) + y[i + 1] * k)
def glisse(f): return np.sin(PI2 * np.cumsum(f) / SR)
def scie(f, ph=0.): p = (np.cumsum(f) / SR + ph) % 1; return 2 * p - 1
def conv(a, b): n = 1 << int(np.ceil(np.log2(len(a) + len(b)))); return np.fft.irfft(np.fft.rfft(a, n) * np.fft.rfft(b, n), n)[:len(a) + len(b) - 1]
def corps(modes, d=2.):      # resonances d'une piece de metal : (frequence, force, duree)
    x = tt(d); return sum(a * np.sin(PI2 * f * x + R.uniform(0, 6)) * np.exp(-x / q) for f, a, q in modes)
def pose(s, t, v=1., pan=0., env_=None, lieu=None):
    """v : volume direct ; pan : -1 a 1 ; env_ : part envoyee dans la reverberation lieu"""
    a = int(t * SR); s = s[:len(sec_) - a]; g = np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.41
    sec_[a:a + len(s)] += s[:, None] * v * g
    if lieu: rev[lieu][a:a + len(s)] += s[:, None] * v * g * env_
METAL = lambda b, n=22, q=.5: [(b * k ** 1.32 * R.uniform(.94, 1.06), 1 / k ** .7, q * R.uniform(.4, 1.3) / k ** .35) for k in range(1, n)]
def impact(b, d, dur, sub=48., brut=.5):      # choc de tole : resonances, bruit et basse qui tombe
    x = tt(d); e = np.zeros(int(d * SR)); e[:int(.012 * SR)] = R.standard_normal(int(.012 * SR)); s = norme(conv(e, corps(METAL(b, 24, dur), d))[:len(e)]) + brut * bruit(d, 80, 5000) * np.exp(-x / (dur * .35)); return norme(np.tanh(2.2 * (s + 1.1 * glisse(sub * (1 + 1.6 * np.exp(-x / .05))) * np.exp(-x / (dur * .9)))))
def grincement(d, f0, f1, b):      # metal force : avance par a-coups, comme un archet, dans un corps resonant
    n = int(d * SR); f = np.interp(tt(d), (0, d), (f0, f1)) * lent(d, 5, .6, 1.5); p = np.cumsum(f) / SR; e = np.zeros(n); i = np.flatnonzero(np.diff(np.floor(p)) > 0); e[i] = R.uniform(.4, 1, len(i)); return norme(conv(e, corps(METAL(b, 20, .16), .8))[:n]) * env(tt(d), (0, 0), (d * .3, 1), (d * .8, .8), (d, 0))
def cuivres(d, notes, ouvert, att=.15):      # nappe de graves desaccordee, dont le timbre s'ouvre
    x = tt(d); s = sum(scie(np.full(len(x), f * k), R.random()) for f in notes for k in (.994, 1., 1.007)); a, b = filtre(s, 25, 170, 2), filtre(s, 25, ouvert, 2); m = env(x, (0, 0), (att, 1), (d * .35, .5), (d, 0)); return norme(np.tanh((a * .8 + b * m) / 2.5)) * env(x, (0, 0), (att, 1), (d * .4, .7), (d, 0))
def coeur(v=1.): x = tt(.7); return v * (glisse(52 * (1 + .5 * np.exp(-x / .03))) * np.exp(-x / .09) + .7 * np.roll(glisse(46 * (1 + .4 * np.exp(-x / .03))) * np.exp(-x / .08) * (x < .4), int(.27 * SR)))
def feu(d):      # fournaise : grondement sature, battements d'air, crepitements
    x = tt(d); s = bruit(d, 28, 260, 1) * lent(d, 11, .45, 1.) * 1.5 + bruit(d, 200, 2600, 1) * lent(d, 17, .15, .75) * .8; k = np.zeros(len(x)); i = R.integers(0, len(x) - 400, int(d * 26)); k[i] = R.uniform(.2, 1, len(i)); return np.tanh(1.5 * (s + .5 * norme(conv(k, bruit(.02, 900, 7000) * np.exp(-tt(.02) / .004))[:len(x)])))

# ---------------------------------------------------------------- 0 a 12,6 s : la cabine, presque rien
x = tt(12.8); e = env(x, (0, 0), (1.5, 1), (9.7, 1), (10.05, .25), (12.8, .1)); pose(filtre(np.sin(PI2 * 50 * x) + .5 * np.sin(PI2 * 100.3 * x) + .25 * np.sin(PI2 * 150.2 * x), 0, 400) * e * lent(12.8, .6, .7, 1.), 0, .040)
pose(bruit(12.8, 120, 900, 1) * e * lent(12.8, .5, .5, 1.), 0, .035, -.3, .3, "cabine"); pose(filtre(glisse(36.7 + 1.2 * np.sin(PI2 * .11 * x)), 0, 90) * env(x, (0, 0), (5, .5), (12.6, 1), (12.8, .8)), 0, .13)
for t, b in ((2.3, 310), (4.6, 260), (8.9, 285)): pose(grincement(.9, 16, 9, b), t, .035, R.uniform(-.7, .7), .8, "cabine")
for t in (1.1, 5.2, 6.0, 9.6): s = tt(.05); pose(norme(filtre(R.standard_normal(len(s)), 700, 5000) * np.exp(-s / .005)), t, .06, R.uniform(-.4, .4), .5, "cabine")
for t in np.arange(5.4, 12.4, 1.): pose(coeur(), t, .10 + .025 * (t - 5.4))      # un coeur, a peine
# les relais, module apres module
for k in range(24): t = 10.42 + .085 * k; pose(impact(R.uniform(62, 80), .9, .22, 44, .35), t, .075 + .003 * k, -.8 + 1.6 * k / 23, .8, "hangar")
pose(cuivres(2.6, (36.7, 55.), 500, 1.2), 10.6, .20, 0, .4, "hangar")

# ---------------------------------------------------------------- 12,6 a 17 s : la montee, l'aspiration
d = 4.15; x = tt(d); k = x / d; f = 27 + 120 * k ** 2.1; s = sum(scie(f * h * (1 + .003 * j), R.random()) / h ** .5 for h in (1, 2, 3) for j in (-1, 0, 1)); s = filtre(s, 25, 420, 1) * (1 - k) + filtre(s, 40, 2600, 1) * k * .8; s = np.tanh(s * .6) * env(x, (0, .25), (1.6, .5), (3.6, 1.), (d, 1.1)); pose(s * (1 + .35 * np.sin(PI2 * np.cumsum(2 + 9 * k ** 2) / SR)), 12.55, .24, 0, .35, "hangar")
pose(filtre(glisse(240 + 2300 * k ** 2.4) + .6 * glisse(243 + 2330 * k ** 2.4), 200, 5000) * k ** 2.2, 12.55, .055, .25, .6, "hangar"); pose(bruit(d, 150, 6000, 1) * k ** 3.2, 12.55, .30, -.2, .3, "hangar")
for t, b in ((14.0, 95), (15.0, 78), (15.7, 88)): pose(grincement(1.3, 14, 34, b), t, .20, R.uniform(-.6, .6), .7, "hangar")
for t in np.arange(12.6, 16.4, .8): pose(coeur(), t, .28)
pose(cuivres(4.2, (36.7, 73.4, 87.3), 900, 3.6), 12.6, .30, 0, .3, "hangar"); x = tt(.55); pose(bruit(.55, 60, 3000, 1) * (x / .55) ** 3, 16.17, .55)

# ---------------------------------------------------------------- 17 a 36,2 s : le couloir
x = tt(3.5); pose(np.tanh(2.4 * glisse(30 + 62 * np.exp(-x / .35))) * np.exp(-x / 1.1), 17, .62); pose(impact(41, 3., 1.3, 38, .9), 17, .50, 0, .6, "couloir"); pose(cuivres(5, (36.7, 55., 73.4), 1300, .04), 17, .42, 0, .5, "couloir")
d = 19.2; x = tt(d); e = env(x, (0, 1), (2, .75), (9, .7), (13, .9), (15.4, 1.), (18.6, .8), (d, .8))
for bas, haut, v, p in ((30, 90, .34, 0), (90, 240, .20, -.7), (180, 480, .15, .7), (420, 950, .070, -.4), (800, 1900, .040, .5)): pose(bruit(d, bas, haut, 3) * lent(d, 1.7, .15, 1.) * e, 17, v, p, .35, "couloir")      # vent immense, en bandes qui respirent
pose(glisse(31 + 2 * np.sin(PI2 * .13 * x)) * e * lent(d, .7, .5, 1.), 17, .16)
def passage(t, v, p0, p1, haut):      # quelque chose d'enorme passe
    x = tt(3.); m = np.exp(-((x - 1.5) / .42) ** 2); s = bruit(3., 45, haut, 1) * m + .6 * glisse(np.where(x < 1.5, 58, 44) + 5 * np.tanh((1.5 - x) * 4)) * m; pose(s * env(x, (0, 1), (3, .3)), t - 1.5, v, p0, .5, "couloir"); pose(s * env(x, (0, .3), (3, 1)), t - 1.5, v, p1, .5, "couloir")
passage(22.7, .30, .6, -.8, 700); passage(24.9, .34, .6, -.8, 500); [passage(t, .17, p, -p, 900) for t, p in ((26.5, .8), (27.2, -.8), (27.9, .8), (28.6, -.8))]
def note(f, d=4.):      # motif : re, la, sol, comme une question qui se dissout
    x = tt(d); g = f * (1 - .012 * (x / d) ** 2 + .004 * np.sin(PI2 * 3.7 * x) * x / d); return norme(sum(a * glisse(g * h) * np.exp(-x / q) for h, a, q in ((1, 1, 1.6), (2.003, .35, .9), (3.01, .18, .5), (5.4, .06, .2), (.5, .4, 1.8)))) * env(x, (0, 0), (.012, 1), (d, 0))
for t, f in ((18.6, 293.66), (19.9, 440.), (21.2, 392.)): pose(note(f), t, .050, -.25, 2.4, "couloir")
for t, f in ((26.3, 293.66), (27.4, 440.), (28.5, 392.)): pose(note(f * .5), t, .07, .25, 2.4, "couloir")
# les voix : cordes vocales sombres, accord tendu, aucun mot
d = 5.4; x = tt(d); S = np.zeros((2, len(x)))
for i in range(14): f = (73.4, 110., 116.5, 146.8, 155.6, 220., 233.1)[i % 7] * R.uniform(.992, 1.008); s = scie(f * (1 + .006 * np.sin(PI2 * R.uniform(4, 5.6) * x + i)) * np.ones(len(x)), R.random()); S[i % 2] += s * lent(d, .8, .4, 1.)
for c in (0, 1): v = sum(a * filtre(S[c], b * .86, b * 1.16, 5) for b, a in ((430 + 60 * c, 1.), (820, .6), (2500, .12))); pose(norme(v) * env(x, (0, 0), (2.6, .8), (4.2, 1.), (d, 0)), 25.2, .20, 1.4 * c - .7, 1.3, "couloir"); pose(bruit(d, 900, 5200, 2) * lent(d, 6, 0, 1) ** 2 * env(x, (0, 0), (2, 1), (4.6, 1), (d, 0)), 25.2, .032, .8 - 1.6 * c, .8, "couloir")
for t in np.arange(23.6, 32., 1 / .9): x = tt(.42); s = np.concatenate([np.sign(glisse(np.full(len(x), f))) * env(x, (0, 0), (.02, 1), (.36, 1), (.42, 0)) for f in (311., 233.)]); pose(filtre(s, 150, 900, 2), t, .060 + .010 * (t - 23.6) / 2, .3, .4, "cabine")      # alarme etouffee, au rythme de la lumiere rouge
for t, d, a, b, m, v in ((25.4, 1.6, 12, 26, 82, .16), (28.0, 1.6, 15, 32, 74, .22), (29.8, 1.5, 18, 40, 66, .34), (31.0, 1.1, 26, 70, 92, .38), (31.5, .6, 40, 120, 110, .36)): pose(grincement(d, a, b, m), t, v, R.uniform(-.4, .4), .5, "couloir")
for k in range(5): pose(impact(130 + 22 * k, .8, .25, 60, .8), 31.12 + .15 * k, .26, -.5 + .25 * k, .4, "couloir")
x = tt(1.); pose(bruit(1., 100, 4500, 1) * x ** 3, 31.0, .30)
pose(impact(52, 2.5, .9, 40, 1.1), 32.0, .62, -.2, .5, "couloir"); pose(impact(37, 4., 1.6, 33, 1.2), 32.62, .85, 0, .7, "couloir"); x = tt(3.5); pose(np.tanh(3 * glisse(26 + 70 * np.exp(-x / .3))) * np.exp(-x / 1.2), 32.62, .60); pose(cuivres(3.6, (34.6, 36.7, 51.9, 73.4), 1700, .03), 32.62, .46, 0, .5, "couloir")
for k in range(34): t = 32.7 + 2.9 * R.random() ** 1.6; pose(impact(R.uniform(110, 420), .7, .18, 70, .5), t, R.uniform(.05, .20), R.uniform(-.9, .9), .5, "couloir")
for t, m in ((33.3, 58), (34.2, 70), (34.9, 50)): pose(grincement(1.4, 60, 15, m), t, .34, R.uniform(-.5, .5), .5, "couloir")
x = tt(3.55); pose(filtre(glisse(620 - 330 * (x / 3.55) + 60 * np.sin(PI2 * 1.8 * x)), 100, 1500) * env(x, (0, 0), (.8, 1), (3.55, 1)), 32.65, .07, .4, .6, "couloir")

# ---------------------------------------------------------------- 36,2 a 40 s : le silence
VIDE = (36.2, 40.); vide = np.zeros((len(sec_), 2))
def dedans(s, t, v, p=0.): a = int(t * SR); vide[a:a + len(s)] += s[:, None] * v * np.array([1 - max(0, p), 1 + min(0, p)])
x = tt(3.8); dedans(glisse(np.full(len(x), 34.)) * env(x, (0, .6), (1, 1), (3.8, 1)), 36.2, .13); dedans(np.sin(PI2 * 5400 * x) * env(x, (0, .0), (.1, 1), (2.6, .15), (3.8, 0)), 36.2, .010); dedans(bruit(3.8, 150, 500, 2) * (.5 - .5 * np.cos(PI2 * x / 1.9)) ** 2, 36.2, .045)      # basse, acouphene, souffle
for t in (36.75, 37.75, 38.75): dedans(coeur(), t, .42)
x = tt(1.1); dedans(bruit(1.1, 50, 2500, 1) * (x / 1.1) ** 4, 38.92, .50)

# ---------------------------------------------------------------- 40 a 50 s : la chute
x = tt(3.5); pose(np.tanh(3 * glisse(30 + 60 * np.exp(-x / .3))) * np.exp(-x / 1.), 40, .62); pose(impact(44, 2.5, .8, 40, 1.4), 40, .55, 0, .3, "hangar"); x = tt(3.42); pose(feu(3.42) * env(x, (0, .5), (.5, 1), (3.38, 1), (3.42, 0)), 40, .46, -.15); pose(feu(3.42) * env(x, (0, .5), (.5, 1), (3.38, 1), (3.42, 0)), 40, .36, .5)
[pose(grincement(1.2, 30, 55, m), t, .26, p, .2, "hangar") for t, m, p in ((40.5, 64, -.5), (41.5, 52, .5), (42.3, 72, 0))]; pose(cuivres(3.4, (36.7, 43.65, 73.4), 1200, 1.4), 40, .30)
x = tt(2.6); pose(bruit(2.6, 90, 500, 1) * lent(2.6, 1.2, .4, 1.), 43.4, .055, -.4); pose(bruit(2.6, 30, 130, 2) * env(x, (0, .25), (2.6, 1)), 43.4, .16, .5, .5, "couloir"); pose(note(440 * .5, 2.6), 43.7, .045, 0, 2., "couloir")      # tres loin : presque rien, le vent du desert
d = 3.9; x = tt(d); k = x / d; pose(feu(d) * (.55 + .45 * k), 46, .46, -.3); pose(feu(d) * (.55 + .45 * k), 46, .46, .4); pose(np.tanh(2 * glisse(32 + 24 * k)) * (.5 + .5 * k), 46, .30)
m = np.zeros(len(x))      # montee sans fin (gamme de Shepard), et le sifflement de la chute
for j in range(7): o = (j + k * 1.6) % 7; f = 32 * 2 ** o; m += glisse(f) * np.exp(-((o - 3.2) / 1.5) ** 2)
pose(norme(m) * k ** 1.2, 46, .20); pose(filtre(glisse(1150 - 700 * k ** 1.3) + .5 * bruit(d, 500, 1600), 200, 3000) * k ** 1.5, 46, .15, .2); pose(cuivres(d, (34.6, 36.7, 69.3, 73.4), 2400, 3.7), 46, .42)
for t in np.arange(46., 49.8, .5): pose(coeur(), t, .34)

# ---------------------------------------------------------------- reverberations, coupures, niveau
def ir(d, haut, pre): x = tt(d); return np.stack([np.concatenate([np.zeros(int(pre * SR)), filtre(R.standard_normal(len(x)), 90, haut, 1) * np.exp(-x * 6.9 / d)]) for _ in (0, 1)], 1)
mix = sec_[:L].copy()
for k, (d, h, p, v) in dict(cabine=(.5, 3500, .004, .020), hangar=(3.4, 2600, .035, .020), couloir=(6.5, 1700, .06, .017)).items():
    H = ir(d, h, p)
    for c in (0, 1): mix[:, c] += v * conv(rev[k][:L, c], H[:, c])[:L]
T = np.arange(L) / SR
def porte(*p): return np.interp(T, [q[0] for q in p], [q[1] for q in p])[:, None]
mix *= porte((0, 1.9), (9.8, 1.9), (10.4, 1), (16.70, 1), (16.73, 0), (16.995, 0), (17., 1), (36.19, 1), (36.21, .0), (39.99, 0), (40., 1), (43.39, 1), (43.42, .9), (50, .9))      # silences nets
def plafond(m, cible): r = np.sqrt(np.convolve((m ** 2).mean(1), np.ones(4800) / 4800, "same")); return m * np.minimum(1, (cible / np.maximum(r, 1e-6)) ** .6)[:, None]
def equilibre(s):      # les haut-parleurs du casque rendent mal l'extreme grave : on l'allege et on ouvre les mediums
    f = np.maximum(np.fft.rfftfreq(len(s), 1 / SR), 1); g = (f ** 4 / (f ** 4 + 30. ** 4)) * np.interp(np.log2(f), np.log2([20, 60, 130, 350, 1200, 4500, 12000, 24000]), [.40, .48, .85, 1.35, 1.9, 1.9, 1.3, 1.]); return np.fft.irfft(np.fft.rfft(s) * g, len(s))
mix = np.stack([equilibre(mix[:, c]) for c in (0, 1)], 1)
mix = np.tanh(plafond(mix, .20) * 1.5) + vide[:L]; mix *= porte((0, 1), (49.895, 1), (49.9, 0), (50, 0)); mix *= .89 / np.abs(mix).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype("<i2").tobytes())
for a, b in ((0, 5.2), (5.2, 10), (10, 12.6), (12.6, 16.7), (16.75, 16.98), (17, 21.5), (21.5, 26), (26, 30), (30, 32.6), (32.6, 36.2), (36.25, 39), (40, 43.4), (43.4, 46), (46, 49.9), (49.92, 50)): q = mix[int(a * SR):int(b * SR)]; print(f"{a:5.1f} a {b:5.1f} s : {20 * np.log10(np.sqrt((q ** 2).mean()) + 1e-9):6.1f} dB moyen, {20 * np.log10(np.abs(q).max() + 1e-9):6.1f} dB crete")
