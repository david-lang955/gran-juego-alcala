"""Corta la toma (voz.mp3, ElevenLabs, voz Rodrigo) y coloca cada frase en su plano. Uso: voz.py SALIDA.wav"""
import os, subprocess, sys, wave
import numpy as np
SR = 48000; AQ = os.path.dirname(os.path.abspath(__file__)); o = np.zeros(int(12.7 * SR))
for a, b, t0, v in ((0, 1.98, 0, 1.06), (2.14, 3.46, 1.90, 1.08), (4.02, 4.92, 3.22, 1), (5.10, 7.02, 4.15, 1.04), (7.46, 8.62, 6.30, 1), (8.92, 9.78, 7.50, 1)):
    x = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{AQ}/voz.mp3", "-af", f"atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={v}", "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(x, "<i2") / 32768; k = min(400, len(x) // 4); x = x.copy(); x[-k:] *= np.linspace(1, 0, k); x[:96] *= np.linspace(0, 1, 96)
    i = int(t0 * SR); o[i:i + len(x)] += x; print(t0, round(t0 + len(x) / SR, 2))
with wave.open(sys.argv[1], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(o, -1, 1) * 32767).astype("<i2").tobytes())
