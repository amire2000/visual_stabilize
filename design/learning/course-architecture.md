# Drone Video Stabilization Course Architecture

- **Created:** 2026-12-04
- **Status:** Accepted
- **Description:** Defines the beginner progression and capstone boundary for a
  classical drone video stabilizer used before single-object tracking.

## Key Decisions

- Teach the required NumPy, linear algebra, and camera model from the beginning.
- Use classical visual methods before introducing learned approaches.
- Develop against recorded Alpine footage before adapting to a live OpenCV
  stream.
- Validate transform correctness with Stabilo before evaluating real UAV shake.
- Progress from translation to partial affine motion, then use homography for
  approximately planar aerial scenes.
- Use centered trajectory smoothing offline and causal exponential smoothing
  for live input.
- Run a CSRT tracker after stabilization and estimate `[cx, cy, vx, vy]` with a
  constant-velocity Kalman filter in stabilized pixel coordinates.
- Defer AI stabilization, ROS 2, sensor fusion, multi-object tracking, and
  ground-plane localization.

## System Boundary

```mermaid
flowchart LR
  A[FrameSource] --> B[Motion Estimator]
  B --> C[Trajectory Smoother]
  C --> D[Frame Warper]
  D --> E[CSRT Tracker]
  E --> F[Kalman Estimator]
  D --> G[Renderer]
  F --> G
```

Each component has one responsibility so recorded and live sources can share
the same stabilization, tracking, and estimation logic.

## Related Course Material

- [Roadmap](../../docs/roadmap.md)
- [Syllabus](../../docs/syllabus.md)
- [Dataset sources](../../docs/sources.md)
- [Module 0: Why Stabilization Matters](../../docs/modules/00-motivation/index.md)
- [Module 1: Images, Video, NumPy, and Coordinates](../../docs/modules/01-images-video-numpy/index.md)
- [NumPy array basics](../../examples/01-images-video-numpy/array-basics/README.md)
- [Synthetic jitter demo](../../examples/00-motivation/jitter-demo/README.md)
- [Real drone comparison](../../examples/00-motivation/real-drone-demo/README.md)
- [Module 2: Camera Geometry and 2D Transforms](../../docs/modules/02-camera-geometry/index.md)
- [2D transform demo](../../examples/02-camera-geometry/transform-demo/README.md)
- [Module 3: Measuring Visual Motion](../../docs/modules/03-measuring-visual-motion/index.md)
- [Visual motion demo](../../examples/03-measuring-visual-motion/feature-tracking/README.md)
- [Gradient visualization](../../examples/03-measuring-visual-motion/gradient-visualization/README.md)

Later lesson pages and runnable examples will be linked when they are
implemented.
