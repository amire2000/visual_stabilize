# Roadmap

## Final goal

Build a visual pipeline that stabilizes a drone-camera image stream before
single-object tracking, then estimates the target center and velocity in
stabilized pixel coordinates.

| Milestone | Modules | Outcome |
| --- | --- | --- |
| Motivation | 0 | Explain why camera shake corrupts tracking measurements. |
| Foundations | 1–2 | Work with frames, coordinates, camera geometry, and 2D transforms. |
| Motion estimation | 3–4 | Measure visual motion and robustly estimate the camera transform. |
| Classical stabilizer | 5–6 | Smooth the camera path, warp frames, and manage exposed borders. |
| UAV validation | 7 | Test assumptions and measure stability, distortion, crop, and runtime. |
| Tracking and estimation | 8 | Track one object and estimate its pixel position and velocity. |
| Capstone | 9 | Run the composed pipeline on recorded footage and a live OpenCV stream. |

## Capstone pipeline

The final pipeline keeps calculation, input, tracking, and visualization
responsibilities separate:

```mermaid
flowchart LR
  A[Frame source] --> B[Motion estimator]
  B --> C[Trajectory smoother]
  C --> D[Correction warp]
  D --> E[CSRT tracker]
  E --> F[Kalman estimator]
  D --> G[Renderer]
  F --> G
```

The recorded version uses Alpine frames. The live version accepts a video file,
USB camera, or network-stream URL through OpenCV `VideoCapture`.

## Recommended sequence

1. Complete Modules 0–4 before attempting stabilization.
2. Validate homography estimation against Stabilo's known synthetic transforms.
3. Build the offline stabilizer in Modules 5–7 and test it on Alpine.
4. Add the tracker and Kalman estimator only after the correction warp is stable.
5. Adapt the same components to a live source in the capstone.

## Completion criteria

The capstone is complete when it can:

- process Alpine frames without losing the sequence on normal camera motion;
- report residual motion, distortion, retained field of view, failures, and FPS;
- keep tracking measurements in stabilized image coordinates;
- estimate `[cx, cy, vx, vy]` and predict through brief missed measurements;
- process a live OpenCV source without unbounded buffering or latency.

## Deferred extensions

AI stabilization, ROS 2, visual–inertial fusion, multi-object tracking, and
ground-plane localization are separate follow-on topics.
