"""Fogata en foso V2 (Suesca) - modelo paramétrico para el visor.
Unidades mm, ejes IFC: origen centro del foso a nivel de piso terminado (grava),
entrada y lado bajo hacia -Y, z arriba. El visor usa (x, z, -y) en metros.
Fuentes: Decisiones (tema Fogata) vigentes al 05/12/2026 y resumen Fogata en Drive.
"""
import json, math
import numpy as np

# ---------------- parámetros
R_MURO = 1322          # cara interior del muro a nivel de piso (Fogata.dwg)
INCL = 45 / 120        # muro inclinado 45/120 (20,6°)
E_MURO = 120           # tolete en soga
H_ALTO, H_BAJO = 1200, 500   # alto del muro sobre piso, lado alto (+Y) y bajo (-Y)
ENTRADA = 1000         # hueco libre de la escalera
VIGA = (250, 350)      # viga ciclópea ancho x alto bajo el muro
GRAVA = 50

# fogón
BASE_D, BASE_TOP, BASE_E = 810, 25, 60   # base de tolete Ø81, cara superior a +2,5
EXT_D, EXT_E, EXT_H = 635, 2, 295        # lámina exterior HR 2 mm
INT_D, INT_E, INT_H = 585, 3, 230        # lámina interior inox 3 mm
BORDE = 350                              # borde superior de las láminas
BOCA_D = 540
PARR_Z, PARR_D, PARR_LUZ = 150, 19.05, 20
REM_E = 6.35                             # remate 1/4"
REM_ALA = 50                             # platina lateral del remate (supuesto)
MALLA_R, MALLA_PASO, MALLA_ALAMBRE = 357, 50, 4   # por dentro de las columnas (cara interior R359,6)
TUBO_AIRE = 60.3                         # 2"
SOMB_D = 100

# estructura de la mesa (tubo 1" cal 18, anillos según orden del rolador 2026-5823)
T1 = 25.4
R_ANI_INT = 770 / 2 - T1 / 2             # Ø77 exterior
R_ANI_EXT = 1020 / 2 - T1 / 2            # Ø102 exterior
R_COL = R_ANI_INT
COL_ANG = [-120, -60, 0, 60, 120, 180]   # entrada (-90°) queda entre dos columnas
TECA_TOP = 559                           # mesa +55,9 (plano Suesca fogata mesa V2, aprobado 12/12)
TECA_E, TECA_A = 18, 80
MESA_R0, MESA_R1 = 350, 550
N_MESA = 36                              # a cada 10°, uno sobre cada viga
CUNA_R = 514.6                           # la cuña va de la punta (R350) a R514,6; últimos 35 mm rectos
CUNA_PUNTA = 80 - 2 * 165 * math.tan(math.radians(5))
DADO = (200, 200, 300)
REM_MALLA_Z = 420

# banca (Fogata.dwg y planos de Andrés del 04/12)
AS_R0, AS_R1 = 903, 1403
AS_Z0, AS_Z1 = 381, 346                  # cara superior adelante / atrás
N_AS, N_ESP = 56, 44
T15 = 38.1                               # tubo 1½" del asiento
R_TAS = (1003, 1292)
ESP_Z0, ESP_Z1 = 408, 876
T_ESP = 25.4                             # redondo 1"
N_MARCOS = 7

# ---------------- utilidades
PARTS = []
COL = {'Terreno': '#9AA27A', 'Grava': '#BDB7AA', 'Concreto ciclópeo': '#A9A69E', 'Ladrillo tolete': '#A9532F',
       'Concreto (referencia)': '#B9B6AE', 'Teca': '#9A5B2E', 'Acero negro (pintado)': '#3D4246',
       'Hierro HR negro alta temperatura': '#2B2E31', 'Inox 304': '#B9C0C4', 'Hierro parrilla': '#2F3336',
       'Mortero': '#C9C3B6', 'Malla (material por definir)': '#C0392B', 'Hierro 1/4"': '#4A5055',
       'Tubo PVC/acero 2"': '#6B7378', 'Varilla roscada': '#8A9196'}

def v(p):  # IFC mm -> visor m
    return [round(p[0] / 1000, 4), round(p[2] / 1000, 4), round(-p[1] / 1000, 4)]

class Geo:
    def __init__(s): s.tri = []; s.edg = []
    def hexa(s, P, edges='all'):
        P = [np.array(p, float) for p in P]
        c = sum(P) / 8
        faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for f in faces:
            a, b, cc, d = (P[i] for i in f)
            for t in ((a, b, cc), (a, cc, d)):
                n = np.cross(t[1] - t[0], t[2] - t[0])
                if np.linalg.norm(n) < 1e-9: continue
                if np.dot(n, (t[0] + t[1] + t[2]) / 3 - c) < 0: t = (t[0], t[2], t[1])
                for q in t: s.tri += v(q)
        E = []
        if edges == 'all': E = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
        elif edges: E = edges
        for a, b in E: s.edg += v(P[a]) + v(P[b])
    def surf(s, A, B, C, up=True):
        A, B, C = (np.array(x, float) for x in (A, B, C))
        n = np.cross(B - A, C - A)
        if up and n[2] < 0: B, C = C, B
        for q in (A, B, C): s.tri += v(q)
    def line(s, a, b): s.edg += v(a) + v(b)

def add(geo, mod, cat, name, mat, corte, nota, ex=(0, 0, 0), cls='IfcBuildingElementPart', hidden=False):
    PARTS.append({'mod': mod, 'cat': cat, 'name': name, 'cls': cls, 'mat': mat, 'color': COL[mat], 'corte': corte,
                  'nota': nota, 'ex': list(ex), 'hidden': hidden, 'tri': geo.tri, 'edges': geo.edg, 'mk': []})

def pol(r, a, z): return (r * math.cos(a), r * math.sin(a), z)
rad = math.radians

def sweep_rect(g, a0, a1, r_in, r_out, z0, z1, n=None, caps=True, zfun=None):
    """Sección rectangular barrida en arco (anillos, láminas, tubos rolados)."""
    if n is None: n = max(2, int(abs(a1 - a0) / rad(7.5)))
    full = abs(abs(a1 - a0) - 2 * math.pi) < 1e-6
    for k in range(n):
        A, B = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        za = zfun(A) if zfun else (z0, z1); zb = zfun(B) if zfun else (z0, z1)
        P = [pol(r_in, A, za[0]), pol(r_out, A, za[0]), pol(r_out, B, zb[0]), pol(r_in, B, zb[0]),
             pol(r_in, A, za[1]), pol(r_out, A, za[1]), pol(r_out, B, zb[1]), pol(r_in, B, zb[1])]
        E = [(1, 2), (5, 6), (0, 3), (4, 7)]
        if caps and not full and k == 0: E += [(0, 1), (1, 5), (5, 4), (4, 0)]
        if caps and not full and k == n - 1: E += [(3, 2), (2, 6), (6, 7), (7, 3)]
        g.hexa(P, E)

def beam(g, p, q, w, h=None, up=(0, 0, 1)):
    """Tubo cuadrado / pieza prismática entre dos puntos."""
    h = h or w
    p, q = np.array(p, float), np.array(q, float)
    d = q - p; d /= np.linalg.norm(d)
    u = np.array(up, float)
    if abs(np.dot(u, d)) > .99: u = np.array([1, 0, 0.])
    s = np.cross(d, u); s /= np.linalg.norm(s); u = np.cross(s, d)
    o = [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]
    P = [p + s*a + u*b for a, b in o] + [q + s*a + u*b for a, b in o]
    g.hexa(P)

def rod(g, p, q, d, n=8):
    p, q = np.array(p, float), np.array(q, float)
    ax = q - p; ax /= np.linalg.norm(ax)
    u = np.array([0, 0, 1.]) if abs(ax[2]) < .9 else np.array([1, 0, 0.])
    s = np.cross(ax, u); s /= np.linalg.norm(s); u = np.cross(s, ax)
    for k in range(n):
        a, b = 2*math.pi*k/n, 2*math.pi*(k+1)/n
        ca, cb = (s*math.cos(a)+u*math.sin(a))*d/2, (s*math.cos(b)+u*math.sin(b))*d/2
        P = [p, p + ca, p + cb, p, q, q + ca, q + cb, q]
        for t in ((P[0], P[1], P[2]), (P[4], P[6], P[5]), (P[1], P[5], P[6]), (P[1], P[6], P[2])):
            for x in t: g.tri += v(x)
        g.line(p + ca, q + ca) if k % 4 == 0 else None
        g.line(p + ca, p + cb); g.line(q + ca, q + cb)

def rod_arc(g, R, z, a0, a1, d, n=None):
    if n is None: n = max(4, int(abs(a1 - a0) / rad(6)))
    pts = [pol(R, a0 + (a1 - a0) * k / n, z) for k in range(n + 1)]
    for a, b in zip(pts, pts[1:]): rod(g, a, b, d, 6)

# ---------------- terreno y foso (referencia)
a_t = H_ALTO - (H_ALTO - H_BAJO) / 2  # nivel en el eje, se recalcula abajo
r_hi = R_MURO + INCL * H_ALTO; r_lo = R_MURO + INCL * H_BAJO
b_t = (H_ALTO - H_BAJO) / (r_hi + r_lo); a_t = H_ALTO - b_t * r_hi
zt = lambda x, y: a_t + b_t * y
def r_top(a):  # radio donde la cara interior del muro corta el terreno
    return (R_MURO + INCL * a_t) / (1 - INCL * b_t * math.sin(a))
half = math.asin((ENTRADA / 2) / R_MURO)
ENT = -math.pi / 2

CANAL = (ENTRADA/2 + E_MURO, -1950)   # corte del terreno para la escalera: |x| < 620 y y > -1950
def en_canal(x, y): return abs(x) < CANAL[0] and CANAL[1] < y < 0
g = Geo(); N = 360; R_OUT = 4800
DR = [0, 40, 100, 200, 350, 550, 800, 1100, 1500, 2000, 2600, 3300]
for k in range(N):
    A, B = 2*math.pi*k/N, 2*math.pi*(k+1)/N
    r0a = r_top(A) + E_MURO / math.cos(math.atan(INCL)); r0b = r_top(B) + E_MURO / math.cos(math.atan(INCL))
    ra = [min(r0a + d, R_OUT) for d in DR] + [R_OUT]; rb = [min(r0b + d, R_OUT) for d in DR] + [R_OUT]
    for j in range(len(ra) - 1):
        if ra[j] >= R_OUT: break
        q = [pol(ra[j], A, 0), pol(rb[j], B, 0), pol(rb[j+1], B, 0), pol(ra[j+1], A, 0)]
        cx = sum(p[0] for p in q)/4; cy = sum(p[1] for p in q)/4
        if en_canal(cx, cy): continue
        q = [(p[0], p[1], zt(p[0], p[1])) for p in q]
        g.surf(q[0], q[2], q[1]); g.surf(q[0], q[3], q[2])
    g.line(*[(p[0], p[1], zt(p[0], p[1])) for p in (pol(R_OUT, A, 0), pol(R_OUT, B, 0))])
add(g, 'Foso (referencia)', 'Terreno', 'Terreno natural', 'Terreno',
    f'Pendiente {b_t*100:.1f} % · +{a_t/10:.1f} en el eje', 'Plano Fogata.dwg: muro 120 en el lado alto y 50 en el lado bajo sobre el piso. Lado bajo hacia la entrada.',
    ex=(0, 0, -700), cls='IfcGeographicElement')

g = Geo()
for k in range(72):
    A, B = 2*math.pi*k/72, 2*math.pi*(k+1)/72
    g.hexa([pol(BASE_D/2, A, -GRAVA), pol(R_MURO, A, -GRAVA), pol(R_MURO, B, -GRAVA), pol(BASE_D/2, B, -GRAVA),
            pol(BASE_D/2, A, 0), pol(R_MURO, A, 0), pol(R_MURO, B, 0), pol(BASE_D/2, B, 0)], [(1, 2), (5, 6), (4, 7)])
add(g, 'Foso (referencia)', 'Piso', 'Grava 5 cm sobre fondo apisonado', 'Grava', f'Anillo R{BASE_D//2}–R{R_MURO} × 50',
    'Piso terminado = nivel 0.', ex=(0, 0, -260))

g = Geo()
sweep_rect(g, ENT + half, ENT + 2*math.pi - half, R_MURO - 20, R_MURO - 20 + VIGA[0], -GRAVA - VIGA[1], -GRAVA)
add(g, 'Foso (referencia)', 'Cimentación', 'Viga ciclópea bajo el muro', 'Concreto ciclópeo', '250 × 350',
    'Referencia, bajo el piso.', ex=(0, 0, -400))

g = Geo(); n = 90
a0, a1 = ENT + half, ENT + 2*math.pi - half
for k in range(n):
    A, B = a0 + (a1-a0)*k/n, a0 + (a1-a0)*(k+1)/n
    def sec(a):
        ztop = zt(*pol(r_top(a), a, 0)[:2])
        return [pol(R_MURO, a, -GRAVA), pol(R_MURO + E_MURO, a, -GRAVA),
                pol(R_MURO + E_MURO + INCL*ztop, a, ztop), pol(R_MURO + INCL*ztop, a, ztop)]
    sa, sb = sec(A), sec(B)
    E = [(0, 4), (3, 7), (2, 6)]
    if k == 0: E += [(0, 1), (1, 2), (2, 3), (3, 0)]
    if k == n-1: E += [(4, 5), (5, 6), (6, 7), (7, 4)]
    g.hexa([sa[0], sa[1], sb[1], sb[0], sa[3], sa[2], sb[2], sb[3]], [(0,3),(4,7),(5,6),(1,2)] + ([(0,1),(1,5),(5,4),(4,0)] if k == 0 else []) + ([(3,2),(2,6),(6,7),(7,3)] if k == n-1 else []))
add(g, 'Foso (referencia)', 'Muro', 'Muro de tolete inclinado 45/120', 'Ladrillo tolete',
    f'Soga 12 · cara interior R{R_MURO} a piso · alto {H_ALTO} (lado alto) a {H_BAJO} (lado bajo)',
    'Plano Fogata.dwg. Hueco libre de entrada 1,00 en el lado bajo.', ex=(0, 0, 0))

# escalera
z_ent = zt(0, -r_top(ENT)); nst = max(2, round(z_ent / 170)); h_st = z_ent / nst
for i in range(1, nst + 1):
    g = Geo(); y0 = -(R_MURO - 60 + (i-1) * 280); y1 = y0 - 280
    g.hexa([(-500, y0, (i-1)*h_st), (500, y0, (i-1)*h_st), (500, y1, (i-1)*h_st), (-500, y1, (i-1)*h_st),
            (-500, y0, i*h_st), (500, y0, i*h_st), (500, y1, i*h_st), (-500, y1, i*h_st)])
    add(g, 'Foso (referencia)', 'Escalera', f'Escalón {i}', 'Concreto (referencia)', f'100 × 28 · nivel +{i*h_st/10:.1f}',
        f'Referencia. {nst} contrahuellas de {h_st/10:.1f} hasta el terreno (+{z_ent/10:.1f}).', ex=(0, -400, -150))

for sgn, nm in ((-1, 'izq'), (1, 'der')):
    g = Geo(); x0, x1 = sgn*500, sgn*(500 + E_MURO)
    ys = [-R_MURO - 40 - 60*i for i in range(12)]
    for ya, yb in zip(ys, ys[1:]):
        za, zb = zt(0, ya), zt(0, yb)
        g.hexa([(x0, ya, -GRAVA), (x1, ya, -GRAVA), (x1, yb, -GRAVA), (x0, yb, -GRAVA), (x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)],
               [(4, 7), (5, 6), (0, 3), (1, 2)])
    add(g, 'Foso (referencia)', 'Escalera', f'Muro lateral escalera {nm}', 'Ladrillo tolete', 'Tolete en soga',
        'Contiene el terreno a los lados de la escalera.', ex=(sgn*300, -400, 0))

# ---------------- fogón
g = Geo(); sweep_rect(g, 0, 2*math.pi, 0, BASE_D/2, BASE_TOP - BASE_E, BASE_TOP, n=48)
add(g, 'Fogón', 'Base', 'Base de tolete Ø81', 'Ladrillo tolete', f'Ø{BASE_D} · cara superior +{BASE_TOP/10:g}',
    'Tolete supuesto 24,5 × 12 × 6, por confirmar.', ex=(0, 0, -150))
g = Geo(); sweep_rect(g, 0, 2*math.pi, TUBO_AIRE/2 + 2, INT_D/2 - INT_E, BASE_TOP, BASE_TOP + 25, n=48)
add(g, 'Fogón', 'Base', 'Sobrepiso de mortero (cenicero)', 'Mortero', 'Liso, más alto alrededor del tubo, pendiente hacia afuera',
    'Con ranura pequeña de desagüe hacia afuera.', ex=(0, 0, -100))

g = Geo(); sweep_rect(g, 0, 2*math.pi, EXT_D/2 - EXT_E, EXT_D/2, BORDE - EXT_H, BORDE, n=64)
add(g, 'Fogón', 'Láminas', 'Lámina exterior', 'Hierro HR negro alta temperatura', f'Desarrollo 1.989 × {EXT_H} · HR 2 mm',
    f'Ø{EXT_D}. Ranura corrida de 2 cm abajo, sobre 6 apoyos. Pintura negra de alta temperatura. Cilindro pedido el 04/12: medida exacta por confirmar.',
    ex=(0, 0, 250))
g = Geo(); sweep_rect(g, 0, 2*math.pi, INT_D/2 - INT_E, INT_D/2, BORDE - INT_H, BORDE, n=64)
add(g, 'Fogón', 'Láminas', 'Lámina interior', 'Inox 304', f'Desarrollo 1.847 × {INT_H} · inox 3 mm',
    f'Ø{INT_D}. 36 muescas 15 × 10 en el borde superior (aire secundario). Va sobre patas, suelta de la exterior.',
    ex=(0, 0, 450))
for k in range(6):
    g = Geo(); a = rad(30 + 60*k); r = EXT_D/2 - 20
    beam(g, pol(r, a, BASE_TOP + 25), pol(r, a, BORDE - EXT_H), 30, 30)
    add(g, 'Fogón', 'Apoyos', f'Apoyo lámina exterior {k+1}', 'Acero negro (pintado)', 'Platina 30 mm · deja 2 cm de ranura',
        'Supuesto: tacos bajo la lámina exterior.', ex=(0, 0, 100))
g = Geo(); sweep_rect(g, 0, 2*math.pi, BOCA_D/2, EXT_D/2 + REM_E, BORDE, BORDE + REM_E, n=64)
sweep_rect(g, 0, 2*math.pi, EXT_D/2, EXT_D/2 + REM_E, BORDE - REM_ALA, BORDE, n=64)
add(g, 'Fogón', 'Remate', 'Remate superior (anillo + platina lateral)', 'Hierro 1/4"', f'Anillo Ø{BOCA_D}–Ø{EXT_D+2*REM_E:.0f} + platina lateral {REM_ALA} · 1/4"',
    'Dos piezas soldadas, mandadas a hacer el 04/12. Medidas exactas por confirmar (aquí: boca Ø54 y ala de 5 cm supuesta).', ex=(0, 0, 650))

ri = INT_D/2 - INT_E - 5; pitch = PARR_D + PARR_LUZ; nb = int(2*ri // pitch)
for i in range(nb):
    x = -ri + pitch/2 + i*pitch + (2*ri - nb*pitch)/2
    L = 2*math.sqrt(max(ri*ri - x*x, 0)); g = Geo()
    rod(g, (x, -L/2, PARR_Z), (x, L/2, PARR_Z), PARR_D)
    add(g, 'Fogón', 'Parrilla', f'Varilla parrilla {i+1}', 'Hierro parrilla', f'Varilla 3/4" × {L:.0f}',
        'Luz 2 cm. Pintura de alta temperatura. Se levanta para sacar la ceniza.', ex=(0, 0, 350))
g = Geo(); sweep_rect(g, 0, 2*math.pi, ri - 20, ri, PARR_Z - PARR_D/2 - 25, PARR_Z - PARR_D/2, n=48)
add(g, 'Fogón', 'Parrilla', 'Aro de la parrilla', 'Hierro parrilla', f'Platina 1" × 1/8" rolada Ø{2*ri:.0f}', 'Supuesto: aro que recibe las varillas.', ex=(0, 0, 330))

g = Geo(); rod(g, (0, 0, -207), (0, 0, 90), TUBO_AIRE, 12); rod(g, (0, 0, -207), (-140, 0, -207), TUBO_AIRE, 12)
add(g, 'Aire primario', 'Ducto', 'Tramo vertical del tubo de aire', 'Tubo PVC/acero 2"', 'Ø2" en el centro exacto',
    'Aún no está hecho: sube en el centro exacto del fogón y empata con el tubo enterrado.', ex=(0, 0, -260))
g = Geo(); rod(g, (0, 0, -250), (0, -(R_MURO + 900), -250 - 0.06*(R_MURO+900)), TUBO_AIRE, 12)
add(g, 'Aire primario', 'Ducto', 'Tubo de aire 2"', 'Tubo PVC/acero 2"', 'Ø2" enterrado + tramo vertical en el centro',
    'Enterrado ya construido; sale por el lado bajo. El tramo vertical aún no está hecho y sube en el centro exacto.', ex=(0, 0, -260))
g = Geo(); sweep_rect(g, 0, 2*math.pi, 0, SOMB_D/2, 95, 100, n=24)
for k in range(4): beam(g, pol(TUBO_AIRE/2 - 3, rad(90*k+45), 90), pol(TUBO_AIRE/2 - 3, rad(90*k+45), 95), 4, 4)
add(g, 'Aire primario', 'Ducto', 'Sombrerete del tubo de aire', 'Inox 304', f'Disco Ø{SOMB_D}', 'Supuesto del 05/12: sombrerete inox Ø100.', ex=(0, 0, 300))

# malla
g = Geo(); nv = round(2*math.pi*MALLA_R / MALLA_PASO); z0m, z1m = BASE_TOP + 30, REM_MALLA_Z - T1/2
for k in range(nv):
    a = 2*math.pi*k/nv
    g.hexa([pol(MALLA_R - 2, a - .004, z0m), pol(MALLA_R + 2, a - .004, z0m), pol(MALLA_R + 2, a + .004, z0m), pol(MALLA_R - 2, a + .004, z0m),
            pol(MALLA_R - 2, a - .004, z1m), pol(MALLA_R + 2, a - .004, z1m), pol(MALLA_R + 2, a + .004, z1m), pol(MALLA_R - 2, a + .004, z1m)], None)
zz = z0m
while zz <= z1m + 1:
    sweep_rect(g, 0, 2*math.pi, MALLA_R - 2, MALLA_R + 2, zz - 2, zz + 2, n=48, caps=False); zz += MALLA_PASO
add(g, 'Fogón', 'Malla', 'Malla de protección', 'Malla (material por definir)', 'Huecos 5 × 5 · R357, a 4 cm de la lámina exterior',
    'Por dentro de las columnas: con los anillos Ø77 ext la cara interior de la columna queda a R359,6, así que la malla no cabe a 5 cm. Material y alambre por definir.', ex=(0, 0, 150))

# ---------------- estructura de la mesa
for k, ang in enumerate(COL_ANG):
    g = Geo(); a = rad(ang)
    g.hexa([(pol(R_COL, a, 0)[0] + dx, pol(R_COL, a, 0)[1] + dy, -GRAVA - DADO[2]) for dx, dy in ((-100, -100), (100, -100), (100, 100), (-100, 100))] +
           [(pol(R_COL, a, 0)[0] + dx, pol(R_COL, a, 0)[1] + dy, -GRAVA) for dx, dy in ((-100, -100), (100, -100), (100, 100), (-100, 100))])
    add(g, 'Estructura mesa', 'Anclaje', f'Dado de concreto {k+1}', 'Concreto (referencia)', '20 × 20 × 30', 'Uno bajo cada varilla roscada.', ex=(0, 0, -500))
    g = Geo(); rod(g, pol(R_COL, a, -GRAVA - 250), pol(R_COL, a, T1 + 10), 9.5, 6)
    add(g, 'Estructura mesa', 'Anclaje', f'Varilla roscada {k+1}', 'Varilla roscada', '3/8" con tuerca', 'Ancla el anillo base al dado.', ex=(0, 0, -350))
z_ring_top = TECA_TOP - TECA_E; z_ring_bot = z_ring_top - T1
g = Geo(); sweep_rect(g, 0, 2*math.pi, R_ANI_INT - T1/2, R_ANI_INT + T1/2, 0, T1, n=64)
add(g, 'Estructura mesa', 'Anillos', 'Anillo base', 'Acero negro (pintado)', 'Tubo 1" cal 18 rolado Ø77 ext',
    'Orden del rolador 2026-5823. Anclado con varilla roscada 3/8".', ex=(0, 0, -200))
for k, ang in enumerate(COL_ANG):
    g = Geo(); a = rad(ang)
    beam(g, pol(R_COL, a, T1), pol(R_COL, a, z_ring_bot), T1, T1, up=(math.cos(a), math.sin(a), 0))
    add(g, 'Estructura mesa', 'Columnas', f'Columna {k+1}', 'Acero negro (pintado)', f'Tubo 1" cal 18 × {z_ring_bot - T1:.0f}',
        'Giradas: la entrada queda entre dos columnas. Sostienen también la malla.', ex=(0, 0, 0))
    g = Geo(); beam(g, pol(R_ANI_INT + T1/2, a, z_ring_bot + T1/2), pol(R_ANI_EXT - T1/2, a, z_ring_bot + T1/2), T1, T1)
    add(g, 'Estructura mesa', 'Vigas', f'Viga {k+1}', 'Acero negro (pintado)', f'Tubo 1" cal 18 × {R_ANI_EXT - R_ANI_INT - T1:.0f}',
        'Une el anillo interior con el exterior sobre cada columna.', ex=(0, 0, 150))
for nm, R in (('Anillo mesa interior', R_ANI_INT), ('Anillo mesa exterior', R_ANI_EXT)):
    g = Geo(); sweep_rect(g, 0, 2*math.pi, R - T1/2, R + T1/2, z_ring_bot, z_ring_top, n=64)
    add(g, 'Estructura mesa', 'Anillos', nm, 'Acero negro (pintado)', f'Tubo 1" cal 18 rolado Ø{(R + T1/2)*2/10:.0f} ext',
        'Medida exterior de la orden 2026-5823 (sin corregir).', ex=(0, 0, 200))
for k in range(6):
    g = Geo(); a0, a1 = rad(COL_ANG[k]) + T1/2/R_COL, rad(COL_ANG[k] + 60) - T1/2/R_COL
    sweep_rect(g, a0, a1, R_COL - T1/2, R_COL + T1/2, REM_MALLA_Z - T1/2, REM_MALLA_Z + T1/2, n=10)
    add(g, 'Estructura mesa', 'Remate malla', f'Remate malla {k+1}', 'Acero negro (pintado)', 'Tubo 1" rolado Ø77 ext, tramo entre columnas',
        'Propuesta del 04/12: 6 tramos bajo las vigas; altura por confirmar.', ex=(0, 0, 80))

# mesa
g = Geo(); sweep_rect(g, 0, 2*math.pi, MESA_R0, MESA_R1, z_ring_top - 2, z_ring_top, n=72)
add(g, 'Mesa', 'Pantalla', 'Pantalla HR bajo la teca', 'Hierro HR negro alta temperatura', f'Anillo R{MESA_R0}–R{MESA_R1} · 2 mm',
    'Supuesto del 05/12: protege la teca del calor.', ex=(0, 0, 350), hidden=True)
g = Geo(); sweep_rect(g, 0, 2*math.pi, MESA_R1, MESA_R1 + 3.2, z_ring_top - 38.1 + TECA_E, TECA_TOP, n=72)
add(g, 'Mesa', 'Fleje', 'Fleje del borde de la mesa', 'Acero negro (pintado)', 'Platina 1½" × 1/8" rolada', 'Supuesto del 05/12.', ex=(0, 0, 450))
for k in range(N_MESA):
    a = 2*math.pi*k/N_MESA; ca, sa = math.cos(a), math.sin(a)
    def P(r, t, z): return (r*ca - t*sa, r*sa + t*ca, z)
    g = Geo(); w0, w1 = CUNA_PUNTA/2, TECA_A/2
    z0, z1 = z_ring_top, TECA_TOP
    # dos prismas: cuña (R350 a R514,6) y tramo recto (R514,6 a R550)
    g.hexa([P(MESA_R0, -w0, z0), P(CUNA_R, -w1, z0), P(CUNA_R, w1, z0), P(MESA_R0, w0, z0),
            P(MESA_R0, -w0, z1), P(CUNA_R, -w1, z1), P(CUNA_R, w1, z1), P(MESA_R0, w0, z1)],
           [(0,1),(3,2),(4,5),(7,6),(0,3),(4,7),(0,4),(3,7)])
    g.hexa([P(CUNA_R, -w1, z0), P(MESA_R1, -w1, z0), P(MESA_R1, w1, z0), P(CUNA_R, w1, z0),
            P(CUNA_R, -w1, z1), P(MESA_R1, -w1, z1), P(MESA_R1, w1, z1), P(CUNA_R, w1, z1)],
           [(0,1),(3,2),(4,5),(7,6),(1,2),(5,6),(1,5),(2,6)])
    sobre = ' Va sobre una viga.' if (k % 6 == 0) else ''
    add(g, 'Mesa', 'Listones mesa', f'Listón mesa {k+1}', 'Teca', f'{MESA_R1-MESA_R0} × {TECA_A} × {TECA_E} · cuña 5° por lado en la punta',
        f'Radial a cada 10°. Cuña simétrica de la punta (R350, {CUNA_PUNTA:.0f} mm) hasta R514,6; últimos 35 mm rectos. Junta 10 mm en la cuña y 16 mm en el borde. Cubierta a +{TECA_TOP/10:g}. Plano Suesca fogata mesa V2.{sobre}',
        ex=(0, 0, 600))

# ---------------- banca
z_as = lambda r: AS_Z0 + (AS_Z1 - AS_Z0) * (r - AS_R0) / (AS_R1 - AS_R0)
b0, b1 = ENT + half + rad(1.5), ENT + 2*math.pi - half - rad(1.5)
for i, R in enumerate(R_TAS):
    g = Geo(); zt_ = z_as(R) - TECA_E
    sweep_rect(g, b0, b1, R - T15/2, R + T15/2, zt_ - T15, zt_, n=80)
    L = (b1 - b0) * R
    add(g, 'Banca', 'Tubos rolados', f'Tubo asiento {"interior" if i == 0 else "exterior"}', 'Acero negro (pintado)',
        f'Tubo 1½" cal 18 rolado R{R + T15/2:.0f} ext · {L/1000:.2f} m', 'Orden del rolador 2026-5823.', ex=(0, 0, 150))
for k in range(N_MARCOS):
    a = b0 + rad(4) + (b1 - b0 - rad(8)) * k / (N_MARCOS - 1); g = Geo()
    rf, rb = R_TAS[0] - T15/2 + 0, R_TAS[1] + T15/2
    zf, zb = z_as(R_TAS[0]) - TECA_E - T15, z_as(R_TAS[1]) - TECA_E - T15
    up = (math.cos(a + math.pi/2), math.sin(a + math.pi/2), 0)
    pts = [pol(rf + T15/2, a, 0), pol(rf + T15/2, a, zf), pol(rb - T15/2, a, zb), pol(rb - T15/2, a, 0)]
    beam(g, pts[0], pts[1], T15, T15, up); beam(g, pts[3], pts[2], T15, T15, up)
    beam(g, pol(rf, a, zf - T15/2), pol(rb, a, zb - T15/2), T15, T15, up)
    beam(g, pol(rf, a, T15/2), pol(rb, a, T15/2), T15, T15, up)
    add(g, 'Banca', 'Marcos', f'Marco {k+1}', 'Acero negro (pintado)', 'Tubo 4×4 cal 18 · desarrollo 1.268 (.316/.329/.293/.330)',
        'Marco cerrado de una pieza doblada, apoyado en el piso. Plano marco silla V1.', ex=(0, 0, -150))
pitch = (b1 - b0) / N_AS
for k in range(N_AS):
    a = b0 + pitch * (k + .5); ca, sa = math.cos(a), math.sin(a)
    def P(r, t, dz): return (r*ca - t*sa, r*sa + t*ca, z_as(r) + dz)
    g = Geo(); w = TECA_A/2
    g.hexa([P(AS_R0, -w, -TECA_E), P(AS_R1, -w, -TECA_E), P(AS_R1, w, -TECA_E), P(AS_R0, w, -TECA_E),
            P(AS_R0, -w, 0), P(AS_R1, -w, 0), P(AS_R1, w, 0), P(AS_R0, w, 0)])
    add(g, 'Banca', 'Listones asiento', f'Listón asiento {k+1}', 'Teca', f'{AS_R1-AS_R0} × {TECA_A} × {TECA_E}',
        f'Radial. Asiento +{AS_Z0/10:g} adelante, +{AS_Z1/10:g} atrás. Junta ≈{pitch*AS_R0 - TECA_A:.0f} mm adentro y ≈{pitch*AS_R1 - TECA_A:.0f} atrás.',
        ex=(0, 0, 300))
# espaldar: tubos redondos 1" pegados al muro y listones paralelos al muro
wall_r = lambda z: R_MURO + INCL * z
cosI, sinI = math.cos(math.atan(INCL)), math.sin(math.atan(INCL))
for i, Rt in enumerate((1499, 1619)):
    z = (Rt - R_MURO) / INCL; g = Geo()
    rod_arc(g, Rt - (T_ESP/2 + 3) * cosI, z - (T_ESP/2 + 3) * sinI, b0, b1, T_ESP)
    add(g, 'Banca', 'Soporte espaldar', f'Tubo espaldar {"inferior" if i == 0 else "superior"}', 'Acero negro (pintado)',
        f'Redondo 1" cal 18 rolado R{Rt} ext · {(b1-b0)*Rt/1000:.2f} m', 'Pegado al muro. Orden del rolador 2026-5823.', ex=(0, 0, 150))
pitch = (b1 - b0) / N_ESP
for k in range(N_ESP):
    a = b0 + pitch * (k + .5); ca, sa = math.cos(a), math.sin(a)
    def P(z, t, off):  # off: distancia hacia adentro desde la cara del muro, perpendicular al muro
        r = wall_r(z) - off / cosI; z2 = z + off * 0
        return (r*ca - t*sa, r*sa + t*ca, z2)
    g = Geo(); w = TECA_A/2; o0, o1 = T_ESP, T_ESP + TECA_E
    # listón paralelo al muro: se desplaza perpendicular a la cara del muro
    def Q(z, t, off):
        r = wall_r(z) - off * cosI; zz = z + off * sinI
        return (r*ca - t*sa, r*sa + t*ca, zz)
    g.hexa([Q(ESP_Z0, -w, o1), Q(ESP_Z0, -w, o0), Q(ESP_Z0, w, o0), Q(ESP_Z0, w, o1),
            Q(ESP_Z1, -w, o1), Q(ESP_Z1, -w, o0), Q(ESP_Z1, w, o0), Q(ESP_Z1, w, o1)])
    add(g, 'Banca', 'Listones espaldar', f'Listón espaldar {k+1}', 'Teca', f'500 × {TECA_A} × {TECA_E}',
        f'Paralelo al muro, de +{ESP_Z0/10:g} a +{ESP_Z1/10:g}.', ex=(0, 0, 300))

if __name__ == '__main__':
    import sys
    json.dump(PARTS, open(sys.argv[1], 'w'), ensure_ascii=False, separators=(',', ':'))
    from collections import Counter
    print(len(PARTS), Counter(p['mod'] for p in PARTS))
    print('terreno a=%.1f b=%.4f  escalones %d de %.1f  z_ent %.1f' % (a_t, b_t, nst, h_st, z_ent))
    print('columnas', z_ring_bot - T1, 'anillos mesa', z_ring_bot, z_ring_top)
