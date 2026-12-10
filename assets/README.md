# Integrationslogo

Ab Version **0.1.3** wird das vom Projekteigentümer bereitgestellte Bild mit blauem Strommast, türkisfarbener Sinuswelle und dunkler, abgerundeter Kachel verwendet. Das Design inklusive Hintergrund und transparenter Außenecken wird unverändert übernommen; für Home Assistant werden lediglich kleinere PNG-Versionen exportiert.

- Originalbild: [netzfrequenz-source.png](netzfrequenz-source.png), 2048 × 2048 Pixel
- Home-Assistant-Icon: [icon.png](../custom_components/netzfrequenz/brand/icon.png), 256 × 256 Pixel
- Hochauflösende Variante: [icon@2x.png](../custom_components/netzfrequenz/brand/icon@2x.png), 512 × 512 Pixel

Home Assistant unterstützt lokale Bilder im `brand/`-Ordner benutzerdefinierter Integrationen ab **2026.3**. Auf älteren unterstützten Versionen funktioniert die Integration weiter; das mitgelieferte Integrationsicon wird dort jedoch nicht über diesen Mechanismus angezeigt. Das Bild ist unabhängig vom konfigurierbaren Symbol der Sensorentität.

Da das Logo quadratisch ist, werden nur `icon.png` und `icon@2x.png` benötigt. Home Assistant verwendet das Icon auch als Logo, wenn keine separate `logo.png` vorhanden ist.

## Export des aktuellen Logos

Die PNG-Dateien werden mit Lanczos-Verkleinerung aus dem Original exportiert. Pillow ist ausschließlich ein Entwicklungswerkzeug, keine Laufzeitabhängigkeit der Integration:

```python
from pathlib import Path
from PIL import Image

with Image.open("assets/netzfrequenz-source.png") as source:
    for size, name in [(256, "icon.png"), (512, "icon@2x.png")]:
        source.resize((size, size), Image.Resampling.LANCZOS).save(
            Path("custom_components/netzfrequenz/brand", name), optimize=True
        )
```

## Vorheriger Entwurf (Version 0.1.2)

Die Datei [netzfrequenz.svg](netzfrequenz.svg) bleibt als Quelle des früheren Entwurfs erhalten. Sie wird nicht mehr für das aktive Integrationslogo verwendet.

Ein erster Motivvorschlag wurde mit dem eingebauten Imagegen-Werkzeug erstellt. Das finale Icon wurde anschließend als eigenständige SVG-Grafik umgesetzt, damit die angegebenen Farben und klare Konturen reproduzierbar bleiben. Die PNG-Dateien werden direkt aus dem SVG gerendert.

Gestaltungsbrief für das finale SVG: „Quadratisches, transparentes Integrationsicon. Vereinfachter Strommast in #00DBE7, davor eine durchgehende Sinuswelle in #39E74E. Kräftige, abgerundete Linien, bei kleiner Darstellung erkennbar. Keine Schrift, Schatten oder Verläufe.“

Prompt für den generierten Motivvorschlag:

> Use case: logo-brand. Asset type: square Home Assistant integration icon, legible at 32 pixels. Create a clean flat two-color symbol on a genuinely transparent background. Centered recognizable high-voltage electricity transmission lattice pylon, drawn with bold simplified geometric strokes in EXACT solid cyan #00DBE7. In front of the pylon, a thick smooth continuous sinusoidal wave runs horizontally across its middle, about one and a half cycles, in EXACT solid green #39E74E. Green wave visibly in foreground, tower behind, shapes separated cleanly. Balanced square composition, fills canvas with small safe edge margin, thick rounded wave stroke, minimal lattice detail, crisp antialiased edges. ONLY these two solid colors plus transparency, no gradients, shadows, glow, text, letters, border, background, badge or extra objects. Flat professional pictogram; not a mockup.

Zum erneuten Export kann beispielsweise das Entwicklungswerkzeug `resvg-py` verwendet werden (keine Laufzeitabhängigkeit der Integration):

```python
from pathlib import Path
import resvg_py

for size, name in [(256, "icon.png"), (512, "icon@2x.png")]:
    Path("custom_components/netzfrequenz/brand", name).write_bytes(
        resvg_py.svg_to_bytes(
            svg_path="assets/netzfrequenz.svg", width=size, height=size
        )
    )
```
