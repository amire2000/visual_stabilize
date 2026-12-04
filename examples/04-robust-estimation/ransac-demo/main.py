"""Compare least-squares and RANSAC camera-motion estimates on synthetic matches."""

from pathlib import Path

import cv2
import numpy as np

OUTPUT = Path("outputs/04-robust-estimation/ransac-demo.png")


def make_matches() -> tuple[np.ndarray, np.ndarray]:
    """Create translated point correspondences with several moving-object outliers."""
    rng = np.random.default_rng(7)
    source = rng.uniform([40, 40], [560, 360], (70, 2)).astype(np.float32)
    target = source + np.array([18, 11], dtype=np.float32) + rng.normal(0, 0.7, source.shape).astype(np.float32)
    target[:12] += rng.normal(0, 55, (12, 2)).astype(np.float32)
    return source, target


def draw_report(source: np.ndarray, target: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Draw inlier and outlier correspondences on a side-by-side canvas."""
    canvas = np.full((430, 700, 3), 248, dtype=np.uint8)
    for point_a, point_b, is_inlier in zip(source, target, mask.ravel().astype(bool)):
        color = (44, 160, 44) if is_inlier else (30, 30, 220)
        a = tuple(np.round(point_a).astype(int))
        b = tuple(np.round(point_b + [70, 0]).astype(int))
        cv2.arrowedLine(canvas, a, b, color, 1, tipLength=0.18)
        cv2.circle(canvas, a, 3, color, -1)
        cv2.circle(canvas, b, 3, color, -1)
    cv2.putText(canvas, "source frame", (190, 405), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (15, 23, 42), 2)
    cv2.putText(canvas, "target frame", (470, 405), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (15, 23, 42), 2)
    cv2.putText(canvas, "green = RANSAC inlier", (20, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (44, 160, 44), 2)
    cv2.putText(canvas, "red = rejected outlier", (20, 52), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (30, 30, 220), 2)
    return canvas


def main() -> None:
    """Estimate translation with least squares and RANSAC, then save a report."""
    source, target = make_matches()
    least_squares = np.mean(target - source, axis=0)
    matrix, mask = cv2.estimateAffinePartial2D(source, target, method=cv2.RANSAC, ransacReprojThreshold=3.0, confidence=0.99)
    if matrix is None or mask is None:
        raise RuntimeError("RANSAC failed to estimate a motion model")
    ransac_shift = matrix[:, 2]
    inliers = int(mask.sum())
    report = draw_report(source, target, mask)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUTPUT), report)
    print(f"Least-squares shift: [{least_squares[0]:.1f}, {least_squares[1]:.1f}] pixels")
    print(f"RANSAC translation component: [{ransac_shift[0]:.1f}, {ransac_shift[1]:.1f}] pixels")
    print(f"RANSAC inliers: {inliers}/{len(source)}")
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
