"""Pantalla del móvil: llamada entrante de una pala."""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 710, 1570
F = "/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf"
def fu(t, b=True): return ImageFont.truetype(F % ("-Bold" if b else ""), t)
im = Image.new("RGB", (W, H)); px = ImageDraw.Draw(im)
for y in range(H):
    k = y / H; px.line((0, y, W, y), fill=(int(38 + 20 * k), int(52 - 22 * k), int(92 - 44 * k)))
d = ImageDraw.Draw(im)
d.rounded_rectangle((250, 26, 460, 74), 24, fill=(0, 0, 0))
d.text((90, 50), "9:41", font=fu(34), fill="white", anchor="mm"); d.rounded_rectangle((590, 36, 650, 64), 7, outline="white", width=3); d.rectangle((596, 42, 634, 58), fill="white")
d.text((W / 2, 175), "Llamada entrante…", font=fu(44, False), fill=(205, 212, 230), anchor="mm")
d.text((W / 2, 268), "PALA", font=fu(124), fill="white", anchor="mm")
cx, cy, r = W / 2, 735, 300
d.ellipse((cx - r - 14, cy - r - 14, cx + r + 14, cy + r + 14), fill=(255, 255, 255)); d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(92, 190, 232))
# la pala, dibujada a 3x e inclinada
s = 3; L = Image.new("RGBA", (700 * s, 700 * s)); q = ImageDraw.Draw(L); n = lambda *a: [v * s for v in a]
osc = (52, 42, 40)
q.rounded_rectangle(n(328, 60, 372, 330), 18 * s, fill=(196, 128, 62), outline=osc, width=7 * s); q.rectangle(n(338, 80, 347, 320), fill=(224, 162, 92))
q.rounded_rectangle(n(262, 28, 438, 74), 23 * s, fill=(226, 70, 48), outline=osc, width=7 * s)
q.polygon(n(310, 300, 390, 300, 400, 350, 300, 350), fill=(120, 130, 142), outline=osc)
hoja = [(205, 345), (495, 345), (500, 500)] + [(350 + 150 * math.cos(a), 500 + 165 * math.sin(a) ** .9) for a in [math.pi * i / 40 for i in range(1, 40)]] + [(200, 500)]
q.polygon([(x * s, y * s) for x, y in hoja], fill=(172, 184, 196)); q.line([(x * s, y * s) for x, y in hoja + hoja[:1]], fill=osc, width=8 * s, joint="curve")
q.polygon(n(220, 360, 262, 360, 258, 560, 222, 520), fill=(212, 222, 230))
for x in (295, 405):
    q.ellipse(n(x - 34, 405, x + 34, 497), fill="white", outline=osc, width=6 * s); q.ellipse(n(x - 17, 432, x + 21, 486), fill=(28, 26, 32)); q.ellipse(n(x - 6, 440, x + 8, 454), fill="white")
q.line(n(258, 392, 322, 380), fill=osc, width=10 * s); q.line(n(378, 380, 442, 392), fill=osc, width=10 * s)
q.chord(n(300, 500, 400, 590), 0, 180, fill=(120, 30, 34), outline=osc, width=6 * s)
L = L.rotate(-14, resample=Image.BICUBIC).resize((560, 560), Image.LANCZOS)
im.paste(L, (int(cx - 285), int(cy - 280)), L)
for x, c, t, g in ((175, (232, 58, 52), "Rechazar", 135), (535, (52, 199, 89), "Aceptar", 0)):
    y = 1300; d.ellipse((x - 92, y - 92, x + 92, y + 92), fill=c)
    T = Image.new("RGBA", (184, 184)); e = ImageDraw.Draw(T)
    e.arc((40, -50, 170, 144), 95, 178, fill="white", width=24); e.rounded_rectangle((34, 34, 70, 78), 12, fill="white"); e.rounded_rectangle((94, 116, 144, 150), 12, fill="white")
    T = T.rotate(-g, resample=Image.BICUBIC); im.paste(T, (x - 92, y - 92), T); d.text((x, y + 136), t, font=fu(36, False), fill="white", anchor="mm")
im.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pantalla.png"))
