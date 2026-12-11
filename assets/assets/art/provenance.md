# Original poster art assets

Source: user-provided `original/ClearDay-HK-original.html` (SHA-256 `b136faf475c0db1d850a186fc1ae9cdcbcb9325d814c46bd847fb9264dd8e3fe`); source ownership and rights remain unchanged and are not claimed by this conversion. Extracted JavaScript is exactly the self-contained block from `const THEME = {` up to (but not including) `const poster`; only that block was evaluated in Node. The HTML application was not executed.

Every SVG retains the source motif's original shapes, paths, coordinates and palette values. Palette classes were converted to inline fill/stroke attributes using their exact original theme colours, and the exact theme background colour was added as a full-canvas rectangle. Each PNG is a CairoSVG rasterization at 900×570 (the source 300:190 ratio, 3×); no labels, text or additional illustrations were added. All 13 original theme keys are exported; `ferry` uses the source's exact `harbour` motif. The Dart lookup maps all `106` current catalog IDs through the original `ic` and `ART_OF` aliases, with a safe `view` fallback.

Reproduce from the project root (or any working directory) with:

```sh
python3 tool/extract_original_art.py
```

Requires Node.js and CairoSVG. This extraction does not modify the source HTML or catalog.
