# Module 3: Measuring Visual Motion

## By the end, you will be able to

- Explain why **[corners](#why-track-corners)** are useful tracking features.
- Describe **[optical flow](#lucas-kanade-optical-flow)** and its small-motion assumption.
- Explain how an **[image pyramid](#why-use-an-image-pyramid)** helps track larger movement.
- Use **[forward-backward error](#check-tracks-with-forward-backward-error)** to reject unreliable tracks.
- Compare **[ORB matching](#orb-matching-for-recovery)** with frame-to-frame optical flow.
- Run the **[feature-tracking demo](#run-the-demo)** and interpret its visual output.

This module introduces:

- finding repeatable points in an image;
- following those points into the next frame;
- checking whether a tracked point is trustworthy;
- matching distinctive patches when nearby-frame tracking is not enough.

Prerequisite: [Module 2: camera geometry and 2D transforms](../02-camera-geometry/index.md).
Next: [Module 4: robust camera-motion estimation](../../syllabus.md#4-robust-camera-motion-estimation).

---

## The Goal: Corresponding Points

Before estimating camera motion, we need evidence about how the image changed.
The key evidence is a set of **correspondences**: locations in two frames that
belong to the same scene point.

![Feature points in two frames connected by displacement arrows](images/correspondence.svg)

For each tracked point, we record its coordinates in the two frames and
calculate the displacement:

\[
\begin{aligned}
\mathbf{p}_t &= (u_t, v_t), &\quad
\mathbf{p}_{t+1} &= (u_{t+1}, v_{t+1}),\\
\mathbf{d}_t &= \mathbf{p}_{t+1} - \mathbf{p}_t.
\end{aligned}
\]

Here, \(\mathbf{p}_t\) is the feature location in the earlier frame,
\(\mathbf{p}_{t+1}\) is its location in the next frame, and \(\mathbf{d}_t\)
is the measured image motion.
Many background point displacements tend to agree when the camera moves. Later,
Module 4 will robustly fit a transform to these measurements.

---

## Why Track Corners?

### Intuition first

Imagine tracking a tiny patch on a blank wall. Sliding the patch sideways barely
changes its appearance, so there is no clear answer for where it went. A corner
has visible edges in two directions; shifting it horizontally or vertically
changes the local pattern. That makes its position easier to identify.

![Corners and textured patches provide trackable local structure](images/correspondence.svg)

The Shi–Tomasi detector scores small image patches by how much they change when
shifted in either direction. It keeps strong corner candidates and spaces them
out so many measurements do not cluster on one edge.

### Practical limits

- A flat, textureless road may contain too few corners.
- Repeated roof tiles can produce ambiguous lookalikes.
- Motion blur smears the corner and weakens its position estimate.
- Moving cars, water, or vegetation create features that do not follow the
  static scene.

Feature detection finds promising points; it does not prove they are static or
correct. Tracking checks their movement, and robust estimation later rejects
inconsistent measurements.

### Real scenes that expose these limits

These photographs make the failure modes concrete. Look for the visual signal
that a detector or tracker would have to use:

| Low texture and repeated structure | Blur and large aerial context |
| --- | --- |
| ![Aerial road crossing taiga, with long low-texture regions](images/aerial-road.jpg)<br>*Long stretches of road and forest can contain few stable, distinctive corners.* | ![Long-exposure motion blur](images/motion-blur.jpg)<br>*Blur spreads edges, so the best corner location becomes uncertain.* |
| ![Repeated roof tiles](images/roof-tiles.jpg)<br>*Repeated tiles produce many similar patches, making matches ambiguous.* | ![Aerial photograph of Trondheim](images/aerial-trondheim.png)<br>*Large scenes combine roads, roofs, vegetation, and water with different texture and motion behavior.* |

The fourth image is a useful reminder that a drone frame can contain several
regions at once. A tracker may find strong points on roofs or water, but those
points can disagree with the static terrain model. Module 4 uses robust
estimation to reduce the influence of such outliers.

Image sources: [Aerial road, CC BY-SA 4.0](https://commons.wikimedia.org/wiki/File:Aerial_view_of_a_road_crossing_the_ta%C3%AFga.jpg),
[Motion blur, CC0](https://commons.wikimedia.org/wiki/File:Motion_blur_(source_1).jpg),
[Roof tiles, CC0](https://commons.wikimedia.org/wiki/File:Roof_tiles.jpg), and
[Aerial Trondheim, CC BY-SA 3.0](https://commons.wikimedia.org/wiki/File:Aerial_photo_of_Trondheim.png).

<div class="quiz" data-answer="corner" data-explanation="A corner has intensity structure in two directions, so small shifts change the patch clearly and make its position easier to localize.">
  <p><strong>Checkpoint:</strong> Why is a corner generally easier to track than a point on a blank wall?</p>
  <label class="quiz-option"><input type="radio" name="motion-corner" value="corner"> Its image patch changes detectably when shifted in either direction.</label>
  <label class="quiz-option"><input type="radio" name="motion-corner" value="color"> Corners always have a unique color.</label>
  <label class="quiz-option"><input type="radio" name="motion-corner" value="static"> A corner guarantees the object is stationary.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Lucas-Kanade Optical Flow

### Intuition first

Lucas–Kanade asks: “Where did this small patch move so its pixels look most
like they did in the previous frame?” It searches near the old location and
uses nearby image gradients to refine the new location.

Under a simple brightness-constancy assumption, a pixel keeps roughly the same
brightness while moving. If the point moves by \((\Delta u,\Delta v)\) between
two consecutive frames, then:

### What does (I) mean?

In this equation, (I) means **image intensity**: the brightness measured at a
pixel location and a particular time. For a grayscale image, it is usually one
number from 0 (black) to 255 (white). It is not the name of an object and it is
not a separate image.

![The same bright feature keeps approximately the same intensity while moving](images/intensity-flow.svg)

For example, (I(100,50,t)=220) means “the pixel at column 100, row 50 in
frame (t) has brightness 220.” If that feature moves by
((\Delta u,\Delta v)=(8,4)), the next frame samples it near
((108,54)). Brightness constancy says the new sample should still be close to
220, allowing small changes from noise, lighting, and interpolation.

\[
I(u, v, t)
\;\approx\;
I\!\left(u + \Delta u,\; v + \Delta v,\; t + 1\right).
\]

The left side samples the point before the motion. The right side samples the
new location in the next frame. The approximation allows small changes from
noise, lighting, and interpolation.
One pixel does not provide enough information to recover two motion components.
Lucas–Kanade combines a neighborhood of pixels, assuming they share similar
local motion, to solve for \((\Delta u,\Delta v)\).

### What “nearby image gradients” means

An image gradient measures how quickly brightness changes around a pixel. In a
small neighborhood, Lucas–Kanade uses two directional derivatives:

\[
I_x = \frac{\partial I}{\partial u},
\qquad
I_y = \frac{\partial I}{\partial v}.
\]

\(I_x\) is strong near a vertical edge because brightness changes as we move
left or right. \(I_y\) is strong near a horizontal edge because brightness
changes as we move up or down. “Nearby” means the pixels inside the local
tracking window around one feature, not pixels from the entire image.

![Three real image sequences showing the original patch, horizontal gradient Ix, and vertical gradient Iy](images/gradient-sequences.png)

Each row is one real scene. Bright colors in the gradient panels mark places
where brightness changes strongly; dark regions provide little directional
evidence. Lucas–Kanade combines many \((I_x,I_y)\) samples in its window with
the observed brightness changes to estimate one displacement for the patch.

An isolated straight edge still creates an ambiguity: motion along the edge is
hard to determine because the pixels look similar after sliding along it. A
corner or textured patch has strong evidence in both directions, which is why
Shi–Tomasi corners are good inputs for optical flow.

The runnable example at
`examples/03-measuring-visual-motion/gradient-visualization/README.md`
regenerates this three-row image from the local real-image assets.

### A minimal Lucas-Kanade program

The full feature demo also includes ORB and forward-backward checks. Start with
this smaller program to see the basic data flow:

```python
import cv2

first, second = make_frames()

# 1. Find strong corners in the first frame.
corners = cv2.goodFeaturesToTrack(
    first, maxCorners=80, qualityLevel=0.01, minDistance=12
)

# 2. Search for those same patches in the next frame.
next_points, status, _ = cv2.calcOpticalFlowPyrLK(
    first, second, corners, None, winSize=(21, 21), maxLevel=2
)

# 3. Keep the points for which OpenCV reports a successful track.
for start, end, found in zip(corners, next_points, status.ravel()):
    if found:
        draw_arrow(start, end)
```

Each line has one responsibility:

1. `goodFeaturesToTrack` returns candidate points as an array of pixel
   coordinates. It is the Shi–Tomasi detector from this module.
2. `calcOpticalFlowPyrLK` receives the two grayscale frames and the old points.
   `winSize` sets the local search window; `maxLevel=2` allows two smaller
   pyramid levels for larger displacement.
3. The method returns three arrays:

   - `next_points`: the estimated locations in the second frame, with shape
     `(N, 1, 2)`. The final `2` stores the floating-point `(u, v)` coordinate.
   - `status`: one byte per point, with shape `(N, 1)`. A value of `1` means
     OpenCV found a usable track; `0` means the search failed.
   - `err`: one tracking error value per point, also shaped `(N, 1)`. Smaller
     values usually mean a better local match, but this value alone does not
     detect moving objects or globally incorrect matches.

   If three corners were detected, the shapes look like this:

   ```text
   corners / next_points: (3, 1, 2)
   [ [[120.4,  80.1]],    # point 0: (u, v)
     [[250.0, 140.7]],    # point 1
     [[410.2, 220.5]] ]   # point 2

   status: (3, 1)
   [ [[1]],               # point 0 succeeded
     [[0]],               # point 1 failed
     [[1]] ]              # point 2 succeeded
   ```

   The dimensions have a simple meaning: `N` is the number of features, the
   middle `1` is OpenCV's one-point container, and `2` stores the two pixel
   coordinates. `next_points[2, 0]` is therefore the third point's `(u, v)`
   location. `status[2, 0] == 1` tells us that this third estimate is usable.
   Flatten only the status array when building a mask:

   ```python
   good = status.ravel() == 1  # shape (N,), for example [True, False, True]
   good_old = corners[good]
   good_new = next_points[good]
   ```

   A typical filtering step is:

   ```python
   good_old = corners[status.ravel() == 1]
   good_new = next_points[status.ravel() == 1]
   ```

   `good_old[i]` and `good_new[i]` remain a correspondence pair. The arrays
   must be filtered with the same mask so an old point is never paired with a
   different new point. A production pipeline also checks forward-backward
   error and a robust camera-motion model.
4. `draw_arrow` is a placeholder for visualization. The runnable file contains
   the complete drawing code using `cv2.arrowedLine`.

Run the complete beginner example with:

```bash
uv run python examples/03-measuring-visual-motion/lucas-kanade-basics/main.py
```

The complete source is:

```python
"""Track Shi-Tomasi corners in two simple synthetic frames."""

import cv2
import numpy as np

first, second = make_frames()

corners = cv2.goodFeaturesToTrack(
    first, maxCorners=80, qualityLevel=0.01, minDistance=12
)

next_points, status, _ = cv2.calcOpticalFlowPyrLK(
    first, second, corners, None, winSize=(21, 21), maxLevel=2
)

for start, end, found in zip(corners, next_points, status.ravel()):
    if found:
        start_xy = tuple(np.round(start.ravel()).astype(int))
        end_xy = tuple(np.round(end.ravel()).astype(int))
        cv2.arrowedLine(report, start_xy, end_xy, (0, 180, 255), 2)
```

The runnable file also contains the small frame generator, error checks, and
image-saving code. It writes the result below, where orange arrows show
displacement and green dots show tracked endpoints:

![Lucas-Kanade result showing tracked corners and motion arrows](images/lucas-kanade-basics-result.png)

Read the result from left to right in each arrow:

- The **blue dot** is the corner location from the first frame.
- The **orange arrow** is the displacement estimated by Lucas–Kanade.
- The **green dot** is the predicted location in the second frame.

The repeated square pattern is synthetic texture created for the demo. The
whole pattern was shifted by a known amount, so the arrows should point in a
similar direction and have similar length. In real footage, disagreement among
arrows can come from blur, moving objects, parallax, or failed matches. That is
why the next stages use forward-backward checks and RANSAC.

The full instructions are in
`examples/03-measuring-visual-motion/lucas-kanade-basics/README.md`.

The core assumption is **small motion between frames**. Large jumps can move a
feature outside the local search region, which is why the method uses image
pyramids.

<div class="quiz" data-answer="patch" data-explanation="Lucas–Kanade combines image-gradient evidence from a local patch to estimate horizontal and vertical displacement.">
  <p><strong>Checkpoint:</strong> How does Lucas–Kanade get two motion components from image evidence?</p>
  <label class="quiz-option"><input type="radio" name="motion-lk" value="patch"> It combines gradient measurements from a neighborhood patch.</label>
  <label class="quiz-option"><input type="radio" name="motion-lk" value="single"> It reads motion from one pixel's brightness alone.</label>
  <label class="quiz-option"><input type="radio" name="motion-lk" value="depth"> It measures the object's physical depth.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Why Use an Image Pyramid?

An image pyramid is a sequence of progressively smaller, slightly blurred copies
of an image. A large movement in the original becomes a smaller movement at a
coarse level. Track there first, then refine the estimate while moving back to
finer detail.

![Coarse-to-fine image pyramid shrinks large apparent movement for tracking](images/pyramid.svg)

Pyramids extend the useful motion range, but they do not make every track
reliable. At coarse resolution, small details disappear; at fine resolution,
blur, occlusion, and repeated texture still cause errors. The implementation
chooses a maximum pyramid level and local window, so those parameters trade
speed, detail, and capture range.

### See it on real UAV footage

This synchronized sequence uses the real RIVeR drone recording. The middle
panel draws Lucas–Kanade arrows over the frame: longer and warmer arrows mean
larger image displacement. The right panel tracks a half-size pyramid level,
where the same physical movement covers fewer pixels and becomes easier for a
small local search to capture.

<video controls loop muted playsinline style="width: 100%">
  <source src="images/real-flow-pyramid.mp4" type="video/mp4">
  Your browser does not support embedded MP4 video.
</video>

Regenerate it with
`examples/03-measuring-visual-motion/real-flow-pyramid/README.md`.

---

## Check Tracks with Forward-Backward Error

Track a point from frame A to B, then track the result back from B to A. If the
backward track returns close to the starting point, the measurement is
self-consistent. If it returns far away, treat the point as suspicious.

![Forward and backward tracking comparison with a visible bad-track residual](images/forward-backward.svg)

The forward-backward error is
\[
e_{FB}=\left\|\mathbf{p}_t-\widehat{\mathbf{p}}_t\right\|_2,
\]
where \(\widehat{\mathbf{p}}_t\) is the backward-tracked location. A pixel
threshold such as 1–2 pixels is a starting point, not a universal constant: it
depends on image scale, blur, and noise.

This check catches many failures, but a wrong match can sometimes be
consistent in both directions. It is a quality signal, not proof of truth.

<div class="quiz" data-answer="return" data-explanation="A large return distance means forward and backward tracking disagree, so the point is likely unreliable and should be rejected or down-weighted.">
  <p><strong>Checkpoint:</strong> What should you infer from a large forward-backward error?</p>
  <label class="quiz-option"><input type="radio" name="motion-fb" value="reliable"> The feature is definitely reliable.</label>
  <label class="quiz-option"><input type="radio" name="motion-fb" value="return"> The tracking is inconsistent and likely unreliable.</label>
  <label class="quiz-option"><input type="radio" name="motion-fb" value="camera"> The camera stopped moving.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## ORB Matching for Recovery

Optical flow follows a selected point from one frame to its nearby neighbor.
ORB takes another route: it finds distinctive keypoints, builds a compact
binary descriptor for each local patch, then matches descriptors across
images. A Hamming distance counts how many bits differ between two descriptors.

![ORB detects keypoints and matches local binary descriptors across frames](images/orb-matching.svg)

ORB is helpful when you need to reconnect after a gap, register a frame to a
reference image, or recover points after local tracking fails. It may return
ambiguous or incorrect matches on repeated textures, so later RANSAC will test
whether matches agree with a common transform.

For dense, nearby video frames, pyramidal Lucas–Kanade usually gives smooth,
direct point motion with less descriptor matching overhead. The methods
complement each other; neither is universally best.

<div class="quiz" data-answer="orb" data-explanation="ORB descriptors help match distinctive local patches across separated images and can support recovery or reference registration.">
  <p><strong>Checkpoint:</strong> When is ORB especially useful?</p>
  <label class="quiz-option"><input type="radio" name="motion-orb" value="every"> It always replaces every adjacent-frame optical-flow track.</label>
  <label class="quiz-option"><input type="radio" name="motion-orb" value="orb"> To match distinctive patches across a gap or to a reference frame.</label>
  <label class="quiz-option"><input type="radio" name="motion-orb" value="depth"> To directly estimate metric scene depth.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Run the Demo

The example creates two synthetic frames with a known shift, detects Shi–Tomasi
corners, tracks them using pyramidal Lucas–Kanade, checks forward-backward
consistency, and draws ORB matches.

```bash
uv run python examples/03-measuring-visual-motion/feature-tracking/main.py
```

The output image is saved to
`outputs/03-measuring-visual-motion/feature-tracking.png`. Orange arrows show
the tracked feature displacement. Open the image to inspect the separate ORB
match view. Full commands and limitations are documented in
`examples/03-measuring-visual-motion/feature-tracking/README.md`.

---

## Hands-On Exercise

1. Run the demo and note the number of forward-backward-consistent tracks.
2. In `main.py`, change the synthetic frame shift from `(8, 5)` to `(24, 15)`.
3. Predict whether more tracks will fail as the point displacement grows.
4. Run the demo again. Increase the Lucas–Kanade pyramid level and compare.
5. Explain why a higher level helps with larger motion but can lose fine detail.

Next, [Module 4 estimates camera motion robustly](../../syllabus.md#4-robust-camera-motion-estimation)
from these correspondences and rejects outliers.
