# Module 2: Camera Geometry and 2D Transforms

## By the end, you will be able to

- Trace a point through **[camera and image coordinates](#from-the-world-to-a-pixel)**.
- Explain the **[pinhole camera model](#the-pinhole-camera-model)** using depth and focal length.
- Interpret the **[intrinsic matrix](#camera-intrinsics)** and its principal point.
- Use **[homogeneous coordinates](#homogeneous-coordinates)** to transform 2D points.
- Compare **[translation, rigid, similarity, affine, and homography models](#the-transform-family)**.
- Recognize **[parallax and lens-distortion failures](#when-one-transform-is-not-enough)**.

This module introduces:

- how a 3D scene becomes a 2D image;
- why pixel motion depends on camera geometry;
- how increasingly flexible 2D transforms move image points;
- when a homography is useful for a drone view—and when it is not.

Prerequisite: [Module 1 topics](../../syllabus.md#1-images-video-numpy-and-coordinates),
especially image coordinates and arrays. The example here uses only Python's
standard library, so you can still run it before Module 1 is implemented.

---

## The Stabilizer's Geometric Job

A drone records rays of light, not world coordinates. The camera turns each 3D
scene point into one 2D pixel. When the camera moves, the ray for the same scene
point lands on a different pixel in the next frame.

A visual stabilizer therefore asks:

> Which 2D mapping best moves the background points in the current frame back
> to their locations in a reference frame?

The mapping is an approximation. A translation has little freedom and is easy
to estimate. A homography has much more freedom and can describe perspective,
but it can also bend the image incorrectly when the scene violates its
assumptions.

---

## From the World to a Pixel

Follow one stationary landmark from the world into the recorded image:

![Four stages from world coordinates to camera coordinates, normalized coordinates, and pixels](images/coordinate-spaces.svg)

1. **World coordinates** describe the point in a fixed scene coordinate system.
2. **Camera coordinates** describe the same point relative to the moving camera.
3. **Normalized coordinates** divide horizontal and vertical position by depth.
4. **Pixel coordinates** scale and shift the normalized point onto the sensor.

Stabilization starts at the final stage. Feature tracking gives pixel
correspondences such as \((u_t, v_t) \leftrightarrow (u_{t+1}, v_{t+1})\).
Later modules use many such pairs to estimate the shared camera motion.

---

## The Pinhole Camera Model

### Intuition first

Hold a finger near your eye, then move it farther away. Its real size does not
change, but its image becomes smaller. The pinhole model captures that behavior:
all rays pass through one camera center and meet an image plane.

![Side view of pinhole projection showing that a farther object has a smaller image](images/pinhole-projection.svg)

The image-plane marks are easiest to compare up close. Magenta is the near
object projection; dashed orange is the far object projection. Both objects
have the same world height.

![Zoomed comparison of the near and far object projections on the image plane](images/image-plane-zoom.svg)

Depth is the key. Equal world motion does not always produce equal pixel motion:
a nearby roof edge can sweep across more pixels than distant terrain.

### The necessary mathematics

Let a point in the camera frame be

\[
P_c = [X_c, Y_c, Z_c]^T,
\]

where (Z_c) is depth. Its normalized image coordinates are

\[
x = \frac{X_c}{Z_c}, \qquad y = \frac{Y_c}{Z_c}.
\]

The division explains perspective: doubling (Z_c) while keeping (X_c) and
(Y_c) fixed halves both normalized coordinates.

<div class="quiz" data-answer="half" data-explanation="Normalized coordinates divide by depth, so doubling depth halves x and y when X and Y stay fixed.">
  <p><strong>Checkpoint:</strong> A point keeps the same X and Y but its depth Z doubles. What happens to its normalized image coordinates?</p>
  <label class="quiz-option"><input type="radio" name="geometry-depth" value="double"> They double.</label>
  <label class="quiz-option"><input type="radio" name="geometry-depth" value="half"> They are halved.</label>
  <label class="quiz-option"><input type="radio" name="geometry-depth" value="same"> They remain unchanged.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Camera Intrinsics

Normalized coordinates have no pixel units. Camera **intrinsics** convert them
to the image's column and row coordinates:

\[
\begin{aligned}
u &= f_x x + c_x,\\
v &= f_y y + c_y.
\end{aligned}
\]

![Image plane with focal scales, principal point, pixel axes, and intrinsic matrix](images/intrinsics.svg)

The same operation is written with the intrinsic matrix

\[
K =
\begin{bmatrix}
f_x & 0 & c_x\\
0 & f_y & c_y\\
0 & 0 & 1
\end{bmatrix}.
\]

- **(f_x, f_y) — focal scales:** convert normalized distance to horizontal
  and vertical pixels, for example (u-c_x=f_xx).
- **(c_x, c_y) — principal point:** locate the optical axis in the image, for
  example the image center is only an approximation of ((c_x,c_y)).
- **(u, v) — pixel coordinates:** name the measured column and row, for
  example a feature may be at ((u,v)=(420,180)).

### What focal scale means

The focal scale is the camera's focal length expressed in **pixels**. It tells
how many pixels a unit of normalized image distance covers. For example, if
\(x=X_c/Z_c=0.1\) and \(f_x=800\) pixels, the point lies \(800\cdot0.1=80\)
pixels to the right of the principal point:

\[
u = c_x + f_x\frac{X_c}{Z_c}.
\]

So \(X_c/Z_c\) is not the focal scale. It is a dimensionless coordinate; \(f_x\)
converts that coordinate to pixel distance.

### How to calculate focal scale

If you know the physical focal length \(f\) and the sensor pixel pitch \(s_x\)
(physical width of one pixel), then

\[
f_x = \frac{f}{s_x}.
\]

Use the same physical units for both values. For instance, a \(4\,\mathrm{mm}\)
focal length and \(0.005\,\mathrm{mm/pixel}\) pixel pitch give
\(f_x=800\) pixels. Likewise, \(f_y=f/s_y\), where \(s_y\) is vertical pixel
pitch. Many cameras have square pixels, so these values are often close, but
calibration estimates them separately.

Usually, you do not need to measure pixel pitch yourself. Camera calibration
estimates \(f_x\), \(f_y\), \(c_x\), and \(c_y\) from several images of a known
pattern, such as a checkerboard. The algorithm adjusts these values until
projected pattern points line up with their observed pixel locations.
Calibration is specific to a camera and image size; changing zoom, focus, or
resolution can change the effective intrinsics.

<div class="quiz" data-answer="pixels" data-explanation="Focal scale converts dimensionless normalized image distance into pixel distance from the principal point.">
  <p><strong>Checkpoint:</strong> If normalized coordinate x = 0.1 and fₓ = 800 pixels, how far is the pixel from cₓ horizontally?</p>
  <label class="quiz-option"><input type="radio" name="geometry-focal-scale" value="80"> 80 pixels.</label>
  <label class="quiz-option"><input type="radio" name="geometry-focal-scale" value="800"> 800 pixels.</label>
  <label class="quiz-option"><input type="radio" name="geometry-focal-scale" value="0.1"> 0.1 pixels.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

The intrinsic matrix models ideal perspective. Real lenses also bend rays.
Calibration estimates both (K) and distortion coefficients so an image can be
undistorted before a global motion model is fitted.

<div class="quiz" data-answer="axis" data-explanation="The principal point is where the camera's optical axis intersects the image plane; it is commonly near, but not guaranteed to equal, the image center.">
  <p><strong>Checkpoint:</strong> What does the principal point describe?</p>
  <label class="quiz-option"><input type="radio" name="geometry-principal-point" value="axis"> Where the optical axis meets the image plane.</label>
  <label class="quiz-option"><input type="radio" name="geometry-principal-point" value="depth"> The depth of the nearest object.</label>
  <label class="quiz-option"><input type="radio" name="geometry-principal-point" value="shake"> The average camera shake.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Homogeneous Coordinates

A 2D point ((x,y)) becomes the three-vector

\[
p = [x,y,1]^T.
\]

This extra coordinate lets one 3×3 matrix express translation, rotation, scale,
shear, and perspective. After multiplication, divide by the last coordinate to
return to ordinary pixels.

![Pipeline for lifting a point to homogeneous coordinates, applying a matrix, and dividing by scale](images/homogeneous-coordinates.svg)

For a homography (H),

\[
\begin{bmatrix}a\\b\\w\end{bmatrix}
= H
\begin{bmatrix}x\\y\\1\end{bmatrix},
\qquad
(x',y') = \left(\frac{a}{w},\frac{b}{w}\right).
\]

The symbol \(\sim\) means “equal up to a nonzero scale,” so the same relationship
is often shortened to \(p' \sim Hp\).

- **\([x,y,1]^T\) — homogeneous point pattern:** adds a scale coordinate, for
  example \([10,20,1]^T\).
- **\(H\) — transform matrix:** maps the source point to an unnormalized target,
  for example \(q=Hp\).
- **\(\sim\) — projective equivalence marker:** says vectors differing only by
  scale represent the same point, for example
  \([2,4,2]^T\sim[1,2,1]^T\).

<div class="quiz" data-answer="divide" data-explanation="A homography produces the homogeneous vector [a, b, w]. Dividing a and b by w returns the ordinary 2D pixel and creates perspective effects.">
  <p><strong>Checkpoint:</strong> After computing <code>q = H p = [a, b, w]</code>, how do you recover a pixel?</p>
  <label class="quiz-option"><input type="radio" name="geometry-homogeneous" value="drop"> Drop <code>w</code> and use <code>(a, b)</code>.</label>
  <label class="quiz-option"><input type="radio" name="geometry-homogeneous" value="divide"> Divide by <code>w</code> and use <code>(a/w, b/w)</code>.</label>
  <label class="quiz-option"><input type="radio" name="geometry-homogeneous" value="multiply"> Multiply by <code>w</code> and use <code>(aw, bw)</code>.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## The Transform Family

Choose the least flexible model that explains the visible background motion.
Every extra degree of freedom needs more reliable point pairs and gives outliers
more opportunity to produce a plausible but wrong fit.

![Five transform models with increasing freedom and their preserved geometric properties](images/transform-family.svg)

- **Translation — 2 degrees of freedom:** horizontal and vertical shift, for
  example small jitter from a nearly fixed downward camera.
- **Rigid transform — 3 degrees of freedom:** translation plus rotation, for
  example yaw with almost no scale change.
- **Similarity transform — 4 degrees of freedom:** rigid motion plus one uniform
  scale, for example a modest altitude change.
- **Affine transform — 6 degrees of freedom:** adds independent scale and shear,
  for example a weak perspective change over nearly planar ground.
- **Homography — 8 degrees of freedom:** adds full projective perspective, for
  example an oblique view of a flat field.

The homography has nine entries but only eight degrees of freedom because
multiplying every entry by the same nonzero value describes the same mapping.

### Composition order

Several motions can be composed by matrix multiplication. With column vectors,

\[
p' = T R p
\]

means “rotate first, then translate.” Matrix order is read from right to left.
In general, (TR \ne RT): translating a point and then rotating it usually
lands somewhere else.

<div class="quiz" data-answer="similarity" data-explanation="A similarity transform is the smallest listed model that represents translation, rotation, and one uniform scale while preserving shape and angles.">
  <p><strong>Checkpoint:</strong> The drone view shifts, rotates, and changes by one uniform scale. Which is the smallest suitable model?</p>
  <label class="quiz-option"><input type="radio" name="geometry-model" value="translation"> Translation.</label>
  <label class="quiz-option"><input type="radio" name="geometry-model" value="similarity"> Similarity.</label>
  <label class="quiz-option"><input type="radio" name="geometry-model" value="homography"> Homography.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## See the Models Move the Same Shape

The dashed polygon is the source. Each blue polygon is produced by applying a
different 3×3 matrix to the same source points.

![Generated comparison of identity, translation, similarity, affine, and homography transforms](images/transform-demo.svg)

Run the generator from the repository root:

```bash
uv run python examples/02-camera-geometry/transform-demo/main.py
```

Expected output:

```text
Created docs/modules/02-camera-geometry/images/transform-demo.svg
```

The central operation is deliberately small:

```python
def apply(matrix: Matrix, point: Point) -> Point:
    """Apply a homogeneous 3×3 transform and divide by its final scale."""
    x, y = point
    hx = matrix[0][0] * x + matrix[0][1] * y + matrix[0][2]
    hy = matrix[1][0] * x + matrix[1][1] * y + matrix[1][2]
    hw = matrix[2][0] * x + matrix[2][1] * y + matrix[2][2]
    if abs(hw) < 1e-9:
        raise ValueError("Transform sent a point to infinity")
    return hx / hw, hy / hw
```

---

## When One Transform Is Not Enough

A homography exactly relates two views of the same **plane**. It also relates
views under ideal **pure camera rotation**, because rotation changes ray
directions without revealing depth-dependent translation.

Real low-altitude UAV footage often contains several depths. A translating
camera makes nearby objects move more than distant ones: this is **parallax**.
Lens distortion is another problem because it bends lines nonlinearly.

![Parallax from near and far points beside ideal and barrel-distorted image grids](images/parallax-distortion.svg)

A single homography is a strong candidate when:

- the ground is approximately planar;
- most reliable features lie on that ground plane;
- the field of view is not extremely wide, or images were undistorted;
- foreground structures occupy little of the frame.

It is likely to fail locally when:

- tall nearby structures and distant terrain appear together;
- the drone translates close to the scene;
- rolling shutter bends the image during fast motion;
- water, vehicles, or trees dominate the matched features.

Later, RANSAC will reject isolated bad matches. It cannot make one global model
correct for two large scene regions that genuinely move differently.

<div class="quiz" data-answer="depth" data-explanation="Camera translation creates depth-dependent parallax: near and far points require different image motion, so one global homography cannot align both perfectly.">
  <p><strong>Checkpoint:</strong> Why can a homography align flat ground but misalign a nearby tower?</p>
  <label class="quiz-option"><input type="radio" name="geometry-parallax" value="color"> The tower has a different color.</label>
  <label class="quiz-option"><input type="radio" name="geometry-parallax" value="depth"> The tower and ground lie at different depths.</label>
  <label class="quiz-option"><input type="radio" name="geometry-parallax" value="pixels"> The image contains integer pixels.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Hands-On Exercise

1. Run the transform demo and open `transform-demo.svg` in this lesson's
   `images/` folder.
2. In `main.py`, find the homography's final row:
   `(0.0018, 0.001, 1)`.
3. Predict what happens if both small perspective values become zero.
4. Make the change and rerun the demo.
5. Explain which transform family the matrix now resembles and why opposite
   edges no longer converge.
6. Restore the original values when finished.

Expected observation: with the final row equal to `(0, 0, 1)`, the perspective
divide no longer varies with position. The mapping behaves as an affine
transform, so parallel lines remain parallel.

---

## Continue

- Review: [Module 0 explains why stabilization precedes tracking](../00-motivation/index.md).
- Next: [Module 3 measures visual motion](../../syllabus.md#3-measuring-visual-motion)
  by finding and tracking image features.
- Later: Module 4 will estimate these transform models robustly with RANSAC.
