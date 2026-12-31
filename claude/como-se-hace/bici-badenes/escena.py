"""Bici contra badenes cada vez más altos. Todo el modelado es procedural.
  python escena.py CARPETA --frames 0,45,120        fotogramas sueltos
  python escena.py CARPETA --rango 0:435 --parte 0/2  vídeo por partes (salta los ya hechos)
"""
import argparse, math, os, random
import bpy
from mathutils import Vector, Matrix

FPS, TOTAL, V = 30, 435, 12.0
T_BAD = [1.50, 3.78, 6.30, 9.72]
ALT = [.01, .10, .25, .50]
FONDO = [.45, .7, 1.0, 1.25]
T_CHOQUE, T_OJOS, T_CIERRE = 11.30, 12.05, 13.80
FIN = TOTAL / FPS
Y4 = V * T_BAD[3]
Y_COCHE = Y4 + 17.0
X_COCHE = 2.35
R = random.Random(7)
C = None


# ---------- utilidades ----------
def mat(nombre, color, rug=.6, metal=0., emi=0., textura=None, esc=8., mezcla=.25, coat=0.):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = (*color, 1)
    b.inputs["Base Color"].default_value = col
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    if emi:
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = emi
    if textura:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        if textura == "ruido":
            t = nt.nodes.new("ShaderNodeTexNoise")
            t.inputs["Scale"].default_value = esc
            t.inputs["Detail"].default_value = 5
            fac = t.outputs[0]
            nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
        else:  # tablas horizontales de fachada
            s = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["Object"], s.inputs[0])
            mu = nt.nodes.new("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = esc
            fr = nt.nodes.new("ShaderNodeMath"); fr.operation = "FRACT"
            nt.links.new(s.outputs[2], mu.inputs[0]); nt.links.new(mu.outputs[0], fr.inputs[0])
            fac = fr.outputs[0]
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = .3 if textura == "ruido" else 0
        r.color_ramp.elements[1].position = .7 if textura == "ruido" else .16
        r.color_ramp.elements[0].color = (*[c * (1 - mezcla) for c in color], 1)
        r.color_ramp.elements[1].color = (*[min(1, c * (1 + (mezcla if textura == "ruido" else 0))) for c in color], 1)
        nt.links.new(fac, r.inputs[0])
        nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return m


def malla(nombre, verts, caras, mats, idx=None, suave=False):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata([tuple(v) for v in verts], [], caras)
    for m in mats:
        me.materials.append(m)
    if idx:
        me.polygons.foreach_set("material_index", idx)
    if suave:
        me.polygons.foreach_set("use_smooth", [True] * len(caras))
    me.update()
    return me


def poner(me, pos=(0, 0, 0), rot=(0, 0, 0), esc=(1, 1, 1), padre=None):
    o = bpy.data.objects.new(me.name, me)
    o.location, o.rotation_euler, o.scale = pos, rot, esc
    o.parent = padre
    C.objects.link(o)
    return o


class Pieza:
    """Acumula formas simples en una sola malla."""
    def __init__(s, nombre):
        s.n, s.v, s.f, s.i, s.m = nombre, [], [], [], []

    def _m(s, m):
        if m not in s.m:
            s.m.append(m)
        return s.m.index(m)

    def add(s, vs, fs, m):
        k = len(s.v); j = s._m(m)
        s.v += [Vector(v) for v in vs]
        s.f += [tuple(a + k for a in f) for f in fs]
        s.i += [j] * len(fs)

    def caja(s, c, t, m, rz=0):
        x, y, z = [a / 2 for a in t]
        q = Matrix.Rotation(rz, 3, "Z")
        vs = [q @ Vector((a * x, b * y, d * z)) + Vector(c) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
        s.add(vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)

    def tubo(s, pts, r, m, n=12, tapas=True):
        pts = [Vector(p) for p in pts]
        rs = r if isinstance(r, (list, tuple)) else [r] * len(pts)
        vs, fs, ref = [], [], None
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            if ref is None:
                ref = d.orthogonal().normalized()
            u = (ref - d * ref.dot(d)).normalized(); ref = u
            w = d.cross(u)
            vs += [p + (u * math.cos(a) + w * math.sin(a)) * rs[i] for a in (2 * math.pi * k / n for k in range(n))]
        for i in range(len(pts) - 1):
            fs += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        if tapas:
            fs += [tuple(reversed(range(n))), tuple(range((len(pts) - 1) * n, len(pts) * n))]
        s.add(vs, fs, m)

    def bola(s, c, r, m, n=12, esc=(1, 1, 1)):
        vs, fs = [], []
        for i in range(n + 1):
            for k in range(n * 2):
                a, b = math.pi * i / n, math.pi * k / n
                vs.append(Vector((math.sin(a) * math.cos(b) * esc[0], math.sin(a) * math.sin(b) * esc[1], math.cos(a) * esc[2])) * r + Vector(c))
        q = n * 2
        for i in range(n):
            fs += [(i * q + k, (i + 1) * q + k, (i + 1) * q + (k + 1) % q, i * q + (k + 1) % q) for k in range(q)]
        s.add(vs, fs, m)

    def capsula(s, a, b, r1, r2, m):
        s.tubo([a, b], [r1, r2], m, 14); s.bola(a, r1, m, 8); s.bola(b, r2, m, 8)

    def perfil(s, pts, x1, x2, m):
        """Polígono (y,z) extruido a lo ancho (x)."""
        n = len(pts)
        vs = [(x1, *p) for p in pts] + [(x2, *p) for p in pts]
        s.add(vs, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] +
              [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], m)

    def mesh(s, suave=False):
        return malla(s.n, s.v, s.f, s.m, s.i, suave)


def curva(pts, n=8):
    q = [Vector(x) for x in pts]; q = [q[0] * 2 - q[1]] + q + [q[-1] * 2 - q[-2]]; r = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for k in range(n):
            t = k / n; r.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return r + [q[-2]]


def hornear():
    """Aplica modificadores una sola vez: cada fotograma se prepara más rápido."""
    dg = bpy.context.evaluated_depsgraph_get(); hechas = {}
    for o in [x for x in bpy.data.objects if x.type == "MESH" and x.modifiers]:
        if o.data not in hechas: hechas[o.data] = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
        enl = [(k.link, k.material) for k in o.material_slots]
        o.modifiers.clear(); o.data = hechas[o.data]
        for k, (l, m) in zip(o.material_slots, enl):
            if l == "OBJECT": k.link = l; k.material = m


def alisar(o, voxel, vueltas=6):
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; m.use_smooth_shade = True
    k = o.modifiers.new("s", "SMOOTH"); k.iterations = vueltas; k.factor = .5
    return o


def biselar(o, w=.03, n=2):
    b = o.modifiers.new("b", "BEVEL"); b.width = w; b.segments = n; b.limit_method = "ANGLE"
    return o


def texto(t, tam, m, pos, rot, esc=(1, 1, 1), grosor=.002):
    c = bpy.data.curves.new(t, "FONT")
    c.body, c.size, c.align_x, c.align_y, c.extrude = t, tam, "CENTER", "CENTER", grosor
    c.offset = tam * .02
    c.materials.append(m)
    return poner(c, pos, rot, esc)


# ---------- mundo ----------
def cielo():
    w = bpy.data.worlds.new("cielo"); bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree; N, L = nt.nodes, nt.links
    N.clear()
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sp.inputs[0])
    gr = N.new("ShaderNodeValToRGB"); e = gr.color_ramp.elements
    e[0].position, e[0].color = 0, (.50, .69, .90, 1)
    e[1].position, e[1].color = .75, (.045, .17, .52, 1)
    L.new(sp.outputs[2], gr.inputs[0])
    # nubes: se proyecta la dirección sobre un techo plano
    mx = N.new("ShaderNodeMath"); mx.operation = "ADD"; mx.inputs[1].default_value = .22
    L.new(sp.outputs[2], mx.inputs[0])
    cb = N.new("ShaderNodeCombineXYZ")
    for k in (0, 1):
        d = N.new("ShaderNodeMath"); d.operation = "DIVIDE"
        L.new(sp.outputs[k], d.inputs[0]); L.new(mx.outputs[0], d.inputs[1]); L.new(d.outputs[0], cb.inputs[k])
    no = N.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.5; no.inputs["Detail"].default_value = 7
    L.new(cb.outputs[0], no.inputs["Vector"])
    ra = N.new("ShaderNodeValToRGB"); ra.color_ramp.elements[0].position = .45; ra.color_ramp.elements[1].position = .60
    L.new(no.outputs[0], ra.inputs[0])
    mi = N.new("ShaderNodeMix"); mi.data_type = "RGBA"
    L.new(ra.outputs[0], mi.inputs[0]); L.new(gr.outputs[0], mi.inputs[6]); mi.inputs[7].default_value = (.93, .94, .96, 1)
    bg = N.new("ShaderNodeBackground"); bg.inputs[1].default_value = 1.0
    out = N.new("ShaderNodeOutputWorld")
    L.new(mi.outputs[2], bg.inputs[0]); L.new(bg.outputs[0], out.inputs[0])
    s = bpy.data.lights.new("sol", "SUN"); s.energy = 4.2; s.angle = .012; s.color = (1, .94, .84)
    o = poner(s); o.rotation_euler = Vector((-.62, .60, -.85)).to_track_quat("-Z", "Y").to_euler()


def arbol(nombre, m_hoja, m_tronco, semilla):
    r = random.Random(semilla); p = Pieza(nombre)
    p.tubo([(0, 0, 0), (.03, 0, 1.4), (-.05, .05, 2.9), (0, 0, 4.4)], [.2, .15, .13, .06], m_tronco, 8)
    for k in range(7):
        a = k * 2.4; z = 2.3 + k * .28
        p.tubo([(0, 0, z), (math.cos(a) * .8, math.sin(a) * .8, z + .9), (math.cos(a) * 1.5, math.sin(a) * 1.5, z + 1.6)], [.07, .045, .02], m_tronco, 6)
    bultos = [(Vector((0, 0, 5.0)), 1.9)] + [(Vector((math.cos(a) * 1.15, math.sin(a) * 1.15, 4.4 + r.random() * 1.5)), 1.25 + r.random() * .3)
                                              for a in [i * math.pi / 3 for i in range(6)]] + [(Vector((0, 0, 6.5)), 1.2)]
    vs, fs = [], []
    for _ in range(9000):
        c, rad = r.choice(bultos)
        d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        q = c + d * rad * (r.random() ** .3)
        u = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized()
        w = u.orthogonal().normalized(); l = .085 + r.random() * .06
        k = len(vs); vs += [q - u * l, q + w * l * .5, q + u * l, q - w * l * .5]; fs.append((k, k + 1, k + 2, k + 3))
    p.add(vs, fs, m_hoja)
    return p.mesh()


def casa(nombre, color, tejado, B, var):
    p = Pieza(nombre); h = 5.4 if var % 2 == 0 else 4.6
    m = mat(nombre, color, .8, textura="tablas", esc=5.5, mezcla=.35)
    # la fachada mira a -X; el origen está en el borde de la fachada
    p.caja((3.5, 0, h / 2), (7, 8.4, h), m)
    if var % 3 == 0:   # hastial hacia la calle
        p.add([(0, -4.2, h), (0, 4.2, h), (0, 0, h + 3), (7, -4.2, h), (7, 4.2, h), (7, 0, h + 3)], [(0, 2, 1), (3, 4, 5)], m)
        for s in (-1, 1):
            p.add([(-.4, s * 4.6, h - .25), (7.4, s * 4.6, h - .25), (7.4, 0, h + 3.1), (-.4, 0, h + 3.1),
                   (-.4, s * 4.6, h - .05), (7.4, s * 4.6, h - .05), (7.4, 0, h + 3.3), (-.4, 0, h + 3.3)],
                  [(0, 1, 2, 3), (4, 7, 6, 5), (0, 3, 7, 4), (0, 4, 5, 1)], tejado)
        p.caja((-.03, 0, h + 1.1), (.08, .9, 1.1), B["trim"]); p.caja((-.07, 0, h + 1.1), (.05, .7, .9), B["vidrio"])
    else:
        p.add([(0, -4.2, h), (7, -4.2, h), (3.5, -4.2, h + 2.4), (0, 4.2, h), (7, 4.2, h), (3.5, 4.2, h + 2.4)], [(0, 1, 2), (3, 5, 4)], m)
        for a, b in ((-.4, 3.5), (7.4, 3.5)):
            p.add([(a, -4.6, h - .25), (a, 4.6, h - .25), (b, 4.6, h + 2.5), (b, -4.6, h + 2.5),
                   (a, -4.6, h - .05), (a, 4.6, h - .05), (b, 4.6, h + 2.7), (b, -4.6, h + 2.7)],
                  [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (0, 3, 7, 4), (1, 5, 6, 2)], tejado)
        p.caja((2, 2.4, h + 2.6), (.7, .7, 1.8), B["ladrillo"])
    for z in (1.6, 4.0):
        for y in (-2.8, 0, 2.8):
            if z < 2 and y == 0:
                p.caja((-.03, 0, 1.25), (.1, 1.1, 2.3), B["trim"]); p.caja((-.07, 0, 1.2), (.08, .9, 2.1), B["puerta"]); continue
            p.caja((-.03, y, z), (.1, 1.15, 1.5), B["trim"])
            for s in (-1, 1):
                p.caja((-.08, y, z + s * .34), (.05, .9, .6), B["vidrio"])
                p.caja((-.05, y + s * .78, z), (.08, .34, 1.45), B["contra"])
    p.caja((-1.0, 0, .3), (2, 7.6, .25), B["trim"]); p.caja((-1.0, 0, 2.75), (2.3, 8, .16), tejado)
    for y in (-3.7, -1.3, 1.3, 3.7):
        p.caja((-1.9, y, 1.5), (.14, .14, 2.4), B["trim"])
    for y in (-2.5, 2.5):
        p.caja((-1.9, y, 1.1), (.07, 2.4, .07), B["trim"])
        for k in range(9):
            p.caja((-1.9, y - 1.1 + k * .27, .75), (.04, .04, .7), B["trim"])
    for s in (-1, 1):
        p.caja((-.02, s * 4.2, h / 2), (.12, .16, h), B["trim"])
    return p.mesh()


def coche(B):
    p = Pieza("coche")
    p.perfil([(0, .36), (-.02, .8), (.08, .9), (1.0, .95), (3.2, .95), (4.45, .84), (4.55, .7), (4.5, .36)], -.88, .88, B["pintura"])
    # cabina: tronco de pirámide
    a, b = .80, .64
    vs = [(-a, .72, .94), (a, .72, .94), (a, 3.3, .94), (-a, 3.3, .94), (-b, 1.2, 1.4), (b, 1.2, 1.4), (b, 2.55, 1.4), (-b, 2.55, 1.4)]
    p.add(vs, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], B["cristal"])
    p.caja((0, 1.875, 1.42), (1.36, 1.45, .06), B["pintura"])
    for s in (-1, 1):
        for (y1, y2) in ((.72, 1.2), (3.3, 2.55), (1.95, 1.9)):
            p.tubo([(s * a, y1, .94), (s * b, y2, 1.41)], .035, B["pintura"], 6)
        p.caja((s * .885, 2.2, .72), (.02, 3.6, .03), B["cromo"])
        p.caja((s * .9, 1.75, .8), (.03, .16, .03), B["cromo"]); p.caja((s * .9, 2.8, .8), (.03, .16, .03), B["cromo"])
        p.caja((s * .97, 3.0, 1.0), (.16, .08, .11), B["pintura"])
        p.caja((s * .66, -.03, .66), (.34, .05, .17), B["piloto"]); p.caja((s * .42, -.03, .66), (.12, .05, .17), B["marcha"])
        for y in (.95, 3.65):
            p.tubo([(s * .66, y, .33), (s * .89, y, .33)], .33, B["goma"], 24)
            p.tubo([(s * .88, y, .33), (s * .905, y, .33)], .19, B["cromo"], 18)
    p.caja((0, -.02, .66), (.7, .04, .2), B["negro"]); p.caja((0, -.05, .66), (.5, .03, .135), B["blanco"])
    p.caja((0, -.12, .43), (1.86, .13, .12), B["cromo"]); p.caja((0, 4.6, .43), (1.86, .13, .12), B["cromo"])
    for s in (-1, 1):
        p.caja((s * .5, -.2, .45), (.07, .06, .2), B["negro"])
    return p.mesh()


def calle(B):
    # calzada, bordillos, césped y acera
    for x1, x2, z, m in ((-4.2, 4.2, 0, B["asfalto"]), (-60, -4.35, .12, B["cesped"]), (4.35, 60, .12, B["cesped"])):
        poner(malla("suelo", [(x1, -40, z), (x2, -40, z), (x2, 420, z), (x1, 420, z)], [(0, 1, 2, 3)], [m]))
    p = Pieza("bordes")
    for s in (-1, 1):
        p.caja((s * 4.28, 190, .07), (.18, 460, .16), B["hormigon"]); p.caja((s * 7.4, 190, .13), (1.5, 460, .05), B["hormigon"])
        for k in range(150):
            p.caja((s * 7.4, -30 + k * 2, .157), (1.5, .03, .004), B["junta"])
    poner(p.mesh())
    # grietas y manchas
    p = Pieza("grietas")
    for y in [k * 6.5 - 10 for k in range(45)]:
        x = R.uniform(-3, 3); a = R.uniform(0, 6.3); pts = [(x, y, .004)]
        for _ in range(14):
            a += R.gauss(0, .6); x += math.cos(a) * .2; y += math.sin(a) * .2; pts.append((x, y, .004))
        pts = [(q.x + R.gauss(0, .008), q.y + R.gauss(0, .008), .004) for q in curva(pts, 5)]
        vs, fs = [], []
        for i, q in enumerate(pts):
            w = .011 * math.sin(math.pi * (i + .4) / len(pts)) + .003
            vs += [(q[0] - w, q[1], .004), (q[0] + w, q[1] + w * .6, .004)]
            if i: fs.append((2 * i - 2, 2 * i - 1, 2 * i + 1, 2 * i))
        p.add(vs, fs, B["grieta"])
    poner(p.mesh())
    hojas = Pieza("hojas_suelo")
    for _ in range(1500):
        x = R.choice((-1, 1)) * (4.2 - abs(R.gauss(0, 1.1))); y = R.uniform(-10, 260); a = R.random() * 6.3; l = R.uniform(.03, .055)
        u, w = Vector((math.cos(a), math.sin(a), 0)) * l, Vector((-math.sin(a), math.cos(a), 0)) * l * .5
        q = Vector((x, y, .012)); hojas.add([q - u, q + w, q + u, q - w], [(0, 1, 2, 3)], R.choice((B["h_naranja"], B["h_amarilla"])))
    poner(hojas.mesh())

    arb = [arbol("a_naranja", B["h_naranja"], B["tronco"], 1), arbol("a_verde", B["h_verde"], B["tronco"], 2),
           arbol("a_naranja2", B["h_naranja"], B["tronco"], 3), arbol("a_verde2", B["h_verde"], B["tronco"], 4)]
    k = 0
    for i in range(48):
        y = -14 + i * 8.2
        for s in (-1, 1):
            k += 1
            if s > 0 and Y4 + 1 < y < Y4 + 9: continue
            poner(arb[R.randrange(4)], (s * 5.5, y + (2.5 if s > 0 else 0) + R.uniform(-.6, .6), .1), (0, 0, R.random() * 6.3), (R.uniform(.92, 1.12),) * 3)
    casas = [casa("c%d" % i, c, t, B, i) for i, (c, t) in enumerate((
        ((.40, .05, .04), B["teja_g"]), ((.46, .50, .44), B["teja_r"]), ((.62, .60, .54), B["teja_g"]),
        ((.40, .50, .58), B["teja_r"]), ((.55, .42, .26), B["teja_g"]), ((.70, .71, .70), B["teja_r"])))]
    for i in range(34):
        for s in (-1, 1):
            poner(casas[(i * 5 + (2 if s > 0 else 0)) % 6], (s * 12.2, -16 + i * 11.2, .1), (0, 0, 0 if s > 0 else math.pi))
    # setos, farolas
    st = Pieza("seto"); st.caja((0, 0, .45), (.9, 4.6, .9), B["seto"]); st = st.mesh()
    fa = Pieza("farola"); fa.tubo([(0, 0, 0), (0, 0, .5), (0, 0, .55), (0, 0, 4.2)], [.1, .09, .05, .04], B["negro"], 10)
    fa.tubo([(0, 0, 4.2), (0, 0, 4.25), (0, 0, 4.75)], [.07, .11, .17], B["lampara"], 8); fa.tubo([(0, 0, 4.75), (0, 0, 4.95)], [.21, .05], B["negro"], 8); fa = fa.mesh()
    for i in range(34):
        for s in (-1, 1):
            poner(st, (s * 9.0, -13 + i * 11.2 + (3 if s > 0 else 0), .1))
            if i % 2 == (s > 0): poner(fa, (s * 5.0, -9 + i * 11.2, .1))


def badenes(B):
    for t, h, d in zip(T_BAD, ALT, FONDO):
        y0 = V * t + .85; p = Pieza("baden"); n, seg = 16, 14; an = 8.3 / seg
        for k in range(seg):
            x1, x2 = -4.15 + k * an, -4.15 + (k + 1) * an - .012
            m = B["amarillo"] if k % 2 == 0 else B["caucho"]
            pr = [(y0 - d / 2 * math.cos(math.pi * i / n), .004 + h * math.sin(math.pi * i / n) ** .75) for i in range(n + 1)]
            p.perfil(pr[::-1], x1, x2, m)
            if k % 2 and h > .05:   # reflectantes
                for s in (-1, 1):
                    y, z = pr[3]; y2, z2 = pr[6]; xc = (x1 + x2) / 2 + s * .09
                    p.add([(xc - .035, y - .006, z + .006), (xc + .035, y - .006, z + .006), (xc + .035, y2 - .004, z2 + .008), (xc - .035, y2 - .004, z2 + .008)], [(0, 1, 2, 3)], B["blanco"])
        poner(p.mesh())
        texto("BADÉN", 1.0, B["pintura_suelo"], (0, y0 - 10.2, .006), (0, 0, 0), (1.25, 2.3, 1), .001)
        q = Pieza("senal"); q.tubo([(0, 0, 0), (0, 0, 2.3)], .03, B["cromo"], 8)
        l = .52; q.add([(0, -.03, 2.5 - l), (l, -.03, 2.5), (0, -.03, 2.5 + l), (-l, -.03, 2.5)], [(0, 1, 2, 3)], B["amarillo_s"])
        q.perfil([(-.05, 2.42), (-.05, 2.45), (-.05, 2.451)], -.3, .3, B["negro"])
        q.bola((0, -.04, 2.44), .17, B["negro"], 10, (1, .05, 1)); poner(q.mesh(), (4.75, y0 - 7, .1))


def trafico(B):
    me = coche(B)
    col = {"azul": (.03, .10, .24), "verde": (.24, .33, .18), "rojo": (.50, .06, .04), "blanco": (.62, .60, .54), "granate": (.20, .02, .02),
           "celeste": (.12, .36, .55), "naranja": (.72, .24, .04), "gris": (.35, .40, .45), "ama": (.80, .36, .03)}
    ms = {k: mat("p_" + k, c, .28, coat=.6) for k, c in col.items()}
    der = [(3.0, "azul"), (29.5, "blanco"), (56.5, "granate"), (95.5, "gris"), (150, "celeste"), (168, "rojo"), (190, "verde")]
    izq = [(5, "verde"), (24, "rojo"), (32, "azul"), (59, "celeste"), (65, "blanco"), (90, "naranja"), (105.5, "verde"),
           (122, "celeste"), (128.5, "blanco"), (138, "rojo"), (155, "gris"), (172, "blanco"), (200, "azul")]
    for lado, x, ry in ((der, 3.05, 0), (izq, -3.15, 0)):
        for y, c in lado:
            o = biselar(poner(me, (x, y, 0), (0, 0, R.uniform(-.015, .015))), .025)
            o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = ms[c]
    o = biselar(poner(me, (X_COCHE, Y_COCHE, 0)), .025)
    o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = ms["ama"]
    texto("¡AY!", .125, B["negro"], (X_COCHE, Y_COCHE - .068, .658), (math.pi / 2, 0, 0))
    # contenedores y buzón junto al choque
    for y, m in ((Y_COCHE - 4.6, B["cont_v"]), (Y_COCHE - 3.7, B["cont_a"])):
        p = Pieza("cont"); p.add([(-.25, -.28, 0), (.25, -.28, 0), (.25, .28, 0), (-.25, .28, 0), (-.32, -.36, 1), (.32, -.36, 1), (.32, .36, 1), (-.32, .36, 1)],
                                 [(0, 3, 2, 1), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
        p.caja((0, 0, 1.03), (.7, .78, .07), m); biselar(poner(p.mesh(), (4.95, y, .12)), .02)
    p = Pieza("boca"); r = B["rojo_b"]; p.tubo([(0, 0, 0), (0, 0, .5), (0, 0, .62), (0, 0, .7)], [.12, .12, .1, .03], r, 14)
    p.tubo([(-.19, 0, .42), (.19, 0, .42)], .06, r, 10); poner(p.mesh(), (4.75, Y4 + 1.6, .12))


# ---------- bici y manos ----------
def mano_agarre(s, B, padre):
    """Mano cerrada sobre el manillar. s=1 derecha, -1 izquierda."""
    p = Pieza("mano"); m = B["piel"]; X = .262
    f = lambda x, y, z: (s * (X + x), y, z)
    muneca = f(.012, -.085, .022)
    for i, dx in enumerate((-.034, -.0115, .0115, .033)):
        k = (.004, .010, .006, -.004)[i]
        a, b, c, d = f(dx, .012 + k, .040), f(dx, .043 + k, .020), f(dx, .036, -.012), f(dx, .004, -.026)
        p.capsula(a, b, .0125, .0112, m); p.capsula(b, c, .0112, .0102, m); p.capsula(c, d, .0102, .0095, m)
        p.capsula(f(dx * .75 + .004, -.055, .030), a, .017, .0135, m)
    p.capsula(f(-.022, -.06, .02), f(-.052, -.022, .012), .016, .0135, m); p.capsula(f(-.052, -.022, .012), f(-.056, .010, -.006), .0125, .0105, m)
    p.capsula(f(-.012, -.055, .02), muneca, .022, .024, m); p.capsula(f(.022, -.05, .02), muneca, .020, .024, m)
    p.capsula(muneca, f(.10, -.33, -.10), .0245, .040, m)
    return alisar(poner(p.mesh(), padre=padre), .0035, 5)


def mano_abierta(s, B, nombre="abierta"):
    p = Pieza(nombre); m = B["piel"]
    for i, (dx, l, ab) in enumerate(((-.036, .072, -.20), (-.012, .080, -.05), (.012, .074, .10), (.035, .058, .28))):
        a = Vector((dx, .088 - abs(dx) * .15, .004)); d = Vector((math.sin(ab), math.cos(ab), .10))
        b = a + d * l * .52; c = b + Vector((d.x, d.y, -.30)) * l * .32; e = c + Vector((d.x, d.y * .9, -.65)) * l * .25
        p.capsula((dx * .55, .0, 0), a, .019, .0135, m); p.capsula(a, b, .0118, .0108, m); p.capsula(b, c, .0106, .0098, m); p.capsula(c, e, .0098, .0086, m)
    p.capsula((-.018, .015, -.002), (-.052, .045, -.012), .018, .0145, m); p.capsula((-.052, .045, -.012), (-.074, .078, -.020), .0130, .0105, m)
    p.capsula((0, -.02, 0), (.004, -.38, -.03), .0255, .043, m)
    o = alisar(poner(p.mesh()), .0036, 5)
    if s < 0:
        for v in o.data.vertices: v.co.x *= -1
        o.data.flip_normals()
    return o


def bici(B):
    e = bpy.data.objects.new("bici", None); C.objects.link(e)
    man = bpy.data.objects.new("manillar", None); C.objects.link(man); man.parent = e; man.location = (0, .43, 1.0)
    p = Pieza("manillar_m"); met, neg = B["cromo"], B["negro"]
    p.tubo([(-.33, -.03, 0), (-.20, -.012, .004), (-.11, 0, -.005), (-.05, .008, -.03), (.05, .008, -.03), (.11, 0, -.005), (.20, -.012, .004), (.33, -.03, 0)], .0128, met, 14)
    p.tubo([(0, .008, -.03), (0, -.075, -.075)], .019, neg, 14); p.tubo([(0, -.075, -.13), (0, -.075, -.045)], .024, neg, 16)
    p.tubo([(0, -.075, -.046), (0, -.075, -.040)], .017, met, 14); p.caja((0, .008, -.03), (.055, .05, .05), neg)
    for s in (-1, 1):
        g = B["puno"]; p.tubo([(s * .20, -.012, .004), (s * .345, -.033, 0)], .0185, g, 16); p.bola((s * .347, -.033, 0), .021, g, 8)
        for k in range(8):
            t = k / 8; p.tubo([(s * (.206 + .13 * t), -.013 - .018 * t, .003), (s * (.210 + .13 * t), -.0135 - .018 * t, .003)], .0205, g, 14)
        p.caja((s * .178, .004, -.004), (.032, .044, .036), neg)                       # soporte del freno
        p.tubo([(s * .172, .026, -.008), (s * .20, .068, -.014), (s * .315, .062, -.022)], [.0065, .0075, .006], met, 10)
        p.tubo(curva([(s * .160, .016, -.002), (s * .125, .075, .045), (s * .075, .115, .055), (s * .035, .115, .005), (s * .012, .06, -.12)]), .0031, neg, 8)
    # timbre, cuentakilómetros y faro
    p.tubo([(-.125, -.006, .008), (-.125, -.006, .020)], .024, neg, 18); p.bola((-.125, -.006, .020), .026, met, 14, (1, 1, .72))
    p.caja((.0, -.005, .012), (.058, .046, .018), neg); p.caja((0, -.005, .0225), (.046, .034, .002), B["pantalla"])
    p.tubo([(0, .03, -.052), (0, .072, -.052), (0, .096, -.050)], [.024, .036, .038], neg, 18); p.tubo([(0, .094, -.050), (0, .099, -.050)], .034, B["lampara"], 18)
    p.caja((.118, -.004, .012), (.026, .03, .03), B["rojo_b"])
    biselar(poner(p.mesh(True), padre=man), .002, 1).data.polygons.foreach_set("use_smooth", [True] * len(p.f))
    texto_v = texto("43", .026, B["negro"], (0, -.005, .0242), (0, 0, 0), grosor=.0002); texto_v.parent = man
    for s in (-1, 1): mano_agarre(s, B, man)
    # cuadro, horquilla y rueda
    p = Pieza("cuadro"); r = B["cuadro"]
    p.tubo([(0, .355, .93), (0, .42, .72)], .026, r, 16); p.tubo([(0, .37, .88), (0, -.28, .78)], .021, r, 14); p.tubo([(0, .40, .76), (0, -.18, .32)], .025, r, 14)
    p.tubo([(0, -.18, .30), (0, -.32, .86)], .02, r, 14); p.caja((0, -.36, .93), (.15, .26, .06), neg)
    p.caja((0, .43, .725), (.15, .05, .05), r)
    for s in (-1, 1): p.tubo([(s * .062, .43, .72), (s * .060, .50, .50), (s * .055, .62, .345)], [.017, .014, .011], r, 12)
    biselar(poner(p.mesh(True), padre=e), .003, 1)
    ru = Pieza("rueda"); n = 48; rr = .335
    circ = lambda rad, x=0: [(x, math.cos(2 * math.pi * k / n) * rad, math.sin(2 * math.pi * k / n) * rad) for k in range(n + 1)]
    ru.tubo(circ(rr), .024, B["goma"], 12, False); ru.tubo(circ(rr - .03), .011, met, 8, False); ru.tubo([(-.05, 0, 0), (.05, 0, 0)], .02, met, 12)
    for k in range(28):
        a = 2 * math.pi * k / 28; s = 1 if k % 2 else -1
        ru.tubo([(s * .028, math.cos(a + .3 * s) * .02, math.sin(a + .3 * s) * .02), (0, math.cos(a) * .31, math.sin(a) * .31)], .0014, met, 5)
    for k in range(40):   # tacos
        a = 2 * math.pi * k / 40; ru.caja((0, math.cos(a) * (rr + .022), math.sin(a) * (rr + .022)), (.03, .012, .012), B["goma"])
    rd = poner(ru.mesh(True), (0, .62, .345), padre=e)
    tr = poner(rd.data, (0, -.45, .345), padre=e)
    return e, man, (rd, tr)


def cuerpo_sombra(B):
    """Solo proyecta sombra."""
    p = Pieza("cuerpo"); m = B["piel"]
    p.bola((0, 0, 0), .13, m); p.capsula((0, -.05, -.25), (0, -.25, -.75), .17, .14, m)
    for s in (-1, 1):
        p.capsula((s * .18, -.05, -.22), (s * .33, .10, -.02), .055, .05, m); p.capsula((s * .33, .1, -.02), (s * .36, .22, .26), .045, .05, m)
        p.capsula((s * .1, -.28, -.8), (s * .17, -.2, -1.2), .085, .065, m); p.capsula((s * .17, -.2, -1.2), (s * .2, -.5, -1.55), .06, .05, m)
    o = poner(p.mesh()); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    return o


def movil(B, cam, img):
    e = bpy.data.objects.new("movil", None); C.objects.link(e); e.parent = cam
    p = Pieza("carcasa"); p.caja((0, 0, 0), (.0775, .163, .008), B["negro"])
    biselar(poner(p.mesh(), padre=e), .0035, 3)
    m = bpy.data.materials.new("pantalla_m"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img); em = nt.nodes.new("ShaderNodeEmission"); em.inputs[1].default_value = 1.15
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(t.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], o.inputs[0])
    w, h = .0355, .0785
    me = malla("pant", [(-w, -h, .0043), (w, -h, .0043), (w, h, .0043), (-w, h, .0043)], [(0, 1, 2, 3)], [m])
    uv = me.uv_layers.new(); [setattr(uv.data[i], "uv", c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    poner(me, padre=e)
    p = Pieza("mano_movil"); k = B["piel"]
    for i, y in enumerate((.034, .011, -.012, -.034)):
        p.capsula((.022, y - .008, -.030), (-.036, y - .002, -.024), .0125, .0115, k); p.capsula((-.036, y - .002, -.024), (-.0475, y, -.006), .0104, .0092, k)
        p.capsula((-.0475, y, -.006), (-.0350, y + .002, .0110), .0092, .0078, k)
        p.capsula((.022, y - .008, -.030), (.035, -.075, -.034), .017, .024, k)
    p.capsula((.035, -.07, -.030), (.054, -.03, -.014), .019, .0145, k); p.capsula((.054, -.03, -.014), (.050, .004, .008), .0135, .0115, k); p.capsula((.050, .004, .008), (.034, .020, .0125), .0112, .0092, k)
    p.capsula((.036, -.075, -.034), (.095, -.36, -.06), .026, .044, k)
    alisar(poner(p.mesh(), padre=e), .0032, 5)
    return e


# ---------- movimiento ----------
def suav(a, b, t):
    t = max(0, min(1, (t - a) / (b - a))); return t * t * (3 - 2 * t)


def salto(t, t0, dur, h):
    u = (t - t0) / dur
    return 4 * h * u * (1 - u) if 0 < u < 1 else 0


def golpe(t, t0, amp, frec=5.5, am=7):
    return amp * math.exp(-am * (t - t0)) * math.sin(2 * math.pi * frec * (t - t0)) if t > t0 else 0


def estado(t):
    """Segundo del vídeo -> cámara (x,y,z,cabeceo,alabeo,giro), bici (y,z,cabeceo) y modo."""
    if t >= T_CIERRE: t -= FIN          # vuelve al arranque: bucle perfecto
    y = V * t
    vib = .004 * math.sin(t * 41) + .003 * math.sin(t * 67 + 1)
    bz = vib; bp = 0
    cz = 1.55 + .012 * math.sin(t * 7.1); cp = -12.4 + .35 * math.sin(t * 5.3); al = .5 * math.sin(t * 3.7); cx = .03 * math.sin(t * 2.1)
    a = T_BAD
    bz += golpe(t, a[0], .018); cz += golpe(t, a[0] + .04, -.02); cp += golpe(t, a[0] + .02, .7)
    # 10 cm: salto corto
    bz += salto(t, a[1] - .02, .46, .24) + golpe(t, a[1] + .44, -.03); cz += salto(t, a[1] + .01, .54, .33) + golpe(t, a[1] + .52, -.05, 2.2, 6); cp -= 7 * math.sin(math.pi * suav(a[1], a[1] + .50, t))
    bp += 5 * math.sin(math.pi * suav(a[1] - .04, a[1] + .46, t)); cp += golpe(t, a[1] + .46, 3.5, 1.7, 5)
    # 25 cm: vuelo largo, el ciclista se despega del sillín
    bz += salto(t, a[2] - .03, 1.26, 1.25) + golpe(t, a[2] + 1.23, -.05); cz += salto(t, a[2] + .0, 1.25, 1.38) + golpe(t, a[2] + 1.25, -.05, 1.9, 5.5)
    u = (t - a[2]) / 1.26
    if 0 < u < 1: bp += 5 * math.sin(2 * math.pi * u); cp -= 13 * math.sin(math.pi * u); al += 3 * math.sin(math.pi * u)
    cp += golpe(t, a[2] + 1.28, 3.5, 1.6, 5)
    modo, by, gz = "bici", y, 0
    if t > a[3]:                          # 50 cm: sale despedido
        modo = "vuelo"; d = t - a[3]; D = T_CHOQUE - a[3]; u = d / D
        by = Y4 + .5 * (1 - math.exp(-9 * d)); bp = -40 * suav(0, .3, d); bz = .25 * suav(0, .2, d)
        y = Y4 + (Y_COCHE - .42 - Y4) * u; cx = (X_COCHE - .15) * suav(0, 1, u) ; cz = 1.55 + 6.1 * d * .55 - .5 * 4.75 * d * d
        cp = -12.4 - 15 * suav(0, .25, u) + 10 * suav(.55, 1, u); al = -9 * suav(.05, .6, u); gz = -3 * math.sin(math.pi * u)
    return (cx, y, cz, cp, al, gz), (by, bz, bp), modo


def montar(img):
    global C
    bpy.ops.wm.read_factory_settings(use_empty=True)
    C = bpy.context.scene.collection
    B = dict(
        asfalto=mat("asfalto", (.125, .125, .132), .92, textura="ruido", esc=1.7, mezcla=.22), cesped=mat("cesped", (.10, .23, .028), .95, textura="ruido", esc=3, mezcla=.35),
        hormigon=mat("hormigon", (.50, .48, .45), .9, textura="ruido", esc=4, mezcla=.1), junta=mat("junta", (.2, .2, .2)), grieta=mat("grieta", (.025, .025, .028), 1),
        tronco=mat("tronco", (.13, .07, .04), .95, textura="ruido", esc=12), h_naranja=mat("hn", (.52, .17, .018), .7, textura="ruido", esc=1.4, mezcla=.45),
        h_amarilla=mat("ha", (.62, .34, .04), .7), h_verde=mat("hv", (.075, .22, .018), .7, textura="ruido", esc=1.4, mezcla=.45), seto=mat("seto", (.035, .11, .02), .95, textura="ruido", esc=14, mezcla=.6),
        trim=mat("trim", (.74, .73, .70), .6), vidrio=mat("vidrio", (.10, .14, .19), .12), contra=mat("contra", (.10, .11, .13), .7), puerta=mat("puerta", (.25, .05, .03), .5),
        ladrillo=mat("ladrillo", (.33, .10, .06), .9), teja_g=mat("teja_g", (.11, .11, .125), .9, textura="tablas", esc=4, mezcla=.4), teja_r=mat("teja_r", (.30, .10, .07), .9, textura="tablas", esc=4, mezcla=.4),
        pintura=mat("pintura", (.5, .5, .5), .28), cristal=mat("cristal", (.025, .04, .06), .06), cromo=mat("cromo", (.62, .64, .67), .22, 1), piloto=mat("piloto", (.55, .02, .015), .25, emi=.15),
        marcha=mat("marcha", (.7, .7, .7), .3), goma=mat("goma", (.018, .018, .02), .8), negro=mat("negro", (.02, .02, .024), .45), blanco=mat("blanco", (.80, .80, .78), .5),
        amarillo=mat("amarillo", (.80, .42, .03), .6, textura="ruido", esc=6, mezcla=.14), caucho=mat("caucho", (.022, .022, .025), .75), amarillo_s=mat("amarillo_s", (.85, .48, .02), .5),
        pintura_suelo=mat("pintura_suelo", (.62, .62, .60), .8, textura="ruido", esc=9, mezcla=.25), lampara=mat("lampara", (.85, .84, .78), .3, emi=.2),
        cont_v=mat("cont_v", (.02, .13, .07), .5), cont_a=mat("cont_a", (.02, .06, .20), .5), rojo_b=mat("rojo_b", (.55, .03, .02), .35), piel=mat("piel", (.56, .30, .20), .55, textura="ruido", esc=22, mezcla=.06),
        puno=mat("puno", (.03, .03, .035), .85), cuadro=mat("cuadro", (.60, .035, .02), .22, coat=.8), pantalla=mat("pantalla", (.42, .50, .40), .3))
    pi = next(n for n in B["piel"].node_tree.nodes if n.type == "BSDF_PRINCIPLED"); pi.inputs["Subsurface Weight"].default_value = .0
    cielo(); calle(B); badenes(B); trafico(B)
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); C.objects.link(cam)
    cd.sensor_fit = "VERTICAL"; cd.clip_start = .02; cd.clip_end = 700; bpy.context.scene.camera = cam
    e, man, ruedas = bici(B)
    vuelo = []
    for s in (-1, 1):
        o = mano_abierta(s, B); o.parent = cam; vuelo.append((s, o))
    sombra = cuerpo_sombra(B)
    mov = movil(B, cam, img)
    # hojas que caen en el plano final
    hj = Pieza("caen"); r = random.Random(3)
    return dict(cam=cam, bici=e, man=man, ruedas=ruedas, vuelo=vuelo, sombra=sombra, movil=mov)


def ver(o, si, f):
    for x in [o] + list(o.children_recursive):
        x.hide_render = not si; x.keyframe_insert("hide_render", frame=f)


def animar(o, f1, f2):
    """Claves en cada fotograma del tramo, con el modo y encuadre de cada uno."""
    cam = o["cam"]
    for f in range(f1, f2 + 1):
        t = f / FPS
        final = T_CHOQUE <= t < T_CIERRE
        if final:
            d = t - T_OJOS
            cam.location = (1.05 + .006 * math.sin(d * 5), Y_COCHE - 1.75, .50 + .008 * math.sin(d * 3.1))
            cam.rotation_euler = (math.radians(90 + 19 - 1.6 * d), math.radians(5), math.radians(-24)); cam.data.angle = math.radians(62)
            modo = "movil"
            vib = math.sin(d * 150) * (1 if (d * 1.55) % 1 < .62 else 0)      # vibra a tonos
            m = o["movil"]; sube = 1 - suav(-.1, .30, d)
            m.location = (-.012 + .0011 * vib, -.026 - .10 * sube, -.262); m.rotation_euler = (math.radians(-7 + 1.2 * math.sin(d * 4)), math.radians(9), math.radians(5 + .9 * vib))
            for c in ("location", "rotation_euler"): m.keyframe_insert(c, frame=f)
        else:
            (x, y, z, p, al, gz), (by, bz, bp), modo = estado(t)
            cam.location = (x, y, z); cam.data.angle = math.radians(90)
            cam.rotation_mode = "XYZ"
            q = Matrix.Rotation(math.radians(gz), 3, "Z") @ Matrix.Rotation(math.radians(90 + p), 3, "X") @ Matrix.Rotation(math.radians(al), 3, "Z")
            cam.rotation_euler = q.to_euler("XYZ", cam.rotation_euler)
            b = o["bici"]; b.location = (x * .8, by, bz); b.rotation_euler = (math.radians(bp), math.radians(-al * .5), 0)
            o["man"].rotation_euler = (0, 0, .018 * math.sin(t * 6.3))
            for w in o["ruedas"]:
                w.rotation_euler = (-(by / .357) % (2 * math.pi * 1000), 0, 0); w.keyframe_insert("rotation_euler", frame=f)
            b.keyframe_insert("location", frame=f); b.keyframe_insert("rotation_euler", frame=f); o["man"].keyframe_insert("rotation_euler", frame=f)
            o["sombra"].location = (x, y - .05, z); o["sombra"].keyframe_insert("location", frame=f)
            d = max(0, t - T_BAD[3])
            for s, h in o["vuelo"]:
                ag = .012 * math.sin(d * 11 + s); u = d / (T_CHOQUE - T_BAD[3])
                h.location = (s * (.205 - .02 * u) + ag * .5, -.085 + .10 * suav(.1, .8, u) + ag, -.40 - .05 * suav(0, .3, u))
                h.rotation_euler = (math.radians(-90 + 38 + 14 * math.sin(d * 9 + s)), math.radians(s * 14), math.radians(-s * (6 + 5 * math.sin(d * 7))))
                h.keyframe_insert("location", frame=f); h.keyframe_insert("rotation_euler", frame=f)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.keyframe_insert("lens", frame=f)
        ver(o["bici"], modo == "bici" or (modo == "vuelo" and t < T_BAD[3] + .06), f)
        for _, h in o["vuelo"]: ver(h, modo == "vuelo" and t > T_BAD[3] + .03, f)
        ver(o["movil"], modo == "movil", f); ver(o["sombra"], modo != "movil", f)


def main():
    a = argparse.ArgumentParser(); a.add_argument("salida"); a.add_argument("--frames"); a.add_argument("--rango"); a.add_argument("--parte", default="0/1")
    a.add_argument("--ancho", type=int, default=720); a.add_argument("--muestras", type=int, default=24); a.add_argument("--hilos", type=int, default=0)
    a.add_argument("--pantalla", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "pantalla.png"))
    o = a.parse_args(); os.makedirs(o.salida, exist_ok=True)
    if o.frames: fs = [int(x) for x in o.frames.split(",")]
    else:
        i, j = map(int, o.rango.split(":")); k, n = map(int, o.parte.split("/")); fs = [f for f in range(i, j) if f % n == k]
    fs = [f for f in fs if not (T_CHOQUE <= f / FPS < T_OJOS)]     # negro: no se calcula
    ob = montar(o.pantalla); hornear(); animar(ob, -1, TOTAL + 1)
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.render.fps = FPS
    s.render.resolution_x, s.render.resolution_y = o.ancho, o.ancho * 16 // 9
    c = s.cycles; c.device = "CPU"; c.samples = o.muestras; c.use_adaptive_sampling = True; c.adaptive_threshold = .05
    c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 1
    c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    s.render.use_persistent_data = True
    if o.hilos: s.render.threads_mode = "FIXED"; s.render.threads = o.hilos
    s.view_settings.view_transform = "AgX"; s.view_settings.look = "AgX - Medium High Contrast"; s.view_settings.exposure = .42
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 96
    for f in fs:
        r = os.path.join(o.salida, f"f{f:04d}.jpg")
        if os.path.exists(r): continue
        t = f / FPS
        # sin desenfoque en los cortes ni en el plano del móvil
        s.render.use_motion_blur = not (T_CHOQUE <= t < T_CIERRE + .04 or T_BAD[3] + .02 < t < T_BAD[3] + .08); s.render.motion_blur_shutter = .5
        s.frame_set(f); s.render.filepath = r; bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
