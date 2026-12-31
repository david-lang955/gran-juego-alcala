"""Campanadas y tictac sintetizados, en bucle exacto de 208 fotogramas. Uso: sonido.py SALIDA.wav"""
import sys, wave, numpy as np
SR, N = 48000, 208 * 1600; o = np.zeros(N); R = np.random.default_rng(3)
def pon(t, x, g): np.add.at(o, (int(round(t * SR)) + np.arange(len(x))) % N, x * g)      # la cola pasa al principio
def campana(d=2.4, f=392):
    e = np.arange(int(d * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * f * k * e + k) * np.exp(-e * q) for k, a, q in ((.5, .7, 1.3), (1, 1, 1.7), (1.19, .6, 2.2), (1.5, .4, 2.8), (2, .7, 3), (2.66, .35, 4.5), (4.1, .25, 7)))
    return (x + .5 * R.standard_normal(len(e)) * np.exp(-e * 160)) * np.minimum(1, (d - e) / .2)
def tic(f): e = np.arange(int(.05 * SR)) / SR; return np.sin(2 * np.pi * f * e) * np.exp(-e * 110) + .4 * R.standard_normal(len(e)) * np.exp(-e * 400)
def brillo():
    x = np.zeros(int(.6 * SR))
    for j, f in enumerate((1568, 2093, 2637, 3136)):
        e = np.arange(len(x) - int(j * .035 * SR)) / SR; x[-len(e):] += np.sin(2 * np.pi * f * e) * np.exp(-e * 11)
    return x
for k in range(8):
    t = (14 + 26 * k) / 30; pon(t, campana(), .30); pon(t, brillo(), .07)
    for j, f in ((6.5, 1900), (13, 1500), (19.5, 1900)): pon(t + j / 30, tic(f), .30)
o = np.tanh(o * 1.25); o *= .89 / np.abs(o).max()
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())
