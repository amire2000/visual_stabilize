# Module 4: Robust Camera-Motion Estimation

## By the end, you will be able to

- Separate **[inliers and outliers](#inliers-and-outliers)** in feature matches.
- Explain the **[RANSAC consensus loop](#ransac-finds-consensus)**.
- Estimate **[translation, partial affine motion, and homography](#estimate-camera-motion)**.
- Choose the **[smallest model](#choose-the-smallest-model)** that explains the background.
- Diagnose **[robust-estimation failure modes](#when-ransac-still-fails)**.
- Run the **[RANSAC demo](#run-the-demo)** and inspect its inlier mask.

This module introduces:

- why a match can be precise but still wrong for camera motion;
- how RANSAC finds a model supported by most background points;
- how reprojection error becomes an inlier test;
- when a more flexible model helps and when it overfits.

Prerequisite: [Module 3: measuring visual motion](../03-measuring-visual-motion/index.md).
Next: [Module 5: camera trajectories and smoothing](../../syllabus.md#5-camera-trajectories-and-smoothing).

---

## Inliers and Outliers

Module 3 produced point pairs. Most static background points should be explained
by one camera-motion transform, but some correspondences do not belong to that
motion. A feature on a moving car, a repeated roof tile, or a failed optical
flow track can point somewhere else.

![Inlier and outlier correspondences](images/inliers-outliers.svg)

- An **inlier** agrees with a candidate model within a chosen pixel threshold.
- An **outlier** falls outside that threshold.
- The **consensus set** is the collection of inliers supporting one model.

The goal is not to keep every match. The goal is to estimate the motion shared
by the largest coherent part of the static scene.

If a candidate transform is \(T\), its reprojection error for correspondence
\(\mathbf{p}_i\leftrightarrow\mathbf{q}_i\) is

\[
e_i = \left\|\mathbf{q}_i - T(\mathbf{p}_i)\right\|_2.
\]

With threshold \(\tau\), the inlier test is

\[
\text{inlier}_i = \begin{cases}
1, & e_i \leq \tau,\\
0, & e_i > \tau.
\end{cases}
\]

The threshold is measured in pixels. A very small value rejects good noisy
matches; a very large value accepts bad matches and weakens the model.

<div class="quiz" data-answer="shared" data-explanation="An inlier is a correspondence whose reprojection agrees with the candidate camera-motion model within the pixel threshold.">
  <p><strong>Checkpoint:</strong> What makes a correspondence an inlier?</p>
  <label class="quiz-option"><input type="radio" name="robust-inlier" value="shared"> Its reprojection error is within the chosen threshold.</label>
  <label class="quiz-option"><input type="radio" name="robust-inlier" value="bright"> It is the brightest point in the image.</label>
  <label class="quiz-option"><input type="radio" name="robust-inlier" value="first"> It was detected first.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## RANSAC Finds Consensus

### Intuition first

Suppose a group of hikers leaves footprints in snow, but a few footprints come
from a dog. If you randomly pick only a few footprints, most trials contain
only hiker footprints. The direction supported by the largest number of prints
reveals the group movement.

RANSAC applies this idea to correspondences. It repeatedly samples the minimum
number of pairs needed by a model, fits a candidate transform, counts its
inliers, and keeps the candidate with the strongest consensus.

![RANSAC samples, fits, counts, and keeps the best consensus](images/ransac-loop.svg)

### The necessary mathematics

If the probability that one random correspondence is an inlier is \(w\), a
minimal sample of size \(s\) is all-inlier with probability \(w^s\). After \(N\)
independent trials, the probability of seeing at least one all-inlier sample is

\[
P = 1 - (1-w^s)^N.
\]

More outliers reduce \(w\), so RANSAC needs more trials for the same confidence.
This is why feature quality, masks, and a reasonable model remain important.

RANSAC does not magically identify the truth. It selects the model with the
largest measured agreement under the assumptions and thresholds you provide.

<div class="quiz" data-answer="consensus" data-explanation="RANSAC prefers the candidate model supported by the largest coherent inlier set, rather than trusting every correspondence equally.">
  <p><strong>Checkpoint:</strong> What does RANSAC maximize?</p>
  <label class="quiz-option"><input type="radio" name="robust-ransac" value="brightness"> Average image brightness.</label>
  <label class="quiz-option"><input type="radio" name="robust-ransac" value="consensus"> The number of correspondences within the reprojection threshold.</label>
  <label class="quiz-option"><input type="radio" name="robust-ransac" value="speed"> The camera frame rate.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Estimate Camera Motion

Use the model family from Module 2, now fitted to noisy correspondences:

- **Translation:** two parameters, useful for small lateral shake with little
  rotation or scale change.
- **Partial affine:** rotation, uniform scale, and translation; a good practical
  model for many near-nadir sequences.
- **Affine:** adds shear and independent scale when perspective is weak but not
  negligible.
- **Homography:** eight degrees of freedom for a planar ground surface or pure
  camera rotation.

OpenCV exposes robust estimators such as `estimateAffinePartial2D` and
`findHomography`. Both can return an inlier mask. Treat that mask as valuable
diagnostic data: the number and spatial distribution of inliers tell you more
than the matrix alone.

![The model family adds freedom only when residuals show it is needed](images/model-choice.svg)

### A transform is only as good as its residuals

After fitting, inspect:

- median and maximum inlier reprojection error;
- inlier ratio, \(N_{inlier}/N_{matches}\);
- whether inliers cover the image or cluster in one small region;
- whether the warped frame looks physically plausible.

A model with a slightly lower residual but a tiny cluster of inliers can be
less useful for stabilization than a simpler model supported across the frame.

<div class="quiz" data-answer="partial" data-explanation="Partial affine motion adds rotation and uniform scale while retaining translation, making it the smallest listed model for that motion.">
  <p><strong>Checkpoint:</strong> Which model is a reasonable next step when translation leaves a consistent rotation and uniform scale residual?</p>
  <label class="quiz-option"><input type="radio" name="robust-model" value="translation"> Translation again.</label>
  <label class="quiz-option"><input type="radio" name="robust-model" value="partial"> Partial affine.</label>
  <label class="quiz-option"><input type="radio" name="robust-model" value="cut"> Scene cut.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Choose the Smallest Model

Start with the least flexible model that could explain the visible background
motion. Upgrade only when residuals and image geometry justify it.

![Decision path from translation to homography](images/model-choice.svg)

This is a bias-variance tradeoff. A simple model may underfit real perspective.
A flexible homography may fit noise, moving objects, or a small local feature
cluster. For stabilization, a plausible global motion estimate matters more
than a perfect fit to every point.

Practical order:

1. Try translation and inspect the inlier mask.
2. Try partial affine if rotation or scale remains.
3. Try homography when the scene is approximately planar or the camera mainly
   rotates.
4. Reject the estimate if inliers are too few, too clustered, or visually
   inconsistent.

---

## When RANSAC Still Fails

RANSAC can reject isolated bad matches. It cannot make one global transform
correct for two large regions that truly move differently.

![Moving objects, parallax, low texture, and scene cuts can defeat one model](images/failure-modes.svg)

- **Moving objects:** their features follow object motion, not camera motion.
- **Parallax:** near and far surfaces require different image warps when the
  camera translates.
- **Low texture:** too few features leave no stable consensus.
- **Scene cuts:** consecutive frames share no physical scene geometry.
- **Repeated patterns:** a wrong match can still look geometrically plausible.

For UAV footage, use masks or region selection to emphasize static terrain,
avoid large moving water regions, and detect scene cuts from match count and
appearance change. Later modules will use the accepted transform to build and
smooth a camera trajectory.

<div class="quiz" data-answer="parallax" data-explanation="A translating camera sees near and far surfaces move by different amounts, so one global transform cannot align both perfectly.">
  <p><strong>Checkpoint:</strong> Which failure cannot be repaired by simply increasing the RANSAC iteration count?</p>
  <label class="quiz-option"><input type="radio" name="robust-failure" value="parallax"> Large depth-dependent parallax.</label>
  <label class="quiz-option"><input type="radio" name="robust-failure" value="noise"> A small amount of measurement noise.</label>
  <label class="quiz-option"><input type="radio" name="robust-failure" value="sample"> A random minimal sample.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Run the Demo

The example creates 70 correspondences with a known translation and injects
twelve moving-object outliers. Compare the naive average with RANSAC:

```bash
uv run python examples/04-robust-estimation/ransac-demo/main.py
```

The report is saved to `outputs/04-robust-estimation/ransac-demo.png`. Green
arrows are the consensus inliers; red arrows are rejected outliers. Full
commands and limitations are in
`examples/04-robust-estimation/ransac-demo/README.md`.

---

## Hands-On Exercise

1. Run the demo and compare its least-squares shift with the RANSAC estimate.
2. Change the outlier count in `make_matches` from 12 to 30.
3. Predict how the inlier ratio and RANSAC reliability will change.
4. Run it again and inspect the report image.
5. Explain why reducing the reprojection threshold can reject noisy inliers.

Next: [Module 5 builds and smooths camera trajectories](../../syllabus.md#5-camera-trajectories-and-smoothing).
