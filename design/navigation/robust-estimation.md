# Robust Camera-Motion Estimation

- **Created:** 2026-12-04
- **Status:** Accepted
- **Description:** Defines the Module 4 teaching and implementation boundary
  for fitting camera-motion transforms when feature correspondences contain
  outliers.

## Key Decisions

- Teach consensus before matrix details: an inlier is a correspondence the
  candidate model predicts within a pixel threshold.
- Use RANSAC for translation, partial affine motion, and homography.
- Prefer the smallest model that explains the static background.
- Keep moving-object rejection as a model-fitting responsibility; tracking and
  masks are introduced later.

## Related Material

- [Module 3](../../docs/modules/03-measuring-visual-motion/index.md)
- [Module 4](../../docs/modules/04-robust-estimation/index.md)
- [RANSAC demo](../../examples/04-robust-estimation/ransac-demo/README.md)
