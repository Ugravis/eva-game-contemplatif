# Sons provisoires du jeu, entierement synthetises (aucun service, aucun echantillon exterieur). Usage : python3 jeu_sons.py dossier_sortie [nom ...]
# Tempo 60, re mineur. Musiques et ambiances en boucle sans raccord : tout est fabrique sur un tour, la fin deborde sur le debut.
# Les sons courts sont secs : la reverberation est ajoutee dans Unity. Seules les musiques ont la leur.
import os, sys, wave
import numpy as np
SR, PI2 = 32000, 2 * np.pi; RE = 73.42; R = np.random.default_rng(7)      # re grave
RE2, FA2, SOL2, LA2, SIB2, DO3 = (RE * 2 ** (k / 12) for k in (0, 3, 5, 7, 8, 10)); tt = lambda d: np.arange(int(d * SR)) / SR
norme = lambda s: s / (np.abs(s).max() + 1e-9)
env = lambda x, *p: np.interp(x, [q[0] for q in p], [q[1] for q in p])
def filtre(s, bas=0, haut=0, pente=3):      # circulaire : une boucle filtree reste une boucle
    f = np.maximum(np.fft.rfftfreq(len(s), 1 / SR), .5); H = np.ones_like(f)
    if bas: H /= np.sqrt(1 + (bas / f) ** (2 * pente))
    if haut: H /= np.sqrt(1 + (f / haut) ** (2 * pente))
    return np.fft.irfft(np.fft.rfft(s) * H, len(s))
bruit = lambda d, bas, haut, pente=2: norme(filtre(R.standard_normal(int(d * SR)), bas, haut, pente))
def lent(d, f, a=0., b=1.):      # variation lente et irreguliere entre a et b, qui boucle
    n = max(3, int(d * f)); y = R.random(n); x = np.arange(int(d * SR)) / (d * SR) * n; i = x.astype(int) % n; k = x % 1; k = k * k * (3 - 2 * k); return a + (b - a) * (y[i] * (1 - k) + y[(i + 1) % n] * k)
glisse = lambda f: np.sin(PI2 * np.cumsum(f) / SR)
def conv(a, b): n = 1 << int(np.ceil(np.log2(len(a) + len(b)))); return np.fft.irfft(np.fft.rfft(a, n) * np.fft.rfft(b, n), n)[:len(a) + len(b) - 1]
def corps(modes, d): x = tt(d); return sum(a * np.sin(PI2 * f * x + R.uniform(0, 6)) * np.exp(-x / q) for f, a, q in modes if f < SR * .45)
METAL = lambda b, n=20, q=.5: [(b * k ** 1.32 * R.uniform(.94, 1.06), 1 / k ** .7, q * R.uniform(.4, 1.3) / k ** .35) for k in range(1, n)]
VERRE = lambda b, q=1.: [(b * m * R.uniform(.997, 1.003), a, q * t) for m, a, t in ((1, 1, 1), (2.32, .5, .6), (4.25, .28, .35), (6.63, .14, .2), (9.4, .07, .12))]
def frappe(modes, d, dur=.004, haut=6000): e = R.standard_normal(int(dur * SR)) * np.hanning(int(dur * SR)); return norme(conv(filtre(np.pad(e, (0, 400)), 0, haut), corps(modes, d))[:int(d * SR)])
def bords(s, a=.004, b=.05): x = np.arange(len(s)) / SR; return s * np.minimum(1, x / a) * np.minimum(1, (x[-1] - x) / b)

class Boucle:
    """un tour de d secondes, en stereo : ce qui depasse la fin revient au debut"""
    def __init__(s, d): s.d = d; s.n = int(d * SR); s.sec = np.zeros((s.n, 2)); s.env = np.zeros((s.n, 2))
    def pose(s, x, t, v=1., pan=0., rev=0.):
        g = v * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.41; i = (int(t * SR) + np.arange(len(x))) % s.n
        for c in (0, 1): np.add.at(s.sec[:, c], i, x * g[c]); np.add.at(s.env[:, c], i, x * g[c] * rev)
    def fini(s, duree, haut):      # salle : bruit qui s'eteint, plus sombre avec le temps
        r = s.sec.copy(); x = tt(min(duree * 1.6, s.d))
        for c in (0, 1): h = filtre(R.standard_normal(len(x)), 120, haut, 1) * np.exp(-6.9 * x / duree) * np.minimum(1, x / .02); h /= np.sqrt((h ** 2).sum()); r[:, c] += np.fft.irfft(np.fft.rfft(s.env[:, c]) * np.fft.rfft(h, s.n), s.n)
        return r

# ---------------------------------------------------------------- Instruments
def nappe(d, f, clair=900):      # cordes tenues, chaudes
    x = tt(d); s = sum(sum(np.sin(PI2 * f * k * m * x + R.uniform(0, 6)) / m ** 1.25 for m in range(1, 12) if f * m < clair * 2.5) for k in (.9965, 1.0, 1.0032)); return norme(filtre(s, 0, clair, 1)) * np.sin(np.pi * np.minimum(1, x / d)) ** .7
def flute(d, f):      # flute grave : souffle, vibrato tardif
    x = tt(d); vi = 1 + .0045 * np.sin(PI2 * 4.6 * x) * np.minimum(1, np.maximum(0, x - .5)); s = glisse(f * vi) + .22 * glisse(2 * f * vi) + .10 * glisse(3 * f * vi) + .16 * bruit(d, f * .9, f * 5); return s * env(x, (0, 0), (.28, 1), (d * .6, .8), (d, 0))
def pince(f, d=4.):      # corde pincee, basse
    n = int(d * SR); p = int(SR / f); y = np.zeros(n); b = filtre(R.standard_normal(p), 0, 2600, 1); b -= b.mean(); y[:p] = b
    for i in range(p, n, p - 1): q = y[i - p:i - p + min(p - 1, n - i) + 1]; y[i:i + len(q) - 1] = .4975 * (q[:-1] + q[1:])
    return bords(norme(y), .002, .4)
def bol(f, d=9.): x = tt(d); return norme(sum(a * np.sin(PI2 * f * m * x) * np.exp(-x / q) * (1 + .25 * np.sin(PI2 * b * x)) for m, a, q, b in ((1, 1, 4, .7), (1.004, .5, 4, .3), (2.71, .45, 2.4, 1.1), (5.18, .16, 1.1, 1.7)))) * np.minimum(1, x / .02)
def voix(d, f, voyelle=((420, 80, 1), (850, 110, .5), (2500, 160, .07))):      # voix graves sans paroles : corde vocale a travers les formants
    s = 0
    for k in range(5): p = np.cumsum(f * 2 ** (R.normal(0, 9) / 1200) * (1 + .006 * lent(d, 2.4, -1, 1))) / SR + R.random(); s = s + (2 * (p % 1) - 1)
    F = np.fft.rfft(s); q = np.fft.rfftfreq(len(s), 1 / SR); H = sum(a / (1 + ((q - c) / l) ** 2) for c, l, a in voyelle) + .25 / (1 + (q / (f * 1.6)) ** 4); s = norme(np.fft.irfft(F * H, len(s))); x = tt(d); return s * env(x, (0, 0), (d * .28, 1), (d * .65, .85), (d, 0))
def motif(f, d=5.): x = tt(d); return norme(corps(VERRE(f, 1.5), d) + .5 * np.sin(PI2 * f / 2 * x) * np.exp(-x / 1.4)) * np.minimum(1, x / .006)

# ---------------------------------------------------------------- Musiques, 64 s : 8 accords de 8 s
def Musique_Parvis():
    b = Boucle(64)
    for i, ac in enumerate(((RE2, LA2, FA2 * 2), (RE2, SIB2, FA2 * 2), (FA2, DO3, LA2 * 2), (SOL2, RE2 * 2, SIB2 * 2)) * 2):
        for k, f in enumerate(ac): b.pose(nappe(12.5, f, 520 + 170 * (i % 4)), i * 8 - 2, .115 / (1 + .35 * k), (-.45, .4, -.1)[k], .5)
    for t, f, d in ((10, RE2 * 4, 3.4), (13.2, DO3 * 2, 2.2), (15.3, LA2 * 2, 4.6), (34, FA2 * 4, 3.), (36.8, RE2 * 4, 2.4), (39, SOL2 * 2, 5.2), (52, LA2 * 2, 5.)): b.pose(flute(d, f), t, .085, .25, .9)
    for t, f in ((4, RE2 * 2), (5, LA2 * 2), (20, FA2 * 2), (21.5, DO3 * 2), (27, SOL2 * 2), (44, RE2 * 2), (45, LA2 * 2), (46, RE2 * 4), (59, SIB2)): b.pose(pince(f), t, .13, -.35, .7)
    return b.fini(3.4, 2600)
def Musique_Nef():
    b = Boucle(64)
    for i, ac in enumerate(((RE2, LA2), (RE2, SIB2), (SOL2 / 2, RE2 * 2), (LA2 / 2, LA2)) * 2):
        for k, f in enumerate(ac): b.pose(voix(11.5, f), i * 8 - 1.8, .17 / (1 + .3 * k), (-.4, .45)[k], .9)
        b.pose(nappe(12, ac[0] / 2 if ac[0] > 60 else ac[0], 160), i * 8 - 2, .12, 0, .3)
    for t, f in ((2, RE2 * 2), (13, LA2 * 2), (25, FA2 * 2), (35, RE2 * 2), (50, SOL2 * 2), (57, LA2 * 2)): b.pose(bol(f), t, .10, R.uniform(-.5, .5), .8)
    for t, f in ((29, LA2 * 2), (45, FA2 * 2)): b.pose(voix(7, f, ((560, 90, 1), (1050, 120, .6), (2600, 170, .1))), t, .055, .1, 1.)
    return b.fini(6.5, 2000)

def Musique_Ouverture():      # 44 s, jouee une fois : une note, puis la salle s'ouvre, puis elle laisse la place a la boucle du parvis
    b = Boucle(56)
    b.pose(motif(RE2 * 4, 6), .2, .20, 0, 1.2); b.pose(motif(LA2 * 2, 6), 4, .18, -.2, 1.2); b.pose(motif(SOL2 * 2, 6), 7, .18, .2, 1.2)
    for t, ac, v in ((2, (RE2, LA2), .10), (10, (SIB2 / 2, FA2 * 2, RE2 * 2), .15), (18, (FA2, DO3, LA2 * 2), .19), (26, (SOL2, RE2 * 2, SIB2 * 2), .22), (33, (RE2, LA2, FA2 * 2, RE2 * 4), .15)):
        for k, f in enumerate(ac): b.pose(nappe(12, f, 500 + 40 * t), t, v / (1 + .3 * k), (-.45, .4, -.1, .2)[k], .7)
        if t >= 10 and t < 33: b.pose(voix(10, ac[0], ((480, 90, 1), (950, 120, .5), (2500, 170, .08))), t + .5, v * .55, .15, 1.)
    for t, f, d in ((19, LA2 * 2, 3.), (22, DO3 * 2, 2.4), (24.4, RE2 * 4, 5.2), (31, SIB2 * 2, 2.4), (33.4, LA2 * 2, 5.)): b.pose(flute(d, f), t, .085, .2, 1.)
    s = b.fini(5, 2600)[:44 * SR]; x = np.arange(len(s)) / SR; return s * env(x, (0, 1), (38, 1), (44, 0))[:, None]

# ---------------------------------------------------------------- Ambiances, 24 s, tres basses
def fond(*bandes, d=24):
    b = Boucle(d)
    for bas, haut, v, pan, f, mini in bandes: b.pose(bruit(d, bas, haut) * lent(d, f, mini, 1.), 0, v, pan)
    return b.sec
def Ambiance_Capsule(): s = fond((50, 160, .30, -.2, .3, .6), (120, 420, .10, .4, .4, .3)); x = tt(24); return s + (.07 * np.sin(PI2 * 50 * x) + .03 * np.sin(PI2 * 100 * x) + .016 * np.sin(PI2 * 150 * x))[:, None] * lent(24, .8, .5, 1.)[:, None]
def Ambiance_Parvis(): return fond((40, 130, .30, 0, .3, .4), (110, 330, .18, -.7, .35, .15), (180, 560, .12, .7, .3, .1), (2200, 6000, .012, .5, .6, 0.))
def Ambiance_Nef(): return fond((35, 100, .26, 0, .2, .6), (160, 520, .05, -.6, .4, .3), (500, 1500, .020, .6, .9, .2))

# ---------------------------------------------------------------- Capsule
def Alarme():      # deux tons doux, une fois par seconde environ
    x = tt(2.4); s = np.zeros(len(x))
    for t, f in ((0, RE2 * 8), (.42, LA2 * 4)): y = tt(.4); i = int(t * SR); s[i:i + len(y)] += (np.sin(PI2 * f * y) + .3 * np.sin(PI2 * 2 * f * y) + .12 * np.sin(PI2 * 3 * f * y)) * np.minimum(1, y / .012) * np.minimum(1, (.4 - y) / .12)
    return s * .5
def Gresillement(): d = 6; k = np.zeros(d * SR); i = R.integers(0, len(k), 260); k[i] = R.uniform(-1, 1, 260) ** 3; return .5 * norme(filtre(k, 900, 9000, 1)) * lent(d, 2.5, 0, 1) ** 2 + .05 * bruit(d, 2500, 9000) * lent(d, 3, .1, 1)
def Fuite_Air(): d = 6; return .35 * bruit(d, 1800, 7500, 1) * lent(d, 1.3, .55, 1) + .12 * bruit(d, 3400, 3900, 4) * lent(d, .9, 0, 1)
def Etincelle(): d = .5; x = tt(d); k = (R.random(len(x)) < .02 * np.exp(-x / .09)) * R.uniform(.3, 1, len(x)); return bords(norme(filtre(k + 1e-4 * R.standard_normal(len(x)), 1200, 0, 1)) * .8)
def grincement(d, f0, f1, b): n = int(d * SR); f = np.interp(tt(d), (0, d), (f0, f1)) * lent(d, 5, .6, 1.5); e = np.zeros(n); i = np.flatnonzero(np.diff(np.floor(np.cumsum(f) / SR)) > 0); e[i] = R.uniform(.4, 1, len(i)); return norme(conv(e, corps(METAL(b, 20, .16), .8))[:n]) * env(tt(d), (0, 0), (d * .3, 1), (d * .8, .5), (d, 0))
def Tole_1(): return grincement(1.6, 18, 9, 170) * .8
def Tole_2(): return grincement(1.2, 10, 22, 130) * .8
def Tole_3(): return bords(frappe(METAL(210, 20, .35), 1.2) * .7)
def Bouton(): s = frappe(METAL(150, 16, .09), .5); x = tt(.5); return bords(.8 * norme(s + .9 * glisse(60 * (1 + np.exp(-x / .02))) * np.exp(-x / .07)))
def Ejection():      # quart de seconde d'air, detonation sourde, sable
    d = 3.2; x = tt(d); s = np.tanh(2 * glisse(38 + 80 * np.exp(-x / .06)) * np.exp(-x / .5)) + .8 * bruit(d, 60, 1500, 1) * np.exp(-x / .22) + .5 * frappe(METAL(70, 24, .8), d) + .12 * bruit(d, 2500, 8000, 1) * env(x, (0, .6), (.5, .3), (3, 0)); return bords(norme(s), .002, .3)
def Porte_Tombe(): d = 2.; x = tt(d); return bords(norme(.8 * frappe(METAL(85, 24, .45), d, .012) + glisse(44 + 40 * np.exp(-x / .04)) * np.exp(-x / .18) + .25 * bruit(d, 900, 6000, 1) * np.exp(-x / .35)), .002, .3)
def Appel():      # l'appel repart : bips, bruit de fond, puis trois notes lointaines repondent a 3 s
    d = 7.5; x = tt(d); s = .10 * bruit(d, 500, 3500) * env(x, (0, 0), (.3, 1), (2.8, .8), (3.4, .15), (d, 0)) * lent(d, 6, .4, 1)
    for t in (.0, .22, .44): y = tt(.12); i = int(t * SR); s[i:i + len(y)] += .3 * np.sin(PI2 * 880 * y) * np.hanning(len(y))
    for t, f in ((3.1, RE2 * 8), (4.1, LA2 * 4), (5.1, SOL2 * 4)): y = motif(f, 2.4); i = int(t * SR); y = y[:len(s) - i]; s[i:i + len(y)] += .38 * filtre(y, 300, 2600)
    return bords(s, .01, .3)
def Annee():      # l'annee defile puis renonce
    s = np.zeros(int(1.9 * SR)); t = 0
    for k in range(17): y = tt(.03); i = int(t * SR); s[i:i + len(y)] += .3 * np.sign(np.sin(PI2 * (500 + 55 * k) * y)) * np.hanning(len(y)); t += .045 + .004 * k
    y = tt(.45); i = int(1.4 * SR); s[i:i + len(y)] += .35 * np.sin(PI2 * 185 * y) * np.exp(-y / .15); return filtre(bords(s), 0, 5000, 1)

# ---------------------------------------------------------------- Reveil et ejection
def Impact():      # une demi-seconde de silence, choc sourd, metal qui se tord, sable qui coule, presque rien
    d = 8; x = tt(d); s = np.zeros(d * SR)
    def p(y, t, v): i = int(t * SR); y = y[:len(s) - i]; s[i:i + len(y)] += v * y
    y = tt(2.6); p(np.tanh(3 * glisse(34 + 70 * np.exp(-y / .05)) * np.exp(-y / .6)) + .8 * norme(filtre(R.standard_normal(len(y)), 40, 1200, 1)) * np.exp(-y / .25), .5, 1.); p(frappe(METAL(58, 24, 1.1), 3., .02), .5, .7); p(frappe(METAL(83, 24, .7), 2., .012), .82, .4)
    for t, f, v in ((1.2, 95, .34), (2.1, 70, .28), (3.4, 110, .16)): p(grincement(1.7, 46, 11, f), t, v)
    y = tt(5.4); p(bruit(5.4, 1500, 7500, 1) * env(y, (0, 0), (.5, 1), (2.4, .35), (5.4, 0)) * lent(5.4, 8, .3, 1), 1.3, .11); p(frappe(METAL(320, 14, .25), 1.), 5.9, .07); return bords(norme(s), .002, .6)
def Acouphene(): d = 4; x = tt(d); return .30 * (np.sin(PI2 * 5200 * x) + .4 * np.sin(PI2 * 5207.25 * x)) * (1 + .15 * np.sin(PI2 * .5 * x)) / 1.4
def Coeur():      # deux battements, 2 s, en boucle
    s = np.zeros(2 * SR)
    for t, v in ((.05, 1), (.33, .7), (1.05, .95), (1.33, .66)): y = tt(.4); i = int(t * SR); s[i:i + len(y)] += v * glisse(50 * (1 + .6 * np.exp(-y / .03))) * np.exp(-y / .10) * np.minimum(1, y / .004)
    return .8 * norme(filtre(s, 0, 260, 1))
def Souffle(): d = 7; x = tt(d); e = np.sin(np.pi * np.clip(x / 2.6, 0, 1)) ** 2 + .75 * np.sin(np.pi * np.clip((x - 3.1) / 3.2, 0, 1)) ** 2; return .4 * (bruit(d, 380, 1500, 1) + .4 * bruit(d, 1800, 4200, 1)) * e
def Relais(): return bords(.8 * norme(frappe(METAL(340, 10, .05), .5) + .4 * frappe(METAL(95, 10, .12), .5)))
def Verrou(): d = 1.1; x = tt(d); return bords(norme(frappe(METAL(120, 20, .28), d, .006) + .9 * glisse(52 + 60 * np.exp(-x / .02)) * np.exp(-x / .09) + .35 * bruit(d, 1500, 8000, 1) * np.exp(-x / .05)) * .9)
def Sifflement(): d = 2.6; x = tt(d); return .4 * (bruit(d, 2200, 8500, 1) + .5 * bruit(d, 3000, 3500, 4)) * env(x, (0, 0), (.08, 1), (1.6, .5), (2.5, 0), (d, 0))
def Echo_Caverne(): d = 5; x = tt(d); s = np.zeros(d * SR); y = tt(1.2); q = bruit(1.2, 40, 420, 1) * np.exp(-y / .3); [np.add.at(s, int(t * SR) + np.arange(len(y)), v * q) for t, v in ((.1, 1), (.75, .6), (1.5, .36), (2.4, .2))]; return bords(.6 * norme(s) + .05 * bruit(d, 2200, 7000, 1) * env(x, (0, 0), (1, 1), (d, 0)), .01, .5)

# ---------------------------------------------------------------- Reponses du parvis et du temple
def Choeur():      # le cristal s'allume : des voix, dans la tonalite de la nef
    b = Boucle(12)
    for k, (f, t) in enumerate(((RE2, 0), (LA2, .5), (RE2 * 2, 1.), (FA2 * 2, 1.6), (LA2 * 2, 2.3))): b.pose(voix(6.5, f, ((480, 90, 1), (950, 120, .5), (2500, 170, .1))), t, .16, (-.4, .4, -.15, .25, 0)[k], 1.)
    for k, f in enumerate((RE2 * 4, LA2 * 4, RE2 * 8)): b.pose(motif(f, 4), 1.4 + .5 * k, .07, .1, 1.)
    s = b.fini(5, 3200)[:10 * SR]; return s * env(np.arange(len(s)) / SR, (0, 1), (7, 1), (10, 0))[:, None]
def Anneau_Repond():      # tres loin et tres grand : une pierre immense qui vibre
    d = 7; x = tt(d); y = sum(np.sin(PI2 * RE2 * h * x + k) / (1 + k) for k, h in enumerate((.5, 1, 1.5, 2.01, 3.02))); return bords(.85 * norme(y * env(x, (0, 0), (.9, 1), (3, .7), (d, 0)) * (1 + .25 * np.sin(PI2 * 3.1 * x)) + .5 * bruit(d, 60, 300, 1) * env(x, (0, 0), (1, 1), (d, 0))), .05, .8)
def Balayage(): d = .7; x = tt(d); return bords(.5 * bruit(d, 1200, 7000, 1) * np.sin(np.pi * x / d) ** 1.5 * lent(d, 14, .5, 1), .02, .1)

# ---------------------------------------------------------------- Parvis et nef
def Teleporteur():      # note douce, tenue, qui guide
    d = 8; x = tt(d); return .5 * sum(a * np.sin(PI2 * round(f * d) / d * x) * (1 + .5 * np.sin(PI2 * r / d * x + p)) for f, a, r, p in ((RE2 * 2, 1, 1, 0), (LA2 * 2, .6, 2, 2), (RE2 * 4, .25, 3, 4), (RE2, .5, 1, 3))) / 2.4
def Pierre_1(): return bords(corps(VERRE(RE2 * 16, .9), 3.) * .35, .002, .4)
def Pierre_2(): return bords(corps(VERRE(LA2 * 8, 1.1), 3.) * .35, .002, .4)
def Pierre_3(): return bords(corps(VERRE(FA2 * 16, .8), 3.) * .35, .002, .4)
def Metal_Froid_1(): return bords(frappe(METAL(620, 12, .10), .5) * .5)
def Metal_Froid_2(): return bords(frappe(METAL(880, 10, .07), .4) * .5)
def Sable(): d = 2.6; x = tt(d); return .4 * bruit(d, 1800, 8000, 1) * np.sin(np.pi * x / d) ** 2 * lent(d, 9, .2, 1)
def goutte(f): d = .5; x = tt(d); return bords(.6 * norme(glisse(f * (1 + .9 * np.minimum(1, x / .05))) * np.exp(-x / .045) + .2 * bruit(d, 2000, 7000) * np.exp(-x / .006)), .001, .1)
def Goutte_1(): return goutte(620)
def Goutte_2(): return goutte(840)
def Goutte_3(): return goutte(480)
def Eau():      # clapotis contre la pierre
    b = np.zeros(10 * SR)
    for t in np.arange(0, 10, .55): y = goutte(R.uniform(230, 420)); d = R.uniform(.2, .5); y = y + np.pad(.35 * bruit(d, 300, 1500) * np.hanning(int(d * SR)), (0, len(y)))[:len(y)]; i = (int((t + R.uniform(0, .3)) * SR) + np.arange(len(y))) % len(b); b[i] += y * R.uniform(.15, .6)
    return .6 * norme(b) + .08 * bruit(10, 250, 900) * lent(10, .8, .2, 1)
def Feu(): d = 8; k = np.zeros(d * SR); i = R.integers(0, len(k), 90); k[i] = R.uniform(.1, 1, 90) ** 2; return .30 * bruit(d, 60, 420) * lent(d, 4, .5, 1) + .45 * norme(filtre(k, 700, 6000, 1))
def bois(b): e = np.zeros(int(1.4 * SR)); f = np.interp(tt(1.4), (0, 1.4), (16, 30)) * lent(1.4, 5, .6, 1.4); i = np.flatnonzero(np.diff(np.floor(np.cumsum(f) / SR)) > 0); e[i] = R.uniform(.3, 1, len(i)); return norme(conv(e, corps([(b * m, a, .03) for m, a in ((1, 1), (1.7, .7), (2.9, .4), (4.3, .2))], .2))[:len(e)]) * np.hanning(len(e)) * .7
def Bois_1(): return bois(240)
def Bois_2(): return bois(310)
def Motif_1(): return bords(motif(RE2 * 4) * .6, .002, .5)
def Motif_2(): return bords(motif(LA2 * 2) * .6, .002, .5)
def Motif_3(): return bords(motif(SOL2 * 2) * .6, .002, .5)
def Motif_4(): return bords(motif(RE2 * 2 ** (14 / 12) * 2, 7) * .6, .002, .8)      # mi : seulement au depart par un teleporteur majeur
def Motif_Loin():      # les trois notes, entendues de tres loin
    s = np.zeros(8 * SR)
    for t, f in ((0, RE2 * 4), (1.3, LA2 * 2), (2.6, SOL2 * 2)): y = motif(f); i = int(t * SR); s[i:i + len(y)] += y[:len(s) - i]
    return bords(.6 * norme(filtre(s, 0, 900, 1)), .01, .5)
def Fresque(): d = 3.5; x = tt(d); return .5 * norme(bol(RE2 * 2, d) + .5 * bol(LA2 * 2, d) + .25 * corps(VERRE(RE2 * 8, .8), d)) * env(x, (0, 0), (.05, .6), (.5, 1), (d, 0))
# ---------------------------------------------------------------- Pieces a presser, coupes, eau
def Declic():      # ressort, puis contact : un gros bouton industriel
    d = .22; s = np.zeros(int(d * SR)); a = frappe(METAL(1150, 9, .018), .08, .002); b = frappe(METAL(420, 10, .035), .14, .004); s[:len(a)] += .45 * a; i = int(.028 * SR); s[i:i + len(b)] += b[:len(s) - i]; return bords(.75 * norme(s), .001, .05)
def Pupitre_Air(): d = 1.1; x = tt(d); return bords(.45 * bruit(d, 900, 6500, 1) * env(x, (0, 0), (.05, 1), (.5, .5), (d, 0)) + .12 * bruit(d, 2600, 2900, 4) * env(x, (0, 0), (.1, 1), (d, 0)), .004, .2)
def Pupitre_Cap(): d = 1.2; x = tt(d); f = 95 + 60 * env(x, (0, 0), (.3, 1), (.8, 1), (d, .1)); return bords(.45 * norme(filtre(np.sign(glisse(f)) + .4 * glisse(f * 5.02), 120, 1900, 1)) * env(x, (0, 0), (.06, 1), (.95, .9), (d, 0)), .004, .1)
def Pupitre_Temps():      # un tic-tac qui ralentit et s'arrete
    s = np.zeros(int(1.6 * SR)); t, p = 0., .11
    for k in range(9): y = frappe([((760 if k % 2 else 980) * m, a, .016) for m, a in ((1, 1), (2.7, .5), (4.4, .3))], .09, .002); i = int(t * SR); y = y[:max(0, len(s) - i)]; s[i:i + len(y)] += y * (.95 - .07 * k); t += p; p *= 1.17
    return bords(.6 * norme(s), .001, .1)
def Pierre_Pressee(): d = .9; x = tt(d); return bords(.75 * norme(.8 * frappe([(95 * m, a, .09) for m, a in ((1, 1), (2.2, .6), (3.7, .35), (6.1, .2))], d, .010, 2500) + .5 * bruit(d, 200, 1500, 1) * np.exp(-x / .10) + .16 * corps(VERRE(RE2 * 8, .5), d)), .002, .2)
def Gardien():      # bourdonnement dans la pierre, plus senti qu'entendu
    d = 6; x = tt(d); y = sum(np.sin(PI2 * RE * h * x + k) / (1 + .7 * k) for k, h in enumerate((1, 1.498, 2.003, 3.01, 4.02))); return bords(.8 * norme(y * (1 + .35 * np.sin(PI2 * 2.3 * x)) * env(x, (0, 0), (1.1, 1), (3.5, .8), (d, 0)) + .35 * bruit(d, 90, 420, 1) * lent(d, 5, .2, 1) * env(x, (0, 0), (.8, 1), (d, 0))), .02, .6)
def Coupe_1(): return bords(.55 * bol(RE2 * 4, 6.), .001, .6)
def Coupe_2(): return bords(.60 * bol(LA2 * 2, 7.), .001, .6)
def Coupe_3(): return bords(.62 * bol(SOL2 * 2, 8.), .001, .6)
def Murmure():      # un souffle qui va et vient dans la pierre, et des notes de verre tres lointaines ; boucle de 12 s
    b = Boucle(12)
    for k in range(6): d = R.uniform(2.6, 4.); x = tt(d); b.pose(bruit(d, 260, 900, 1) * np.sin(np.pi * x / d) ** 2, k * 2 + R.uniform(0, .4), R.uniform(.25, .45), R.uniform(-.6, .6), .8)
    for t, f in ((1.0, RE2 * 4), (4.3, LA2 * 4), (6.1, RE2 * 8), (9.4, FA2 * 4)): b.pose(corps(VERRE(f, 1.3), 4.) * np.minimum(1, tt(4.) / .25), t, .12, R.uniform(-.5, .5), 1.)
    return .5 * norme(filtre(b.fini(2.4, 2400).mean(1), 140, 2600, 1))
def clapot(f):
    d = .8; s = np.zeros(int(d * SR))
    for k in range(5): y = goutte(f * R.uniform(.7, 1.5)); i = int(R.uniform(0, .22) * SR); y = y[:len(s) - i]; s[i:i + len(y)] += y * R.uniform(.3, 1)
    x = tt(d); return bords(.6 * norme(s + .5 * bruit(d, 300, 2400, 1) * np.sin(np.pi * np.minimum(1, x / .45)) ** 2 * (x < .45)), .004, .2)
def Clapotis_1(): return clapot(420)
def Clapotis_2(): return clapot(560)
def Clapotis_3(): return clapot(350)

# ---------------------------------------------------------------- Bandeau, menu, reponses de la capsule, statue et barque
def Trois_Coups():      # les trois coups du theatre : un baton lourd sur un plancher
    d = 2.6; s = np.zeros(int(d * SR))
    for t, v in ((.05, .8), (.62, .85), (1.19, 1.)): y = frappe([(78 * m, a, q) for m, a, q in ((1, 1, .16), (1.9, .6, .10), (3.1, .4, .06), (5.3, .25, .03))], 1.2, .009, 1800); i = int(t * SR); y = y[:len(s) - i]; s[i:i + len(y)] += v * y
    return bords(.7 * norme(s), .002, .4)
def Extincteur():      # jet de poudre, assez long pour etre coupe a tout moment
    d = 4; x = tt(d); return bords((.55 * bruit(d, 700, 9000, 1) * lent(d, 14, .7, 1) + .25 * bruit(d, 180, 700, 1)) * env(x, (0, 0), (.03, 1), (.3, .75), (d, .7)) * .8, .004, .05)
def Vapeur(): d = 2.; x = tt(d); return bords(.6 * norme(bruit(d, 1200, 8000, 1) + .3 * bruit(d, 3200, 3700, 4)) * env(x, (0, 0), (.04, 1), (.9, .55), (d, 0)), .004, .3)
def Coque_Gemit():      # toute la capsule s'affaisse un peu
    d = 3.2; s = np.zeros(int(d * SR)); a = grincement(2.6, 26, 8, 92); b = grincement(1.6, 9, 20, 150); s[:len(a)] += a; i = int(1.1 * SR); s[i:i + len(b)] += .5 * b; x = tt(d); return bords(.85 * norme(s + .5 * bruit(d, 35, 160, 1) * env(x, (0, 0), (.5, 1), (2.2, .4), (d, 0))), .01, .5)
def Statue_Tourne():      # une tete de pierre de plusieurs tonnes frotte sur son cou ; boucle de 4 s
    d = 4; s = .8 * bruit(d, 40, 190, 1) * lent(d, 3, .5, 1) + .5 * bruit(d, 260, 1300, 1) * lent(d, 9, 0, 1) ** 2; return .7 * norme(s)
def Barque_Grince():      # la coque roule, le bois force, l'eau claque dessous
    d = 3.; s = np.zeros(int(d * SR))
    for t, b, v in ((.0, 150, 1.), (.7, 205, .8), (1.5, 135, .7)): y = bois(b); i = int(t * SR); y = y[:len(s) - i]; s[i:i + len(y)] += v * y
    x = tt(d); return bords(.85 * norme(s + .55 * bruit(d, 140, 1500, 1) * np.maximum(0, np.sin(PI2 * x / 1.3)) ** 3 * np.exp(-x / 1.6)), .004, .4)
def Lueurs(): d = 4.5; s = np.zeros(int(d * SR)); [np.add.at(s, int(t * SR) + np.arange(int(1.8 * SR)), v * bords(corps(VERRE(f, .7), 1.8), .02, .4)) for t, f, v in ((0, RE2 * 4, 1), (.7, LA2 * 4, .8), (1.4, SOL2 * 4, .7), (2.4, RE2 * 8, .5))]; return bords(.4 * norme(s), .01, .6)

# ---------------------------------------------------------------- Scene 2 : la cite
def pose(s, y, t, v=1.): i = int(t * SR); y = y[:max(0, len(s) - i)]; s[i:i + len(y)] += v * y
MAJ = ((RE2, LA2, FA2 * 2 * 2 ** (1 / 12)), (SOL2, RE2 * 2, SIB2 * 2 * 2 ** (1 / 12)), (LA2, RE2 * 2, FA2 * 2 * 2 ** (1 / 12)), (SOL2, SIB2 * 2 ** (1 / 12) * 2, RE2 * 4))      # re majeur : la seule scene lumineuse
def cloche(f, d=6.): x = tt(d); return norme(sum(a * np.sin(PI2 * f * m * x) * np.exp(-x / q) for m, a, q in ((.5, .5, 3.2), (1, 1, 2.4), (1.19, .5, 1.7), (1.5, .35, 1.4), (2, .5, 1.1), (2.74, .25, .6), (4.1, .12, .3)))) * np.minimum(1, x / .004)
def Musique_Balcon():      # la ville se decouvre : cordes larges, harpe, flute
    b = Boucle(64)
    for i, ac in enumerate(MAJ * 2):
        for k, f in enumerate(ac): b.pose(nappe(12.5, f, 800 + 260 * (i % 4)), i * 8 - 2, .125 / (1 + .3 * k), (-.5, .45, 0)[k], .6)
        for k in range(8): b.pose(pince(ac[(k * 2) % 3] * (2 if k % 3 else 4), 3.), i * 8 + k * .5 + (.02 if k % 2 else 0), .060, .35 - .1 * k, .7)
    for t, f, d in ((9, LA2 * 4, 2.6), (11.5, FA2 * 4 * 2 ** (1 / 12), 2.), (13.3, RE2 * 4, 4.4), (25, SIB2 * 2 ** (1 / 12) * 2, 2.6), (27.4, LA2 * 2, 4.6), (41, RE2 * 8, 2.8), (43.6, LA2 * 4, 2.2), (45.6, SOL2 * 4, 2.2), (47.6, FA2 * 4 * 2 ** (1 / 12), 5.)): b.pose(flute(d, f), t, .075, .2, .9)
    return b.fini(3.6, 3400)
def Musique_Decouverte():      # 20 s, jouee une fois : la balustrade, la ville entiere. Trois marches, puis l'accord s'ouvre, grave et large
    b = Boucle(30); MA = FA2 * 2 ** (1 / 12)
    for t, ac, v, h in ((0, (RE2, LA2), .07, 700), (1.6, (SOL2 / 2, RE2, SIB2 * 2 ** (1 / 12)), .13, 1100), (3.2, (LA2 / 2, LA2, RE2 * 2), .20, 1500), (4.8, (RE2 / 2, RE2, LA2, MA * 2, RE2 * 4), .34, 2600), (10., (SOL2 / 2, SOL2, RE2 * 2, SIB2 * 2 * 2 ** (1 / 12)), .27, 2200), (14.2, (RE2, LA2, MA * 2), .20, 1500)):
        for k, f in enumerate(ac): b.pose(nappe(7.5, f, h), t - .9 if t else 0, v / (1 + .15 * k), (-.5, .5, -.2, .3, 0)[k], .8)
    for k, f in enumerate((RE2, LA2, RE2 * 2, MA * 2)): b.pose(voix(7., f, ((520, 90, 1), (1000, 120, .6), (2500, 170, .1))), 4.3, .17, (-.5, .5, -.2, .2)[k], 1.1)
    for t, v in ((1.55, .30), (3.15, .45), (4.75, .95), (4.98, .30), (9.95, .55)): x = tt(1.8); b.pose(glisse(48 * (1 + .9 * np.exp(-x / .03))) * np.exp(-x / .42) + .12 * bruit(1.8, 60, 400, 1) * np.exp(-x / .10), t, v, 0, .8)
    for t, f in ((4.8, RE2 * 4), (4.8, LA2 * 4), (6.4, MA * 4), (8., LA2 * 4), (10., SOL2 * 4), (11.6, RE2 * 8), (14.2, RE2 * 4)): b.pose(cloche(f, 5.), t, .15, R.uniform(-.5, .5), 1.)
    for k in range(18): b.pose(pince((RE2 * 2, LA2 * 2, RE2 * 4, MA * 4, LA2 * 4, RE2 * 8)[k % 6], 3.), 4.8 + k * .2, .09, -.6 + .07 * k, .8)
    for t, f, d in ((5.2, LA2 * 4, 1.8), (6.8, RE2 * 8, 3.4), (10.4, SIB2 * 4 * 2 ** (1 / 12), 1.6), (12., LA2 * 4, 3.6)): b.pose(flute(d, f), t, .10, .2, 1.)
    s = b.fini(5, 3800)[:20 * SR]; x = np.arange(len(s)) / SR; return s * env(x, (0, 1), (15, 1), (20, 0))[:, None]
def Musique_Place():      # meme harmonie, plus proche : cordes pincees en danse lente, petit tambour
    b = Boucle(64); pas = (0, 1.5, 2, 3, 4, 5.5, 6, 7)
    for i, ac in enumerate(MAJ * 2):
        for k, f in enumerate(ac): b.pose(nappe(12, f, 620), i * 8 - 2, .075 / (1 + .3 * k), (-.45, .4, 0)[k], .5)
        for k, t in enumerate(pas): b.pose(pince(ac[(0, 2, 1, 2, 0, 1, 2, 1)[k]] * (1 if k in (0, 4) else 4 if k in (3, 6) else 2), 2.6), i * 8 + t, .11 if k in (0, 4) else .080, (-.3, .3)[k % 2], .4)
        for t, v in ((0, .10), (3, .05), (4, .08), (6.5, .04), (7, .05)): x = tt(.5); b.pose(glisse(96 * (1 + .5 * np.exp(-x / .02))) * np.exp(-x / .10), i * 8 + t, v, .1, .3)
    for t, f, d in ((16, RE2 * 4, 1.6), (17.5, FA2 * 4 * 2 ** (1 / 12), 1.4), (19, LA2 * 4, 3.), (32, SIB2 * 2 ** (1 / 12) * 4, 1.6), (33.5, LA2 * 4, 1.4), (35, FA2 * 4 * 2 ** (1 / 12), 3.4), (50, SOL2 * 4, 1.6), (51.5, FA2 * 4 * 2 ** (1 / 12), 1.5), (53, RE2 * 4, 4.)): b.pose(flute(d, f), t, .085, -.25, .7)
    return b.fini(2.0, 3200)
def Ambiance_Atelier(): return fond((60, 260, .12, -.3, .3, .5), (200, 800, .07, .5, .5, .3))
def Ambiance_Balcon(): return fond((50, 190, .24, 0, .3, .4), (160, 620, .15, -.7, .4, .2), (700, 2600, .07, .6, .25, .6), (2500, 7000, .018, .3, .5, .1))
def pas(v=130): return frappe([(v * R.uniform(.85, 1.2) * m, a, .022) for m, a in ((1, 1), (2.3, .5), (4.2, .3))], .14, .007, 2000)      # une semelle sur la pierre
def marteau(f=430): return frappe([(f * m, a, .05) for m, a in ((1, 1), (2.6, .6), (4.7, .35))], .35, .003, 3500)
def flot(b, d, n, v):      # des passants : chacun marche quelques secondes, a son rythme, en traversant l'espace
    for _ in range(n):
        t, p, q, c = R.uniform(0, d), R.uniform(.46, .62), R.uniform(-.9, .9), R.uniform(-.12, .12); f = R.uniform(100, 190); k = R.integers(7, 14); g = v * R.uniform(.3, 1)
        for i in range(k): b.pose(pas(f * (1.06 if i % 2 else 1)), t + i * p + R.uniform(-.015, .015), g * np.sin(np.pi * (i + 1) / (k + 1)), float(np.clip(q + c * i, -1, 1)), .6)
def Ambiance_Place():      # une place vivante sans une voix : pas, metiers, eau, vaisselle
    a = fond((60, 240, .10, 0, .3, .5), (300, 1400, .030, .4, .5, .4), (900, 3600, .020, -.6, .5, .6)); b = Boucle(24); flot(b, 24, 30, .13)
    for t0, q, f in ((3.2, -.8, 520), (14.5, -.8, 520), (9.0, .9, 390), (19.5, .9, 390)):      # deux ateliers, au loin
        for i in range(5): b.pose(filtre(marteau(f), 0, 1700, 1), t0 + i * .46 + R.uniform(-.02, .02), .07, q, 1.2)
    for t, q in ((6.4, .5), (12.1, .2), (17.3, .6), (22.0, -.3)): b.pose(corps(VERRE(R.uniform(1700, 2500), .2), .6), t, .022, q, .8)
    for t, q in ((1.5, -.4), (11.0, .5)): b.pose(filtre(bois(150), 0, 1400, 1), t, .05, q, .8)
    return 2. * (a + b.fini(1.1, 2400))
def Table_Amis():      # une table ou l'on s'attarde : tasses, cuilleres, ce que l'on verse, un luth tout bas ; boucle de 14 s
    b = Boucle(14)
    for t, f, v in ((.6, 2050, .5), (2.9, 1750, .4), (3.1, 2500, .3), (6.2, 1900, .5), (8.8, 2300, .35), (11.4, 1800, .45), (11.55, 2150, .35)): b.pose(corps(VERRE(f, .22), .8), t, v * .5, R.uniform(-.5, .5), .25)
    for t in (4.6, 9.9):
        for i in range(6): b.pose(frappe(METAL(1500, 6, .03), .12), t + i * .17, .13, .3, .2)
    x = tt(1.6); b.pose(bruit(1.6, 500, 2600, 1) * env(x, (0, 0), (.2, 1), (1.3, .8), (1.6, 0)) * lent(1.6, 14, .4, 1), 7.3, .10, -.3, .2)
    for t, f in ((0, RE2 * 2), (1.75, LA2 * 2), (3.5, FA2 * 4 * 2 ** (1 / 12)), (5.25, LA2 * 2), (7, SOL2 * 2), (8.75, RE2 * 4), (10.5, SIB2 * 2 * 2 ** (1 / 12)), (12.25, LA2 * 2)): b.pose(pince(f, 2.4), t, .22, .1, .4)
    return .6 * norme(b.fini(.8, 3200).mean(1))
def Horloge():      # un tour de 4 s : tic, tac
    s = np.zeros(4 * SR)
    for k in range(4): pose(s, frappe([((1250 if k % 2 else 980) * m, a, .018) for m, a in ((1, 1), (2.7, .5), (4.4, .3))], .15, .002), k + .02, .8)
    return .5 * norme(s)
def Cloche_1(): return bords(.5 * cloche(RE2 * 4), .002, .8)
def Cloche_2(): return bords(.5 * cloche(LA2 * 2), .002, .8)
def Vaisseau_Passe():      # long souffle grave qui arrive, passe au-dessus et s'eloigne
    d = 11; x = tt(d); e = np.exp(-((x - 4.6) / 2.1) ** 2); f = 1.06 - .12 / (1 + np.exp(-(x - 4.6) * 1.6)); return bords(.85 * norme(e * (sum(a * glisse(h * f) for h, a in ((55, 1), (82.5, .7), (110.6, .5), (165, .3), (221, .15))) * (1 + .15 * np.sin(PI2 * 7 * x)) + .7 * bruit(d, 90, 900, 1) * (.4 + .6 * e))), .3, 1.)
def Clameur():      # toute la ville salue l'anneau : des milliers de mains, et les cloches
    d = 8; b = Boucle(14); x = tt(d); m = bruit(d, 500, 2200, 1) * lent(d, 22, .55, 1); b.pose(m * env(x, (0, 0), (1.8, 1), (4.6, .75), (d, 0)), 0, .30, 0, .8)
    for _ in range(420): t = R.gamma(3., .95); b.pose(bruit(.05, 700, 2600, 1) * np.exp(-tt(.05) / .010), min(t, 7.5), R.uniform(.05, .22), R.uniform(-.9, .9), .7)
    for t, f in ((.4, RE2 * 4), (1.3, LA2 * 4), (2.1, FA2 * 4 * 2 ** (1 / 12)), (3.0, RE2 * 4), (3.9, LA2 * 4), (5.0, RE2 * 4)): b.pose(cloche(f, 4.), t, .26, R.uniform(-.6, .6), 1.)
    s = b.fini(3, 2200).mean(1)[:d * SR]; return bords(.8 * norme(filtre(s, 120, 2600, 1)) * env(x, (0, 0), (.8, 1), (5, .8), (d, 0)), .05, 1.)
def Ligne_Anneau():      # la ligne s'allume segment par segment : notes qui montent, puis l'anneau vibre
    d = 8; s = np.zeros(d * SR); N_ = (RE2, LA2, RE2 * 2, FA2 * 2 * 2 ** (1 / 12), LA2 * 2, RE2 * 4, FA2 * 4 * 2 ** (1 / 12), LA2 * 4)
    for k, f in enumerate(N_): pose(s, bords(corps(VERRE(f * 2, 1.2), 3.5), .01, .5), .1 + k * .5, .5 + .06 * k)
    x = tt(d); return bords(.85 * norme(norme(s) + .7 * sum(np.sin(PI2 * RE2 * h * x) / h for h in (.5, 1, 1.5, 2, 3)) * env(x, (0, 0), (4.2, 1), (6, .7), (d, 0))), .01, .8)
def Maquette_Eveil(): d = 4.5; s = np.zeros(int(d * SR)); [pose(s, bords(corps(VERRE(f, .5), 1.6), .004, .3), t, R.uniform(.3, .8)) for t, f in zip(np.linspace(0, 2.2, 16), R.choice((RE2 * 8, LA2 * 8, FA2 * 8 * 2 ** (1 / 12), LA2 * 4, RE2 * 16), 16))]; pose(s, motif(RE2 * 4, 2.), 2.4, 1.4); return bords(.5 * norme(s), .002, .5)
def Ronron(): d = 4; x = tt(d); return .5 * norme(sum(a * np.sin(PI2 * f * x) for f, a in ((64, 1), (96, .7), (128, .5), (192, .25))) * (.65 + .35 * np.sin(PI2 * 11 * x)) + .25 * bruit(d, 200, 900) * lent(d, 3, .4, 1))
def Page(): d = .9; x = tt(d); return bords(.4 * norme(bruit(d, 1400, 8000, 1) * (np.exp(-((x - .22) / .10) ** 2) + .7 * np.exp(-((x - .52) / .13) ** 2)) * lent(d, 30, .3, 1)), .004, .15)
def Globe_Tourne(): d = 3.; x = tt(d); return bords(.5 * norme(.6 * bruit(d, 200, 1100, 1) * lent(d, 12, .3, 1) + .5 * norme(filtre(np.sign(np.sin(PI2 * np.cumsum(14 * np.exp(-x / 1.3)) / SR)) * .2, 300, 3000, 1))) * np.exp(-x / 1.1), .01, .4)
def Vaisselle_1(): return bords(corps(VERRE(2100, .25), .9) * .35 + .2 * frappe(METAL(900, 8, .05), .9), .001, .2)
def Vaisselle_2(): s = np.zeros(SR); pose(s, corps(VERRE(1700, .22), .6), 0, .8); pose(s, corps(VERRE(2450, .2), .5), .13, .6); return bords(.3 * s, .001, .2)
def Medaillon(): d = 4; return bords(.6 * norme(.5 * bol(RE2 * 2, d) + corps(VERRE(RE2 * 4, 1.5), d) + .6 * corps(VERRE(LA2 * 4, 1.3), d)), .02, .8)
# ---------------------------------------------------------------- Scene 3 : la lune
def Musique_Esplanade():      # presque rien : un souffle grave, deux notes perdues
    b = Boucle(64)
    for i, ac in enumerate(((RE2 / 2, LA2 / 2), (RE2 / 2, SIB2 / 2), (FA2 / 2, DO3 / 2), (RE2 / 2, LA2 / 2)) * 2):
        for k, f in enumerate(ac): b.pose(nappe(13, f, 210), i * 8 - 2.5, .17 / (1 + .4 * k), (-.5, .5)[k], .6)
    for t, f in ((6, RE2 * 4), (9.5, LA2 * 2), (30, FA2 * 2), (33.5, RE2 * 2), (48, SIB2 * 2), (52, LA2 * 2)): b.pose(bol(f, 8), t, .060, R.uniform(-.6, .6), 1.3)
    b.pose(flute(6, LA2 * 2), 20, .035, .5, 1.6); b.pose(flute(7, FA2 * 2), 40, .035, -.5, 1.6); return b.fini(8, 1500)
def Musique_Salle():      # accords qui n'aboutissent pas
    b = Boucle(64)
    for i, ac in enumerate(((RE2, FA2, SIB2), (RE2, FA2 * 2 ** (1 / 12), LA2), (RE2 * 2 ** (1 / 12), SOL2, SIB2), (RE2, SOL2, LA2)) * 2):
        for k, f in enumerate(ac): b.pose(nappe(12.5, f, 330), i * 8 - 2, .115 / (1 + .3 * k), (-.5, .5, 0)[k], .7)
        b.pose(voix(10, ac[0], ((380, 70, 1), (760, 100, .4), (2300, 150, .04))), i * 8 - 1, .065, (-.3, .3)[i % 2], 1.2)
    for t, f in ((3, LA2 * 4), (19, SIB2 * 4), (35, LA2 * 4), (51, FA2 * 4)): b.pose(motif(f, 5), t, .045, R.uniform(-.5, .5), 1.4)
    return b.fini(6, 1700)
def Ambiance_Lune(): return fond((24, 62, .42, 0, .25, .3), (60, 120, .10, .5, .3, .1))
def Ambiance_Salle(): x = tt(24); return fond((28, 80, .24, 0, .3, .5), (140, 420, .035, -.5, .5, .2)) + (.045 * np.sin(PI2 * 50 * x) + .020 * np.sin(PI2 * 150 * x) + .010 * np.sin(PI2 * 250 * x))[:, None] * lent(24, .7, .4, 1)[:, None]
def Grondement_1(): d = 6; x = tt(d); return bords(.9 * norme(bruit(d, 22, 70, 2) * np.sin(np.pi * x / d) ** 1.5 * lent(d, 1.5, .4, 1)), .2, 1.)
def Craquement():      # la planete fendue travaille encore, tres loin
    d = 5; s = np.zeros(d * SR); [pose(s, filtre(frappe(METAL(R.uniform(38, 70), 14, .5), 2.2, .02, 500), 0, 260, 1), t, v) for t, v in ((.1, 1), (.55, .5), (1.5, .7), (1.75, .3))]; return bords(.9 * norme(s + .4 * bruit(d, 25, 90) * np.exp(-tt(d) / 1.6)), .01, .8)
def Frole_1(): d = 1.8; x = tt(d); return bords(.4 * norme(bruit(d, 300, 2200, 1) * lent(d, 10, .1, 1) * np.sin(np.pi * x / d) ** 2), .01, .3)
def Mecanisme(): d = 6; s = .25 * bruit(d, 90, 400) * lent(d, 2, .5, 1); [pose(s, frappe([(240 * m, a, .03) for m, a in ((1, 1), (2.2, .5), (3.9, .3))], .3, .004), k * .75, R.uniform(.25, .5)) for k in range(8)]; return .6 * norme(s)
def Ecran_Eveil(): d = 1.2; x = tt(d); return bords(.4 * norme(glisse(180 + 420 * np.minimum(1, x / .25)) * np.exp(-x / .35) + .4 * bruit(d, 1500, 6000, 1) * np.exp(-x / .12) + .4 * np.sin(PI2 * 100 * x) * np.exp(-x / .7)), .004, .2)
def Dernier_Instant():      # 18 s : les machines s'affolent, s'etouffent une a une (8,2, 9,6 et 11 s), la planete gronde, puis plus rien a 13,5 s ; a 14,5 s un souffle monte avec le blanc. Temps repris dans RecitLune.Instant
    d = 18; x = tt(d); s = np.zeros(d * SR); m = env(x, (0, 0), (2, .16), (7, .55), (11, .8), (11.6, .25), (13.5, .25), (d, 0)); h = RE * (1 + .9 * (np.minimum(x, 13) / 13) ** 2)
    s += m * (sum(glisse(h * k) / k for k in (.5, 1, 1.5, 2, 3, 4.01)) * .6 + .7 * bruit(d, 30, 220) + .35 * bruit(d, 300, 1800, 1) * env(x, (0, 0), (5, .1), (10, 1), (d, 1)))
    for t in np.arange(1.5, 8, 1.5): pose(s, corps(VERRE(RE2 * 8, .4), .9), t, .16)
    t = 3.
    while t < 10.8:      # relais et voyants, de plus en plus serres, jamais reguliers
        pose(s, frappe(METAL(R.choice((620, 840, 1150)), 7, .025), .12), t, R.uniform(.10, .26)); t += R.uniform(.5, 1.3) * (1 - .7 * (t - 3) / 8)
    sourd = filtre(s, 0, 260, 1); k = env(x, (0, 0), (7.5, 0), (11.2, 1), (d, 1)); s = s * (1 - k) + 1.5 * sourd * k      # le son s'etouffe
    for t in (8.2, 9.6, 11.): pose(s, frappe(METAL(95, 10, .12), .6), t, .7); pose(s, glisse(320 * np.exp(-tt(.7) / .25)) * np.exp(-tt(.7) / .2), t, .35)      # un ecran meurt
    s += env(x, (0, 0), (5, 0), (9, .35), (13.3, 1.5), (13.5, 1.5), (d, 0)) * (bruit(d, 20, 75, 2) + .5 * bruit(d, 60, 160, 1) * lent(d, 3, .3, 1))      # la planete
    for t, q in ((6., .25), (8.8, .35), (10.9, .5), (12.3, .6)): pose(s, filtre(grincement(1.4, 30, 9, 62), 0, 900, 1), t, q)
    s[int(13.5 * SR):] = 0; n = int(.03 * SR); s[int(13.5 * SR) - n:int(13.5 * SR)] *= np.linspace(1, 0, n)
    s = norme(np.tanh(1.1 * s)); s += .22 * env(x, (0, 0), (14.5, 0), (16, 1), (17.8, 0), (d, 0)) * norme(bruit(d, 250, 1600, 1) + sum(np.sin(PI2 * f * x) for f in (RE2 * 4, LA2 * 4, RE2 * 8)) * .25); return bords(.95 * norme(s), .05, .2)
def Acouphene():      # 8 s, dans la tete : un choc tres sourd, un sifflement leger qui baisse en six secondes, le coeur, deux souffles
    d = 8; x = tt(d); s = .055 * (np.sin(PI2 * 4150 * x) + .5 * np.sin(PI2 * 4163 * x)) * env(x, (0, 0), (.5, 1), (1.6, .9), (6.3, 0), (d, 0)); y = tt(2.)
    pose(s, filtre(np.sin(PI2 * 36 * y) * np.exp(-y / .6), 0, 120, 1) * np.minimum(1, y / .05), .05, .55)
    for k in range(7):
        for dt, v in ((0, .34), (.27, .22)): z = tt(.22); pose(s, np.sin(PI2 * 52 * z) * np.sin(np.pi * z / .22) ** 2, 1. + k * (.84 + .03 * k) + dt, v * (1 - .09 * k))
    for t, l, b, h, v in ((2., 1.3, 500, 2000, .10), (3.5, 1.5, 300, 1300, .13), (5.3, 1.1, 500, 1900, .08), (6.5, 1.4, 300, 1200, .10)): pose(s, norme(bruit(l, b, h, 1)) * np.sin(np.pi * tt(l) / l) ** 2, t, v)
    return bords(s, .05, .3)
def Cordes(): s = np.zeros(int(3.6 * SR)); [pose(s, pince(f, 3.), t, .9 - .05 * k) for k, (t, f) in enumerate(zip(np.arange(8) * .085, (RE2 * 2, LA2 * 2, RE2 * 4, FA2 * 4 * 2 ** (1 / 12), LA2 * 4, RE2 * 8, FA2 * 8 * 2 ** (1 / 12), LA2 * 8)))]; return bords(.7 * norme(s), .001, .8)
def Envol():      # des ailes, toutes en meme temps
    d = 1.5; s = np.zeros(int(d * SR))
    for k in range(4): [pose(s, bruit(.05, 500, 3000, 1) * np.hanning(int(.05 * SR)), .02 * k + i * R.uniform(.062, .075), (1 - i / 17) * R.uniform(.5, 1)) for i in range(16)]
    return bords(.5 * norme(s), .002, .3)
def Alerte():      # les ecrans s'affolent : l'alarme par paires, qui se fatigue, avec voyants et relais irreguliers, 6 s
    d = 6; s = np.zeros(d * SR); t = .35
    while t < 5.2: pose(s, frappe(METAL(R.choice((620, 840, 1150)), 7, .025), .12), t, R.uniform(.15, .4)); t += R.uniform(.25, .7)
    for k, t in enumerate((.05, .75, 1.40, 2.0, 2.55, 3.05, 3.7, 4.6)): f = LA2 * 8 * (1 - .02 * max(0, k - 5)); [pose(s, bip(f, .12), t + q * .19, .8) for q in (0, 1)]
    return bords(.6 * norme(s) * env(tt(d), (0, 1), (3.5, .9), (d, .15)), .004, .4)
def Abri():      # le choc au loin, la poussiere et les pierres sur le dome, puis le silence dessous ; 10 s
    d = 10; s = np.zeros(d * SR); y = tt(2.6); pose(s, filtre(glisse(30 + 50 * np.exp(-y / .08)) * np.exp(-y / .8) + .5 * bruit(2.6, 30, 220, 1) * np.exp(-y / .7), 0, 300, 1), 2., 1.)
    for _ in range(46): t = 3.1 + R.gamma(2.2, .55); pose(s, filtre(frappe(METAL(R.uniform(110, 240), 10, .12), .5, .008, 1400), 0, 1100, 1), min(t, 7.6), R.uniform(.05, .35))
    pose(s, bol(RE2 * 2, 4.), 6., .35); pose(s, corps(VERRE(RE2 * 4, 1.2), 3.5), .1, .20); return bords(.85 * norme(s), .01, 1.2)
def souvenir(f): d = 6; s = np.zeros(d * SR); f(s); x = tt(d); return bords(.55 * norme(filtre(s, 260, 2300, 1)) * env(x, (0, 0), (.8, 1), (4.2, 1), (d, 0)), .02, .5)      # comme entendu a travers le cristal
def Souvenir_1():      # le marche : des pas, des caisses, de la vaisselle
    return souvenir(lambda s: [pose(s, pas(R.uniform(110, 180)), R.uniform(0, 5.2), R.uniform(.3, .9)) for _ in range(34)] + [pose(s, corps(VERRE(f, .2), .6), t, .5) for t, f in ((.6, 1900), (2.2, 2300), (2.35, 1700), (4.1, 2050))] + [pose(s, marteau(480), 3. + i * .42, .5) for i in range(4)])
def Souvenir_2(): return souvenir(lambda s: [pose(s, pince(f, 2.5), t, .9) for t, f in ((.1, RE2 * 4), (.9, LA2 * 2), (1.6, FA2 * 4 * 2 ** (1 / 12)), (2.4, RE2 * 4), (3.1, LA2 * 4), (4.0, FA2 * 4 * 2 ** (1 / 12)))])
def Souvenir_3():      # des enfants sautent a cloche-pied et tapent dans leurs mains : le rythme suffit a les reconnaitre
    def clap(): x = tt(.09); return bruit(.09, 900, 3600, 1) * np.exp(-x / .014)
    return souvenir(lambda s: [pose(s, pas(210), t, .8) for t in (.2, .55, .9, 1.4, 2.6, 2.95, 3.3, 3.8)] + [pose(s, clap(), t, .9) for t in (1.1, 1.25, 1.6, 2.1, 2.25, 3.5, 3.65, 4.0, 4.5, 4.65, 4.8)] + [pose(s, corps(VERRE(f, .35), 1.), t, .35) for t, f in ((1.9, RE2 * 8), (2.3, LA2 * 8), (4.3, RE2 * 16))])
def Souvenir_4(): return souvenir(lambda s: [pose(s, cloche(f, 4.), t, 1) for t, f in ((.1, RE2 * 4), (1.5, LA2 * 2), (2.9, RE2 * 4), (4.2, SOL2 * 2))])
def bip(f, d=.11, v=1.): x = tt(d); return v * (np.sin(PI2 * f * x) + .28 * np.sin(PI2 * 2 * f * x) + .14 * np.sin(PI2 * 3 * f * x)) * np.minimum(1, x / .004) * np.minimum(1, (d - x) / .02)      # voyant d'alarme, net
def Moteur_Meurt():      # moteur electrique : le relais colle, il prend son elan, patine, a deux rates, s'eteint. Meme courbe que les roues (RecitLune.regime)
    d = 8.; x = tt(d); w = env(x, (0, 0), (.8, 0), (2.4, 1), (4.2, 1), (4.5, .5), (4.9, .8), (5.3, .35), (5.7, .5), (7.2, 0), (d, 0)); s = np.zeros(len(x))
    s += sum(a * glisse(k * (38 + 92 * w) * (1 + .004 * lent(d, 7, -1, 1))) for k, a in ((1, .9), (2, .55), (3, .30), (5, .16), (8, .10))) * w ** .7      # bobines
    s += .10 * glisse(520 * w + 40) * w ** 1.5 + .05 * glisse(783 * w + 40) * w ** 1.5      # sifflement des engrenages
    s += .16 * bruit(d, 60, 420, 1) * w * (.6 + .4 * glisse(11 * w))      # le sable sous les roues, sourd
    tours = np.cumsum(w * 260 / 360 * 8) / SR; q = np.flatnonzero(np.diff(np.floor(tours)) > 0)
    for k in q: pose(s, filtre(frappe(METAL(R.uniform(85, 130), 9, .06), .3, .006, 900), 0, 800, 1), k / SR, .30 * w[k] + .10)      # un coup sourd par crampon
    for t, v in ((.02, .7), (.30, .4), (.52, .5), (4.28, .6), (5.12, .5), (7.05, .35)): pose(s, frappe(METAL(210, 9, .05), .3, .004), t, v)      # relais
    return bords(.8 * norme(np.tanh(.9 * s)), .005, .5)
def Bips_Instant():      # l'alarme des ecrans pendant le dernier instant : deux notes, de plus en plus serrees, qui s'etouffent ; coupees quand le dernier ecran meurt, a 11 s
    d = 11.2; s = np.zeros(int(d * SR)); t = 3.4
    while t < 10.5: k = (t - 3.4) / 7.1; e = .20 - .06 * k; f = LA2 * 8 * (1 + .06 * (k > .55)); [pose(s, bip(f, .13 - .03 * k), t + q * e, .45 + .45 * k) for q in (0, 1)]; t += 1.6 * (1 - k) ** .8 + .42
    x = np.arange(len(s)) / SR; k = np.clip((x - 7.5) / 3.3, 0, 1); s = s * (1 - .9 * k) + filtre(s, 0, 700, 1) * .5 * k; s[int(11. * SR):] = 0; return bords(.6 * norme(s), .002, .05)
def Ambiance_Pluie():      # la pluie sur la coque, de nuit : un fond sourd, et des gouttes sur la tole ; 20 s en boucle
    b = Boucle(20); x = bruit(20, 400, 3600, 1); y = bruit(20, 350, 3000, 1); b.pose(x * lent(20, .5, .7, 1), 0, .055, -.6); b.pose(y * lent(20, .5, .7, 1), 0, .055, .6)
    for _ in range(420): f = R.uniform(260, 900); b.pose(frappe([(f, 1, .018), (f * 2.7, .4, .010)], .12, .002, 3500), R.uniform(0, 20), R.uniform(.01, .075), R.uniform(-.9, .9), .5)
    for _ in range(14): b.pose(frappe(METAL(R.uniform(150, 240), 9, .08), .5, .005, 1800), R.uniform(0, 20), R.uniform(.03, .07), R.uniform(-.7, .7), .8)
    return b.fini(1.1, 1800)
def parasites(d, v=1.): s = bruit(d, 700, 3200, 1) * (.35 + .65 * lent(d, 16, 0, 1) ** 2); return v * s
def Radio_Appel():      # la radio s'ouvre : un clic, du souffle, deux bips
    d = 1.5; s = parasites(d, .45) * env(tt(d), (0, 0), (.03, 1), (1.2, .7), (1.35, 0), (d, 0)); pose(s, frappe(METAL(900, 6, .02), .1), 0, .7); [pose(s, bip(LA2 * 8, .10), t, .45) for t in (.35, .55)]; pose(s, frappe(METAL(700, 6, .02), .1), 1.34, .6); return bords(.6 * norme(s), .002, .05)
def Radio_Voix():      # « Il y a quelqu'un ? » a la radio : cinq syllabes, le ton monte a la fin. On entend une voix, le texte dit les mots
    d = 2.8; s = np.zeros(int(d * SR))
    for t, l, f, v in ((.35, .17, 118, ((300, 60, 1), (2200, 160, .5))), (.53, .15, 122, ((280, 60, 1), (2100, 160, .5))), (.68, .20, 126, ((700, 90, 1), (1250, 120, .6))), (.95, .24, 124, ((420, 70, 1), (1900, 150, .5))), (1.20, .42, 150, ((520, 80, 1), (1150, 120, .6)))): pose(s, voix(l + .10, f, v), t, .9)
    s = np.tanh(2.2 * filtre(s, 380, 2700, 2)) * .8; x = tt(d); s += parasites(d, .22) * env(x, (0, 0), (.03, 1), (2.3, 1), (2.45, 0), (d, 0)); pose(s, frappe(METAL(900, 6, .02), .1), 0, .5); pose(s, frappe(METAL(700, 6, .02), .1), 2.42, .6); return bords(.75 * norme(s), .002, .1)
def Salut():      # des manches, toutes presque ensemble
    d = 2.2; s = np.zeros(int(d * SR)); [pose(s, bruit(.55, 350, 2400, 1) * np.hanning(int(.55 * SR)) ** 1.5, t, R.uniform(.3, .8)) for t in np.sort(R.uniform(0, 1.4, 11))]; return bords(.42 * norme(s), .01, .2)
def Ambiance_Aube():      # la place avant le jour : l'eau au loin, l'air, quelques notes d'oiseaux ; 32 s en boucle
    b = Boucle(32); b.pose(bruit(32, 300, 2200, 1) * lent(32, .3, .6, 1), 0, .030, -.5); b.pose(bruit(32, 90, 420, 1) * lent(32, .2, .5, 1), 0, .050, .4)
    for t in (3.2, 3.9, 9.5, 15.1, 15.6, 16.0, 22.4, 27.3, 27.9):
        d = R.uniform(.16, .30); x = tt(d); f = R.uniform(2100, 2900); b.pose(glisse(f * (1 + .16 * np.sin(np.pi * x / d * R.uniform(.8, 1.6)))) * np.sin(np.pi * x / d) ** 2, t, R.uniform(.010, .022), R.uniform(-.9, .9), 1.6)
    return b.fini(2.6, 2600)
def Planete_Eteinte(): d = 5; x = tt(d); return bords(.7 * norme(glisse(RE2 * 4 * (1 - .5 * x / d)) * env(x, (0, 0), (.4, 1), (d, 0)) + .8 * frappe(METAL(70, 16, .9), d, .01) + .3 * bruit(d, 40, 200) * np.exp(-x / 1.5)), .01, .8)
def Pose_Cristal(): return bords(.6 * norme(corps(VERRE(LA2 * 8, .9), 1.6) + .6 * frappe(METAL(700, 8, .04), 1.6)), .001, .4)

# ---------------------------------------------------------------- Scene 4 : le temple des airs
def choeur_(b, t, d, ac, v, clair=1.):
    for k, f in enumerate(ac): b.pose(voix(d, f, ((480, 90, 1), (950, 120, .5 * clair), (2500, 170, .09 * clair))), t, v / (1 + .18 * k), (-.5, .5, -.2, .25)[k % 4], 1.1)
CIEL = ((RE2, LA2, RE2 * 2, FA2 * 2 * 2 ** (1 / 12)), (SOL2, RE2 * 2, SIB2 * 2 ** (1 / 12) * 2), (LA2, RE2 * 2, FA2 * 2 * 2 ** (1 / 12)), (SOL2 / 2 * 2, SIB2 * 2 ** (1 / 12), RE2 * 2, LA2 * 2))
def Musique_Promontoire():
    b = Boucle(64)
    for i, ac in enumerate(CIEL * 2): choeur_(b, i * 8 - 2, 12, ac, .10); [b.pose(nappe(12.5, f, 700), i * 8 - 2, .055 / (1 + .3 * k), (-.4, .4)[k], .7) for k, f in enumerate(ac[:2])]
    for t, f in ((6, RE2 * 4), (22, LA2 * 2), (38, FA2 * 4 * 2 ** (1 / 12)), (54, LA2 * 2)): b.pose(bol(f), t, .05, R.uniform(-.5, .5), 1.)
    return b.fini(7, 2600)
def Musique_Temple_Air():
    b = Boucle(64)
    for i, ac in enumerate(CIEL * 2):
        choeur_(b, i * 8 - 2, 12, ac, .11, 1.3); choeur_(b, i * 8, 9, [f * 2 for f in ac[:2]], .035, 1.5); [b.pose(nappe(12.5, f, 1100), i * 8 - 2, .070 / (1 + .3 * k), (-.45, .45, 0)[k], .6) for k, f in enumerate(ac[:3])]
        for k in range(4): b.pose(pince(ac[k % len(ac)] * 2, 4.), i * 8 + k * 2, .045, .3 - .2 * k, .9)
    for t, f, d in ((12, FA2 * 4 * 2 ** (1 / 12), 3.), (15, RE2 * 4, 4.), (44, LA2 * 4, 3.), (47, FA2 * 4 * 2 ** (1 / 12), 4.)): b.pose(flute(d, f), t, .05, .1, 1.2)
    return b.fini(6, 3000)
def Ambiance_Promontoire(): return fond((70, 300, .20, -.4, .35, .25), (250, 900, .10, .6, .4, .1), (900, 3200, .030, 0, .2, .6), (3000, 7500, .010, .5, .6, 0.))
def Ambiance_Temple_Air(): return fond((40, 110, .24, 0, .2, .6), (200, 700, .08, -.5, .4, .3), (1500, 4500, .012, .5, .7, .1))
def Cortege():      # pas legers, tissu, clochettes ; boucle de 12 s
    b = Boucle(12)
    for k in range(64): b.pose(frappe([(130 * m, a, .03) for m, a in ((1, 1), (2.1, .4))], .2, .010, 1300), R.uniform(0, 12), R.uniform(.06, .2), R.uniform(-.8, .8), .7)
    for k in range(20): d = R.uniform(.5, 1.1); b.pose(bruit(d, 1200, 5000, 1) * np.hanning(int(d * SR)), R.uniform(0, 12), R.uniform(.02, .06), R.uniform(-.8, .8), .4)
    for t, f in ((1., RE2 * 8), (4.2, LA2 * 8), (7.1, RE2 * 8), (9.9, SOL2 * 8)): b.pose(corps(VERRE(f, .9), 2.6), t, .035, R.uniform(-.7, .7), 1.)
    return .6 * norme(b.fini(2.4, 2000).mean(1))
def Tintement_1(): return bords(.3 * corps(VERRE(RE2 * 24, .5), 1.6), .001, .4)
def Tintement_2(): return bords(.3 * corps(VERRE(LA2 * 16, .6), 1.8), .001, .4)
def Flamme_Violette(): d = 2.4; x = tt(d); return bords(.6 * norme(bruit(d, 120, 900, 1) * np.exp(-((x - .35) / .35) ** 2) + .5 * corps(VERRE(RE2 * 4, 1.), d) * np.minimum(1, x / .3)), .02, .5)
def Lanterne_Eveil(): d = 3; return bords(.5 * norme(corps(VERRE(LA2 * 4, 1.), d) + .5 * bol(LA2 * 2, d)), .02, .6)
def Lanterne_Monte(): d = 5; x = tt(d); s = np.zeros(d * SR); [pose(s, bords(corps(VERRE(f, .8), 2.), .01, .5), t, .7 - .1 * k) for k, (t, f) in enumerate(((0, RE2 * 4), (.6, LA2 * 4), (1.2, RE2 * 8), (1.8, FA2 * 8 * 2 ** (1 / 12)), (2.4, LA2 * 8)))]; return bords(.45 * norme(s + .25 * bruit(d, 300, 1400, 1) * np.sin(np.pi * x / d) ** 2), .01, .8)
def Presence():      # les trois figures arrivent : trois voix, l'une apres l'autre, puis presque le silence
    b = Boucle(12); [b.pose(voix(7 - k, f, ((520, 90, 1), (1020, 120, .6), (2600, 170, .1))), .1 + k * .7, .2, (-.4, .4, 0)[k], 1.) for k, f in enumerate((LA2 * 2, RE2 * 4, RE2))]; s = b.fini(5, 2800).mean(1)[:9 * SR]; return bords(.7 * norme(s) * env(tt(9), (0, 1), (6, .8), (9, 0)), .05, 1.)
def Motif_Complet():      # les quatre notes, enfin jouees ensemble, et le choeur qui les porte
    b = Boucle(18); MI = RE2 * 2 ** (14 / 12) * 2
    for t, f in ((.1, RE2 * 4), (1.3, LA2 * 2), (2.5, SOL2 * 2), (4.1, MI)): b.pose(motif(f, 6), t, .30, 0, 1.)
    choeur_(b, 4.3, 9, (LA2, MI / 2, LA2 * 2, MI), .15, 1.3); choeur_(b, 7.5, 8, (RE2, LA2, RE2 * 2, FA2 * 2 * 2 ** (1 / 12)), .17, 1.4); s = b.fini(6, 3200)[:16 * SR]; return s * env(tt(16), (0, 1), (13, 1), (16, 0))[:, None]
def coup(f=44, d=3.2): x = tt(d); return glisse(f * (1 + 1.1 * np.exp(-x / .035))) * np.exp(-x / .75) + .16 * bruit(d, 50, 420, 1) * np.exp(-x / .14)      # grand tambour
def cuivre(d, f):      # cuivres graves : le son s'ouvre avec la force
    x = tt(d); m = env(x, (0, 0), (d * .22, 1), (d * .7, .85), (d, 0)); o = sum(np.sin(PI2 * f * k * q * x + R.uniform(0, 6)) * m ** (1 + .28 * k) / k ** .8 for q in (.9975, 1.0021) for k in range(1, 15) if f * k < 3200); return norme(o) * m
def Revelation():      # 24 s : le silence, un souffle qui monte pendant 7 s, puis l'accord s'ouvre en entier (Montee, dans RecitAir.cs), et s'eteint sous les voix
    b = Boucle(36); MA = FA2 * 2 ** (1 / 12); x = tt(7.); m = (x / 7.) ** 2.4
    b.pose(nappe(14.5, RE2 / 2, 260), -.2, .17, 0, .5); b.pose(bruit(7., 160, 1500, 1) * m, 0, .15, 0, .9); b.pose(glisse(RE2 * 2 ** (x / 7.)) * m, 0, .12, 0, .8)
    for t, v in ((2., .10), (3.5, .16), (4.75, .24), (5.75, .34), (6.4, .42)): b.pose(coup(40, 2.2), t, v, 0, .9)
    for k, f in enumerate((RE2, LA2, RE2 * 2)): b.pose(voix(7.6, f) * np.minimum(1, (tt(7.6) / 6.6) ** 2), .2, .13, (-.5, .5, 0)[k], 1.1)
    b.pose(coup(36, 5.), 7., 1.05, 0, 1.); b.pose(coup(55, 3.), 7.02, .5, 0, .8)
    for k, f in enumerate((RE2 / 2, RE2, LA2, RE2 * 2, MA * 2, LA2 * 2)): b.pose(cuivre(6.5, f), 6.75, .24 / (1 + .12 * k), (-.5, .5, -.25, .3, -.1, .15)[k], .8); b.pose(nappe(11, f * 2, 2600), 6.3, .12 / (1 + .1 * k), (.4, -.4, .2, -.2, .5, -.5)[k], .9)
    choeur_(b, 6.4, 9.5, (RE2, LA2, RE2 * 2, MA * 2, LA2 * 2), .24, 1.4); choeur_(b, 12.4, 9., (SOL2 / 2, SOL2, RE2 * 2, SIB2 * 2 * 2 ** (1 / 12)), .15, 1.4); b.pose(coup(36, 4.), 13., .5, 0, 1.)
    for t, f in ((7., RE2 * 4), (7.05, RE2 * 2), (8.6, LA2 * 4), (10.2, SOL2 * 4), (13., RE2 * 2 ** (14 / 12) * 2), (16., RE2 * 4)): b.pose(cloche(f, 6.), t, .17, R.uniform(-.5, .5), 1.2)
    s = b.fini(7, 4200)[:24 * SR]; return s * env(tt(24), (0, 1), (17, 1), (24, 0))[:, None]
def Musique_Fin():      # 64 s, jouee une fois sous le nom du jeu : les quatre notes, puis tout le peuple, puis le ciel
    b = Boucle(80); MA = FA2 * 2 ** (1 / 12); MI = RE2 * 2 ** (14 / 12) * 2; SI = SIB2 * 2 ** (1 / 12)
    b.pose(nappe(16, RE2 / 2, 240), 0, .15, 0, .5)
    for t, f in ((.4, RE2 * 4), (2.4, LA2 * 2), (4.4, SOL2 * 2)): b.pose(motif(f, 6), t, .22, 0, 1.2)
    x = tt(4.); b.pose(bruit(4., 160, 1700, 1) * (x / 4.) ** 2.5, 4., .15, 0, .9); b.pose(coup(40, 2.), 6.5, .25, 0, .8); b.pose(coup(40, 2.), 7.3, .36, 0, .8); b.pose(motif(MI, 7), 8., .26, 0, 1.2)
    suite = ((8., (RE2 / 2, RE2, LA2, RE2 * 2, MA * 2), 1.), (15., (SIB2 / 2, SIB2, RE2 * 2, FA2 * 2), .78), (22., (SOL2 / 2, SOL2, SI, RE2 * 2), .86), (29., (LA2 / 2, LA2, RE2 * 2, MI / 2), .92), (36., (RE2 / 2, RE2, LA2, MA * 2, LA2 * 2), 1.08), (44., (SOL2 / 2, RE2, SI, RE2 * 2), .55), (51., (RE2 / 2, RE2, LA2, MA * 2), .40))
    for i, (t, ac, v) in enumerate(suite):
        for k, f in enumerate(ac):
            b.pose(nappe(10.5, f * (2 if k else 1), 2400 if v > .7 else 1100), t - .8, .15 * v / (1 + .12 * k), (-.5, .5, -.2, .3, 0)[k], .7)
            if v > .7: b.pose(cuivre(7.2, f), t - .2, .19 * v / (1 + .15 * k), (.4, -.4, .2, -.3, .1)[k], .7)
        choeur_(b, t - .4, 9., ac[1:], .17 * v, 1.3)
        if v > .7: b.pose(coup(38, 4.5), t, .85 * v, 0, .9); b.pose(coup(52, 2.), t + 3.5, .34 * v, .1, .8); b.pose(coup(52, 2.), t + 5.25, .26 * v, -.1, .8)
        for k in range(14 if v > .5 else 7): b.pose(pince(ac[1 + k % (len(ac) - 1)] * (4 if k % 3 else 2), 3.), t + k * .5, .055, -.5 + .07 * k, .8)
    for t, f in ((8., RE2 * 4), (15., FA2 * 4), (22., RE2 * 4), (29., LA2 * 4), (36., RE2 * 4), (36.05, RE2 * 2), (51., RE2 * 2)): b.pose(cloche(f, 6.), t, .15, R.uniform(-.5, .5), 1.1)
    for t, f, d in ((9., LA2 * 4, 2.6), (11.6, RE2 * 8, 3.2), (16., DO3 * 4, 2.4), (18.4, SIB2 * 4, 3.2), (23., SI * 4, 2.6), (25.6, LA2 * 4, 3.), (30., RE2 * 8, 2.4), (32.4, MI * 2, 3.4), (37., MA * 8, 3.2), (40.2, RE2 * 8, 3.6), (52., RE2 * 4, 4.), (56., LA2 * 2, 4.5)): b.pose(flute(d, f), t, .085, .2, 1.1)
    s = b.fini(7, 4200)[:64 * SR]; return s * env(tt(64), (0, 1), (56, 1), (64, 0))[:, None]
def Promesse_Rentrer():      # pluie sur un toit, voiture au loin, une porte qui s'ouvre
    d = 12; x = tt(d); s = .30 * bruit(d, 900, 6500, 1) * lent(d, 1.2, .75, 1) + .25 * bruit(d, 200, 700) * lent(d, 2, .5, 1); [pose(s, goutte(R.uniform(700, 1500)), R.uniform(0, 11.4), R.uniform(.05, .28)) for _ in range(90)]
    s += .5 * bruit(d, 90, 800, 1) * np.exp(-((x - 4.) / 1.5) ** 2); pose(s, frappe(METAL(420, 10, .05), .5), 7.6, .5); pose(s, bois(170), 7.8, .55); return bords(.7 * norme(s) * env(x, (0, 0), (1, 1), (10.5, 1), (d, 0)), .01, .8)
def Promesse_Rester():      # une place animee : de l'eau, un luth, des pas, une cloche
    d = 12; x = tt(d); s = .20 * bruit(d, 500, 2600, 1) * lent(d, 1.5, .6, 1)
    for _ in range(9):
        t, p, f, g = R.uniform(0, 9), R.uniform(.46, .6), R.uniform(110, 180), R.uniform(.15, .4); [pose(s, pas(f), t + i * p, g) for i in range(5)]
    [pose(s, corps(VERRE(f, .22), .7), t, .22) for t, f in ((1.1, 2100), (5.9, 1800), (8.4, 2300))]; [pose(s, cloche(f, 4.), t, .28) for t, f in ((2.2, RE2 * 4), (7.1, LA2 * 2))]
    [pose(s, pince(f, 2.4), t, .55) for t, f in ((2.9, RE2 * 4), (3.6, LA2 * 2), (4.3, FA2 * 4 * 2 ** (1 / 12)), (5., LA2 * 2), (6.4, SOL2 * 2), (7.1, RE2 * 4), (7.8, SIB2 * 2 * 2 ** (1 / 12)), (8.5, LA2 * 2))]; return bords(.7 * norme(s) * env(x, (0, 0), (1, 1), (10.5, 1), (d, 0)), .01, .8)
def Vent_Monte(): d = 7; x = tt(d); return bords(.7 * norme(bruit(d, 180, 1100, 1) * lent(d, 1.5, .5, 1) * np.sin(np.pi * x / d) ** 1.3 + .3 * bruit(d, 1200, 4200, 1) * np.sin(np.pi * x / d) ** 3), .02, 1.)

# ---------------------------------------------------------------- Ecran titre, menu, et les deux moments forts
def Musique_Titre():      # 64 s en boucle, des le lancement et dans les menus : trois notes posent la question, la quatrieme ne vient jamais. Peu de medium, pour lire au calme
    b = Boucle(64)
    for i, ac in enumerate(((RE2, LA2, RE2 * 2), (SIB2 / 2, FA2, RE2 * 2), (FA2 / 2, DO3, LA2 * 2), (SOL2 / 2, RE2, SIB2 * 2)) * 2):
        for k, f in enumerate(ac): b.pose(nappe(13, f, 420 + 60 * (i % 4)), i * 8 - 2.5, .135 / (1 + .3 * k), (-.45, .45, 0)[k], .7)
        b.pose(voix(10.5, ac[1]), i * 8 - 1, .040, (-.35, .35)[i % 2], 1.3)
    for t0, v in ((3., .16), (35., .19)):
        for t, f, pan in ((0, RE2 * 4, -.15), (3.4, LA2 * 2, .15), (6.8, SOL2 * 2, 0)): b.pose(motif(f, 7), t0 + t, v, pan, 1.5)
    for t, f in ((18, FA2 * 4), (21, RE2 * 4), (26, LA2 * 2), (50, DO3 * 4), (53, LA2 * 4), (58, FA2 * 4)): b.pose(bol(f, 7), t, .045, R.uniform(-.6, .6), 1.2)
    for t, f in ((8, RE2 * 2), (16, SIB2), (24, FA2 * 2), (40, RE2 * 2), (48, SIB2), (56, SOL2)): b.pose(pince(f), t, .085, -.3, .9)
    return b.fini(6.5, 2400)
def Musique_Rencontre():      # 48 s en boucle, sous les voix des trois figures : elle prend la suite de Revelation, meme accord, sans trou
    b = Boucle(48)
    for i, ac in enumerate((CIEL[0], CIEL[1], CIEL[2], CIEL[3], CIEL[0], CIEL[2])):
        choeur_(b, i * 8 - 2.5, 13, ac, .12, 1.2); [b.pose(nappe(13, f, 900), i * 8 - 2.5, .095 / (1 + .25 * k), (-.45, .45, 0)[k], .7) for k, f in enumerate(ac[:3])]
        for k in range(4): b.pose(pince(ac[(k * 2 + i) % len(ac)] * 2, 4.), i * 8 + k * 2, .040, .3 - .2 * k, 1.)
    for t, f in ((4, RE2 * 4), (20, LA2 * 2), (36, SOL2 * 2)): b.pose(motif(f, 6), t, .07, 0, 1.3)
    return b.fini(7, 2800)
def Musique_Instant():      # 36 s, jouee une fois avec le dernier instant (RecitLune.Instant) : la peur monte jusqu'a 13,5 s, se fige sans jamais se taire, rompt a 16 s, puis pleure
    b = Boucle(46); d = 14.; x = tt(d); m = (x / d) ** 1.6
    for k, (a, z) in enumerate(((RE2, RE2 * 2), (RE2 * 1.5, RE2 * 2 * 2 ** (1 / 12)), (RE2 * 2, FA2 * 2 * 2 ** (1 / 12)), (LA2 * 2, RE2 * 8), (SIB2 * 2, RE2 * 8 * 2 ** (1 / 12)))):      # des cordes glissent, chacune vers une note voisine de l'autre
        f = a * (z / a) ** ((x / d) ** 2.2); s = sum(glisse(f * q * h) / h ** 1.1 for q in (.997, 1.004) for h in (1, 2, 3, 4, 5)); b.pose(norme(s) * (.12 + .88 * m) * (1 - .55 * lent(d, 7, 0, 1) * m), 0, .135, (-.6, .6, -.3, .3, 0)[k], .8)
    t, e = .6, 1.75
    while t < 13.4: k = t / 13.4; b.pose(coup(38 + 6 * k, 1.8), t, .24 + .46 * k, 0, .6); b.pose(coup(46, 1.2), t + .24, .13 + .25 * k, .1, .5); t += e; e = max(.52, e * .89)
    for t, ac, v in ((3.4, (RE2 / 2, RE2, LA2), .20), (7.6, (SIB2 / 2, RE2, FA2 * 2), .28), (10.6, (RE2 / 2 * 2 ** (1 / 12), SOL2, SIB2, RE2 * 2 * 2 ** (1 / 12)), .38)): [b.pose(cuivre(3.1, f), t, v / (1 + .15 * k), (-.4, .4, 0, .2)[k], .7) for k, f in enumerate(ac)]
    choeur_(b, 5.5, 9., (RE2 * 2, FA2 * 2, LA2 * 2), .13, 1.3); choeur_(b, 9., 5.6, (RE2 * 4, RE2 * 4 * 2 ** (1 / 12)), .12, 1.5)
    y = tt(3.4); fil = norme(np.sin(PI2 * LA2 * 16 * y) + .6 * np.sin(PI2 * LA2 * 16 * 1.0035 * y) + .5 * bruit(3.4, 2500, 5200, 1)) * env(y, (0, 0), (.3, .7), (2.3, 1), (3.4, 0)); b.pose(fil, 13.1, .060, 0, 1.3); b.pose(nappe(4.6, RE2 / 2, 150), 12.6, .24, 0, .3)      # tout retient son souffle : un fil aigu, un fond grave, le coeur
    for k in range(3): b.pose(coup(44, .7), 13.75 + k * .78, .26, 0, .3); b.pose(coup(40, .6), 14.02 + k * .78, .17, 0, .3)
    b.pose(bruit(1.5, 200, 3800, 1) * (tt(1.5) / 1.5) ** 3, 14.5, .22, 0, .9)
    b.pose(coup(30, 6.), 16., 1.35, 0, 1.1); b.pose(coup(47, 3.4), 16.03, .7, -.2, .9); b.pose(coup(30, 4.), 18.3, .55, .2, 1.)
    for k, f in enumerate((RE2 / 2, RE2, LA2, RE2 * 2, FA2 * 2, LA2 * 2)): b.pose(cuivre(5.6, f), 15.9, .30 / (1 + .12 * k), (-.5, .5, -.25, .3, -.1, .15)[k], .9)
    choeur_(b, 15.7, 9., (RE2, LA2, RE2 * 2, FA2 * 2), .24, 1.5)
    for t, ac, v in ((20., (SIB2 / 2, FA2, RE2 * 2), .13), (25.5, (SOL2 / 2, RE2, SIB2 * 2), .12), (30.5, (RE2 / 2, LA2, FA2 * 2), .12)): [b.pose(nappe(9.5, f, 620), t, v / (1 + .25 * k), (-.45, .45, 0)[k], .8) for k, f in enumerate(ac)]; b.pose(voix(8.5, ac[1]), t + .4, .07, .1, 1.3)
    for t, f, d in ((21., LA2 * 4, 2.6), (23.6, SOL2 * 4, 2.2), (25.8, FA2 * 4, 3.4), (30., RE2 * 4, 4.6)): b.pose(flute(d, f), t, .085, .15, 1.3)
    s = b.fini(7, 3600)[:36 * SR]; return s * env(tt(36), (0, 1), (32, 1), (36, 0))[:, None]
def Rupture():      # 9 s, a 16 s du dernier instant : la planete cede. Un choc que l'on sent, la roche qui se dechire de proche en proche, puis une pluie de pierres, tres loin
    d = 9; x = tt(d); s = np.zeros(d * SR); pose(s, coup(26, 5.), 0, 1.5); pose(s, glisse(70 * np.exp(-tt(3.) / .5) + 24) * np.exp(-tt(3.) / 1.1), .02, 1.)
    s += .9 * bruit(d, 24, 150, 1) * np.exp(-x / 2.2) * lent(d, 5, .4, 1) + .30 * bruit(d, 150, 1500, 1) * np.exp(-x / .9)
    for k, t in enumerate((.35, .8, 1.15, 1.9, 2.5, 3.5, 4.7)): pose(s, filtre(frappe(METAL(R.uniform(44, 90), 16, .45), 2., .02, 900), 0, 700, 1), t, .75 / (1 + .28 * k)); pose(s, filtre(grincement(1.5, 42, 8, 70), 0, 1100, 1), t + .1, .5 / (1 + .3 * k))
    for _ in range(70): t = 1.2 + 6.6 * R.random() ** 1.5; pose(s, filtre(frappe([(R.uniform(180, 720) * m, a, .03) for m, a in ((1, 1), (2.3, .5))], .2, .005, 2200), 0, 1800, 1), t, R.uniform(.03, .15) * (1 - t / 9))
    return bords(.95 * norme(np.tanh(1.2 * s)), .002, 1.5)
def Salle_Tremble():      # 14 s : la salle de controle vibre de plus en plus, le metal force, la poussiere tombe
    d = 14; x = tt(d); m = (x / d) ** 1.4; s = m * (bruit(d, 28, 110, 2) * lent(d, 9, .3, 1) + .35 * bruit(d, 300, 2200, 1) * lent(d, 12, 0, 1) ** 3)
    for t, v in ((4., .25), (6.7, .35), (8.6, .45), (10.1, .55), (11.3, .65), (12.4, .8)): pose(s, grincement(1.5, R.uniform(14, 24), R.uniform(28, 46), R.uniform(70, 150)), t, v * .7); pose(s, frappe(METAL(R.uniform(90, 200), 14, .3), 1.), t + .2, v * .5)
    return bords(.8 * norme(s), .4, .5)
def Papier():      # 1,1 s : un grand papier que l'on deroule
    d = 1.1; x = tt(d); s = bruit(d, 1100, 8500, 1) * lent(d, 46, .05, 1) ** 2 * env(x, (0, 0), (.08, .7), (.7, 1), (.86, .25), (d, 0)); pose(s, bruit(.08, 400, 3000, 1) * np.exp(-tt(.08) / .02), .84, .8); return bords(.5 * norme(s), .004, .1)

# ---------------------------------------------------------------- Gestes communs
def Toucher(): return bords(.6 * norme(frappe(METAL(900, 8, .03), .16) + corps([(RE2 * 8, .6, .05)], .16)), .001, .04)
def Saisir(): d = .22; x = tt(d); return bords(.5 * norme(bruit(d, 500, 4500) * np.exp(-((x - .05) / .035) ** 2) + .6 * np.sin(PI2 * 190 * x) * np.exp(-x / .03)), .002, .05)
def Lacher(): d = .2; x = tt(d); return bords(.4 * norme(bruit(d, 300, 3000) * np.exp(-x / .03) + .5 * np.sin(PI2 * 140 * x) * np.exp(-x / .03)), .001, .05)
def Choc(): return bords(.6 * norme(frappe([(420 * m, a, .035) for m, a in ((1, 1), (1.9, .6), (3.2, .4))], .25, .006)), .001, .06)
def Cran(): return bords(.6 * frappe([(300 * m, a, .02) for m, a in ((1, 1), (2.4, .6), (4.1, .3))], .12, .003), .001, .03)
def Cale(): return bords(.7 * norme(frappe([(150 * m, a, .10) for m, a in ((1, 1), (2.1, .6), (3.6, .3))], .8, .008) + .5 * corps(VERRE(RE2 * 8, .25), .8)), .001, .2)

# ---------------------------------------------------------------- Ecriture des textes : un son tres court par voix
def Ecriture_Joueur(): d = .05; x = tt(d); return bords(.35 * norme(bruit(d, 700, 3200) * np.exp(-x / .008) + .5 * np.sin(PI2 * 330 * x) * np.exp(-x / .010)), .001, .015)
def Ecriture_Ordinateur(): d = .045; x = tt(d); return bords(.22 * filtre(np.sign(np.sin(PI2 * 1174 * x)), 0, 4500, 1), .002, .012)
def Ecriture_Figure(): return bords(.35 * corps(VERRE(RE2 * 8, .06), .16), .001, .05)
def Panneau(): d = .5; x = tt(d); return bords(.4 * norme(bruit(d, 700, 5000) * np.exp(-((x - .13) / .07) ** 2) * .5 + corps(VERRE(LA2 * 4, .2), d)), .004, .1)

if __name__ == "__main__":
    tous = [n for n, f in list(globals().items()) if n[0].isupper() and callable(f) and n not in ("METAL", "VERRE", "MAJ", "CIEL", "Boucle")]; sortie = sys.argv[1]; os.makedirs(sortie, exist_ok=True)
    for i, n in enumerate(tous):
        if sys.argv[2:] and n not in sys.argv[2:]: continue
        R = np.random.default_rng(100 + sum(map(ord, n))); s = np.asarray(globals()[n]()); m = np.abs(s).max()
        if n.startswith("Musique"): s = np.tanh(s / m * 1.1) * .8
        elif m > .95: s = s / m * .95
        with wave.open(os.path.join(sortie, n + ".wav"), "wb") as w: w.setnchannels(s.ndim); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype("<i2").tobytes())
        rac = abs(float(np.max(np.abs(s[0] - s[-1])))); print(f"{n:20s} {len(s) / SR:5.1f} s  pic {np.abs(s).max():.2f}  moyen {20 * np.log10(np.sqrt((s ** 2).mean()) + 1e-9):6.1f} dB  raccord {rac:.3f}")
