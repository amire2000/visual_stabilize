"""Print beginner NumPy image and point-array shape transformations."""

import numpy as np


def main() -> None:
    """Create an image patch, flatten it, and reshape it into point rows."""
    patch = np.arange(6, dtype=np.uint8).reshape(2, 3)
    flat = patch.ravel()
    points = flat.reshape(3, 2)
    print(f"patch:  shape={patch.shape}, dtype={patch.dtype}, values=\n{patch}")
    print(f"ravel:  shape={flat.shape}, values={flat}")
    print(f"points: shape={points.shape}, rows=(x, y)=\n{points}")
    assert np.array_equal(flat, np.array([0, 1, 2, 3, 4, 5], dtype=np.uint8))
    assert points.shape == (3, 2)


if __name__ == "__main__":
    main()
