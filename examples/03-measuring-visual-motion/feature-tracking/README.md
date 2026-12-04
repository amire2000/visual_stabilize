# Feature Tracking Demo

Creates a synthetic static scene, moves it by a known pixel offset, tracks
Shi–Tomasi corners with pyramidal Lucas–Kanade, filters tracks using a
forward–backward consistency check, and compares ORB descriptors.

## Prerequisites

- Python 3.11 or newer
- course `.venv` and dependencies, installed with `uv sync`

## Run from the repository root

```bash
uv run python examples/03-measuring-visual-motion/feature-tracking/main.py
```

Expected output includes the detected corner count, consistent track count,
ORB match count, and `Created outputs/03-measuring-visual-motion/feature-tracking.png`.
Open the PNG to inspect feature matches.

## Limitations

The demo uses a synthetic translation and has no blur, occlusion, moving
objects, or parallax. ORB matches are visualized separately; they are not used
to replace the optical-flow tracks.
