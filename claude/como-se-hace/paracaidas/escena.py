"""«La primera vez que salté en paracaídas…»: 4 planos en 3D procedural.
  python escena.py CARPETA --frames 10,70 | --rango 0:379 --parte 0/2 [--ancho 504 --muestras 6 --hilos 2]"""
import argparse, math, os, random, sys, time
import bpy, numpy as np
from mathutils import Vector as Ve, Matrix as Ma, noise
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "bici-badenes"))
import escena as E
from escena import Pieza, malla, poner, alisar, biselar, curva, mano_abierta
FPS, TOTAL = 30, 379
T2, T3, T4 = 1.85, 3.03, 5.90
R = random.Random(5)

def suav(a, b, t): x = max(0, min(1, (t - a) / (b - a))); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k
def tramo(t, ps):
    """Interpolación suave entre (tiempo, valor)."""
    if t <= ps[0][0]: return ps[0][1]
    for (a, x), (b, y) in zip(ps, ps[1:]):
        if t <= b: return lerp(x, y, suav(a, b, t))
    return ps[-1][1]

# ---------- materiales ----------
def mat(n, c, rug=.7, bruma=False, bulto=0., esc_b=20, **k):
    m = E.mat(n, c, rug, **k); nt = m.node_tree; N, L = nt.nodes, nt.links
    b = next(x for x in N if x.type == "BSDF_PRINCIPLED"); out = next(x for x in N if x.type == "OUTPUT_MATERIAL")
    if bulto:
        tc = N.new("ShaderNodeTexCoord"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = esc_b; no.inputs["Detail"].default_value = 4
        bu = N.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = bulto; bu.inputs["Distance"].default_value = .02
        L.new(tc.outputs["Object"], no.inputs["Vector"]); L.new(no.outputs[0], bu.inputs["Height"]); L.new(bu.outputs[0], b.inputs["Normal"])
    if bruma:     # perspectiva aérea: se funde con el cielo según la distancia
        cd = N.new("ShaderNodeCameraData"); mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = 25; mr.inputs[2].default_value = 620; mr.inputs[4].default_value = .56
        em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (.50, .68, .88, 1); em.inputs[1].default_value = .85; mx = N.new("ShaderNodeMixShader")
        L.new(cd.outputs["View Distance"], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m

def mat_piel():
    m = E.mat("piel", (.80, .47, .32), .5); nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(x for x in N if x.type == "BSDF_PRINCIPLED")
    b.inputs["Subsurface Weight"].default_value = .12; b.inputs["Subsurface Radius"].default_value = (.06, .02, .01)
    tc = N.new("ShaderNodeTexCoord"); previo = None
    for s in (-1, 1):                                        # coloretes
        d = N.new("ShaderNodeVectorMath"); d.operation = "DISTANCE"; d.inputs[1].default_value = (s * .165, -.225, -.085); L.new(tc.outputs["Object"], d.inputs[0])
        mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = .03; mr.inputs[2].default_value = .105; mr.inputs[3].default_value = .6; mr.inputs[4].default_value = 0; L.new(d.outputs["Value"], mr.inputs[0])
        mi = N.new("ShaderNodeMix"); mi.data_type = "RGBA"; L.new(mr.outputs[0], mi.inputs[0]); mi.inputs[7].default_value = (.80, .20, .15, 1)
        if previo: L.new(previo.outputs[2], mi.inputs[6])
        else: mi.inputs[6].default_value = (.80, .47, .32, 1)
        previo = mi
    L.new(previo.outputs[2], b.inputs["Base Color"]); return m

def mat_monte():
    m = mat("monte", (.3, .3, .3), .95, bruma=True, bulto=.6, esc_b=.25); nt = m.node_tree; N, L = nt.nodes, nt.links; b = next(x for x in N if x.type == "BSDF_PRINCIPLED")
    g = N.new("ShaderNodeNewGeometry"); s = N.new("ShaderNodeSeparateXYZ"); no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = .05; no.inputs["Detail"].default_value = 6
    L.new(g.outputs["Position"], s.inputs[0]); L.new(g.outputs["Position"], no.inputs["Vector"])
    a = N.new("ShaderNodeMath"); a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = 60; L.new(no.outputs[0], a.inputs[0]); L.new(s.outputs[2], a.inputs[2])
    mr = N.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -70; mr.inputs[2].default_value = 130; L.new(a.outputs[0], mr.inputs[0])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = 0, (.13, .30, .045, 1); e[1].position, e[1].color = 1, (.92, .94, .97, 1)
    for p, c in ((.22, (.20, .38, .06, 1)), (.36, (.17, .27, .09, 1)), (.46, (.27, .28, .30, 1)), (.66, (.36, .38, .42, 1)), (.72, (.88, .91, .95, 1))): e.new(p).color = c
    L.new(mr.outputs[0], r.inputs[0]); L.new(r.outputs[0], b.inputs["Base Color"]); return m

def materiales():
    B = dict(piel=mat_piel(), mono=mat("mono", (.80, .185, .02), .85, bulto=.35, esc_b=26), mono2=mat("mono2", (.50, .095, .012), .9), marino=mat("marino", (.018, .035, .10), .7, bulto=.2, esc_b=60),
        cinta=mat("cinta", (.85, .62, .04), .6), bota=mat("bota", (.12, .055, .03), .6), suela=mat("suela", (.03, .03, .03), .8), pelo=mat("pelo", (.10, .042, .020), .42, bulto=.4, esc_b=70), pelo2=mat("pelo2", (.17, .075, .032), .42),
        blanco=mat("blanco", (.86, .86, .84), .18, coat=.6), iris=mat("iris", (.22, .10, .02), .2, coat=.8), iris2=mat("iris2", (.55, .27, .05), .3), negro=mat("negro", (.008, .008, .01), .3), brillo=mat("brillo", (1, 1, 1), .3, emi=1.5),
        boca=mat("boca", (.10, .012, .015), .6), lengua=mat("lengua", (.70, .14, .14), .5), diente=mat("diente", (.9, .9, .86), .3), rojo=mat("rojo", (.70, .02, .015), .35), herida=mat("herida", (.60, .045, .03), .6),
        metal=mat("metal", (.62, .64, .67), .28, metal=1), cristal=mat("cristal", (.02, .10, .16), .08, coat=1), goma=mat("goma", (.02, .02, .022), .7), avion=mat("avion", (.82, .82, .80), .28, coat=.5), franja=mat("franja", (.02, .30, .36), .28, coat=.5),
        interior=mat("interior", (.035, .04, .05), .9), marco=mat("marco", (.80, .46, .02), .5), verde_luz=mat("verde_luz", (.05, .9, .15), .3, emi=3), lona_r=mat("lona_r", (.72, .04, .025), .75, bulto=.3, esc_b=7), lona_b=mat("lona_b", (.84, .82, .76), .75, bulto=.3, esc_b=7),
        lona_a=mat("lona_a", (.85, .50, .03), .75, bulto=.3, esc_b=7), monte=mat_monte(), agua=mat("agua", (.03, .30, .32), .15, bruma=True), pino=mat("pino", (.05, .22, .075), .9, bruma=True, textura="ruido", esc=5, mezcla=.4), tronco=mat("tronco", (.16, .08, .04), .95),
        nube=mat("nube", (.95, .96, .98), 1, emi=.22, bruma=True), hierba=mat("hierba", (.17, .36, .045), .95, textura="ruido", esc=2.5, mezcla=.3), hierba2=mat("hierba2", (.22, .46, .06), .8), piedra=mat("piedra", (.33, .33, .34), .95, bulto=.6, esc_b=5),
        fibra=mat("fibra", (.86, .76, .52), .8), flor=mat("flor", (.92, .90, .86), .7), corazon=mat("corazon", (.92, .03, .20), .22, emi=.12, coat=1), heno=mat("heno", (.62, .42, .12), .95, textura="ruido", esc=14, mezcla=.4, bulto=.9, esc_b=45))
    return B

# ---------- personaje (mira a -Y, Z arriba, origen en la cadera) ----------
class Miembro:
    """Tubo articulado que se recalcula en cada fotograma, con arrugas y bandas de material."""
    def __init__(s, nombre, radios, mats, bandas, padre, n=18, m=44):
        s.r, s.n, s.m = radios, n, m; fs, idx = [], []
        for i in range(m - 1):
            u = i / (m - 1); k = next((j for a, b, j in bandas if a <= u < b), 0)
            for j in range(n): fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j)); idx.append(k)
        fs += [tuple(reversed(range(n))), tuple(range((m - 1) * n, m * n))]; idx += [0, 0]
        s.o = poner(malla(nombre, [(0, 0, 0)] * (n * m), fs, mats, idx, True), padre=padre); s.sem = R.random() * 9
    def pose(s, a, b, c):
        a, b, c = Ve(a), Ve(b), Ve(c); q1, q2 = a.lerp(b, .82), b.lerp(c, .18); P = []
        for i in range(s.m):
            u = i / (s.m - 1)
            if u < .42: p = a.lerp(q1, u / .42)
            elif u < .58: x = (u - .42) / .16; p = q1.lerp(b, x).lerp(b.lerp(q2, x), x)
            else: p = q2.lerp(c, (u - .58) / .42)
            P.append(p)
        vs = []; ref = None; plie = 1 - max(-1, min(1, (b - a).normalized().dot((c - b).normalized())))
        for i, p in enumerate(P):
            d = (P[min(i + 1, s.m - 1)] - P[max(i - 1, 0)]).normalized()
            if ref is None: ref = d.orthogonal().normalized() if abs(d.y) > .9 else (Ve((0, 1, 0)) - d * d.y).normalized()
            v = (ref - d * ref.dot(d)).normalized(); ref = v; w = d.cross(v); u = i / (s.m - 1); rr = float(np.interp(u, *zip(*s.r)))
            for j in range(s.n):
                g = 2 * math.pi * j / s.n
                ar = 1 + .045 * math.sin(u * 60 + s.sem + 1.6 * math.sin(g)) * (.5 + math.exp(-((u - .5) / .12) ** 2) * (.6 + plie) + math.exp(-((u - .88) / .08) ** 2))
                vs.append(p + (v * math.cos(g) + w * math.sin(g)) * rr * ar)
        s.o.data.vertices.foreach_set("co", [x for q in vs for x in q]); s.o.data.update()

def ik(a, c, l1, l2, polo):
    a, c, polo = Ve(a), Ve(c), Ve(polo); d = c - a; L = min(d.length, (l1 + l2) * .999); d.normalize(); c = a + d * L
    x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x)); n = polo - a; n = (n - d * n.dot(d)); n = n.normalized() if n.length > 1e-5 else d.orthogonal().normalized()
    return a + d * x + n * h, c

def vacio(n, padre=None): o = bpy.data.objects.new(n, None); E.C.objects.link(o); o.parent = padre; o.rotation_mode = "QUATERNION"; return o

def cabeza(B, padre):
    c = vacio("cabeza", padre); r = .30
    p = Pieza("craneo"); p.bola((0, 0, 0), r, B["piel"], 28, (1.03, .95, .96)); p.bola((0, -.292, -.052), .027, B["piel"], 10, (1.1, .9, .85))
    for s in (-1, 1): p.bola((s * .302, .01, -.03), .062, B["piel"], 10, (.45, .8, 1.1))
    poner(p.mesh(True), padre=c)
    # pelo: casquete y mechones
    h = Pieza("pelo"); q = random.Random(11); vs, fs = [], []; n, m = 14, 40
    for i in range(n + 1):
        for j in range(m):
            a = 1.75 * i / n; b = 2 * math.pi * j / m; frente = max(0, -math.sin(b)); a *= 1 - .48 * frente ** 1.2
            vs.append(Ve((math.sin(a) * math.cos(b) * 1.03, math.sin(a) * math.sin(b) * .96, math.cos(a) * .97)) * (r + .022))
    for i in range(n): fs += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
    h.add(vs, fs, B["pelo"])
    for k in range(620):
        a = q.random() ** .7 * 1.75; b = q.random() * 2 * math.pi; frente = max(0, -math.sin(b)); a *= 1 - .47 * frente ** 1.2
        d = Ve((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))); base = Ve((d.x * 1.03, d.y * .96, d.z * .97)) * (r + .012)
        # nace en la coronilla y cae hacia fuera; arriba, de punta
        tan = (d * d.z * -1 + Ve((0, 0, 1))) * -1; tan = tan.normalized() if tan.length > .05 else Ve((q.gauss(0, 1), q.gauss(0, 1), 0)).normalized()
        tan = (tan + Ve((.55, -.25, 0)) * (1 if d.z > .5 else .1) + Ve((q.gauss(0, .3), q.gauss(0, .3), q.gauss(0, .2)))).normalized(); l = .10 + q.random() * .085; al = .55 if d.z > .75 else .20
        pts = [base, base + tan * l * .4 + d * l * (al * .8 + .1), base + tan * l * .8 + d * l * al, base + tan * l * 1.25 + d * l * (al * .7 - .05)]
        if any(p.y < -.05 and abs(p.x) < .25 and p.z < .105 or p.y < -.24 and .10 < p.z < .30 for p in pts): continue      # deja libres los ojos
        g = .0125 + q.random() * .009; h.tubo(curva(pts, 3), [g * x for x in (.7, .95, 1.05, 1.05, 1, .9, .75, .55, .32, .05)], B["pelo" if q.random() < .7 else "pelo2"], 7)
    poner(h.mesh(True), padre=c)
    # gafas de aviador en la frente
    g = Pieza("gafas"); ar = [Ve((.352 * math.cos(x), .335 * math.sin(x), .155 - .035 * math.sin(x))) for x in np.linspace(0, 2 * math.pi, 41)]
    for z in (-.02, -.007, .007, .02): g.tubo([a + Ve((0, 0, z)) for a in ar], .0125, B["goma"], 6)
    for s in (-1, 1):
        ce = Ve((s * .098, -.345, .195)); ej = Ve((s * .25, -1, .32)).normalized(); u = ej.orthogonal().normalized(); w = ej.cross(u)
        aro = [ce + (u * math.cos(x) * 1 + w * math.sin(x)) * .076 for x in np.linspace(0, 2 * math.pi, 25)]; g.tubo(aro, .017, B["metal"], 8); g.tubo([ce - ej * .035, ce + ej * .004], .074, B["goma"], 20); g.bola(ce - ej * .006, .072, B["cristal"], 12, (1, .35, 1))
    g.tubo([(-.03, -.365, .205), (.03, -.365, .205)], .012, B["metal"], 8); poner(g.mesh(True), padre=c)
    ojos = []
    for s in (-1, 1):
        o = vacio("ojo", c); o.location = (s * .112, -.212, .010)
        p = Pieza("globo"); rr = .083; p.bola((0, 0, 0), rr, B["blanco"], 20)
        for rad, y, m, ap in ((.049, .068, "iris", .42), (.038, .0755, "iris2", .37), (.025, .082, "negro", .36)): p.bola((0, -y, 0), rad, B[m], 16, (1, ap, 1))
        p.bola((.014, -.0885, .015), .0095, B["brillo"], 8, (1, .4, 1)); p.bola((-.011, -.0895, -.012), .0045, B["brillo"], 6, (1, .4, 1))
        gl = poner(p.mesh(True), padre=o); gl.rotation_mode = "XYZ"
        vs, fs = [], []; n, m = 12, 32
        for i in range(n + 1):
            for j in range(m): a = math.pi / 2 * i / n; b = 2 * math.pi * j / m; vs.append(Ve((math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a))) * (rr + .0125))
        for i in range(n): fs += [(i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m) for j in range(m)]
        t = Pieza("parpado"); t.add(vs, fs, B["piel"]); t.tubo([Ve((math.cos(x), math.sin(x), 0)) * (rr + .013) for x in np.linspace(math.pi, 2 * math.pi, 20)], .0042, B["negro"], 6); pa = poner(t.mesh(True), padre=o); pa.rotation_mode = "XYZ"
        z = Pieza("ceja"); z.tubo(curva([(-.062, 0, -.004), (-.02, -.014, .013), (.025, -.014, .013), (.066, .006, -.008)], 4), [.006, .011, .013, .014, .0145, .015, .015, .0145, .014, .013, .011, .008, .004], B["pelo"], 8)
        ce = poner(z.mesh(True), padre=c); ojos.append((s, gl, pa, ce))
    b = Pieza("boca"); b.bola((0, 0, 0), .06, B["boca"], 16, (1, .3, 1)); b.bola((0, -.008, -.026), .034, B["lengua"], 10, (1, .4, .6)); b.bola((0, -.007, .036), .036, B["diente"], 10, (1, .4, .36)); bo = poner(b.mesh(True), padre=c)
    k = Pieza("sonrisa"); k.tubo(curva([(-.072, .010, .020), (-.03, -.004, -.012), (.03, -.004, -.012), (.078, .014, .034)], 5), .0075, B["boca"], 8); k.bola((-.074, .012, .022), .011, B["herida"], 6, (1, .5, 1)); k.bola((.080, .015, .036), .011, B["herida"], 6, (1, .5, 1)); so = poner(k.mesh(True), padre=c)
    x = Pieza("heridas")
    def raya(cx, cz, l, an, rad=.0052):
        P = []
        for u in (-.5, 0, .5):
            X, Z = cx + l * u * math.cos(an), cz + l * u * math.sin(an); f = 1 - (X / (r * 1.03)) ** 2 - (Z / (r * .96)) ** 2; P.append((X, -.95 * r * math.sqrt(max(.02, f)) - .0015, Z))
        x.tubo(P, [rad * .4, rad, rad * .4], B["herida"], 6)
    for i in range(3): raya(.208, -.085 - i * .021, .06, .25)
    raya(-.19, -.12, .055, .8); raya(-.19, -.12, .055, -.8); raya(-.075, -.205, .05, .3); raya(.05, .118, .045, -.5); raya(.10, -.215, .035, 1.0)
    he = poner(x.mesh(True), padre=c)
    ti = Pieza("tirita"); f = -.95 * r * math.sqrt(1 - (.12 / .309) ** 2 - (.118 / .288) ** 2) - .003
    poner(ti.mesh(), padre=c) if False else None
    return dict(c=c, ojos=ojos, boca=bo, sonrisa=so, heridas=he)

def torso(B, padre):
    t = vacio("torso", padre); n = 36
    an = [(-.10, .150, .125), (-.03, .172, .140), (.05, .172, .142), (.10, .166, .137), (.16, .172, .142), (.26, .186, .148), (.36, .194, .150), (.45, .185, .142), (.52, .150, .120), (.565, .105, .098), (.62, .088, .088)]
    vs, fs, idx = [], [], []; M = 40; zz = np.linspace(-.10, .62, M); A = np.array(an)
    rx, ry = np.interp(zz, A[:, 0], A[:, 1]), np.interp(zz, A[:, 0], A[:, 2])
    for i, z in enumerate(zz):
        for j in range(n):
            g = 2 * math.pi * j / n; w = 1 + .022 * math.sin(z * 70 + 2 * math.sin(g * 2)) * (1.4 if z < .2 else .5); vs.append((rx[i] * w * math.cos(g), ry[i] * w * math.sin(g), z))
    for i in range(M - 1): fs += [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for j in range(n)]
    poner(malla("tronco_p", vs, fs + [tuple(reversed(range(n))), tuple(range((M - 1) * n, M * n))], [B["mono"]], suave=True), padre=t)
    def sup(x, z, d=.0): a = np.interp(z, A[:, 0], A[:, 1]); b = np.interp(z, A[:, 0], A[:, 2]); return Ve((x, -b * math.sqrt(max(.03, 1 - min(.98, abs(x) / a) ** 2)) - d, z))
    h = Pieza("arnes")
    def cinta(pts, an=.022):
        pts = curva(pts, 5)
        for k, (w, e, m) in enumerate(((an, .012, "marino"), (an * .30, .017, "cinta"))):
            vs, fs = [], []
            for i, p in enumerate(pts):
                d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nn = Ve((p.x * .8, p.y, 0)); nn = (nn - d * nn.dot(d)).normalized(); s = d.cross(nn)
                vs += [p + s * w - nn * .01, p + s * w + nn * e, p - s * w + nn * e, p - s * w - nn * .01]
            for i in range(len(pts) - 1): fs += [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for j in range(4)]
            h.add(vs, fs + [(0, 1, 2, 3), (len(vs) - 1, len(vs) - 2, len(vs) - 3, len(vs) - 4)], B[m])
    for s in (-1, 1): cinta([Ve((s * .115, .10, .555)), Ve((s * .118, .0, .585)), sup(s * .112, .50), sup(s * .098, .40), sup(s * .085, .28), sup(s * .10, .14), sup(s * .125, .0)])
    cinta([sup(-.17, .33), sup(-.09, .335), sup(0, .335), sup(.09, .335), sup(.17, .33)], .02)
    for z in (.02,): cinta([Ve((.176 * math.cos(g), .146 * math.sin(g), z)) for g in np.linspace(0, 2 * math.pi, 14)], .024)
    for x, z in ((0, .335), (0, .02)):
        q = sup(x, z, .022); q2 = [q + Ve(v) for v in ((-.032, 0, -.03), (.032, 0, -.03), (.032, 0, .03), (-.032, 0, .03), (-.032, 0, -.03))]; h.tubo(q2, .0065, B["metal"], 6); h.tubo([q + Ve((0, 0, -.03)), q + Ve((0, 0, .03))], .005, B["metal"], 6)
    q = sup(-.13, .245, .02); h.tubo([q + Ve((0, 0, .03)), q + Ve((-.035, -.02, .015)), q + Ve((-.035, -.02, -.035)), q + Ve((0, 0, -.045))], .011, B["rojo"], 8)
    poner(h.mesh(True), padre=t)
    m = Pieza("mochila"); m.caja((0, .235, .29), (.31, .20, .50), B["marino"]); o = biselar(poner(m.mesh(True), padre=t), .055, 5)
    m = Pieza("mochila2"); m.caja((0, .345, .30), (.21, .03, .34), B["cinta"]); m.caja((0, .352, .30), (.17, .035, .30), B["marino"]); biselar(poner(m.mesh(True), padre=t), .02, 3)
    k = Pieza("cuello"); k.tubo([(.098 * math.cos(g), .096 * math.sin(g) - .004, .588) for g in np.linspace(0, 2 * math.pi, 25)], .026, B["mono2"], 10); k.tubo([sup(0, .56, .004), sup(0, .45, .003), sup(0, .36, .003)], .006, B["metal"], 6); poner(k.mesh(True), padre=t)
    return t

def bota(B, s):
    p = Pieza("bota"); p.bola((0, -.075, -.005), .078, B["bota"], 14, (.92, 1.25, .78)); p.bola((0, .02, 0), .072, B["bota"], 14, (.95, 1.05, .95)); p.tubo([(0, .012, 0), (0, .012, .10)], [.072, .078], B["bota"], 18)
    p.tubo([(0, .012, .085), (0, .012, .112)], .085, B["suela"], 18); p.caja((0, -.03, -.063), (.135, .275, .032), B["suela"])
    for i in range(3): p.tubo([(-.035, -.075 + i * .035, .052 + i * .012), (.035, -.075 + i * .035, .052 + i * .012)], .0065, B["cinta"], 6)
    return p.mesh(True)

class Persona:
    def __init__(s, B):
        s.raiz = vacio("raiz"); s.t = torso(B, s.raiz); s.cab = cabeza(B, s.raiz)
        ma = [B["mono"], B["marino"], B["cinta"], B["mono2"]]
        s.br = {k: Miembro("brazo", [(0, .088), (.2, .080), (.5, .070), (.85, .062), (.93, .056), (1, .050)], ma, [(.90, 1.1, 3)], s.raiz) for k in (-1, 1)}
        s.pi = {k: Miembro("pierna", [(0, .112), (.25, .100), (.5, .086), (.85, .080), (1, .074)], ma, [(.20, .235, 1), (.235, .255, 2), (.255, .29, 1), (.93, 1.1, 3)], s.raiz) for k in (-1, 1)}
        s.ma, s.bo = {}, {}
        for k in (-1, 1):
            o = mano_abierta(k, B, "mano"); o.name = "mano"
            for ve in o.data.vertices:                       # sin antebrazo: lo pone la manga
                if ve.co.y < -.06: ve.co = (ve.co.x * .6, -.06, ve.co.z * .6)
            o.parent = s.raiz; o.rotation_mode = "QUATERNION"; o.scale = (1.02,) * 3; s.ma[k] = o
            b = poner(bota(B, k), padre=s.raiz); b.rotation_mode = "QUATERNION"; s.bo[k] = b
    def objetos(s): return [s.raiz] + list(s.raiz.children_recursive)
    def pose(s, P):
        """P en el espacio de la raíz: manos/pies (posición), polos, ejes de mano y cabeza."""
        for k in (-1, 1):
            hom = Ve((k * .172, .0, .475)); cod, mu = ik(hom, P["mano"][k], .30, .30, P["codo"][k]); s.br[k].pose(hom - Ve((k * .04, 0, -.01)), cod, mu)
            d = P.get("dedos", {}).get(k); d = Ve(d).normalized() if d else (mu - cod).normalized(); pal = Ve(P.get("palma", {}).get(k, (0, -1, 0)))
            z = -pal; z = (z - d * z.dot(d)); z = z.normalized() if z.length > .05 else d.orthogonal().normalized(); x = d.cross(z); M = Ma((x, d, z)).transposed()
            s.ma[k].location = mu + d * .045; s.ma[k].rotation_quaternion = M.to_quaternion()
            cad = Ve((k * .088, 0, -.05)); rod, to = ik(cad, P["pie"][k], .33, .33, P["rod"][k]); s.pi[k].pose(cad + Ve((0, 0, .05)), rod, to)
            z = (rod - to).normalized(); f = Ve(P.get("punta", {}).get(k, (k * .15, -1, 0))); f = (f - z * f.dot(z)).normalized(); s.bo[k].location = to - z * .045; s.bo[k].rotation_quaternion = Ma((-f.cross(z) * -1 if False else z.cross(f) * -1, -f, z)).transposed().to_quaternion()
        c = s.cab; c["c"].location = P.get("cab_pos", (0, -.02, .875)); c["c"].rotation_quaternion = P["cab"].to_quaternion() if isinstance(P["cab"], Ma) else P["cab"]
        for (lado, gl, pa, ce) in c["ojos"]:
            cie = P["cierre"][lado]; gl.rotation_euler = (P["mira"][1], 0, P["mira"][0]); pa.rotation_euler = (math.radians(lerp(-52, 58, cie)), 0, 0)
            sub, inc = P["ceja"][lado]; ce.location = (lado * .112, -.262 + max(0, sub) * .35, .128 + sub); ce.rotation_euler = (0, lado * inc, 0); ce.scale = (lado, 1, 1)
        a, h = P["boca"]; c["boca"].location = (0, -.262, -.142); c["boca"].scale = (max(.001, a), 1, max(.001, h)); c["boca"].rotation_euler = (.38, 0, 0)
        so = P.get("sonrisa", 0); c["sonrisa"].location = (0, -.272, -.135); c["sonrisa"].scale = (max(.001, so),) * 3; c["sonrisa"].rotation_euler = (.38, 0, 0)

# ---------- escenarios ----------
def pino(B, sem, bajo=False):
    r = random.Random(sem); p = Pieza("pino"); p.tubo([(0, 0, 0), (0, 0, 1.6)], [.16, .12], B["tronco"], 8); capas, n = (5, 14) if bajo else (9, 30)
    for i in range(capas):
        u = i / (capas - 1); z = .7 + u * 4.6; rad = 1.35 * (1 - u) ** .85 + .12; al = 5.6 / capas * 1.5; vs, fs = [(0, 0, z + al)], []
        for j in range(n):
            g = 2 * math.pi * (j + r.random() * .4) / n; q = rad * (1.12 if j % 2 else .74) * (.88 + r.random() * .24); vs.append((q * math.cos(g), q * math.sin(g), z - (.28 if j % 2 else 0) * rad * .8 - r.random() * .1))
        for j in range(n): fs.append((0, 1 + j, 1 + (j + 1) % n))
        p.add(vs, fs, B["pino"])
    return p.mesh()

def nube(B, sem, res=.55):
    r = random.Random(sem); p = Pieza("nube")
    for i in range(9): x = r.uniform(-4, 4); p.bola((x, r.uniform(-1.6, 1.6), r.uniform(0, 1.3) * (1 - abs(x) / 5)), r.uniform(1.1, 2.1) * (1 - abs(x) / 9), B["nube"], 10, (1.15, 1, .8))
    o = alisar(poner(p.mesh(True)), res * .4, 8); d = o.modifiers.new("d", "DISPLACE"); t = bpy.data.textures.new("n", "CLOUDS"); t.noise_scale = 1.1; d.texture = t; d.strength = .55
    return o

def altura(x, y):
    d = math.hypot(x, y); h = 6 * noise.noise(Ve((x * .012, y * .012, 3))) + 2 * noise.noise(Ve((x * .04, y * .04, 1))); k = max(0, min(1, (d - 130) / 190)); k = k * k * (3 - 2 * k)
    return -74 + h + k * (20 + 150 * max(0, noise.ridged_multi_fractal(Ve((x * .0075, y * .0075, 7)), 1, 2.1, 5, 1, 2) * .42))

def valle(B):
    n = 190; L = 460; xs = np.linspace(-L, L, n); vs = [(x, y, altura(x, y)) for y in xs for x in xs]; lago = lambda x, y: ((x - 22) / 34) ** 2 + ((y - 62) / 46) ** 2 + .35 * noise.noise(Ve((x * .05, y * .05, 0)))
    vs = [(x, y, z - 9 * max(0, min(1, (1.25 - lago(x, y)) * 2)) if lago(x, y) < 1.25 else z) for x, y, z in vs]
    fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]; o = [poner(malla("valle", vs, fs, [B["monte"]], suave=True))]
    a = Pieza("lago"); a.caja((22, 62, -79.3), (130, 150, .1), B["agua"]); o.append(poner(a.mesh())); ps = [pino(B, i, True) for i in range(4)]; r = random.Random(2)
    for _ in range(1700):
        g = r.uniform(0, 2 * math.pi); d = 200 * math.sqrt(r.random()); x, y = d * math.cos(g), d * math.sin(g)
        if lago(x, y) < 1.3 or noise.noise(Ve((x * .02, y * .02, 9))) < -.08: continue
        e = r.uniform(.8, 1.7); o.append(poner(r.choice(ps), (x, y, altura(x, y) - .2), (0, 0, r.random() * 6), (e, e, e * r.uniform(.9, 1.4))))
    return o

def avion(B):
    p = Pieza("fuselaje"); n = 48; ys = [(-4.5, .85), (-3, 1.12), (0, 1.2), (4, 1.2), (6, 1.0), (9, .62), (12, .28), (12.6, .08)]; Y = np.linspace(-4.5, 12.6, 50); vs = []
    for y in Y:
        q = float(np.interp(y, *zip(*ys)))
        for j in range(n): g = 2 * math.pi * j / n; vs.append((q * math.cos(g), y, 1.22 + (1.2 - q) * .45 + q * math.sin(g) * 1.06))
    for m, es in (("avion", lambda g: not (.62 < abs(g) / math.pi * 2 % 2 < 0)),): pass
    for i in range(len(Y) - 1):
        for j in range(n):
            s = math.sin(2 * math.pi * (j + .5) / n); m = "franja" if -.36 < s < -.10 or s < -.62 else "avion"; p.add([vs[i * n + j], vs[i * n + (j + 1) % n], vs[(i + 1) * n + (j + 1) % n], vs[(i + 1) * n + j]], [(3, 2, 1, 0)], B[m])
    me = p.mesh(True); o = [poner(me)]
    q = Pieza("puerta")                                              # hueco, marco, interior y ventanillas sobre el costado +X
    def lado(z, d=0): s = max(-.97, min(.97, (z - 1.22) / 1.272)); return 1.2 * math.sqrt(1 - s * s) + d
    zs = np.linspace(.30, 2.10, 12)
    for a, b in zip(zs, zs[1:]): q.add([(lado(a, .012), -.75, a), (lado(a, .012), .75, a), (lado(b, .012), .75, b), (lado(b, .012), -.75, b)], [(0, 1, 2, 3)], B["interior"])
    for y in (-.78, .78): q.tubo([(lado(z, .03), y, z) for z in zs], .05, B["marco"], 8)
    for z in (.30, 2.10): q.tubo([(lado(z, .03), -.78, z), (lado(z, .03), .78, z)], .05, B["marco"], 8)
    q.bola((lado(1.75, .06), .58, 1.75), .06, B["verde_luz"], 10)
    for y in (2.0, 2.95, 3.9, 4.85):
        for rr, m, d in ((.30, "metal", .0), (.25, "cristal", .02)): q.bola((lado(1.62, d - .03), y, 1.62), rr, B[m], 14, (.28, .9, 1.15))
    o.append(poner(q.mesh(True))); r = Pieza("remaches")
    for y in np.arange(1.3, 9, .16):
        f = float(np.interp(y, *zip(*ys))) / 1.2
        for z in (1.02, 2.02): r.bola((lado(z) * f + .004, y, z), .013, B["metal"], 4)
    o.append(poner(r.mesh(True)))
    a = Pieza("ala"); a.caja((3.4, 1.1, 2.75), (11, 2.1, .22), B["avion"]); a.caja((7.8, 1.1, 2.75), (1.2, 2.14, .24), B["franja"]); a.caja((3.4, 2.0, 2.72), (11, .35, .15), B["franja"]); a.tubo([(1.05, 1.6, .5), (4.6, 1.3, 2.68)], .065, B["avion"], 10); a.tubo([(1.05, 2.2, .5), (4.6, 1.9, 2.68)], .05, B["avion"], 10); o.append(biselar(poner(a.mesh()), .05, 2))
    c = Pieza("cola"); c.perfil([(9.4, 1.75), (12.7, 1.6), (13.6, 4.4), (12.2, 4.4)], -.09, .09, B["franja"]); c.caja((0, 12.0, 1.75), (5.6, 1.25, .14), B["avion"]); o.append(biselar(poner(c.mesh()), .04, 2))
    s = Pieza("plataforma"); N = 9; X0, X1 = 1.05, 2.35; Y0, Y1 = -.72, .72                       # peldaño con rayas de peligro
    s.caja(((X0 + X1) / 2, 0, .20), (X1 - X0, Y1 - Y0, .12), B["marco"])
    for i in range(-N, N * 2):
        k = .17; pol = [(X0 + i * k, Y0), (X0 + i * k + k / 2, Y0), (X0 + i * k + k / 2 + .8, Y1), (X0 + i * k + .8, Y1)]
        for eje, lim, sg in ((0, X0 + .03, 1), (0, X1 - .03, -1)):
            nu = []
            for u, v in zip(pol, pol[1:] + pol[:1]):
                du, dv = sg * (u[eje] - lim), sg * (v[eje] - lim)
                if du >= 0: nu.append(u)
                if du * dv < 0: w = du / (du - dv); nu.append(tuple(u[z] + (v[z] - u[z]) * w for z in (0, 1)))
            pol = nu
            if not pol: break
        if len(pol) > 2: s.add([(x, y, .264) for x, y in pol], [tuple(range(len(pol)))], B["negro"])
    for y in (Y0, Y1): s.tubo([(X0, y, -.35), (X1 - .05, y, .13)], .035, B["metal"], 8)
    o.append(biselar(poner(s.mesh()), .012, 1)); return o

class Campana:
    """Paracaídas redondo en dos mitades: se hincha, se raja por el centro y cada mitad sale volando con sus cuerdas."""
    G, H, NL = 48, 22, 7
    def __init__(s, B):
        s.o, s.l = {}, {}; r = random.Random(3); s.z = [0] + [r.uniform(.05, .17) * (1 if i % 2 else -1) for i in range(1, s.H + 1)]
        for k in (-1, 1):
            G, H = s.G, s.H; fs = [(j * (G + 1) + i, j * (G + 1) + i + 1, (j + 1) * (G + 1) + i + 1, (j + 1) * (G + 1) + i) for j in range(H) for i in range(G)]
            o = poner(malla("campana", [(0, 0, 0)] * ((G + 1) * (H + 1)), fs, [B["lona_r"], B["lona_b"], B["lona_a"]], [(i // 8 + (0 if k > 0 else 1)) % 3 for j in range(H) for i in range(G)], True)); s.o[k] = o
            m = 9; s.l[k] = [poner(malla("cuerda", [(0, 0, 0)] * (m * 5), [(i * 5 + j, i * 5 + (j + 1) % 5, (i + 1) * 5 + (j + 1) % 5, (i + 1) * 5 + j) for i in range(m - 1) for j in range(5)], [B["fibra"]], suave=True)) for _ in range(s.NL)]
    def objetos(s): return list(s.o.values()) + s.l[-1] + s.l[1]
    def pose(s, t, hombro):
        ab = suav(1.80, 2.06, t) * (1 + .16 * math.sin(max(0, t - 2.0) * 21) * math.exp(-max(0, t - 2.0) * 7)); d = max(0, t - 2.52); raja = suav(2.36, 2.52, t); R0 = 1.42
        for k in (-1, 1):
            vs = []; giro = Ma.Rotation(k * (.05 * raja + 2.3 * d), 3, "Y") @ Ma.Rotation(1.2 * d, 3, "Z"); piv = Ve((0, 0, 2.55)); mov = Ve((k * (.05 * raja + 2.0 * d), .6 * d, 2.2 * d + 9 * d * d)); arr = min(1, d * 3.5)
            def punto(u, v):
                j = v * s.H; i0 = min(s.H - 1, int(j)); zz = lerp(s.z[i0], s.z[i0 + 1], j - i0); f0, f1, pico = -math.pi / 2, math.pi / 2, zz * (1 - u) ** 9 - zz * .8 * u ** 9
                f = lerp(f0, f1, u) if k > 0 else lerp(f0, f1 - 2 * math.pi, u); f += pico; a_ = v * 1.42; go = abs(math.sin(u * math.pi * 3))
                r = R0 * ab * math.sin(a_) * (.90 + .13 * go) + .02; z = 2.10 + 1.05 * math.cos(a_) * (1.5 - .5 * ab) - .10 * (1 - go) * v - (1 - ab) * .6 * v
                p = Ve((r * math.cos(f), r * math.sin(f), z)); n = noise.noise_vector(Ve((u * 5 + t * 5, v * 4 - t * 7, k * 3)))
                p = p + n * (.03 + .42 * arr * (.3 + v)) + n * .12 * (1 - min(1, ab)); return hombro + piv + giro @ (p - piv) + mov
            for j in range(s.H + 1):
                for i in range(s.G + 1): vs += tuple(punto(i / s.G, j / s.H))
            s.o[k].data.vertices.foreach_set("co", vs); s.o[k].data.update()
            for i, c in enumerate(s.l[k]):
                e = punto((i + .5) / s.NL, 1.0); b0 = hombro + Ve((k * .13, .10, .56)); lib = min(1, d * 6); b = b0.lerp(e + Ve((k * .3 * math.sin(i * 2 + t * 9), .2, -1.1 + .3 * math.sin(i * 1.7 + t * 11))), lib); med = b.lerp(e, .5) + Ve((math.sin(t * 17 + i) * .16, 0, 0)) * lib; pts = [b * (1 - q) ** 2 + med * 2 * q * (1 - q) + e * q * q for q in np.linspace(0, 1, 9)]; w = []
                for x in pts:
                    for g in range(5): w += (x.x + .011 * math.cos(g * 1.2566), x.y + .011 * math.sin(g * 1.2566), x.z)
                c.data.vertices.foreach_set("co", w); c.data.update()

def prado(B):
    n = 80; vs = []; o = []
    alt = lambda x, y: .05 * noise.noise(Ve((x * .8, y * .8, 0))) + max(0, y - 6) * .06 + (.5 * noise.noise(Ve((x * .15, y * .15, 4))) if y > 3 else 0)
    for j in range(n):
        for i in range(n): x = lerp(-14, 14, i / (n - 1)); y = lerp(-4, 34, j / (n - 1)); vs.append((x, y, alt(x, y)))
    o.append(poner(malla("prado", vs, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)], [B["hierba"]], suave=True))); r = random.Random(8)
    ma = []
    for k in range(5):
        p = Pieza("mata")
        for _ in range(38):
            x, y = r.gauss(0, .11), r.gauss(0, .11); h = r.uniform(.05, .13); g = r.random() * 6.28; w = .007; dx, dy = math.cos(g), math.sin(g); lx, ly = r.gauss(0, .035), r.gauss(0, .035)
            p.add([(x - dx * w, y - dy * w, -.02), (x + dx * w, y + dy * w, -.02), (x + lx * .4 + dx * w * .7, y + ly * .4 + dy * w * .7, h * .6), (x + lx * .4 - dx * w * .7, y + ly * .4 - dy * w * .7, h * .6), (x + lx, y + ly, h)], [(0, 1, 2, 3), (3, 2, 4)], B["hierba2" if r.random() < .6 else "hierba"])
        if k == 4:
            for _ in range(3):
                x, y = r.gauss(0, .1), r.gauss(0, .1); p.tubo([(x, y, 0), (x, y, .13)], .003, B["hierba2"], 5); p.bola((x, y, .135), .012, B["cinta"], 6)
                for q in range(6): p.bola((x + .02 * math.cos(q * 1.047), y + .02 * math.sin(q * 1.047), .134), .013, B["flor"], 5, (1, 1, .4))
        ma.append(p.mesh())
    for _ in range(3600):
        y = -3.6 + 11 * r.random() ** 1.5; x = r.uniform(-1, 1) * (1.6 + (y + 3.6) * .55)
        if -1.35 < x < 2.3 and -.30 < y < .42: continue
        e = r.uniform(.7, 1.25); o.append(poner(ma[4] if r.random() < .07 else r.choice(ma[:4]), (x, y, alt(x, y)), (0, 0, r.random() * 6), (e,) * 3))
    ps = [pino(B, 20 + i) for i in range(4)]
    for x, y, e in ((-3.9, 8.6, 1.15), (-1.9, 10.2, 1.45), (.4, 10.8, 1.25), (2.3, 9.3, 1.1), (4.4, 10.4, 1.5), (-5.6, 11.5, 1.6), (-.7, 13.5, 1.8), (1.8, 14, 1.9), (3.4, 14.6, 1.8), (-3.3, 14.5, 1.9), (6.2, 13, 1.7)): o.append(poner(ps[int(abs(x * 7)) % 4], (x, y, alt(x, y) - .1), (0, 0, x), (e,) * 3))
    pi = Pieza("rocas")
    for _ in range(34): x = r.uniform(-5.5, 5.5); y = 6.6 + r.random() * 1.2; pi.bola((x, y, alt(x, y) + .05), r.uniform(.12, .38), B["piedra"], 5, (1.2, 1, .75))
    o.append(poner(pi.mesh(True)))
    # paracaídas desgarrado, colgado de los pinos y caído sobre la hierba
    G = 30; H = 26; vs, fs, idx = [], [], []
    for j in range(H + 1):
        v = j / H
        for i in range(G + 1):
            u = i / G; x = lerp(-2.7, 2.6, u) * (1 - .15 * v) + .10 * math.sin(v * 9); fest = abs(math.sin(u * math.pi * 5)); z = lerp(3.55, .10, v ** .8) - .35 * (1 - fest) * (1 - v) - 1.15 * math.sin(u * math.pi) ** 2 * (1 - v) + .55 * abs(u - .75) * (1 - v)
            y = 7.3 - 2.0 * v ** 1.6 + .22 * math.sin(u * math.pi * 10) * (.4 + v) + .10 * noise.noise(Ve((u * 9, v * 9, 2))); vs.append((x, y, max(z, alt(x, y) + .05)))
    for j in range(H):
        for i in range(G):
            if (i in (17, 18) and 6 < j < 19 - (i - 17) * 4) or ((i - 7) ** 2 + (j - 11) ** 2 < 5): continue
            fs.append((j * (G + 1) + i, j * (G + 1) + i + 1, (j + 1) * (G + 1) + i + 1, (j + 1) * (G + 1) + i)); idx.append(i // 3 % 3)
    w = poner(malla("lona", vs, fs, [B["lona_r"], B["lona_b"], B["lona_a"]], idx, True)); sd = w.modifiers.new("s", "SOLIDIFY"); sd.thickness = .02; sb = w.modifiers.new("b", "SUBSURF"); sb.levels = sb.render_levels = 1; o.append(w)
    c = Pieza("cuerdas")
    for i in range(8): x = -2.2 + i * .6; c.tubo(curva([(x * .85, 5.35, .25), (x * .5 + .3, 3.4, .10 + .05 * (i % 2)), (.55 + x * .12, 1.6, .07), (.75 + .02 * i, .42, .12)], 8), .009, B["fibra"], 5)
    o.append(poner(c.mesh(True))); m = Pieza("montes")
    vs, fs = [], []; n2 = 90
    for j in range(24):
        for i in range(n2): x = lerp(-90, 90, i / (n2 - 1)); y = 45 + j * 3.2; k = min(1, j / 10); vs.append((x, y, -2 + k * (6 + 34 * max(0, noise.ridged_multi_fractal(Ve((x * .028 + 4, y * .028, 1)), 1, 2.1, 5, 1, 2) * .5))))
    for j in range(23): fs += [(j * n2 + i, j * n2 + i + 1, (j + 1) * n2 + i + 1, (j + 1) * n2 + i) for i in range(n2 - 1)]
    o.append(poner(malla("montes", vs, fs, [B["piedra_l"]], suave=True))); return o

def corazon(B):
    n = 40; c = [(.062 * 16 * math.sin(g) ** 3 / 16, .062 * (13 * math.cos(g) - 5 * math.cos(2 * g) - 2 * math.cos(3 * g) - math.cos(4 * g)) / 16) for g in np.linspace(0, 2 * math.pi, n, endpoint=False)]; vs, fs = [], []
    for k, (e, y) in enumerate(((.0, -.026), (.55, -.024), (.85, -.016), (1, 0), (.85, .016), (.55, .024), (0, .026))): vs += [(x * e, y, z * e) for x, z in c]
    for k in range(6): fs += [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for i in range(n)]
    return malla("corazon", vs, fs, [B["corazon"]], suave=True)

# ---------- montaje y animación ----------
def montar():
    bpy.ops.wm.read_factory_settings(use_empty=True); E.C = bpy.context.scene.collection; B = materiales(); B["piedra_l"] = mat("piedra_l", (.30, .32, .35), .95, bruma=True, bulto=.6, esc_b=.6)
    for n in B["piedra_l"].node_tree.nodes:
        if n.type == "MAP_RANGE": n.inputs[1].default_value = 5; n.inputs[2].default_value = 170
    E.cielo(); bpy.context.scene.world.cycles.sampling_method = "NONE"; cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); E.C.objects.link(cam); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 24; cd.clip_start = .03; cd.clip_end = 1200; cam.rotation_mode = "QUATERNION"; bpy.context.scene.camera = cam
    q = dict(cam=cam, per=Persona(B)); q["valle"] = valle(B); q["avion"] = avion(B); gr = vacio("avion_g"); [setattr(o, "parent", gr) for o in q["avion"]]; q["avion_g"] = gr; q["avion"].append(gr); q["campana"] = Campana(B)
    q["prado"] = prado(B); r = random.Random(6); q["nubes"] = []; ms = [nube(B, i) for i in range(4)]; q["base_nubes"] = ms
    for i in range(46):
        g = r.uniform(.1, math.pi - .1); d = r.uniform(45, 230); o = poner(ms[i % 4].data, (d * math.cos(g) * 1.1, d * math.sin(g), r.uniform(-48, 26) - d * .05), (0, 0, r.random() * 6)); e = r.uniform(1.1, 3.2) * (.6 + d / 160); o.scale = (e, e, e * .7); q["nubes"].append((o, ms[i % 4]))
    for i in range(16): o = poner(ms[i % 4].data, (r.choice((-1, 1)) * r.uniform(3.4, 9), r.uniform(3, 14), 0), (0, 0, r.random() * 6), (r.uniform(.35, .7),) * 3); o["z0"] = r.uniform(-14, 26); q.setdefault("veloces", []).append(o)
    me = corazon(B); q["cor"] = []
    for i in range(18): o = poner(me); o["t0"] = 8.95 + i * .21; o["x"] = r.uniform(-.62, .72); o["y"] = r.uniform(-.25, .9); o["e"] = r.uniform(.65, 1.5); o["f"] = r.random() * 6; q["cor"].append(o)
    pv = Pieza("polvo"); q["polvo"] = []
    for i in range(16): o = poner(ms[i % 4].data); o["g"] = r.uniform(-.2, math.pi + .2); o["v"] = r.uniform(.6, 1.5); o["x"] = r.uniform(-.75, 1.5); o["s"] = r.uniform(.6, 1.3); q["polvo"].append(o)
    for m in bpy.data.materials: m.cycles.emission_sampling = "NONE"       # la bruma no es una lámpara: mucho más rápido
    E.hornear()
    for o, b in q["nubes"]: o.data = b.data
    for o in q["veloces"] + q["polvo"]: o.data = ms[0].data
    for b in ms: b.hide_render = True
    return q

def mirar(cam, pos, a, lente, giro=0):
    pos, a = Ve(pos), Ve(a); cam.location = pos; cam.rotation_quaternion = (a - pos).to_track_quat("-Z", "Y") @ Ma.Rotation(giro, 3, "Z").to_quaternion(); cam.data.lens = lente

PAL = [(0, .2, .35), (.22, .7, .5), (.5, .9, .6), (.72, .9, .3), (.86, .98, .5), (1.0, 1.75, .7)]
def habla(t):
    for a, b, v in PAL:
        if a <= t < b: return v * (.55 + .45 * abs(math.sin((t - a) * 17)))
    return .12
def pestaneo(t, ts): return max([0] + [max(0, 1 - abs(t - x) / .075) for x in ts])
eul = lambda x, y, z: Ma.Rotation(z, 3, "Z") @ Ma.Rotation(y, 3, "Y") @ Ma.Rotation(x, 3, "X")

def cuadro(q, t):
    """Coloca todo para el segundo t. Devuelve el número de plano."""
    pe, cam = q["per"], q["cam"]; pl = 1 if t < T2 else 2 if t < T3 else 3 if t < T4 else 4; w = 2 * math.pi
    P = dict(cierre={-1: 0, 1: 0}, mira=(0, 0), ceja={-1: (0, 0), 1: (0, 0)}, boca=(0, 0), cab=eul(0, 0, 0), dedos={}, palma={})
    if pl == 1:
        ag = suav(.86, 1.08, t) * (1 - suav(1.08, 1.26, t)); sa = max(0, t - 1.14); v = suav(1.10, 1.32, t); gi = suav(1.14, 1.95, t)
        pe.raiz.location = (1.78 + 1.55 * sa, -.05 - 1.35 * sa, 1.055 - .17 * ag + 2.1 * sa - 4.9 * sa * sa); pe.raiz.rotation_quaternion = eul(.03 * math.sin(t * 5) - .25 * ag, 0, .10).to_quaternion() if gi == 0 else (eul(0, 1.75 * gi, .10) @ eul(-.35 * gi, 0, 0)).to_quaternion()
        o = .035 * math.sin(t * 9)
        for k in (-1, 1):
            P["mano"] = P.get("mano", {}); P.setdefault("codo", {}); P.setdefault("pie", {}); P.setdefault("rod", {}); alto = lerp(.60 + o * k, .95, v) - .55 * ag
            P["mano"][k] = (k * lerp(.66, .60, v), -.14 + .35 * ag, alto); P["codo"][k] = (k * .5, .1, .1 if v < .5 else .5); P["dedos"][k] = (k * .55, -.05, .85); P["palma"][k] = (0, -1, .1)
            P["pie"][k] = (k * (.105 + .10 * v), -.02 + .28 * v * (1 if k > 0 else -.2), -.735 + .17 * ag + .10 * v); P["rod"][k] = (k * .2, -1, -.4)
        P["cab"] = eul(-.06 - .16 * ag, .05 * math.sin(t * 6), .06 * math.sin(t * 3.1)); P["boca"] = (.95, .25 + .75 * habla(t)); P["ceja"] = {k: (.018 + .012 * v, -.08) for k in (-1, 1)}; c = pestaneo(t, (.62,)); P["cierre"] = {-1: c, 1: c}; P["mira"] = (.05 * math.sin(t * 2), .02)
        q["avion_g"].location = (0, 0, 0); q["avion_g"].rotation_quaternion = eul(0, .012 * math.sin(t * 7), 0).to_quaternion(); s = suav(1.15, 1.9, t)
        mirar(cam, (2.75 + .08 * t, -4.75 + .16 * t, 1.85 - .3 * s), (1.72 + .75 * s, 0, 1.40 - .55 * s), 31, -.03 + .05 * s)
        P["punta"] = {k: (k * .25, -1, 0) for k in (-1, 1)}
    elif pl == 2:
        d = max(0, t - 2.52); ti = math.sin(max(0, t - 1.98) * 13) * math.exp(-max(0, t - 1.98) * 5) * (t > 1.98); al = suav(2.05, 2.2, t) * (1 - suav(2.44, 2.52, t)); su = suav(2.44, 2.56, t)
        pe.raiz.location = (.03 * math.sin(t * 6), 0, .16 * ti - .9 * d * d); pe.raiz.rotation_quaternion = eul(.10 * ti + .25 * d, .07 * math.sin(t * 7) + .5 * d * d, .10).to_quaternion(); P.update(mano={}, codo={}, pie={}, rod={})
        for k in (-1, 1):
            f = d * 30 + k; P["mano"][k] = (k * lerp(.30, .56, su), -.10 + .10 * math.sin(f) * su, lerp(1.02, .88, su) + .12 * math.cos(f * .9) * su); P["codo"][k] = (k * .9, -.1, .5); P["dedos"][k] = (k * .35 * su, 0, 1); P["palma"][k] = (0, -1, 0)
            P["pie"][k] = (k * (.12 + .08 * su), -.06 - .10 * ti + .20 * math.sin(d * 22 + k * 1.5) * su, -.70); P["rod"][k] = (k * .2, -1, -.4)
        P["cab"] = eul(.10 * al - .30 * su, .10 * al, .05 * math.sin(t * 5)); P["mira"] = (0, -.05 * al); P["boca"] = (.95 * su, .25 + .75 * su) if su > .05 else (0, 0); P["sonrisa"] = 1.15 if su <= .05 else 0; P["ceja"] = {k: (.012 + .024 * su, -.05 - .25 * su) for k in (-1, 1)}; P["cierre"] = {k: .85 * al - .25 * su for k in (-1, 1)}
        q["campana"].pose(t, Ve(pe.raiz.location)); ac = suav(2.5, 3.03, t); mirar(cam, Ve((.5, -7.2, .5)).lerp(Ve((.3, -5.0, .55)), ac), Ve((.02, 0, 1.36)).lerp(Ve((0, 0, .98)), ac), 31, .03 + .05 * math.sin(d * 30) * math.exp(-d * 6))
        for o in q["veloces"]: o.location.z = (o["z0"] + 9 * (t - T3) + 14) % 40 - 14
    elif pl == 3:
        u = t - T3; pe.raiz.location = (.04 * math.sin(u * 5), 0, 0); gi = .10 * math.sin(u * 3.1); pe.raiz.rotation_quaternion = (eul(0, math.pi + gi, 0) @ eul(.12, 0, 0)).to_quaternion()
        for k in (-1, 1):
            f = u * 17 + k; P.setdefault("mano", {})[k] = (k * (.62 + .03 * math.sin(f)), -.16 + .07 * math.cos(f * 1.1), .53 + .085 * math.sin(f * .9)); P.setdefault("codo", {})[k] = (k * .4, .3, .1); P["dedos"][k] = (k * .8, -.1 + .3 * math.sin(f), .7); P["palma"][k] = (0, -1, 0)
            g = u * 9 + k * 1.5; P.setdefault("pie", {})[k] = (k * .14, .10 + .13 * math.sin(g), -.70 + .04 * math.cos(g)); P.setdefault("rod", {})[k] = (k * .2, -1, -.3)
        ac = suav(3.9, 5.65, t); P["cab"] = eul(-.08, .09 * math.sin(u * 4), .10 * math.sin(u * 2.6) * (1 - ac)); P["boca"] = (.52 + .1 * math.sin(u * 13), .85 + .15 * math.sin(u * 11)); P["ceja"] = {k: (.034, -.30) for k in (-1, 1)}; P["mira"] = (.03 * math.sin(u * 20), 0); c = pestaneo(t, (4.35,)); P["cierre"] = {-1: c - .25, 1: c - .25}
        q["avion_g"].location = (-2.8 + .3 * u, 5.5 + 1.5 * u, 3.4 + 3.6 * u); q["avion_g"].rotation_quaternion = eul(0, .25, -.55).to_quaternion()
        ce = pe.raiz.location + pe.raiz.rotation_quaternion @ Ve((0, -.1, .87)); a = Ve((.05, 0, -.38)).lerp(ce + Ve((0, 0, .10)), ac); mirar(cam, Ve((.22, -4.4 + .3 * u, -.95)).lerp(ce + Ve((-.05, -1.12, -.06)), ac), a, 31, lerp(-.10, .28, suav(4.3, 5.7, t)))
        for o in q["veloces"]: o.location.z = (o["z0"] + 24 * u + 14) % 40 - 14
    else:
        u = t - T4; inc = suav(6.25, 6.95, t); caida = math.exp(-u * 7) * abs(math.cos(u * 16)) * .20; lad = lerp(-math.pi / 2 - .02, -math.pi / 2 + .60, inc)
        pe.raiz.location = (.62, 0, .175 + caida + .03 * inc); Q = eul(0, lad, 0) @ eul(0, 0, .10 * inc); pe.raiz.rotation_quaternion = Q.to_quaternion(); inv = Q.transposed(); loc = lambda p: inv @ (Ve(p) - pe.raiz.location); dv = lambda d: inv @ Ve(d)
        cabz = pe.raiz.location + Q @ Ve((0, -.03, .86)); gc = lerp(-math.pi / 2 - .1, -.42, inc) + .05 * math.sin(t * 2.2) * inc + .08 * suav(8.2, 8.5, t); W = eul(-.04 * inc, gc, .14 * inc); cabz += Ve((0, -.02, .05 * inc)); P["cab_pos"] = inv @ (cabz - pe.raiz.location); P["cab"] = inv @ W
        su = cabz + W @ Ve((-.27, -.12, -.19)); P["mano"] = {-1: loc(Ve((cabz.x - .55, -.25, .07)).lerp(su + Ve((0, 0, -.06)), inc))}; P["codo"] = {-1: loc(Ve((cabz.x - .02, -1.0, .02 - .9 * inc)))}; P["dedos"][-1] = dv(Ve((-.8, -.5, 0)).lerp(W @ Ve((-.12, -.1, 1)), inc)); P["palma"][-1] = dv(Ve((0, 0, -1)).lerp(W @ Ve((1, .1, .1)), inc))
        # brazo de arriba: cadera -> beso -> saludo lánguido
        boca = cabz + W @ Ve((.09, -.42, -.27)); cad = pe.raiz.location + Q @ Ve((.19, -.10, .06)); fue = Ve((.27, -.36, 1.12)); pt = [(6.3, Ve((.45, -.38, .12))), (6.95, cad), (7.75, cad), (8.12, boca), (8.38, boca), (8.85, fue)]; m = tramo(t, pt); m = m + Ve((.06 * math.sin((t - 8.85) * 3.4), 0, .015 * math.sin((t - 8.85) * 6.8))) * suav(8.8, 9.2, t); P["mano"][1] = loc(m); P["codo"][1] = loc(Ve((.9, -.35, 1.0)).lerp(Ve((.75, -.5, -.2)), suav(7.8, 8.2, t)))
        P["dedos"][1] = dv(tramo(t, [(6.95, Ve((.6, -.5, -.5))), (7.75, Ve((.6, -.5, -.5))), (8.12, Ve((-.55, .1, .85))), (8.38, Ve((-.55, .1, .85))), (8.85, Ve((.55, -.35, .75)))]) + Ve((.25 * math.sin((t - 8.85) * 6.8), 0, 0)) * suav(8.8, 9.2, t)); P["palma"][1] = dv(tramo(t, [(7.75, Ve((-.3, .6, -.6))), (8.12, Ve((-.5, .8, 0))), (8.38, Ve((-.5, .8, 0))), (8.85, Ve((-.1, -1, .15)))]))
        P["pie"] = {-1: loc((1.22, .02, .10)), 1: loc((1.20 - .12 * inc, -.05, .20 + .02 * inc))}; P["rod"] = {-1: loc((.95, -1.2, .1)), 1: loc((.8, -1.5, .9))}; P["punta"] = {k: dv((.3, -1, .1)) for k in (-1, 1)}
        ab = suav(6.15, 6.6, t); gu = max(suav(9.0, 9.1, t) * (1 - suav(9.38, 9.5, t)), suav(11.2, 11.3, t) * (1 - suav(11.6, 11.72, t))); pe_ = pestaneo(t, (7.3, 10.3)); beso = suav(8.02, 8.14, t) * (1 - suav(8.45, 8.6, t)); pi = suav(6.9, 7.3, t)
        P["cierre"] = {-1: max(1 - ab, .30 * pi, pe_, .85 * beso), 1: max(1 - ab, .22 * pi, pe_, .85 * beso, gu)}; P["ceja"] = {-1: (.004, .10), 1: (.028 * pi + .010 * math.sin(max(0, t - 7.0) * 14) * suav(7, 7.1, t) * (1 - suav(7.6, 7.8, t)) - .018 * gu, -.14 * pi)}
        ha = 1 if 6.7 < t < 8.0 else 0; P["boca"] = (lerp(.70, .26, beso) * max(ha, beso), (.30 + .35 * abs(math.sin(t * 13))) * ha * (1 - beso) + .30 * beso); P["sonrisa"] = 1 if not ha and beso < .3 else 0; P["mira"] = (.03, .02)
        ac = suav(6.7, 7.7, t); mirar(cam, Ve((.12, -4.2, .78)).lerp(Ve((-.10, -2.75 - .0 * t, .80)), ac) + Ve((0, -.018 * max(0, t - 8), 0)), Ve((.10, 0, .62)).lerp(Ve((.06, 0, .78)), ac), 33)
        for o in q["cor"]:
            d = t - o["t0"]; o.hide_render = not 0 < d < 3.2
            if d > 0: e = o["e"] * suav(0, .3, d) * (1 - suav(2.7, 3.2, d)); o.location = (o["x"] + .07 * math.sin(d * 2.4 + o["f"]), o["y"], .72 + .42 * d + .1 * o["y"]); o.rotation_euler = (0, .25 * math.sin(d * 2 + o["f"]), .5 * math.sin(d * 1.6 + o["f"])); o.scale = (max(.001, e),) * 3
        for o in q["polvo"]:
            o.hide_render = u > .75; d = o["v"] * (1 - math.exp(-u * 4)); e = .045 * suav(0, .15, u) * (1 - suav(.3, .75, u)) + 1e-4; o.location = (o["x"] + .5 * d * math.cos(o["g"]), -.38 - .25 * d * abs(math.sin(o["g"])), .04 + .14 * d * o["s"]); o.scale = (e * o["s"] * .6,) * 3
    sol = next(o for o in bpy.data.objects if o.type == "LIGHT"); sol.rotation_euler = Ve({1: (.50, .72, -.62), 2: (.50, .85, -.42), 3: (.50, .85, -.42), 4: (.52, .55, -.80)}[pl]).to_track_quat("-Z", "Y").to_euler()
    pe.pose(P); pe.cab["heridas"].hide_render = pl != 4
    return pl

def grupos(q, pl):
    def v(l, si):
        for o in l: o.hide_render = not si
    v(q["valle"] + [o for o, _ in q["nubes"]], pl != 4); v(q["avion"], pl in (1, 3)); v(q["campana"].objetos(), pl == 2); v(q["prado"], pl == 4); v(q["per"].objetos(), True); v(q["veloces"], pl in (2, 3))
    if pl != 4: v(q["cor"] + q["polvo"], False)

def main():
    a = argparse.ArgumentParser(); a.add_argument("salida"); a.add_argument("--frames"); a.add_argument("--rango", default=f"0:{TOTAL}"); a.add_argument("--parte", default="0/1"); a.add_argument("--ancho", type=int, default=504); a.add_argument("--muestras", type=int, default=6); a.add_argument("--hilos", type=int, default=0); o = a.parse_args(); os.makedirs(o.salida, exist_ok=True)
    if o.frames: fs = [int(x) for x in o.frames.split(",")]
    else: i, j = map(int, o.rango.split(":")); k, n = map(int, o.parte.split("/")); fs = [f for f in range(i, j) if f % n == k]
    q = montar(); s = bpy.context.scene; s.render.engine = "CYCLES"; s.render.fps = FPS; s.render.resolution_x, s.render.resolution_y = o.ancho, o.ancho * 16 // 9
    c = s.cycles; c.device = "CPU"; c.samples = o.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 2; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 0; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    if o.hilos: s.render.threads_mode = "FIXED"; s.render.threads = o.hilos
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .22; s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 96
    # objetos y cámara con claves para el desenfoque de movimiento
    mov = [q["cam"], q["avion_g"], q["per"].raiz] + q["veloces"]
    for f in sorted({g for f in fs for g in (f - 1, f, f + 1)}):
        t = f / FPS; cuadro(q, max(0, t))
        for x in mov:
            x.keyframe_insert("location", frame=f)
            if x not in q["veloces"]: x.keyframe_insert("rotation_quaternion" if x.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
    ant = None; cortes = [round(x * FPS) for x in (0, T2, T3, T4)]
    for f in fs:
        r = os.path.join(o.salida, f"f{f:04d}.jpg")
        if os.path.exists(r): continue
        s.frame_set(f); pl = cuadro(q, f / FPS)
        if pl != ant: grupos(q, pl); cuadro(q, f / FPS); ant = pl
        s.render.use_motion_blur = pl != 4 and not any(abs(f - x) < 2 for x in cortes); s.render.motion_blur_shutter = .4
        s.render.filepath = r; t0 = time.time(); bpy.ops.render.render(write_still=True); print("F", f, round(time.time() - t0, 1), flush=True)

if __name__ == "__main__": main()
