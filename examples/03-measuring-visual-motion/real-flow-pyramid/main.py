"""Create a real-UAV video that visualizes flow intensity and pyramid tracking."""

from pathlib import Path

import cv2
import numpy as np

SOURCE = Path("docs/modules/00-motivation/images/real-drone-stabilization.mp4")
OUTPUT = Path("docs/modules/03-measuring-visual-motion/images/real-flow-pyramid.mp4")
SIZE = (320, 180)


def draw_flow(frame: np.ndarray, old_points: np.ndarray, new_points: np.ndarray, status: np.ndarray) -> np.ndarray:
    """Draw tracked feature arrows colored by displacement magnitude."""
    canvas = frame.copy()
    for old, new, ok in zip(old_points.reshape(-1, 2), new_points.reshape(-1, 2), status.ravel()):
        if not ok:
            continue
        magnitude = float(np.linalg.norm(new - old))
        # OpenCV uses BGR: low motion is orange, stronger motion becomes yellow.
        color = (0, min(255, int(70 + magnitude * 18)), 255)
        start = tuple(np.round(old).astype(int))
        end = tuple(np.round(new).astype(int))
        cv2.arrowedLine(canvas, start, end, color, 1, tipLength=0.25)
        cv2.circle(canvas, end, 2, (255, 255, 255), -1)
    return canvas


def label(frame: np.ndarray, title: str, subtitle: str) -> np.ndarray:
    """Add readable title and legend text to a video panel."""
    cv2.rectangle(frame, (0, 0), (SIZE[0], 40), (15, 23, 42), -1)
    cv2.putText(frame, title, (8, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)
    cv2.putText(frame, subtitle, (8, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.34, (190, 220, 255), 1, cv2.LINE_AA)
    return frame


def main() -> None:
    """Read real UAV footage and write synchronized flow and pyramid panels."""
    capture = cv2.VideoCapture(str(SOURCE))
    if not capture.isOpened():
        raise RuntimeError(f"Could not open {SOURCE}")
    fps = capture.get(cv2.CAP_PROP_FPS) or 25.0
    writer = cv2.VideoWriter(str(OUTPUT), cv2.VideoWriter_fourcc(*"mp4v"), fps, (SIZE[0] * 3, SIZE[1]))
    previous = None
    while True:
        ok, raw = capture.read()
        if not ok:
            break
        current = cv2.resize(raw, SIZE)
        gray = cv2.cvtColor(current, cv2.COLOR_BGR2GRAY)
        if previous is None:
            previous = gray
            continue
        points = cv2.goodFeaturesToTrack(previous, maxCorners=80, qualityLevel=0.01, minDistance=8)
        if points is None:
            previous = gray
            continue
        tracked, status, _ = cv2.calcOpticalFlowPyrLK(previous, gray, points, None, winSize=(21, 21), maxLevel=3)
        if tracked is None or status is None:
            previous = gray
            continue
        flow = draw_flow(current, points, tracked, status)
        coarse_previous = cv2.resize(previous, (160, 90))
        coarse_current = cv2.resize(gray, (160, 90))
        coarse_points = cv2.goodFeaturesToTrack(coarse_previous, maxCorners=40, qualityLevel=0.01, minDistance=5)
        pyramid = cv2.cvtColor(coarse_current, cv2.COLOR_GRAY2BGR)
        if coarse_points is not None:
            coarse_tracked, coarse_status, _ = cv2.calcOpticalFlowPyrLK(coarse_previous, coarse_current, coarse_points, None, winSize=(15, 15), maxLevel=2)
            if coarse_tracked is not None and coarse_status is not None:
                pyramid = draw_flow(pyramid, coarse_points, coarse_tracked, coarse_status)
        pyramid = cv2.resize(pyramid, SIZE)
        panels = [label(current, "REAL UAV FRAME", "same source footage"), label(flow, "FLOW INTENSITY", "longer / warmer arrows = more motion"), label(pyramid, "PYRAMID LEVEL", "half-size view makes large motion smaller")]
        writer.write(cv2.hconcat(panels))
        previous = gray
    capture.release()
    writer.release()
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
