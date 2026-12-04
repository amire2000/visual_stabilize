# Real Drone Stabilization Comparison

This demo downloads a pinned RIVeR UAV sample, verifies its SHA-256 digest,
stabilizes it with FFmpeg's classical `vidstab` filters, and produces a labeled
side-by-side comparison for Module 0.

## Prerequisites

- The course `.venv`, created with `uv sync`
- Internet access for the 13 MB source download
- FFmpeg with `libx264`, `vidstabdetect`, and `vidstabtransform`

## Run from the Repository Root

```bash
uv run python examples/00-motivation/real-drone-demo/main.py
```

## Expected Output

```text
Created docs/modules/00-motivation/images/real-drone-stabilization.mp4
```

The generated file is a three-second, 1280×360 MP4. The raw UAV recording is
on the left and the stabilized result is on the right.

## Source and License

Source: RIVeR `canuelas.mp4`, © UNC / CONICET / ORUS, licensed under
[CC BY 4.0](https://github.com/oruscam/RIVeR#data-and-models).

## Limitations

- The source is only three seconds long and its shake is subtle.
- The yellow crosshair is a fixed visual reference, not a tracked feature.
- FFmpeg's `vidstab` result demonstrates the effect but is not the algorithm
  implemented later in this course.
