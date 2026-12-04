# NumPy Array Basics

Shows how a small image patch changes shape with `ravel()` and `reshape()`.
The values stay the same; only their grouping changes.

## Prerequisites

- Python 3.11 or newer
- course dependencies installed with `uv sync`

## Run from the repository root

```bash
uv run python examples/01-images-video-numpy/array-basics/main.py
```

Expected output:

```text
patch:  shape=(2, 3), dtype=uint8, values=
[[0 1 2]
 [3 4 5]]
ravel:  shape=(6,), values=[0 1 2 3 4 5]
points: shape=(3, 2), rows=(x, y)=
[[0 1]
 [2 3]
 [4 5]]
```

## Limitations

This example uses a tiny numeric patch instead of reading a camera. The lesson
shows how the same shape ideas apply to real grayscale and color frames.
