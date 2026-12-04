# RANSAC Camera-Motion Demo

Creates synthetic feature correspondences with a known translation and twelve
moving-object outliers. It compares the naive average displacement with an
OpenCV RANSAC estimate and draws green inliers and red rejected matches.

## Prerequisites

- Python 3.11 or newer
- course dependencies installed with `uv sync`

## Run from the repository root

```bash
uv run python examples/04-robust-estimation/ransac-demo/main.py
```

Expected output is close to:

```text
Least-squares shift: [15.0, 8.0] pixels
RANSAC translation component: [18.0, 11.0] pixels
RANSAC inliers: 58/70
Created outputs/04-robust-estimation/ransac-demo.png
```

The exact least-squares value varies only if the synthetic seed or noise is
changed. Open the PNG to see the consensus set.

## Limitations

The demo uses synthetic translation, not a real frame pair. It does not yet
smooth trajectories, warp frames, or handle scene cuts.
