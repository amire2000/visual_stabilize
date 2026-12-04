"""Generate a dependency-free SVG comparison of common 2D transforms."""

from math import cos, radians, sin
from pathlib import Path

Point = tuple[float, float]
Matrix = tuple[tuple[float, float, float], ...]

OUTPUT = Path("docs/modules/02-camera-geometry/images/transform-demo.svg")
SHAPE: tuple[Point, ...] = ((25, 25), (95, 25), (95, 55), (60, 55), (60, 95), (25, 95))


def apply(matrix: Matrix, point: Point) -> Point:
    """Apply a homogeneous 3×3 transform and divide by its final scale."""
    x, y = point
    hx = matrix[0][0] * x + matrix[0][1] * y + matrix[0][2]
    hy = matrix[1][0] * x + matrix[1][1] * y + matrix[1][2]
    hw = matrix[2][0] * x + matrix[2][1] * y + matrix[2][2]
    if abs(hw) < 1e-9:
        raise ValueError("Transform sent a point to infinity")
    return hx / hw, hy / hw


def rotation_scale(angle_degrees: float, scale: float, tx: float, ty: float) -> Matrix:
    """Create a similarity transform from rotation, uniform scale, and translation."""
    angle = radians(angle_degrees)
    return (
        (scale * cos(angle), -scale * sin(angle), tx),
        (scale * sin(angle), scale * cos(angle), ty),
        (0.0, 0.0, 1.0),
    )


def points_text(points: tuple[Point, ...]) -> str:
    """Format polygon points for SVG output."""
    return " ".join(f"{x:.1f},{y:.1f}" for x, y in points)


def panel(index: int, title: str, matrix: Matrix) -> str:
    """Render one panel containing reference and transformed shapes."""
    offset = 20 + index * 180
    transformed = tuple(apply(matrix, point) for point in SHAPE)
    return f'''<g transform="translate({offset} 55)">
      <rect width="155" height="135" rx="10" fill="#f8fafc" stroke="#cbd5e1"/>
      <text x="77.5" y="-16" text-anchor="middle" class="title">{title}</text>
      <polygon points="{points_text(SHAPE)}" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="5 4"/>
      <polygon points="{points_text(transformed)}" fill="#38bdf8" fill-opacity=".35" stroke="#0369a1" stroke-width="3"/>
    </g>'''


def build_svg() -> str:
    """Build the visual and run small transform sanity checks."""
    identity: Matrix = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    translation: Matrix = ((1, 0, 22), (0, 1, 12), (0, 0, 1))
    affine: Matrix = ((0.82, 0.28, 8), (-0.12, 0.9, 18), (0, 0, 1))
    homography: Matrix = ((0.9, 0.08, 4), (0.02, 0.82, 9), (0.0018, 0.001, 1))
    models = (
        ("Identity", identity),
        ("Translation", translation),
        ("Similarity", rotation_scale(-16, 0.82, 14, 25)),
        ("Affine", affine),
        ("Homography", homography),
    )
    assert apply(identity, (3, 4)) == (3, 4)
    assert apply(translation, (3, 4)) == (25, 16)
    panels = "\n".join(panel(index, title, matrix) for index, (title, matrix) in enumerate(models))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 235" role="img" aria-labelledby="title desc">
  <title id="title">Effects of five two-dimensional transform models</title>
  <desc id="desc">A dashed reference shape and a blue transformed shape compare identity, translation, similarity, affine, and homography.</desc>
  <style>.title{{font:700 16px system-ui;fill:#172554}}</style>
  <rect width="920" height="235" fill="#e0f2fe" rx="16"/>
  {panels}
  <text x="460" y="218" text-anchor="middle" style="font:14px system-ui;fill:#334155">Dashed: original · Blue: transformed</text>
</svg>'''


def main() -> None:
    """Create the lesson SVG at its documented path."""
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(build_svg(), encoding="utf-8")
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
