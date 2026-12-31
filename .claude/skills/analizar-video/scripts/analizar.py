#!/usr/bin/env python3
"""Analiza un vídeo: mide todos los fotogramas y genera láminas para mirarlos.

  analizar.py VIDEO SALIDA                       análisis completo
  analizar.py VIDEO SALIDA --desde 3 --hasta 4.5 lupa: todos los fotogramas del tramo
"""
import argparse, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def run(cmd):
    return subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout


def datos(video):
    d = json.loads(run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]))
    v = next(s for s in d["streams"] if s["codec_type"] == "video")
    w, h = v["width"], v["height"]
    giro = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0)
    if giro in (90, 270):
        w, h = h, w
    a, b = map(int, v["avg_frame_rate"].split("/"))
    return {"ancho": w, "alto": h, "fps": a / b if b else 30.0,
            "duracion": float(d["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in d["streams"])}


def leer(video, fps, w, h, desde=None, dur=None):
    """Entrega los fotogramas uno a uno, sin cargar el vídeo entero en memoria."""
    cmd = ["ffmpeg", "-v", "error"]
    if desde is not None:
        cmd += ["-ss", str(desde), "-t", str(dur)]
    cmd += ["-i", video, "-vf", f"fps={fps},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = w * h * 3
    while len(buf := p.stdout.read(n)) == n:
        yield np.frombuffer(buf, np.uint8).reshape(h, w, 3)
    if p.wait():
        sys.exit("ffmpeg no pudo leer el vídeo")


def fuente(t):
    try:
        return ImageFont.truetype("DejaVuSans-Bold.ttf", t)
    except OSError:
        return ImageFont.load_default(t)


def laminas(items, salida, nombre, col, filas):
    """items: (segundo, imagen, etiqueta). Marca naranja = corte."""
    rutas = []
    for k in range(0, len(items), col * filas):
        g = items[k:k + col * filas]
        h, w = g[0][1].shape[:2]
        hoja = Image.new("RGB", (col * (w + 6), -(-len(g) // col) * (h + 28)), "white")
        d = ImageDraw.Draw(hoja)
        for i, (t, im, et) in enumerate(g):
            x, y = i % col * (w + 6), i // col * (h + 28)
            d.rectangle((x, y, x + w, y + 24), fill="#d9480f" if et else "#222")
            d.text((x + 5, y + 3), f"{t:.2f}s {et}", font=fuente(15), fill="white")
            hoja.paste(Image.fromarray(im), (x, y + 24))
        r = salida / f"{nombre}_{len(rutas) + 1:02d}.jpg"
        hoja.save(r, quality=88)
        rutas.append(r.name)
    return rutas


def medir(video, inf):
    """Compara cada fotograma con el anterior: movimiento y cortes."""
    w = 72
    h = max(2, round(w * inf["alto"] / inf["ancho"]))
    ant, mov, hist, mini = None, [], [], []
    hant = None
    for f in leer(video, inf["fps"], w, h):
        g = f.astype(np.int16)
        hh = np.concatenate([np.histogram(f[..., c], 16, (0, 256))[0] for c in range(3)]) / (w * h * 3)
        mov.append(0.0 if ant is None else float(np.abs(g - ant).mean()))
        hist.append(0.0 if hant is None else float(np.abs(hh - hant).sum() / 2))
        mini.append(g)
        ant, hant = g, hh
    mov, hist = np.array(mov), np.array(hist)
    cortes, r = [], max(2, round(inf["fps"] / 4))
    for i in range(1, len(mov)):
        vec = np.r_[mov[max(1, i - r):i], mov[i + 1:i + r + 1]]
        base = float(np.median(vec)) if len(vec) else 0.0
        # umbral relativo al contraste: en vídeos oscuros un corte mueve menos la media
        s1, s2 = float(mini[i - 1].std()), float(mini[i].std())
        # si la pantalla se vacía o se llena de golpe, basta con menos movimiento
        vacia = min(s1, s2) < .5 * max(s1, s2)
        if mov[i] > max(5, (.15 if vacia else .28) * max(s1, s2)) and mov[i] > 4 * base + 2 and hist[i] > .05:
            if not cortes or i - cortes[-1] > 2:
                cortes.append(i)
    return mov, cortes, mini


def elegir(mini, cortes, fps, umbral, hueco, gancho):
    """Guarda un fotograma cada vez que la imagen ha cambiado lo suficiente."""
    sel, ult = [0], 0
    for i in range(1, len(mini)):
        dif = np.abs(mini[i] - mini[ult])
        # la media ve cambios globales; el percentil ve textos o iconos pequeños
        cambio = max(dif.mean(), np.percentile(dif, 98) / 8)
        u, m = (umbral / 2, .2) if i / fps < gancho else (umbral, hueco)
        if i in cortes or cambio > u or (i - ult) / fps >= m:
            sel.append(i)
            ult = i
    return sel


def audio(video):
    sr = 16000
    x = np.frombuffer(run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", str(sr),
                           "-f", "s16le", "-"]), np.int16) / 32768
    p = sr // 20
    x = x[:len(x) // p * p].reshape(-1, p)
    db = 20 * np.log10(np.sqrt((x ** 2).mean(1)) + 1e-5)
    sil, ini = [], None
    for i, s in enumerate(np.r_[db < -40, False]):
        if s and ini is None:
            ini = i
        elif not s and ini is not None:
            if i - ini >= 5:
                sil.append([round(ini * .05, 2), round(i * .05, 2)])
            ini = None
    golpes = [round(i * .05, 2) for i in range(3, len(db)) if db[i] > -30 and db[i] - db[i - 3:i].max() > 9]
    return db, sil, golpes


def transcribir(video, modelo):
    try:
        import whisper  # openai-whisper
        d = whisper.load_model(modelo, device="cpu").transcribe(video, word_timestamps=True, fp16=False)
        return {"idioma": d["language"], "frases": [
            {"ini": round(float(f["start"]), 2), "fin": round(float(f["end"]), 2), "texto": f["text"].strip(),
             "palabras": [[round(float(p["start"]), 2), p["word"].strip()] for p in f.get("words", [])]}
            for f in d["segments"]]}
    except ImportError:
        pass
    except Exception as e:
        return {"error": f"{type(e).__name__}: {str(e)[:200]}"}
    try:
        from faster_whisper import WhisperModel
        segs, i = WhisperModel(modelo, device="cpu", compute_type="int8").transcribe(video, word_timestamps=True)
        fr = [{"ini": round(s.start, 2), "fin": round(s.end, 2), "texto": s.text.strip(),
               "palabras": [[round(p.start, 2), p.word.strip()] for p in s.words or []]} for s in segs]
        return {"idioma": i.language, "frases": fr}
    except Exception as e:
        return {"error": f"{type(e).__name__}: {str(e)[:200]}"}


def grafica(mov, cortes, fps, db, dur, ruta):
    W, H = 1600, 420
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    X = lambda t: 10 + t / dur * (W - 20)
    for t in range(int(dur) + 1):
        d.line((X(t), 20, X(t), H - 20), fill="#e5e5e5")
        if t % 5 == 0:
            d.text((X(t), H - 18), f"{t}s", font=fuente(13), fill="#333")
    for c in cortes:
        d.line((X(c / fps), 20, X(c / fps), H - 20), fill="#d9480f", width=2)
    d.line([(X(i / fps), 200 - min(m, 30) * 5.5) for i, m in enumerate(mov)], fill="#1864ab", width=2)
    if db is not None and len(db) > 1:
        d.line([(X(i * .05), 395 - max(0, v + 60) * 2.9) for i, v in enumerate(db)], fill="#2b8a3e", width=2)
    d.text((10, 2), "Azul: movimiento   Naranja: cortes   Verde: volumen", font=fuente(14), fill="#333")
    im.save(ruta)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("video"); a.add_argument("salida", type=Path)
    a.add_argument("--desde", type=float); a.add_argument("--hasta", type=float)
    a.add_argument("--fps", type=float, help="solo lupa; por defecto, todos los fotogramas")
    a.add_argument("--umbral", type=float, default=7, help="menor = más fotogramas")
    a.add_argument("--hueco", type=float, default=.5, help="segundos máximos sin fotograma")
    a.add_argument("--gancho", type=float, default=3)
    a.add_argument("--modelo", default="small"); a.add_argument("--sin-voz", action="store_true")
    o = a.parse_args()
    o.salida.mkdir(parents=True, exist_ok=True)
    inf = datos(o.video)
    fps = inf["fps"]
    vertical = inf["alto"] > inf["ancho"]
    w = 270 if vertical else 480
    h = round(w * inf["alto"] / inf["ancho"])
    col, filas = (6, 3) if vertical else (4, 5)

    if o.desde is not None:
        fin = min(o.hasta if o.hasta is not None else o.desde + 1, inf["duracion"])
        if fin <= o.desde:
            sys.exit("--hasta debe ser mayor que --desde")
        f = o.fps or fps
        its = [(o.desde + i / f, im, "") for i, im in enumerate(leer(o.video, f, w, h, o.desde, fin - o.desde))]
        print(*laminas(its, o.salida, f"lupa_{o.desde:g}-{fin:g}", col, filas), sep="\n")
        return

    for viejo in o.salida.glob("fotogramas_*.jpg"):
        viejo.unlink()
    mov, cortes, mini = medir(o.video, inf)
    sel = elegir(mini, set(cortes), fps, o.umbral, o.hueco, o.gancho)
    quiero, sc = set(sel), set(cortes)
    its = [(i / fps, im, "CORTE" if i in sc else "")
           for i, im in enumerate(leer(o.video, fps, w, h)) if i in quiero]
    hojas = laminas(its, o.salida, "fotogramas", col, filas)
    db, sil, golpes = audio(o.video) if inf["audio"] else (None, [], [])
    grafica(mov, cortes, fps, db, inf["duracion"], o.salida / "ritmo.png")
    lim = [0] + cortes + [len(mov)]
    planos = [{"ini": round(p / fps, 2), "dur": round((q - p) / fps, 2),
               "movimiento": round(float(mov[p + 1:q].mean()) if q > p + 1 else 0, 2)} for p, q in zip(lim, lim[1:])]
    voz = {"error": "omitida"} if o.sin_voz or not inf["audio"] else transcribir(o.video, o.modelo)
    res = {**inf, "fotogramas_medidos": len(mov), "fotogramas_en_laminas": len(sel),
           "pct_casi_quietos": round(float((mov[1:] < .3).mean() * 100), 1) if len(mov) > 1 else 100,
           "planos": planos, "silencios": sil, "golpes_de_sonido": golpes, "voz": voz, "laminas": hojas}
    (o.salida / "informe.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "voz"}, ensure_ascii=False))
    print("VOZ:", voz.get("error") or "\n".join(f"{s['ini']}-{s['fin']} {s['texto']}" for s in voz["frases"]))


if __name__ == "__main__":
    main()
