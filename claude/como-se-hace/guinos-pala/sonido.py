"""Jingle Bells (James Lord Pierpont, 1857, dominio público) sintetizada, corte en seco y tono de llamada propio. Uso: sonido.py SALIDA.wav"""
import sys, wave
import numpy as np
SR, DUR, T0, B, CORTE = 48000, 504 / 30, .45, .4175, 12.8
n = int(DUR * SR); o = np.zeros((n, 2)); R = np.random.default_rng(2)
def pon(t0, x, g, pan=0., tope=DUR):
    a = int(t0 * SR); m = min(len(x), int(tope * SR) - a)
    if m > 0: o[a:a + m] += x[:m, None] * g * np.array([1 - max(0, pan), 1 + min(0, pan)])
seg = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def campana(m, d=1.4): e = seg(d); f = hz(m); return sum(a * np.sin(2 * np.pi * f * k * e) * np.exp(-e * q) for k, a, q in ((1, 1, 3), (2, .55, 4), (2.76, .3, 7), (4.07, .18, 11), (5.4, .1, 16))) * np.minimum(1, e / .002)
def pluma(m, d): e = seg(d); f = hz(m); return sum(np.sin(2 * np.pi * f * k * e) / k ** 1.5 for k in range(1, 6)) * np.exp(-e * 5 / d) * np.minimum(1, e / .004)
def alto(x, k=6): return x - np.convolve(x, np.ones(k) / k, "same")
MEL = [(0, 76), (1, 76), (2, 76), (4, 76), (5, 76), (6, 76), (8, 76), (9, 79), (10, 72), (11.5, 74), (12, 76), (16, 77), (17, 77), (18, 77), (19.5, 77), (20, 77), (21, 76), (22, 76), (23, 76), (24, 79), (25, 79), (26, 77), (27, 74), (28, 72)]
ACO = [(0, (48, 60, 64, 67)), (4, (48, 60, 64, 67)), (8, (48, 60, 64, 67)), (12, (48, 60, 64, 67)), (16, (41, 60, 65, 69)), (20, (48, 60, 64, 67)), (24, (43, 59, 62, 65)), (28, (48, 60, 64, 67))]
for b, m in MEL: pon(T0 + b * B, campana(m), .30, 0, CORTE); pon(T0 + b * B, campana(m + 12, .9), .09, .3, CORTE); pon(T0 + b * B, pluma(m - 12, .5), .10, -.2, CORTE)
for b0, ac in ACO:
    for k in range(4):
        t = T0 + (b0 + k) * B; pon(t, pluma(ac[0] if k % 2 == 0 else ac[0] + (7 if ac[0] != 43 else -5), .45), .34, 0, CORTE)
        if k % 2:
            for m in ac[1:]: pon(t, pluma(m, .28), .11, .25, CORTE)
for k in range(60):                                                  # cascabeles y bombo suave
    t = T0 + k * B / 2; e = seg(.12); x = alto(R.standard_normal(len(e))) * np.exp(-e * 38) + .4 * sum(np.sin(2 * np.pi * f * e) for f in (6100, 7350, 8800)) * np.exp(-e * 30); pon(t, x, .075 if k % 2 == 0 else .045, .35 if k % 4 < 2 else -.35, CORTE)
    if k % 4 == 0: e = seg(.22); pon(t, np.sin(2 * np.pi * (50 * e + 3.2 * (1 - np.exp(-e * 38)))) * np.exp(-e * 16), .50, 0, CORTE)
a = int(CORTE * SR); o[a - 480:a] *= np.linspace(1, 0, 480)[:, None]
# llamada: melodía propia y vibración
for v in np.arange(CORTE + .05, DUR - .2, 1.95):
    for d, m in ((0, 76), (.13, 79), (.26, 83), (.39, 79), (.58, 81), (.71, 77), (.84, 74), (1.0, 76)):
        e = seg(.34); f = hz(m); x = (np.sin(2 * np.pi * f * e + 1.5 * np.exp(-e * 14) * np.sin(6 * np.pi * f * e)) + .3 * np.sin(4 * np.pi * f * e)) * np.exp(-e * 8) * np.minimum(1, e / .002); pon(v + d, x, .46)
    for d in (0, .62): e = seg(.48); x = np.tanh(2 * np.sin(2 * np.pi * 155 * e)) * np.minimum(1, np.minimum(e, .48 - e) / .02); pon(v + d, x, .11)
o = np.tanh(o * 1.25) * .8; o[-2400:] *= np.linspace(1, 0, 2400)[:, None]
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
