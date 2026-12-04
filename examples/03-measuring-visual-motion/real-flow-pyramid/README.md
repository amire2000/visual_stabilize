# Real Optical Flow and Pyramid Video

Uses the existing RIVeR UAV video to create three synchronized panels: the real
frame, Lucas–Kanade arrows colored by motion intensity, and a half-size pyramid
level with its own tracking arrows.

## Run from the repository root

```bash
uv run python examples/03-measuring-visual-motion/real-flow-pyramid/main.py
```

Expected output:

```text
Created docs/modules/03-measuring-visual-motion/images/real-flow-pyramid.mp4
```

## Limitations

This visualization uses a short-window Lucas–Kanade track and does not reject
outliers with RANSAC. Arrow color is a teaching aid, not a calibrated velocity
measurement. The source is the RIVeR sample described in Module 0.
