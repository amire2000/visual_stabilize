"""Create a three-sequence visual explanation of Lucas-Kanade image gradients."""

from pathlib import Path

import cv2
import numpy as np

IMAGE_DIR = Path("docs/modules/03-measuring-visual-motion/images")
OUTPUT = IMAGE_DIR / "gradient-sequences.png"
SOURCES = (
    ("Roof tiles", IMAGE_DIR / "roof-tiles.jpg"),
    ("Motion blur", IMAGE_DIR / "motion-blur.jpg"),
    ("Aerial terrain", IMAGE_DIR / "aerial-road.jpg"),
)
PANEL_SIZE = (300, 190)


def load_patch(path: Path) -> np.ndarray:
    """Load and center-crop a real image to a consistent teaching panel."""
    image = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
    if image is None:
        raise FileNotFoundError(path)
    height, width = image.shape
    side = min(height, width)
    y0, x0 = (height - side) // 2, (width - side) // 2
    return cv2.resize(image[y0 : y0 + side, x0 : x0 + side], PANEL_SIZE)


def color_panel(image: np.ndarray, title: str, palette: int | None = None) -> np.ndarray:
    """Add a title and optional false-color gradient palette to one panel."""
    if palette is None:
        panel = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
    else:
        panel = cv2.applyColorMap(image, palette)
    cv2.rectangle(panel, (0, 0), (panel.shape[1], 32), (15, 23, 42), -1)
    cv2.putText(panel, title, (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (255, 255, 255), 2, cv2.LINE_AA)
    return panel


def gradient_panel(gradient: np.ndarray, title: str) -> np.ndarray:
    """Normalize a signed Sobel gradient so bright colors show strong edges."""
    magnitude = cv2.normalize(np.abs(gradient), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    return color_panel(magnitude, title, cv2.COLORMAP_TURBO)


def main() -> None:
    """Generate the three-row, three-panel gradient comparison."""
    rows = []
    for label, path in SOURCES:
        image = load_patch(path)
        ix = cv2.Sobel(image, cv2.CV_32F, 1, 0, ksize=3)
        iy = cv2.Sobel(image, cv2.CV_32F, 0, 1, ksize=3)
        row = [
            color_panel(image, f"{label}: real patch"),
            gradient_panel(ix, "Ix: horizontal change"),
            gradient_panel(iy, "Iy: vertical change"),
        ]
        rows.append(np.hstack(row))
    canvas = np.vstack(rows)
    cv2.imwrite(str(OUTPUT), canvas)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
