# UAV Video Stabilization Dataset Sources

These datasets support a progression from homography estimation to complete
UAV video stabilization and realistic stress testing.

## 1. Stabilo Benchmark

[Stabilo Benchmark](https://github.com/rfonod/stabilo-benchmark) is the best
starting point for learning feature detection, feature matching, RANSAC, and
homography estimation.

- The repository includes a small sample that runs without downloading the
  complete dataset.
- The static benchmark uses synthetic transformations with exact ground-truth
  homographies.
- The dynamic benchmark uses real hovering-UAV imagery with moving vehicles and
  audited ground-control points.
- The [complete dataset](https://doi.org/10.5281/zenodo.23623540) is about
  6.2 GB. The benchmark code is MIT-licensed and the data is CC BY 4.0.

Use this dataset first to verify that a feature-matching and homography pipeline
is numerically correct.

---

## 2. UAS Image-Velocimetry Stabilization Dataset

The [UAS image-velocimetry stabilization dataset](https://zenodo.org/records/4557921)
contains real unstabilized UAV image sequences and results from seven digital
stabilization tools. It is licensed under CC BY 4.0 and provides three cases:

- **Alpine:** 2.9 GB — recommended starting case.
- **Basento:** 5.7 GB.
- **Kolubara:** 8.2 GB.

### Is Alpine good for homography estimation?

Yes. Its mostly downward-looking view makes the static terrain approximately
planar, which suits a global homography. It also provides real UAV motion for
testing a practical stabilization pipeline.

The moving river surface does not obey a single rigid homography. Detect and
match features on riverbanks, rocks, buildings, and other static terrain. Use
RANSAC or a water mask to reject matches on the water.

Alpine does not provide exact ground-truth homographies. Its stabilized images
are outputs from existing tools, so use them for visual comparison rather than
as pixel-perfect targets. Validate the homography implementation with Stabilo
before applying it to Alpine.

---

## 3. UAV-Test

[UAV-Test](https://github.com/liutao23/LightStab) is a realistic final stress
test containing 92 unstable aerial sequences:

- 74 RGB and 18 infrared sequences.
- 1280×720 and 1920×1080 resolutions at 25 or 30 frames per second.
- Urban, highway, forest and mountain, waterfront, and industrial scenes.

The official repository provides the dataset download link. UAV-Test is an
evaluation dataset without paired stable targets or exact camera transforms,
so it is better for measuring stability, distortion, and cropping after the
algorithm already works.

---

## Recommended Learning Order

1. Use the Stabilo static sample to implement feature matching, RANSAC, and
   homography estimation against known transformations.
2. Download `Alpine.zip` and build the full trajectory-smoothing, warping, and
   border-handling pipeline on real UAV footage.
3. Use UAV-Test to evaluate the finished stabilizer on more varied and
   difficult aerial motion.

