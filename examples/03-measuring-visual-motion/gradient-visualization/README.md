# Image Gradient Visualization

Generates a three-sequence visual using real Module 3 images. Each row contains
the original patch, its horizontal Sobel gradient (I_x), and its vertical
Sobel gradient (I_y).

## Run from the repository root

```bash
uv run python examples/03-measuring-visual-motion/gradient-visualization/main.py
```

Expected output:

```text
Created docs/modules/03-measuring-visual-motion/images/gradient-sequences.png
```

## Limitations

The visualization uses Sobel derivatives to explain the local evidence. It does
not implement the complete Lucas–Kanade least-squares solve or track points.
