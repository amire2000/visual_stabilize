"""Demonstrate Shi-Tomasi, pyramidal Lucas-Kanade, and ORB on a synthetic scene."""

from pathlib import Path

import cv2
import numpy as np

OUTPUT = Path("outputs/03-measuring-visual-motion/feature-tracking.png")


def make_frames() -> tuple[np.ndarray, np.ndarray]:
    """Create a textured synthetic scene and a translated second frame."""
    first = np.zeros((360, 520), dtype=np.uint8)
    for x in range(30, 500, 45):
        for y in range(30, 340, 45):
            cv2.rectangle(first, (x, y), (x + 20, y + 20), 150 + (x + y) % 100, 2)
            cv2.circle(first, (x + 10, y + 10), 4, 255, -1)
    cv2.putText(first, "STATIC TERRAIN", (105, 185), cv2.FONT_HERSHEY_SIMPLEX, 1.0, 255, 2)
    second = cv2.warpAffine(first, np.float32([[1, 0, 8], [0, 1, 5]]), (520, 360))
    return first, second


def main() -> None:
    """Track corners, check forward-backward consistency, and save a visual report."""
    first, second = make_frames()
    corners = cv2.goodFeaturesToTrack(first, maxCorners=120, qualityLevel=0.01, minDistance=8)
    if corners is None:
        raise RuntimeError("No corners detected in the synthetic frame")
    next_points, status, _ = cv2.calcOpticalFlowPyrLK(first, second, corners, None)
    if next_points is None or status is None:
        raise RuntimeError("Lucas-Kanade tracking returned no points")
    back_points, back_status, _ = cv2.calcOpticalFlowPyrLK(second, first, next_points, None)
    if back_points is None or back_status is None:
        raise RuntimeError("Backward tracking returned no points")

    errors = np.linalg.norm(corners.reshape(-1, 2) - back_points.reshape(-1, 2), axis=1)
    valid = status.ravel().astype(bool) & back_status.ravel().astype(bool) & (errors < 1.5)
    canvas = cv2.cvtColor(second, cv2.COLOR_GRAY2BGR)
    for start, end in zip(corners.reshape(-1, 2)[valid], next_points.reshape(-1, 2)[valid]):
        cv2.arrowedLine(canvas, tuple(np.round(start).astype(int)), tuple(np.round(end).astype(int)), (0, 180, 255), 1, tipLength=0.25)
        cv2.circle(canvas, tuple(np.round(end).astype(int)), 3, (40, 210, 70), -1)

    orb = cv2.ORB_create(nfeatures=200)
    key_a, desc_a = orb.detectAndCompute(first, None)
    key_b, desc_b = orb.detectAndCompute(second, None)
    if desc_a is None or desc_b is None:
        raise RuntimeError("ORB did not produce descriptors")
    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(desc_a, desc_b)
    matches = sorted(matches, key=lambda match: match.distance)[:30]
    report = cv2.drawMatches(first, key_a, second, key_b, matches, None, flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(OUTPUT), report)
    print(f"Detected corners: {len(corners)}")
    print(f"Forward-backward consistent tracks: {int(valid.sum())}")
    print(f"ORB matches shown: {len(matches)}")
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
