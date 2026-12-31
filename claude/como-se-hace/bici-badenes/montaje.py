"""Textos, parpadeos y sonido sintetizado. Uso: montaje.py FOTOGRAMAS SALIDA.mp4 FUENTE.ttf
Antes: escena.py FOTOGRAMAS --rango 0:435 --ancho 576 --muestras 12. Fuente usada: Inter-ExtraBold.otf"""
import os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

CARP, SAL, FUENTE = sys.argv[1:4]
W, H, FPS, N, SR = 1080, 1920, 30, 435, 48000
DUR = N / FPS
BAD = [1.50, 3.78, 6.30, 9.72]
interp = lambda t, p: float(np.interp(t, *zip(*p)))

# ---------- textos ----------
def rotulo(lineas, cuerpo, color):
    f = ImageFont.truetype(FUENTE, cuerpo)
    im = Image.new("RGBA", (W, int(cuerpo * 1.18 * len(lineas)) + 40)); d = ImageDraw.Draw(im)
    for k, l in enumerate(lineas):
        d.text((W / 2, 20 + cuerpo * 1.18 * (k + .5)), l, font=f, fill=color, anchor="mm", stroke_width=max(6, cuerpo // 11), stroke_fill="black")
    return im
AM = (255, 221, 45)
TX = [(0, 2.2, 300, rotulo(["¿Y si el badén fuera", "más grande cada vez?"], 78, "white")),
      (0, 2.2, 545, rotulo(["1 cm"], 118, AM)), (2.45, 4.5, 400, rotulo(["10 cm"], 128, AM)),
      (4.95, 7.6, 400, rotulo(["25 cm"], 138, AM)), (8.05, 9.7, 400, rotulo(["50 cm"], 150, AM)),
      (13.0, 13.62, 330, rotulo(["¿Otra vez?"], 118, "white"))]

# ---------- párpados ----------
OJO = [(12.05, 0), (12.13, .38), (12.19, .38), (12.27, 0), (12.32, 0), (12.47, 1), (12.76, 1), (12.80, .1), (12.85, 1),
       (13.43, 1), (13.47, .1), (13.52, 1), (13.64, 1), (13.79, 0), (13.93, 0), (14.13, 1)]
X, Y = np.meshgrid(np.linspace(-1, 1, W // 4), np.linspace(-1, 1, H // 4))
def parpados(im, a):
    if a >= .999: return im
    if a <= .001: return Image.new("RGB", (W, H))
    borde = a * 1.75 * np.sqrt(np.clip(1 - (X / 1.5) ** 2, 0, 1))
    m = np.clip((borde - np.abs(Y)) / .10, 0, 1)
    m = Image.fromarray((m * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    return Image.composite(im, Image.new("RGB", (W, H)), m)

def fotograma(i):
    t = i / FPS; r = f"{CARP}/f{i:04d}.jpg"
    if not os.path.exists(r):
        assert 339 <= i <= 361, f"falta el fotograma {i}"
        return Image.new("RGB", (W, H))
    im = Image.open(r).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    if t >= 12:
        b = interp(t, [(12.05, 16), (12.3, 12), (12.6, 0)])
        if b > .5: im = im.filter(ImageFilter.GaussianBlur(b))
        im = parpados(im, interp(t, OJO))
    for a, b, y, s in TX:
        if a <= t < b:
            op = min(1, 1 if a == 0 else (t - a + 1 / FPS) / .1, (b - t) / .1)
            z = 1 if a == 0 else 1 + .18 * max(0, 1 - (t - a) / .12)
            q = s.resize((int(s.width * z), int(s.height * z)), Image.LANCZOS) if z > 1 else s
            q.putalpha(q.getchannel("A").point(lambda v: int(v * op))) if q is not s else None
            if q is s: q = s.copy(); q.putalpha(s.getchannel("A").point(lambda v: int(v * op)))
            im.paste(q, ((W - q.width) // 2, y - (q.height - s.height) // 2), q)
    return im

# ---------- sonido ----------
def audio(ruta):
    n = int(DUR * SR); T = np.arange(n) / SR; R = np.random.default_rng(4); o = np.zeros(n)
    def banda(lo, hi, m=n):
        F = np.fft.rfft(R.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR)   # periódico: el bucle no hace clic
        F *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(F, m); return x / x.std()
    env = lambda p: np.interp(T, *zip(*p))
    def pon(t0, x, g=1):
        a = int(t0 * SR); x = x[:n - a]; o[a:a + len(x)] += g * x
    aire = [(a, a + d) for a, d in zip(BAD[:3], (.10, .52, 1.25))]
    suelo = np.ones(n)
    for a, b in aire: suelo *= 1 - ((T > a + .03) & (T < b))
    suelo *= (T < BAD[3]) | (T > 13.8); k = np.ones(480) / 480; suelo = np.convolve(suelo, k, "same")
    suelo[:480] = suelo[-480:] = 1
    ojos = env([(0, 1), (11.29, 1), (11.31, 0), (13.8, 0), (14.1, 1), (DUR, 1)])
    o += .055 * banda(90, 900) * suelo * ojos                                               # ruedas
    o += .034 * banda(300, 2600) * ojos * env([(0, 1), (6.3, 1), (6.9, 2.2), (7.6, 1), (9.7, 1), (10, 2), (11.25, 4.5), (DUR, 1)])  # viento
    clic = np.zeros(n); paso = DUR / 348                                                    # carraca
    e = np.arange(500) / SR; c = np.exp(-e * 900) * np.sin(2 * np.pi * 3600 * e)
    for j in range(348):
        a = int(j * paso * SR)
        if a + 500 < n: clic[a:a + 500] += c * (.8 + .4 * (j % 3 == 0))
    o += .10 * clic * ojos * np.where((T > BAD[3]) & (T < 13.8), 0, 1)
    def golpe(f, d, g, t0):
        e = np.arange(int(d * SR)) / SR
        pon(t0, np.sin(2 * np.pi * (f * e + f * .05 * (1 - np.exp(-e * 25)))) * np.exp(-e * 7 / d) + .35 * banda(80, 1500, len(e)) * np.exp(-e * 45), g)
    for t0, g in ((1.46, .28), (1.60, .2), (3.74, .42), (4.31, .5), (6.26, .55), (7.55, .7), (9.68, .95)): golpe(62, .35, g, t0)
    def metal(t0, g, fs, d):                                                                  # timbre, coche
        e = np.arange(int(d * SR)) / SR; pon(t0, sum(np.sin(2 * np.pi * f * e + f) * np.exp(-e * (3 + f / 900)) for f in fs) / len(fs), g)
    for t0, g in ((4.32, .16), (7.56, .22), (9.70, .3)): metal(t0, g, (2310, 3170, 4480), .7)
    e = np.arange(int(1.0 * SR)) / SR                                                         # choque
    golpe(48, .8, 1.3, 11.28); pon(11.28, banda(150, 5000, len(e)) * np.exp(-e * 9), .30); metal(11.29, .8, (211, 347, 523, 811, 1290), .8)
    for j in range(14): metal(11.4 + R.random() * .38, .06, (3000 + R.random() * 4000,), .15)
    llam = np.zeros(n)                                                                       # tono de llamada propio
    notas = [(0, 76), (.13, 79), (.26, 83), (.39, 79), (.58, 81), (.71, 77), (.84, 74)]
    for v in (12.12, 13.02):
        for a, m in notas:
            t0 = v + a * .92
            if t0 > 13.72: continue
            e = np.arange(int(.32 * SR)) / SR; f = 440 * 2 ** ((m - 69) / 12)
            x = (np.sin(2 * np.pi * f * e + 1.5 * np.exp(-e * 14) * np.sin(2 * np.pi * 3 * f * e)) + .3 * np.sin(4 * np.pi * f * e)) * np.exp(-e * 9)
            a0 = int(t0 * SR); llam[a0:a0 + len(x)] += x[:n - a0]
        vib = ((T > v) & (T < min(v + .55, 13.7))).astype(float); llam += .22 * np.convolve(vib, k, "same") * np.sign(np.sin(2 * np.pi * 155 * T)) * .5
    o += .34 * llam * env([(0, 0), (12.05, 0), (12.12, .5), (12.45, 1), (13.7, 1), (13.82, 0), (DUR, 0)])
    o = np.tanh(o * 1.5) * .8
    with wave.open(ruta, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    wav = SAL[:-4] + ".wav"; audio(wav)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
        "-af", "volume=4dB,alimiter=limit=0.84:level=false", "-ac", "2", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv",
        "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR}", "-movflags", "+faststart", SAL], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(fotograma(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
