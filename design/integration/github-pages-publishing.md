# GitHub Pages Publishing

- **Created:** 2026-12-04
- **Status:** Accepted
- **Description:** Defines the repeatable VS Code and GitHub Actions path for
  publishing the MkDocs course at its canonical GitHub Pages URL.

## Key Decisions

- Publish the public repository as `amire2000/visual_stabilize`.
- Keep the Git author local to this repository as `amire2000
  <amire2000@gmail.com>`.
- Use the VS Code task to run one idempotent Bash script from the repository
  root.
- Validate the strict MkDocs build before creating or pushing a commit.
- Use GitHub Actions as the Pages build source so every later push to `main`
  republishes the course.
- Set the GitHub About description, topics, and homepage link through `gh`.

## Publishing Flow

```mermaid
flowchart LR
  A[VS Code publish task] --> B[Validate MkDocs]
  B --> C[Initialize local Git]
  C --> D[Create or update GitHub repository]
  D --> E[Push main]
  E --> F[GitHub Pages workflow]
  F --> G[Published course URL]
```

## Related Files

- [Publisher script](../../scripts/init-github-pages.sh)
- [VS Code tasks](../../.vscode/tasks.json)
- [Pages workflow](../../.github/workflows/pages.yml)
- [MkDocs configuration](../../mkdocs.yml)
- [Course README](../../README.md)
