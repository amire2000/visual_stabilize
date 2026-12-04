# Module 0: Why Stabilization Matters

## By the end, you will be able to

- Explain how **[camera shake](#camera-shake-and-apparent-motion)** creates
  false motion in an image sequence.
- Distinguish **[camera motion](#camera-motion-versus-object-motion)** from
  **[object motion](#camera-motion-versus-object-motion)**.
- Describe the **[stabilization-first pipeline](#why-stabilize-before-tracking)**
  used by this course.
- Compare **[raw and stabilized UAV footage](#real-drone-footage)**.
- Run the **[jitter demonstration](#run-the-video-demos)** and predict how more
  shake changes a target measurement.

This module introduces:

- what unwanted camera motion looks like;
- why a tracker cannot automatically tell shake from target motion;
- how stabilization makes downstream measurements easier to interpret;
- what the course will build, without implementing the stabilizer yet.

---

## Intuition

Imagine pointing a camera at a parked car. If the camera moves five pixels to
the right, the car appears to move five pixels to the left—even though the car
never moved in the world.

A tracker only sees changing pixels. Without another source of information, it
cannot know whether that change came from the target, the camera, or both.
Stabilization estimates the shared motion of the scene and removes it before
the tracker measures the target.

---

## Camera Shake and Apparent Motion

The video below shows the same synthetic aerial scene twice. The left view has
high-frequency camera jitter. The right view uses a fixed virtual camera. The
red square and white box represent a tracked target.

<video controls autoplay loop muted playsinline style="width: 100%">
  <source src="images/stabilization-effect.mp4" type="video/mp4">
  Your browser does not support embedded MP4 video.
</video>

On the left, every landmark moves together. That shared motion is the clue that
the camera moved. On the right, the target measurement remains steady because
the camera contribution has been removed.

### Real drone footage

This comparison uses a real nadir UAV recording. The raw video is on the left
and an FFmpeg `vidstab` result is on the right. The yellow crosshair is fixed to
the screen: watch the riverbank move underneath it on the raw side.

<video controls autoplay loop muted playsinline style="width: 100%">
  <source src="images/real-drone-stabilization.mp4" type="video/mp4">
  Your browser does not support embedded MP4 video.
</video>

The stabilization is intentionally presented as an output, not as the method
taught in this module. Later lessons build the motion-estimation and trajectory
smoothing stages so you can explain where such a result comes from.

Source: RIVeR `canuelas.mp4`, © UNC / CONICET / ORUS,
[CC BY 4.0](https://github.com/oruscam/RIVeR#data-and-models). The source clip
is available from the
[RIVeR repository](https://github.com/oruscam/RIVeR/blob/main/examples/data/videos/nadir/canuelas.mp4).

### A small motion model

For one image coordinate, think of the observed target position as

\[
p_t = o_t + c_t,
\]

where:

- \(p_t\) is the target position measured in frame \(t\);
- \(o_t\) is motion caused by the object;
- \(c_t\) is apparent motion caused by the camera.

Between two frames,

\[
\Delta p = \Delta o + \Delta c.
\]

If a velocity estimator treats \(\Delta p\) as pure object motion, camera shake
becomes false target velocity. Stabilization estimates \(\Delta c\) from the
background and compensates for it before tracking.

<div class="quiz" data-answer="camera" data-explanation="Shared camera motion shifts the background and target together, so the tracker observes motion even when the target is stationary.">
  <p><strong>Checkpoint:</strong> A parked target moves left in the image while every background feature also moves left. What is the most likely cause?</p>
  <label class="quiz-option"><input type="radio" name="motivation-motion-source" value="object"> The target accelerated.</label>
  <label class="quiz-option"><input type="radio" name="motivation-motion-source" value="camera"> The camera moved right.</label>
  <label class="quiz-option"><input type="radio" name="motivation-motion-source" value="filter"> The Kalman filter changed the pixels.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Camera Motion Versus Object Motion

Camera motion affects much of the image in a consistent way. Object motion is
usually local: the target changes relative to the surrounding background.

```mermaid
flowchart LR
  A[Changes between frames] --> B{Where is motion visible?}
  B -->|Across the background| C[Likely camera motion]
  B -->|Around one target| D[Likely object motion]
  C --> E[Estimate a global transform]
  D --> F[Track the target locally]
```

This is a useful starting rule, not a guarantee. Water, trees, crowds, and
large moving vehicles can occupy much of a frame. Later modules use robust
estimation and masks so these regions do not control the camera-motion model.

<div class="quiz" data-answer="local" data-explanation="Object motion changes the target relative to nearby static background, while camera motion tends to shift many background features together.">
  <p><strong>Checkpoint:</strong> Which observation is strongest evidence of object motion?</p>
  <label class="quiz-option"><input type="radio" name="motivation-object-motion" value="global"> Buildings, road markings, and the target all shift together.</label>
  <label class="quiz-option"><input type="radio" name="motivation-object-motion" value="local"> The target changes position relative to nearby road markings.</label>
  <label class="quiz-option"><input type="radio" name="motivation-object-motion" value="blur"> The complete frame becomes slightly blurred.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Why Stabilize Before Tracking

The course pipeline removes estimated camera motion before the tracker and
state estimator consume the image:

```mermaid
flowchart LR
  A[Drone frames] --> B[Estimate camera motion]
  B --> C[Smooth camera trajectory]
  C --> D[Warp into stabilized coordinates]
  D --> E[Track one object]
  E --> F[Estimate position and velocity]
```

This ordering provides three practical benefits:

- The tracker sees less irrelevant background motion.
- Bounding-box centers are measured in a steadier coordinate system.
- The Kalman filter does not have to explain high-frequency camera shake as
  target acceleration.

Stabilization does not make tracking perfect. Warping can crop the image,
expose missing borders, or distort a nonplanar scene. The course measures these
tradeoffs rather than hiding them.

<div class="quiz" data-answer="before" data-explanation="Stabilizing first removes estimated camera motion before the tracker creates target measurements.">
  <p><strong>Checkpoint:</strong> Where does stabilization belong in this course's tracking pipeline?</p>
  <label class="quiz-option"><input type="radio" name="motivation-order" value="after"> After the Kalman filter.</label>
  <label class="quiz-option"><input type="radio" name="motivation-order" value="before"> Before the object tracker.</label>
  <label class="quiz-option"><input type="radio" name="motivation-order" value="display"> Only in the final display.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Run the Video Demos

The demo uses Python's standard library to invoke FFmpeg and generate the video
shown above. From the repository root, run:

```bash
uv run python examples/00-motivation/jitter-demo/main.py
```

Expected output:

```text
Created docs/modules/00-motivation/images/stabilization-effect.mp4
```

The script creates an eight-second, side-by-side MP4. It simulates camera shake
by moving a crop window over a larger static scene; it does not implement a
stabilization algorithm.

To download the pinned real UAV source, verify it, stabilize it, and regenerate
the real comparison, run:

```bash
uv run python examples/00-motivation/real-drone-demo/main.py
```

Expected output:

```text
Created docs/modules/00-motivation/images/real-drone-stabilization.mp4
```

---

## Hands-On Exercise

1. Open `examples/00-motivation/jitter-demo/main.py`.
2. Change `JITTER_X` from `25` to `45`.
3. Predict how the apparent horizontal target velocity will change.
4. Regenerate and replay the video.
5. Restore the value to `25` when finished.

The target is stationary in the synthetic world. Any additional target motion
seen on the shaky side therefore comes entirely from the camera.

<div class="quiz" data-answer="increase" data-explanation="A larger crop displacement moves the whole scene farther between frames, increasing apparent target motion even though the target remains stationary.">
  <p><strong>Checkpoint:</strong> What happens to apparent target motion when `JITTER_X` increases?</p>
  <label class="quiz-option"><input type="radio" name="motivation-jitter-amplitude" value="decrease"> It decreases because more pixels are visible.</label>
  <label class="quiz-option"><input type="radio" name="motivation-jitter-amplitude" value="increase"> It increases because the virtual camera moves farther.</label>
  <label class="quiz-option"><input type="radio" name="motivation-jitter-amplitude" value="same"> It stays identical because the target is stationary.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## What Comes Next

Prerequisite: none.

Next, follow the syllabus to
[images, video, NumPy, and coordinates](../../syllabus.md#1-images-video-numpy-and-coordinates)
before estimating motion from real pixels.
