# Drone Video Stabilization for Visual Tracking

A beginner-first MkDocs course for building a classical visual stabilization
front end for a single-object drone tracking pipeline.

## Course goal

Start with images, NumPy, camera geometry, and visual motion. Progress through
robust transform estimation, trajectory smoothing, frame warping, UAV failure
modes, CSRT tracking, and Kalman state estimation. The capstone runs first on
recorded Alpine footage and then on a live OpenCV stream.

AI stabilization is intentionally deferred until the classical pipeline and
its assumptions are understood.

## View the course

Published course: <https://amire2000.github.io/visual_stabilize/>

1. Install the current documentation environment:

   ```bash
   uv sync
   ```

2. Start the site:

   ```bash
   uv run mkdocs serve
   ```

3. Validate documentation changes:

   ```bash
   uv run mkdocs build --strict
   ```

## Repository layout

- `docs/` — MkDocs pages
- `docs/modules/` — lessons grouped by module
- `examples/` — runnable examples matching modules
- `design/` — course and implementation decisions that need to outlive a task
- `.vscode/tasks.json` — build and preview tasks
- `scripts/init-github-pages.sh` — initialize Git and publish the course
- `AGENTS.md` and `CONTEXT.md` — Codex project guidance
