# Syllabus

Lesson pages will be linked here as they are implemented.

## [0. Why Stabilization Matters](modules/00-motivation/index.md)

- Separate intentional camera motion, unwanted shake, and object motion.
- Observe how shake changes feature tracks, bounding boxes, and apparent target
  velocity.
- Trace the complete stabilization-before-tracking pipeline.

---

## [1. Images, Video, NumPy, and Coordinates](modules/01-images-video-numpy/index.md)

- Represent grayscale and color images as NumPy arrays.
- Read frames, inspect shapes and data types, and use image coordinates.
- Build a minimal OpenCV frame loop with deterministic debugging output.

---

## [2. Camera Geometry and 2D Transforms](modules/02-camera-geometry/index.md)

- Build intuition for the pinhole camera, intrinsics, and lens distortion.
- Use vectors, matrices, homogeneous coordinates, and transform composition.
- Compare translation, rigid, similarity, affine, and homography models.
- Identify planar-scene, pure-rotation, parallax, and distortion assumptions.

---

## [3. Measuring Visual Motion](modules/03-measuring-visual-motion/index.md)

- Detect Shi–Tomasi corners and track them with pyramidal Lucas–Kanade optical
  flow.
- Visualize correspondences and forward–backward tracking error.
- Use ORB matching as an alternative for recovery or reference registration.

---

## [4. Robust Camera-Motion Estimation](modules/04-robust-estimation/index.md)

- Explain why moving objects and incorrect matches are outliers.
- Use RANSAC to estimate translation, partial affine motion, and homography.
- Prefer the smallest motion model that explains the scene.
- Diagnose failures caused by water, parallax, low texture, repeated patterns,
  motion blur, and scene cuts.

---

## 5. Camera Trajectories and Smoothing

- Compose inter-frame transforms into a cumulative camera trajectory.
- Distinguish intended low-frequency motion from high-frequency shake.
- Apply a centered moving average for offline video.
- Apply a causal exponential smoother when future frames are unavailable.

---

## 6. Correction Warps and Borders

- Derive correction transforms from raw and smoothed trajectories.
- Warp frames with affine and projective OpenCV operations.
- Propagate valid-region masks and compare crop, zoom, and exposed-border
  tradeoffs.
- Understand what motion inpainting adds without implementing it yet.

---

## 7. UAV Robustness and Evaluation

- Validate transform code with Stabilo's exact synthetic homographies.
- Stabilize `Alpine.zip` while selecting static terrain and rejecting moving
  water.
- Measure residual motion, distortion, retained field of view, failure rate,
  and runtime.
- Reserve UAV-Test for varied final stress testing without paired ground truth.

---

## 8. Single-Object Tracking and State Estimation

- Initialize and update an OpenCV CSRT bounding-box tracker after stabilization.
- Keep all measurements in stabilized image coordinates.
- Use the bounding-box center as the Kalman measurement.
- Estimate `[cx, cy, vx, vy]` with a constant-velocity model and predict through
  brief missed observations.

---

## 9. Recorded-to-Live Capstone

- Compose frame input, motion estimation, smoothing, warping, tracking, Kalman
  estimation, and rendering as separate responsibilities.
- Run the complete pipeline on Alpine before changing the frame source.
- Accept a video file, USB camera, or network-stream URL through OpenCV
  `VideoCapture`.
- Report FPS and dropped frames, and prevent unbounded live-stream latency.
- Document known limitations and choose the next improvement from measured
  failures.
