# Finger-Ski-Park 🎿

Finger-Skis und ein Mini-Park zum 3D-Drucken. Zeige- und Mittelfinger sind die Beine, und jeder Finger steckt in der Mulde von einem Ski.

| Teil | Größe (mm) | Druck-Tipp |
|---|---|---|
| `finger_ski_L` / `finger_ski_R` | 96 × 9 × 13 | liegen schon **auf der Seite**, damit die Twin-Tips ohne Stützen gehen. 100 % Infill |
| `drop_in` | 184 × 44 × 60 | Start-Rampe |
| `kicker` | 82 × 44 × 30 | runde Transition |
| `landing` | 164 × 44 × 30 | direkt hinter den Kicker stellen (gleiche Höhe) |
| `funbox` | 138 × 36 × 17 | Auffahrt, Flat, Abfahrt |
| `flat_rail` | 160 × 30 × 18 | Tropfenprofil, deshalb ohne Stützen druckbar |
| `down_rail` | 117 × 38 × 44 | Plattform, 4 Stufen, Rail mit Knick |

- Alle Teile passen auf ein 220-mm-Bett und brauchen **keine Stützen**. Das Skript prüft automatisch, dass nichts flacher als 45° überhängt.
- Empfehlung: PLA, 0,2 mm Schichthöhe, 15 % Infill für den Park.
- Tipp: Rails und Box-Kanten mit etwas Kerzenwachs einreiben, dann sliden die Skis richtig 🔥

Neu erzeugen: `pip install manifold3d trimesh numpy` und dann `python3 generate.py`.
