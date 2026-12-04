# Module 1: Images, Video, NumPy, and Coordinates

## By the end, you will be able to

- Describe an image as a **[NumPy array](#an-image-is-an-array)** with shape and dtype.
- Read **[pixels and color channels](#pixels-channels-and-coordinate-order)** using row and column indices.
- Use **[reshape and ravel](#reshape-and-ravel)** to change array dimensions safely.
- Explain a **[video frame loop](#the-video-frame-loop)** and end-of-stream check.
- Run the **[NumPy shape example](#run-the-demo)** and predict its output.

This module introduces:

- arrays as the common language between image libraries and algorithms;
- row, column, channel, and point-list conventions;
- the difference between changing shape and changing data;
- the frame loop used by every later tracking module.

Next: [Module 2: camera geometry and 2D transforms](../02-camera-geometry/index.md).

---

## An Image Is an Array

An image is a rectangular table of numbers. A grayscale image has one brightness
value at every row and column. A color image has several values at every pixel,
usually one each for red, green, and blue.

![Grayscale, color, and point-list array shapes](images/array-shapes.svg)

NumPy gives every array a few properties worth checking immediately:

```python
print(frame.shape)  # height, width, and possibly channels
print(frame.dtype)  # for example uint8 or float32
print(frame.min(), frame.max())  # value range
```

For an 8-bit grayscale frame, `shape == (height, width)` and values usually lie
between 0 and 255. A color frame may have `shape == (height, width, 3)`.
Never guess these properties: print them when opening a new camera or video.

<div class="quiz" data-answer="shape" data-explanation="The shape describes the number of rows, columns, and optional channel values in the array.">
  <p><strong>Checkpoint:</strong> What does a color image shape of <code>(480, 640, 3)</code> mean?</p>
  <label class="quiz-option"><input type="radio" name="numpy-shape" value="shape"> 480 rows, 640 columns, and 3 color channels.</label>
  <label class="quiz-option"><input type="radio" name="numpy-shape" value="pixels"> 480 total pixels with 640-bit values.</label>
  <label class="quiz-option"><input type="radio" name="numpy-shape" value="frames"> 3 frames of size 480 × 640.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Pixels, Channels, and Coordinate Order

NumPy indexes a frame as `frame[row, column]`, which is `frame[y, x]` in image
coordinates. The first index moves down; the second moves right.

```python
x, y = 250, 150
pixel = gray[y, x]           # frame[150, 250]
blue_pixel = color[y, x]     # three channel values at that pixel
blue = color[y, x, 0]        # OpenCV stores color as B, G, R
```

The `(y, x)` array order differs from the `(x, y)` point notation commonly used
by geometry. Write the conversion explicitly when moving between them:

![Image frame coordinates with the origin at the top left](images/frame-coordinates.svg)

\[
\text{array index}=(y,x),
\qquad
\text{geometric point}=(x,y).
\]

This small convention prevents many tracking bugs. A point `[250, 150]` usually
means `(x=250, y=150)` in a point list, but `image[150, 250]` means row 150 and
column 250.

---

## Reshape and Ravel

### `ravel()` removes dimensions by flattening

`ravel()` turns an array into one dimension while preserving the element order.
For a 2 × 3 patch:

```python
patch = np.array([[1, 2, 3], [4, 5, 6]])
flat = patch.ravel()
# flat.shape == (6,)
# flat == [1, 2, 3, 4, 5, 6]
```

Use it when you need one long sequence, for example to calculate a histogram
or to turn `(N, 1)` status values into a simple `(N,)` mask.

### `reshape()` changes dimensions without changing values

`reshape()` groups the same elements into a new shape. The new dimensions must
have the same total number of elements:

```python
flat = np.array([1, 2, 3, 4, 5, 6])
points = flat.reshape(3, 2)
# points == [[1, 2], [3, 4], [5, 6]]
```

![Ravel and reshape reorganize the same six values](images/reshape-ravel.svg)

The idea behind “removing a dimension” is grouping, not deletion. For example,
an OpenCV point array with shape `(N, 1, 2)` can become `(N, 2)`:

```python
points_2d = next_points.reshape(-1, 2)
```

The `-1` means “calculate this dimension from the remaining element count.” If
there are 20 points, `(20, 1, 2)` and `(20, 2)` both contain 40 numbers. No
coordinates disappear; only the unnecessary middle container dimension is
removed.

![Reshaping OpenCV point output from N by 1 by 2 to N by 2](images/point-reshape.svg)

`reshape()` can fail if the requested dimensions require a different element
count. Check the product first:

\[
2\times3=6,
\qquad
3\times2=6.
\]

<div class="quiz" data-answer="reshape" data-explanation="Reshape keeps the same elements and changes only how they are grouped into dimensions.">
  <p><strong>Checkpoint:</strong> Which operation changes an array from <code>(N, 1, 2)</code> to <code>(N, 2)</code> while keeping every coordinate?</p>
  <label class="quiz-option"><input type="radio" name="numpy-reshape" value="delete"> Delete every second coordinate.</label>
  <label class="quiz-option"><input type="radio" name="numpy-reshape" value="reshape"> <code>points.reshape(-1, 2)</code>.</label>
  <label class="quiz-option"><input type="radio" name="numpy-reshape" value="reverse"> Reverse the array.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## The Video Frame Loop

A video is a time-ordered sequence of image arrays. The stabilizer will repeat
the same four responsibilities for every frame:

![Read, check, process, and display a video frame](images/frame-loop.svg)

```python
import cv2

capture = cv2.VideoCapture("input.mp4")
while True:
    ok, frame = capture.read()
    if not ok:
        break
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    # detect, track, estimate, or display gray here
capture.release()
```

- `VideoCapture` opens a file, camera index, or stream URL.
- `read()` returns a Boolean and the next frame array.
- `ok == False` means the stream ended or a frame could not be read.
- `release()` closes the file or camera device.

For live input, processing must keep up with the incoming frames. Later modules
will measure FPS and deal with latency; this module focuses on the array and
loop contracts.

<div class="quiz" data-answer="ok" data-explanation="The Boolean returned by read() tells the loop whether a valid frame was produced.">
  <p><strong>Checkpoint:</strong> What should a frame loop check before processing <code>frame</code>?</p>
  <label class="quiz-option"><input type="radio" name="numpy-loop" value="ok"> The <code>ok</code> Boolean from <code>read()</code>.</label>
  <label class="quiz-option"><input type="radio" name="numpy-loop" value="name"> The video filename length.</label>
  <label class="quiz-option"><input type="radio" name="numpy-loop" value="color"> Whether the frame is colorful.</label>
  <button class="quiz-check" type="button">Check answer</button>
  <p class="quiz-result" aria-live="polite"></p>
</div>

---

## Run the Demo

The example prints the same six values as a 2 × 3 image patch, a flat vector,
and three point rows:

```bash
uv run python examples/01-images-video-numpy/array-basics/main.py
```

Expected output:

```text
patch:  shape=(2, 3), dtype=uint8, values=
[[0 1 2]
 [3 4 5]]
ravel:  shape=(6,), values=[0 1 2 3 4 5]
points: shape=(3, 2), rows=(x, y)=
[[0 1]
 [2 3]
 [4 5]]
```

The code is in
`examples/01-images-video-numpy/array-basics/main.py`, with prerequisites and
limitations in its README.

---

## Hands-On Exercise

1. Change `np.arange(6)` to `np.arange(12)`.
2. Reshape it into a `(3, 4)` image patch.
3. Flatten it with `ravel()`.
4. Reshape the flat array into `(6, 2)` point rows.
5. Print every shape and explain why the element count stays 12.

Next: [Module 2 explains camera geometry and 2D transforms](../02-camera-geometry/index.md).
