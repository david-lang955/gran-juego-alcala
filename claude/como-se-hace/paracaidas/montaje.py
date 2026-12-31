"""Textos, fundido y sonido sintetizado. Uso: montaje.py FOTOGRAMAS SALIDA.mp4 FUENTE.ttf [VOZ.wav] (VOZ.wav sale de voz.py)
Antes: escena.py FOTOGRAMAS (504 px, 6 muestras). Fuente usada: Inter-ExtraBold.otf"""
import subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
CARP, SAL, FUENTE = sys.argv[1:4]; VOZ = sys.argv[4] if len(sys.argv) > 4 else None
W, H, FPS, N, SR = 1080, 1920, 30, 379, 48000
DUR = N / FPS; T2, T3, T4 = 1.85, 3.03, 5.90
interp = lambda t, p: float(np.interp(t, *zip(*p)))
# fin del rótulo, altura del centro, líneas de (palabra, segundo en que se ilumina)
TX = [(0, .64, 400, [[("LA", 0), ("PRIMERA", .16), ("VEZ", .45)]]),
      (.64, 1.85, 390, [[("QUE", .64), ("SALTÉ", .78), ("EN", 1.05)], [("PARACAÍDAS,", 1.14)]]),
      (2.26, 3.03, 830, [[("¡SE", 2.26), ("ROMPIÓ!", 2.46)]]),
      (3.2, 4.12, 400, [[("MIENTRAS", 3.2), ("CAÍA,", 3.64)]]), (4.12, 4.82, 1500, [[("TODA", 4.12), ("MI", 4.42), ("VIDA", 4.58)]]),
      (4.82, 6.0, 1480, [[("PASÓ", 4.82), ("ANTE", 5.12)], [("MIS", 5.3), ("OJOS…", 5.46)]]),
      (6.3, 7.5, 390, [[("Y", 6.3), ("EN", 6.43), ("CADA", 6.6)], [("ESCENA…", 6.84)]]), (7.5, DUR + 1, 400, [[("SALÍAS", 7.5), ("TÚ", 8.02)]])]
F = ImageFont.truetype(FUENTE, 104); AM, GR = (255, 224, 38), (12, 12, 14)
def rotulo(im, t):
    for a, b, yc, ls in TX:
        if not a <= t < b: continue
        cp = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(cp); esp = F.getlength(" ") * .9
        for paso in (0, 1):                                          # primero todos los bordes, luego las letras
            for k, l in enumerate(ls):
                x = (W - sum(F.getlength(p) for p, _ in l) - esp * (len(l) - 1)) / 2; y = yc + 122 * (k - (len(ls) - 1) / 2)
                act = max([i for i, (_, s) in enumerate(l) if s <= t + 1e-6], default=-1)
                if k + 1 < len(ls) and ls[k + 1][0][1] <= t: act = -1
                for i, (p, _) in enumerate(l):
                    if paso == 0: d.text((x, y), p, font=F, fill=GR, anchor="lm", stroke_width=17, stroke_fill=GR)
                    else: d.text((x, y), p, font=F, fill=AM if i == act else "white", anchor="lm", stroke_width=2, stroke_fill=AM if i == act else "white")
                    x += F.getlength(p) + esp
        z = 1 if a == 0 else 1 + .10 * max(0, 1 - (t - a) / .10)
        if z > 1: q = cp.resize((int(W * z), int(H * z)), Image.BICUBIC); cp = q.crop(((q.width - W) // 2, int(yc * (z - 1)), (q.width - W) // 2 + W, int(yc * (z - 1)) + H))
        im.paste(cp, (0, 0), cp)
    return im
Yv, Xv = np.mgrid[0:H, 0:W]; VI = np.clip(1.06 - .22 * (((Xv - W / 2) / W) ** 2 * 1.4 + ((Yv - H / 2) / H) ** 2) * 2, 0, 1)[..., None].astype("float32")
def fotograma(i):
    t = i / FPS; im = Image.open(f"{CARP}/f{i:04d}.jpg").convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2.2, 70, 2))
    im = ImageEnhance.Color(im).enhance(1.32); a = np.asarray(im, "float32") / 255; a = (a + .16 * (a * a * (3 - 2 * a) - a) * 2) * VI
    if t > T4: a = a * (1 - .10 * interp(t, [(8.8, 0), (9.6, 1)]) * np.array([0, .8, .35], "float32"))         # tinte rosado
    b = interp(t, [(5.35, 0), (5.72, 1), (5.92, 1), (6.2, 0)])
    im = Image.fromarray((np.clip(a * (1 - b) + np.array([1, .985, .94], "float32") * b, 0, 1) * 255).astype("uint8"))
    return rotulo(im, t)

def audio(ruta):
    n = int(DUR * SR); T = np.arange(n) / SR; R = np.random.default_rng(4); o = np.zeros(n); mus = np.zeros(n)
    def banda(lo, hi, m=n):
        G = np.fft.rfft(R.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); G *= 1 / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4); x = np.fft.irfft(G, m); return x / x.std()
    env = lambda p: np.interp(T, *zip(*p))
    def pon(d, t0, x, g=1.): a = int(t0 * SR); x = x[:n - a]; d[a:a + len(x)] += g * x
    seg = lambda d: np.arange(int(d * SR)) / SR
    nota = lambda m: 440 * 2 ** ((m - 69) / 12)
    def cuerda(m, d, br=.5):                                          # pulsación tipo ukelele (Karplus-Strong)
        p = int(SR / nota(m)); y = np.zeros(int(d * SR)); y[:p] = R.uniform(-1, 1, p)
        for k in range(1, len(y) // p):
            s = y[(k - 1) * p:k * p]; y[k * p:(k + 1) * p] = .994 * (br * s + (1 - br) * np.roll(s, 1))
        return y * np.exp(-seg(d)[:len(y)] * 2.2) * np.minimum(1, seg(d)[:len(y)] / .002)
    motor = sum(np.sin(2 * np.pi * 92 * k * T + .6 * np.sin(2 * np.pi * 11 * T)) / k for k in range(1, 7)); o += .055 * motor * env([(0, 1), (1.2, 1), (1.84, .4), (1.86, .10), (3.02, .08), (3.05, .35), (4.4, 0), (DUR, 0)])
    o += banda(250, 2400) * env([(0, .035), (1.1, .04), (1.5, .13), (1.84, .13), (2.0, .12), (2.12, .03), (2.5, .03), (3.04, .10), (4.2, .09), (5.4, .13), (5.72, .13), (5.88, 0), (DUR, 0)]) * (1 + .25 * np.sin(T * 7))
    for k, (m, t0) in enumerate(((60, 0), (64, .15), (67, .3), (72, .45), (67, .6), (64, .75), (65, .9), (69, 1.05))): pon(mus, t0, cuerda(m, .8), .30)
    e = seg(.7); pon(o, 1.12, banda(400, 5000, len(e)) * np.sin(np.pi * e / .7) ** 2, .16)
    e = seg(.45); pon(o, 1.84, banda(300, 3500, len(e)) * np.sin(np.pi * e / .45) ** 2, .16); pon(o, 1.98, np.sin(2 * np.pi * (75 * e + 4 * (1 - np.exp(-e * 22)))) * np.exp(-e * 12), .7); pon(o, 1.98, banda(150, 1800, len(e)) * np.exp(-e * 20), .30)      # se abre
    for j, m in enumerate((67, 72, 76)): pon(mus, 2.06 + j * .09, cuerda(m, .5), .4)
    e = seg(.5); pon(o, 2.40, banda(1200, 9000, len(e)) * (.45 + .55 * (np.sin(2 * np.pi * (38 * e + 40 * e * e)) > 0)) * np.minimum(1, e / .08) * np.exp(-np.maximum(0, e - .15) * 9), .30)      # rasgadura
    e = seg(.6); pon(o, 2.52, np.sin(2 * np.pi * (700 * np.exp(-e * 9) + 110) * e) * np.exp(-e * 9), .35); pon(o, 2.52, cuerda(43, .6), .7)
    e = seg(2.45); f = 1250 * np.exp(-e * .55); pon(o, 3.12, np.sin(2 * np.pi * np.cumsum(f + 14 * np.sin(2 * np.pi * 7 * e)) / SR) * np.minimum(1, e / .2) * np.minimum(1, (2.45 - e) / .4), .045)       # silbido de caída
    for j in range(8): e = seg(.10); pon(o, 3.1 + j * .31, banda(200, 900, len(e)) * np.sin(np.pi * e / .1), .06)   # tela
    e = seg(.5); pon(o, T4, np.sin(2 * np.pi * (58 * e + 3 * (1 - np.exp(-e * 25)))) * np.exp(-e * 11), .95); pon(o, T4, banda(100, 1600, len(e)) * np.exp(-e * 22), .22); pon(o, 6.05, np.sin(2 * np.pi * 70 * e) * np.exp(-e * 18), .4)
    for t0 in (6.35, 7.35, 9.9, 11.4):                                # pajaritos
        for j in range(3): e = seg(.09); pon(o, t0 + j * .13, np.sin(2 * np.pi * (2900 + 500 * j) * e + 9 * np.sin(2 * np.pi * 14 * e)) * np.sin(np.pi * e / .09), .028)
    AC = [(6.6, (48, 60, 64, 67, 71)), (8.2, (45, 57, 60, 64, 67)), (9.7, (41, 57, 60, 65, 69)), (11.2, (43, 59, 62, 65, 67))]      # balada
    for t0, ac in AC:
        for j, m in enumerate((ac[0], ac[1], ac[2], ac[3], ac[4], ac[3], ac[2], ac[3])): pon(mus, t0 + j * .185, cuerda(m, 1.4), .34 if j else .5)
        e = seg(1.7); pon(mus, t0, sum(np.sin(2 * np.pi * nota(m) * e * q) for m in ac[1:4] for q in (.998, 1.002)) * np.sin(np.pi * e / 1.7) ** 2, .022)
    e = seg(.14); pon(o, 8.40, np.sin(2 * np.pi * np.cumsum(500 + 1500 * (e / .14) ** 2) / SR) * np.sin(np.pi * e / .14) + .25 * banda(1500, 6000, len(e)) * np.exp(-e * 40), .30)       # beso
    for i in range(18):                                               # campanitas de los corazones
        t0 = 8.95 + i * .21
        if t0 < DUR - .1: e = seg(.6); m = (84, 88, 91, 95, 96)[i * 3 % 5]; pon(o, t0, np.sin(2 * np.pi * nota(m) * e) * np.exp(-e * 9), .045)
    e = seg(.09); pon(o, 9.03, np.sin(2 * np.pi * 1760 * e) * np.exp(-e * 30), .12)
    fin = env([(0, 1), (DUR - .35, 1), (DUR, 0)])
    if VOZ:
        with wave.open(VOZ) as w: v = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; assert w.getframerate() == SR and w.getnchannels() == 1
        v = np.pad(v[:n], (0, max(0, n - len(v)))); d = np.convolve(np.abs(v), np.ones(4800) / 4800, "same"); baja = 1 - .72 * np.clip(d / .02, 0, 1); o *= baja; mus *= baja; o += v * .95 / max(.01, np.abs(v).max())
    o = np.tanh((o + mus) * 1.3) * .8 * fin
    with wave.open(ruta, "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    wav = SAL[:-4] + ".wav"; audio(wav)
    if SAL.startswith("-"): sys.exit()
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ac", "2", "-ar", "48000", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
        "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "192k", "-t", f"{DUR}", "-movflags", "+faststart", SAL], stdin=subprocess.PIPE)
    for i in range(N): p.stdin.write(fotograma(i).tobytes())
    p.stdin.close(); sys.exit(p.wait())
