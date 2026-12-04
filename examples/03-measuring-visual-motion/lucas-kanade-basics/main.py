"""Track Shi-Tomasi corners in two simple synthetic frames."""

from pathlib import Path

import cv2
import numpy as np

OUTPUT = Path("docs/modules/03-measuring-visual-motion/images/lucas-kanade-basics-result.png")


def make_frames() -> tuple[np.ndarray, np.ndarray]:
    """Create a textured frame and a second frame shifted by eighteen pixels."""
    first = np.zeros((300, 460), dtype=np.uint8)
    for x in range(40, 430, 70):
        for y in range(35, 270, 70):
            cv2.rectangle(first, (x, y), (x + 28, y + 28), 220, 2)
            cv2.circle(first, (x + 14, y + 14), 5, 255, -1)
    second = cv2.warpAffine(first, np.float32([[1, 0, 18], [0, 1, 10]]), (460, 300))
    return first, second


def main() -> None:
    """Detect corners, track them once, and save a motion-arrow image."""
    first, second = make_frames()

    corners = cv2.goodFeaturesToTrack(
        first,
        maxCorners=80,
        qualityLevel=0.01,
        minDistance=12,
    )
    if corners is None:
        raise RuntimeError("No corners were detected")

    next_points, status, _ = cv2.calcOpticalFlowPyrLK(
        first,
        second,
        corners,
        None,
        winSize=(21, 21),
        maxLevel=2,
    )
    if next_points is None or status is None:
        raise RuntimeError("Lucas-Kanade returned no tracks")

    scene = cv2.cvtColor(cv2.bitwise_not(second), cv2.COLOR_GRAY2BGR)
    report = np.full((340, scene.shape[1], 3), 255, dtype=np.uint8)
    report[: scene.shape[0]] = scene
    cv2.putText(report, "Lucas-Kanade: old point -> new point", (12, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (15, 23, 42), 2, cv2.LINE_AA)
    cv2.circle(report, (18, 318), 5, (220, 80, 30), -1)
    cv2.putText(report, "blue = old corner", (30, 323), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (15, 23, 42), 1, cv2.LINE_AA)
    cv2.circle(report, (210, 318), 5, (40, 180, 70), -1)
    cv2.putText(report, "green = new location", (222, 323), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (15, 23, 42), 1, cv2.LINE_AA)
    for start, end, found in zip(corners, next_points, status.ravel()):
        if not found:
            continue
        start_xy = tuple(np.round(start.ravel()).astype(int))
        end_xy = tuple(np.round(end.ravel()).astype(int))
        cv2.circle(report, start_xy, 4, (220, 80, 30), -1)
        cv2.circle(report, end_xy, 4, (40, 210, 70), -1)
        direction = np.asarray(end_xy, dtype=float) - np.asarray(start_xy, dtype=float)
        length = np.linalg.norm(direction)
        unit = direction / length if length else np.zeros(2)
        arrow_start = tuple(np.round(np.asarray(start_xy) + unit * 5).astype(int))
        arrow_end = tuple(np.round(np.asarray(end_xy) - unit * 5).astype(int))
        cv2.arrowedLine(report, arrow_start, arrow_end, (0, 140, 240), 3, tipLength=0.45)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUTPUT), report)
    print(f"Detected corners: {len(corners)}")
    print(f"Successful tracks: {int(status.sum())}")
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
