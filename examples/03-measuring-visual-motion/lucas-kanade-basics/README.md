# Lucas–Kanade Basics

This is the smallest runnable example in Module 3. It creates two synthetic
frames, detects Shi–Tomasi corners in the first frame, tracks them with
pyramidal Lucas–Kanade, and draws arrows on the second frame.

## Prerequisites

- Python 3.11 or newer
- course dependencies installed with `uv sync`

## Run from the repository root

```bash
uv run python examples/03-measuring-visual-motion/lucas-kanade-basics/main.py
```

Expected output:

```text
Detected corners: 80
Successful tracks: 80
Created docs/modules/03-measuring-visual-motion/images/lucas-kanade-basics-result.png
```

The actual corner count can change if detector parameters are modified. Open
`docs/modules/03-measuring-visual-motion/images/lucas-kanade-basics-result.png` to see orange
motion arrows and green tracked points.

## Limitations

The example uses a clean synthetic translation. It does not handle outliers,
occlusion, scene cuts, or camera-motion estimation. Those belong to the later
RANSAC example.
