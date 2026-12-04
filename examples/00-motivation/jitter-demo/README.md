# Camera-Shake Motivation Demo

This demo generates the side-by-side video used in Module 0. It moves one crop
window over a static synthetic scene to simulate camera shake and compares it
with a fixed crop.

## Prerequisites

- The course `.venv`, created with `uv sync`
- FFmpeg with the `libx264` encoder

## Run from the Repository Root

```bash
uv run python examples/00-motivation/jitter-demo/main.py
```

## Expected Output

The command prints:

```text
Created docs/modules/00-motivation/images/stabilization-effect.mp4
```

The generated file is an eight-second, 1280×360 MP4. The left half jitters and
the right half remains fixed.

## Limitations

- The scene is synthetic and planar.
- The demo simulates translation only.
- It does not estimate motion or stabilize input video.
- It does not reproduce parallax, rolling shutter, blur, or compression noise.
