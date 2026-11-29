# F13 photo + SVG reveal experiment

This folder contains one real F13 response requested with `photo: true`, plus a local page showing three ways to use it:

1. **Compare:** see the generated photo and SVG side by side. They share a broad subject, not exact geometry; the photo can be context while the diagram is interactive.
2. **Answer to reveal:** choose the correct answer to fade a black copy of the SVG and reveal its colored copy underneath. The identical copies align exactly.
3. **Animate parts:** press the button to start CSS motion on SVG groups named `flower` and `leaf`.

The photo and SVG have the same overall frame, but they are not a guaranteed pixel-perfect overlay. The `data-part` names are present in this particular response; generated responses may vary.

## Open the demo

Double-click `index.html`. It is a static page with no server or new dependencies.

## Rebuild the derived SVG variants

Run `python prepare_assets.py` from this folder after generating a new `sunflower.svg`. The script creates:

- `sunflower-silhouette.svg`: removes the white background and text labels so the page can use the vector artwork as a black cover.
- `sunflower-animated.svg`: adds CSS motion to the named flower and leaf groups, leaving the original SVG untouched.

To make another F13 pair, run `python generate_pair.py` from the project root environment where `ESPRESSO_API_KEY` is already configured. The key is read locally and is never written into these files.
