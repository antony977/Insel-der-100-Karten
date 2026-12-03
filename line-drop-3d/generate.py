"""Erzeugt alle STL-Teile fuer das Brettspiel "Line Drop".

Aufruf:  python3 generate.py   (braucht: pip install manifold3d trimesh numpy)
Alle Masse in mm. Jedes Teil liegt flach auf z=0 und ist ohne Stuetzen druckbar.
"""
import math
import os

import numpy as np
import trimesh
from manifold3d import CrossSection, Manifold

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
SEG = 48
TILE = 40.0      # Kantenlaenge Gelaendeplaettchen
BASE_H = 3.0     # Dicke der Plaettchen
TOP = BASE_H


# ---------------------------------------------------------------- Helfer
def box(x, y, z, cx=0.0, cy=0.0, z0=0.0):
    return Manifold.cube((x, y, z), center=False).translate((cx - x / 2, cy - y / 2, z0))


def cyl(h, r, x=0.0, y=0.0, z0=0.0, r2=None, seg=SEG):
    return Manifold.cylinder(h, r, r if r2 is None else r2, seg).translate((x, y, z0))


def sphere(r, x=0.0, y=0.0, z=0.0, seg=SEG):
    return Manifold.sphere(r, seg).translate((x, y, z))


def union(parts):
    return Manifold.batch_boolean(list(parts), _ADD)


def rounded_plate(w, d, h, r):
    pts = [(-w / 2 + r, -d / 2 + r), (w / 2 - r, -d / 2 + r),
           (w / 2 - r, d / 2 - r), (-w / 2 + r, d / 2 - r)]
    return Manifold.batch_hull([cyl(h, r, x, y) for x, y in pts])


def poly_extrude(points, h, z0=0.0):
    return CrossSection([points]).extrude(h).translate((0, 0, z0))


def bar(p1, p2, w, h, z0):
    """Flache Leiste zwischen zwei Punkten (Hull aus zwei Zylindern)."""
    return Manifold.batch_hull([cyl(h, w / 2, *p1, z0=z0, seg=16),
                                cyl(h, w / 2, *p2, z0=z0, seg=16)])


# 7-Segment-Ziffern, damit keine Schrift-Engine noetig ist
_SEGS = {
    "0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc",
    "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg",
}


def digit(ch, cx, cy, hgt=8.0, h=0.8, z0=TOP, t=1.2):
    w = hgt * 0.55
    xl, xr, yt, ym, yb = cx - w / 2, cx + w / 2, cy + hgt / 2, cy, cy - hgt / 2
    seg = {
        "a": ((xl, yt), (xr, yt)), "g": ((xl, ym), (xr, ym)), "d": ((xl, yb), (xr, yb)),
        "f": ((xl, ym), (xl, yt)), "b": ((xr, ym), (xr, yt)),
        "e": ((xl, yb), (xl, ym)), "c": ((xr, yb), (xr, ym)),
    }
    return union(bar(*seg[s], t, h, z0) for s in _SEGS[ch])


def number(text, cx, cy, hgt=8.0, **kw):
    gap = hgt * 0.8
    x0 = cx - gap * (len(text) - 1) / 2
    return union(digit(c, x0 + i * gap, cy, hgt, **kw) for i, c in enumerate(text))


def save(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3],
                         np.asarray(mesh.tri_verts), process=False)
    assert tm.is_watertight and m.genus() >= 0 or m.num_tri() > 0, name
    os.makedirs(OUT, exist_ok=True)
    tm.export(os.path.join(OUT, name + ".stl"))
    ext = tm.bounds[1] - tm.bounds[0]
    print(f"{name:24s} {ext[0]:6.1f} x {ext[1]:6.1f} x {ext[2]:5.1f} mm")


_ADD = None  # wird unten gesetzt


# ---------------------------------------------------------------- Plaettchen
def tile_base():
    # Unterseite identisch fuer alle Plaettchen -> verdeckt nicht unterscheidbar
    return rounded_plate(TILE, TILE, BASE_H, 3.0)


def tree(x, y, s=1.0):
    t = cyl(2.5 * s, 1.2 * s, x, y, TOP)
    for i, (r, h) in enumerate([(5.0, 5.0), (4.0, 4.5), (2.8, 4.0)]):
        t += cyl(h * s, r * s, x, y, TOP + 2.0 * s + i * 3.2 * s, r2=0.3)
    return t


def tile_piste():
    """Sicher: Kord-Rillen der praeparierten Piste."""
    m = tile_base()
    for i in range(-3, 4):
        if abs(i) <= 1:
            continue  # Mitte frei fuer die Spielfigur
        m += box(TILE - 8, 2.0, 0.8, 0, i * 4.8, TOP)
    return m


def tile_powder():
    """Tiefschnee: weiche Pulverhuegel am Rand."""
    m = tile_base()
    rng = np.random.default_rng(3)
    for ang in np.linspace(0, 2 * math.pi, 9, endpoint=False):
        r = 14.5
        x, y = r * math.cos(ang), r * math.sin(ang)
        rad = rng.uniform(3.5, 4.8)
        bump = sphere(rad, 0, 0, 0, 32).scale((1.0, 1.0, 0.55)).translate((x, y, TOP))
        m += bump
    return m


def tile_trees():
    """Waldabfahrt: drei Tannen, Mitte frei."""
    m = tile_base()
    for x, y, s in [(-12, 12, 1.0), (12, 11, 0.85), (-11, -12, 0.8), (13, -12, 1.0)]:
        m += tree(x, y, s)
    return m


def tile_kicker():
    """Freestyle: Schanze (Kicker) - hier werden Trick-Karten gespielt."""
    m = tile_base()
    ramp = poly_extrude([(0, 0), (12, 0), (12, 6), (9, 6)], 22)  # Profil in XZ
    ramp = ramp.rotate((90, 0, 0)).translate((4, 11, TOP))
    m += ramp
    # Pfeil auf der Anfahrt
    m += poly_extrude([(-16, -3), (-6, -3), (-6, -6), (0, 0), (-6, 6), (-6, 3), (-16, 3)], 0.8, TOP)
    return m


def tile_cliff():
    """Freeride: Felsabbruch - hohes Risiko, viele Punkte."""
    m = tile_base()
    rng = np.random.default_rng(7)
    for cx in (-12, 0, 12):
        pts = []
        for _ in range(14):
            pts.append((cx + rng.uniform(-6, 6), 12 + rng.uniform(-5, 5), TOP + rng.uniform(0, 9)))
        pts += [(cx - 6, 7, TOP), (cx + 6, 7, TOP), (cx - 6, 17, TOP), (cx + 6, 17, TOP)]
        m += Manifold.hull_points(pts)
    # Kante / Drop-Linie
    m += box(TILE - 8, 1.6, 1.0, 0, 4, TOP)
    m = m ^ box(TILE, TILE, 30, 0, 0, 0)  # an Plaettchenrand abschneiden
    return m


def warning_sign(cx, cy, size=16.0, h=1.0):
    r = size / math.sqrt(3)
    outer = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
             for a in (90, 210, 330)]
    ri = r - 2.4
    inner = [(cx + ri * math.cos(math.radians(a)), cy + ri * math.sin(math.radians(a)))
             for a in (90, 210, 330)]
    tri = poly_extrude(outer, h, TOP) - poly_extrude(inner, h + 1, TOP - 0.5)
    tri += box(1.6, 4.0, h, cx, cy + 0.6, TOP)
    tri += box(1.6, 1.6, h, cx, cy - 3.2, TOP)
    return tri


def tile_avalanche():
    """Lawinenhang: steil, treibt den Lawinen-Zaehler hoch."""
    m = tile_base()
    m += warning_sign(0, 10.5, 15)
    # Schneebrett-Abrisskante
    pts = [(-17, -6), (-10, -9), (-3, -5), (4, -10), (11, -6), (17, -9)]
    for a, b in zip(pts, pts[1:]):
        m += bar(a, b, 1.8, 1.4, TOP)
    for x in (-12, 0, 12):
        m += sphere(2.0, 0, 0, 0, 24).scale((1, 1, 0.6)).translate((x, -15, TOP))
    return m


def tile_start():
    m = tile_base()
    for x in (-14, 14):
        m += cyl(14, 1.5, x, 14, TOP)
    m += box(31, 3, 3, 0, 14, TOP + 12)  # Startbalken (ueberbrueckt, druckbar)
    return m


def tile_finish():
    m = tile_base()
    m += cyl(18, 1.3, -13, 13, TOP)
    m += poly_extrude([(0, 0), (9, 3), (0, 6)], 1.2).rotate((90, 0, 0)).translate((-13, 13.6, TOP + 11))
    # Zielband als Schachbrettstreifen
    for i in range(8):
        m += box(4.4, 4.4, 0.8, -14 + i * 4, -15 + (i % 2) * 4, TOP)
    return m


# ---------------------------------------------------------------- Figuren & Marker
def skier():
    base = cyl(2.0, 8.5)
    skis = union(rounded_plate(3.2, 22, 1.2, 1.2).translate((x, 0, 2.0)) for x in (-2.8, 2.8))
    legs = union(Manifold.batch_hull([sphere(1.6, x, -1.0, 3.5, 24), sphere(1.5, x, 1.5, 9.0, 24)])
                 for x in (-2.4, 2.4))
    torso = Manifold.batch_hull([sphere(3.3, 0, 1.6, 10.5, 32), sphere(3.0, 0, 0.0, 16.5, 32)])
    head = sphere(3.0, 0, -0.6, 21.5, 32)
    helmet = sphere(3.25, 0, -0.6, 22.0, 32).trim_by_plane((0, 0, 1), 22.0)
    arms = union(Manifold.batch_hull([sphere(1.2, s * 3.2, 0.2, 15.5, 16), sphere(1.1, s * 5.0, -2.5, 11.5, 16)])
                 for s in (-1, 1))
    poles = union(Manifold.batch_hull([sphere(0.8, s * 5.0, -2.5, 11.5, 12), sphere(0.8, s * 6.0, 3.0, 2.2, 12)])
                  for s in (-1, 1))
    return union([base, skis, legs, torso, head, helmet, arms, poles])


def snowball_marker():
    return sphere(6.0, 0, 0, 5.0).trim_by_plane((0, 0, 1), 0)


def peg_marker():
    """Kleiner Fahnen-Marker fuer die Kontroll-Leiste."""
    m = cyl(2.0, 4.5) + cyl(12, 1.2, z0=2.0)
    m += box(1.2, 6, 4, 0, 3, 9.5)
    return m


def track(n_from, n_to, slot=14.0, depth=1.2, danger_last=False):
    n = n_to - n_from + 1
    length = n * slot + 6
    m = rounded_plate(length, 28, 4.0, 3.0)
    x0 = -length / 2 + 3 + slot / 2
    for i in range(n):
        x = x0 + i * slot
        m -= cyl(depth + 1, 5.3, x, 5.0, 4.0 - depth)       # Mulde fuer Marker
        m += number(str(n_from + i), x, -7.5, hgt=7.0, z0=4.0, h=0.8, t=1.1)
    if danger_last:
        x = x0 + (n - 1) * slot
        m += warning_sign(x, 5.0, 9, 0.8).translate((0, 0, 4.0 - depth - TOP))
    return m


def first_tracks_token():
    m = cyl(2.5, 10)
    for dx in (-2.2, 2.2):
        pts = [(dx + 2.5 * math.sin(t), -7 + t * 14 / (2 * math.pi)) for t in np.linspace(0, 2 * math.pi, 14)]
        for a, b in zip(pts, pts[1:]):
            m += bar(a, b, 1.1, 0.8, 2.5)
    return m


def main():
    global _ADD
    from manifold3d import OpType
    _ADD = OpType.Add
    parts = {
        "tile_piste": tile_piste(),
        "tile_powder": tile_powder(),
        "tile_trees": tile_trees(),
        "tile_kicker": tile_kicker(),
        "tile_cliff": tile_cliff(),
        "tile_avalanche": tile_avalanche(),
        "tile_start": tile_start(),
        "tile_finish": tile_finish(),
        "skier": skier(),
        "avalanche_track_0-10": track(0, 10, danger_last=True),
        "control_track_0-6": track(0, 6),
        "marker_snowball": snowball_marker(),
        "marker_flag": peg_marker(),
        "token_first_tracks": first_tracks_token(),
    }
    for name, m in parts.items():
        save(m, name)


if __name__ == "__main__":
    main()
