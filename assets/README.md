# Integrationsicon

Das Icon zeigt einen Strommast in **#00DBE7** mit einer davorliegenden Sinuswelle in **#39E74E**. Der Hintergrund ist transparent. Die beiden Farben sind in den vollständig deckenden Flächen exakt gesetzt; Randpixel werden für eine saubere Darstellung geglättet.

- Bearbeitbare Quelle: [netzfrequenz.svg](netzfrequenz.svg)
- Home-Assistant-Icon: [icon.png](../custom_components/netzfrequenz/brand/icon.png), 256 × 256 Pixel
- Hochauflösende Variante: [icon@2x.png](../custom_components/netzfrequenz/brand/icon@2x.png), 512 × 512 Pixel

Home Assistant unterstützt lokale Bilder im `brand/`-Ordner benutzerdefinierter Integrationen ab **2026.3**. Auf älteren unterstützten Versionen funktioniert die Integration weiter; das mitgelieferte Integrationsicon wird dort jedoch nicht über diesen Mechanismus angezeigt. Das Bild ist unabhängig vom konfigurierbaren Symbol der Sensorentität.

## Gestaltung und Export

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
