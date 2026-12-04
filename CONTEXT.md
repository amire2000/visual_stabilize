# Drone Video Stabilization for Visual Tracking

## Domain model

The course treats stabilization as the visual front end of a single-object
tracking pipeline. It begins with recorded image sequences and then reuses the
same components for a live OpenCV stream.

- A **frame** is one image sampled from a video or camera stream.
- The **camera frame** is a 3D coordinate system fixed to the camera. The
  **image plane** is the 2D plane where camera rays become image points.
- **Camera intrinsics** \(f_x, f_y, c_x, c_y\) map normalized camera coordinates
  to pixels. The **principal point** \((c_x,c_y)\) is where the optical axis
  meets the image plane.
- **Homogeneous coordinates** represent a 2D point as a scale-equivalent
  three-vector so translation and perspective fit in matrix products.
- **Camera motion** moves the whole observed scene. **Object motion** moves a
  target relative to that scene.
- A **feature** is a repeatable image point. A **correspondence** associates the
  same scene point between frames.
- **Optical flow** estimates how image points move between nearby frames.
  **Forward-backward error** checks tracking consistency by tracking a point
  forward and then back to its starting frame.
- **ORB** is a binary feature detector and descriptor used to match points when
  local tracking needs recovery or reference registration.
- **Inliers** agree with one candidate camera-motion model within a pixel
  threshold. **Outliers** do not agree because of bad matches, moving objects,
  or scene changes. **RANSAC** repeatedly tests small random samples and keeps
  the model with the strongest consensus set.
- A **transform** maps points between coordinate systems. The course progresses
  through translation, rigid, similarity, affine, and projective models.
- A **homography** is a projective transform suitable for a planar scene or a
  camera rotating about its optical center. It is not a universal motion model.
- The **raw camera trajectory** is the cumulative motion estimated from frame
  correspondences. The **smoothed trajectory** removes unwanted high-frequency
  shake while preserving intended motion.
- A **correction warp** maps a frame from the raw trajectory to the smoothed
  trajectory. Its **valid region** contains pixels supported by source imagery.
- **Stabilized coordinates** are image-pixel coordinates after the correction
  warp. Tracking measurements and state estimates use this coordinate system.
- A **tracker** produces a target bounding-box measurement. The course uses a
  classical CSRT tracker.
- A **state estimator** filters measurements and predicts through short missed
  observations. The Kalman state is `[cx, cy, vx, vy]` in stabilized pixels.

## Boundaries

- The core method is classical and visual-only: no IMU, GPS, or flight-control
  telemetry is required.
- The capstone tracks one initialized object, not multiple detected objects.
- Recorded Alpine footage comes before an OpenCV live stream.
- AI stabilization, ROS 2 integration, and ground-plane localization in meters
  are deferred to later work.
