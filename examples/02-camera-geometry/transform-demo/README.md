# 2D Transform Demo

Generates the lesson's side-by-side SVG comparison of identity, translation,
similarity, affine, and homography transforms using only Python's standard
library.

## Prerequisites

- Python 3.11 or newer
- the course `.venv`, created by `uv sync`

## Run from the repository root

```bash
uv run python examples/02-camera-geometry/transform-demo/main.py
```

Expected output:

```text
Created docs/modules/02-camera-geometry/images/transform-demo.svg
```

The script also checks identity and translation with assertions. Open the SVG
in a browser or view it in the Module 2 lesson.

## Limitations

This demo transforms a synthetic polygon. It does not estimate motion from
images, resample pixels, or model lens distortion and rolling shutter.
