"""Ritmo de fiesta y ruleta sintetizados, bucle exacto de 7 s. Uso: sonido.py SALIDA.wav"""
import sys, wave, numpy as np
SR, N = 48000, 336000; o = np.zeros(N); R = np.random.default_rng(3); B = 7 / 16
def pon(t, x, g): np.add.at(o, (int(round(t * SR)) + np.arange(len(x))) % N, x * g)
E = lambda d: np.arange(int(d * SR)) / SR; hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def bombo(): e = E(.28); return np.sin(2 * np.pi * (48 * e + 5 * (1 - np.exp(-e * 30)))) * np.exp(-e * 12)
def palma(): e = E(.14); return np.diff(R.standard_normal(len(e) + 1)) * np.exp(-e * 38)
def nota(m, d, q): e = E(d); f = hz(m); return (np.sin(2 * np.pi * f * e) + .35 * np.sin(4 * np.pi * f * e) + .15 * np.sin(6 * np.pi * f * e)) * np.exp(-e * q) * np.minimum(1, e * 300) * np.minimum(1, (d - e) * 100)
ac = [(45, (69, 72, 76)), (41, (69, 72, 77)), (43, (67, 71, 74)), (40, (68, 71, 76))]     # la, fa, sol, mi: aire andaluz
mel = [76, 77, 76, 74, 72, 74, 72, 69, 71, 72, 71, 69, 68, 69, 71, 76]
for b in range(16):
    t = b * B; raiz, tri = ac[b // 4]
    if b % 2 == 0: pon(t, bombo(), .8)
    pon(t + B / 2, palma(), .13); (b % 2) and pon(t, palma(), .3)
    pon(t, nota(raiz, .4, 7), .33); pon(t + B / 2, nota(raiz + 12, .2, 12), .16)
    for m in tri: pon(t + B / 2, nota(m, .22, 13), .07)
    pon(t, nota(mel[b] + 12, .4, 9), .12); pon(t + B / 2, nota(mel[(b + 1) % 16] + 12, .25, 14), .05)
for k in range(53): e = E(.03); pon(k * 4 / 30, np.sin(2 * np.pi * 2300 * e) * np.exp(-e * 190), .10)    # ruleta
for j, m in enumerate((88, 92, 95, 100)): pon(142 / 30 + j * .03, nota(m, .7, 6), .16)                    # la dorada
o = np.tanh(o * 1.2); o *= .89 / np.abs(o).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
