"""Finger-Ski-Park: Finger-Skis + Mini-Park zum 3D-Drucken.

Aufruf:  python3 generate.py   (braucht: pip install manifold3d trimesh numpy)
Alle Masse in mm. Jedes Teil steht schon in Druck-Lage auf z=0 und ist
ohne Stuetzen druckbar (keine Ueberhaenge steiler als 45 Grad).
"""
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold, OpType

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
W = 44.0          # Standardbreite der Park-Elemente
SEG = 48


# ---------------------------------------------------------------- Helfer
def box(x, y, z, cx=0.0, cy=0.0, z0=0.0):
    return Manifold.cube((x, y, z)).translate((cx - x / 2, cy - y / 2, z0))


def union(parts):
    return Manifold.batch_boolean(list(parts), OpType.Add)


def ccw(pts):
    a = sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else pts[::-1]


def along_x(profile_yz, length, x0=0.0):
    """Querschnitt (y,z) entlang x extrudieren - robust ueber Rotationen."""
    m = CrossSection([ccw(profile_yz)]).extrude(length)   # (y,z,extr)
    # Achsen umsortieren: (a,b,c) -> (c,a,b)  => x=extr, y=a, z=b
    m = m.warp(lambda v: (v[2], v[0], v[1]))
    return m.translate((x0, 0, 0))


def along_y(profile_xz, width):
    """Seitenprofil (x,z) quer in y extrudieren, zentriert."""
    m = CrossSection([ccw(profile_xz)]).extrude(width)
    m = m.warp(lambda v: (v[0], width / 2 - v[2], v[1]))   # Rotation, keine Spiegelung
    return m


def save(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3],
                         np.asarray(mesh.tri_verts), process=False)
    tm.fix_normals()
    assert tm.is_watertight, name
    assert len(m.decompose()) == 1, name + " besteht aus mehreren Koerpern"
    zmin = tm.bounds[0][2]
    tm.apply_translation((0, 0, -zmin))
    # Ueberhang-Check: nach unten zeigende Flaechen ueber dem Druckbett
    n, c = tm.face_normals, tm.triangles_center
    bad = (n[:, 2] < -0.72) & (c[:, 2] > 0.2)
    over = tm.area_faces[bad].sum()
    os.makedirs(OUT, exist_ok=True)
    tm.export(os.path.join(OUT, name + ".stl"))
    ext = tm.bounds[1] - tm.bounds[0]
    print(f"{name:20s} {ext[0]:6.1f} x {ext[1]:6.1f} x {ext[2]:5.1f} mm  "
          f"Ueberhang {over:5.1f} mm2")
    return ext


# ---------------------------------------------------------------- Finger-Ski
def finger_ski():
    """Twin-Tip-Ski (96 x 13 mm) mit Fingermulde. Gedruckt auf der Seite:
    das Seitenprofil liegt flach, so brauchen die hochgebogenen Spitzen
    keine Stuetzen und die Schichten laufen entlang des Skis (bruchfest)."""
    L, T, H = 96.0, 2.0, 13.0          # Laenge, Dicke, Breite
    tip, rise = 17.0, 5.0
    n = 24

    def bottom(x):
        d = abs(x) - (L / 2 - tip)
        return rise * (d / tip) ** 2 if d > 0 else 0.0

    xs = [-L / 2 + L * i / (n * 4) for i in range(n * 4 + 1)]
    low = [(x, bottom(x)) for x in xs]
    top = [(x, bottom(x) + T) for x in reversed(xs)]
    ski = along_y(low + top, H)
    # Spitzen in der Draufsicht abrunden (Schnitt mit gerundeter Kontur)
    r = H / 2
    outline = Manifold.batch_hull([
        Manifold.cylinder(20, r, r, SEG).translate((-L / 2 + r, 0, -5)),
        Manifold.cylinder(20, r, r, SEG).translate((L / 2 - r, 0, -5))])
    ski = ski ^ outline
    # Bindung: Block mit flacher V-Mulde fuer die Fingerkuppe
    bl, bh = 22.0, 5.5
    binding = along_x([(-H / 2, T - .2), (H / 2, T - .2), (H / 2, T + bh),
                       (H / 2 - 1.2, T + bh), (0, T + 2.2), (-H / 2 + 1.2, T + bh),
                       (-H / 2, T + bh)], bl, -bl / 2)
    # Fersen- und Zehenkante, damit der Finger nicht rutscht
    lip = along_x([(-H / 2, T + bh - .5), (H / 2, T + bh - .5), (H / 2, T + bh + 1.6),
                   (-H / 2, T + bh + 1.6)], 2.2, bl / 2 - 2.2)
    m = union([ski, binding, lip])
    # Druck-Lage: Breite (y) wird zur Hoehe
    return m.warp(lambda v: (v[0], -v[2], v[1]))


# ---------------------------------------------------------------- Park
def kicker():
    """Kicker 30 mm hoch mit runder Transition und flachem Table-Absatz."""
    L, Hh, n = 78.0, 30.0, 32
    pts = [(0.0, 0.0)]
    for i in range(n + 1):
        t = i / n
        pts.append((L * t, Hh * (1 - math.cos(t * math.pi / 2.6)) / (1 - math.cos(math.pi / 2.6))))
    pts += [(L + 4, Hh), (L + 4, 0.0)]
    return along_y(pts, W)


def landing():
    """Knuckle + Landehang, passt hinter den Kicker (gleiche Hoehe 30 mm)."""
    Hh, deck, slope = 30.0, 26.0, 120.0
    pts = [(0.0, 0.0), (0.0, Hh), (deck, Hh)]
    n = 12
    for i in range(1, n + 1):   # runder Knuckle
        a = i / n * 0.38
        pts.append((deck + 14 * math.sin(a), Hh - 14 * (1 - math.cos(a))))
    pts += [(deck + slope, 1.5), (deck + slope + 18, 0.0)]
    return along_y(pts, W)


def funbox():
    """Fun Box: Auffahrt, 70 mm Flat, Abfahrt; 16 mm hoch."""
    Hh, ramp, flat = 16.0, 34.0, 70.0
    pts = [(0, 0), (ramp, Hh), (ramp + flat, Hh), (2 * ramp + flat, 0)]
    body = along_y(pts, W - 8)
    # Metall-Kanten an der Oberseite (leicht erhoeht, 45-Grad-Fase)
    edge = lambda s: along_x([(s * (W / 2 - 5.6) - 1.4, Hh - .6), (s * (W / 2 - 5.6) + 1.4, Hh - .6),
                             (s * (W / 2 - 5.6) + .4, Hh + 1.0), (s * (W / 2 - 5.6) - .4, Hh + 1.0)],
                            flat + 2, ramp - 1)
    return union([body, edge(-1), edge(1)])


def rail_profile(z_top, base=True):
    """Tropfenfoermiger Rail-Querschnitt: oben rund, unten 45-Grad-Flanken + Steg."""
    r, pts = 3.0, []
    for i in range(0, 19):                       # Halbkreis oben (0..180 Grad)
        a = math.radians(i * 10)
        pts.append((r * math.cos(a), z_top - r + r * math.sin(a)))
    # 45-Grad-Flanken runter auf Stegbreite 2.4
    pts += [(-1.2, z_top - r - (r - 1.2)), (-1.2, 0.0), (1.2, 0.0), (1.2, z_top - r - (r - 1.2))]
    return pts


def flat_rail():
    """Flat Rail 150 mm, 18 mm hoch, auf Steg + Grundplatte."""
    L, Hh = 150.0, 18.0
    rail = along_x(rail_profile(Hh), L, -L / 2)
    plate = union([box(L + 10, 8, 2.0), box(16, 30, 2.0, -L / 2 + 4), box(16, 30, 2.0, L / 2 - 4)])
    return union([rail, plate])


def down_rail():
    """Plattform + 4 Stufen, daneben eine Down Rail."""
    Hh, deck, steps, run, sw = 32.0, 30.0, 4, 16.0, 26.0
    # Treppe als Seitenprofil
    pts = [(0, 0), (0, Hh), (deck, Hh)]
    for i in range(steps):
        z = Hh - (i + 1) * Hh / (steps + 1)
        x = deck + i * run
        pts += [(x, z), (x + run, z)]
    pts += [(deck + steps * run, 0)]
    stairs = along_y(pts, sw).translate((0, -6, 0))
    # Rail: flaches Stueck auf der Plattform, dann schraeg runter (Knick)
    y = sw / 2 + 2
    rt = 12.0                       # Rail-Hoehe ueber Treppe
    x0, x1, x2 = 2.0, deck, deck + steps * run + 18
    z1, z2 = Hh + rt, rt + 2
    flat = along_x(rail_profile(z1), x1 - x0, x0)
    slope_len = math.hypot(x2 - x1, z1 - z2)
    ang = math.degrees(math.atan2(z1 - z2, x2 - x1))
    sl = along_x(rail_profile(rt + 40), slope_len + 1)      # Steg extra lang, wird unten abgeschnitten
    sl = sl.translate((0, 0, -40)).rotate((0, ang, 0)).translate((x1, 0, z1 - rt))
    rail = union([flat, sl]).translate((0, y - 6, 0))
    rail = rail ^ box(400, 50, 200, 100, 0, 0)          # alles unter z=0 weg
    foot = box(16, 10, 2.0, x2 - 6, y - 6)
    base = box(x2 + 2, sw + 12, 2.0, (x2 + 2) / 2, 0)
    return union([stairs, rail, foot, base])


def drop_in():
    """Start-Rampe: 60 mm hoch, Plattform + steile, dann flacher werdende Anfahrt."""
    Hh, deck, L, n = 60.0, 34.0, 150.0, 40
    pts = [(0, 0), (0, Hh), (deck, Hh)]
    for i in range(1, n + 1):
        t = i / n
        # Viertelkreis-artige Kurve (oben steil, unten tangential flach)
        pts.append((deck + L * t, Hh * (1 - t) ** 2.2))
    return along_y(pts, W)


def main():
    parts = {
        "finger_ski_L": finger_ski(),
        "finger_ski_R": finger_ski(),
        "kicker": kicker(),
        "landing": landing(),
        "funbox": funbox(),
        "flat_rail": flat_rail(),
        "down_rail": down_rail(),
        "drop_in": drop_in(),
    }
    for name, m in parts.items():
        ext = save(m, name)
        assert max(ext[0], ext[1]) <= 220 and ext[2] <= 220, name + " zu gross"


if __name__ == "__main__":
    main()
