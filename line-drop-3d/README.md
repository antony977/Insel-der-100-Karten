# Line Drop – 3D-Druckteile

Alle STL-Dateien liegen in `stl/`. Neu erzeugen: `pip install manifold3d trimesh numpy && python3 generate.py`

![Vorschau](preview.png)

## Druckliste (2–4 Spieler)

| Datei | Anzahl | Wofür |
|---|---|---|
| `tile_piste.stl` | 8 | Sichere Piste |
| `tile_powder.stl` | 6 | Tiefschnee (Bonuspunkte) |
| `tile_trees.stl` | 5 | Waldabfahrt |
| `tile_kicker.stl` | 4 | Schanze: Trick-Karten spielen |
| `tile_cliff.stl` | 3 | Felsabbruch: viel Risiko, viele Punkte |
| `tile_avalanche.stl` | 4 | Lawinenhang: Lawinen-Zähler +1 |
| `tile_start.stl` | 1 | Start (oben) |
| `tile_finish.stl` | 1 | Ziel (unten) |
| `skier.stl` | 4 | Spielfiguren, eine Farbe pro Spieler |
| `control_track_0-6.stl` | 4 | Kontroll-Leiste pro Spieler |
| `marker_flag.stl` | 4 | Marker für die Kontroll-Leiste |
| `avalanche_track_0-10.stl` | 1 | Gemeinsamer Lawinen-Zähler |
| `marker_snowball.stl` | 1 | Marker für den Lawinen-Zähler |
| `token_first_tracks.stl` | 8 | „First Tracks“-Bonus |

Die 30 Gelände-Plättchen (40 × 40 mm) haben alle die gleiche flache Unterseite: Mischen, verdeckt auslegen (6 Reihen × 5), Start oben, Ziel unten.

## Druckeinstellungen

- PLA, 0,2 mm Schichthöhe, 15 % Infill, keine Stützen
- **Ausnahme Skifahrer:** 0,12 mm Schichthöhe; bei Problemen Baum-Stützen (nur auf der Druckplatte)
- Plättchen in Weiß, Kicker/Felsen/Lawine gern in Grau, Blau oder Rot, damit man sie aufgedeckt schnell erkennt
- Lawinen-Zähler ist 160 mm lang und passt auf jede Standard-Druckplatte (≥ 180 mm)
