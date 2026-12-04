#!/usr/bin/env bash
set -euo pipefail

readonly OWNER="amire2000"
readonly REPOSITORY_NAME="visual_stabilize"
readonly REPOSITORY="${OWNER}/${REPOSITORY_NAME}"
readonly HTTPS_ORIGIN="https://github.com/${REPOSITORY}.git"
readonly DESCRIPTION="A visual, beginner-friendly course on classical drone video stabilization for object tracking and state estimation."
readonly PAGES_URL="https://${OWNER}.github.io/${REPOSITORY_NAME}/"
readonly COMMIT_MESSAGE="Deploy drone video stabilization course"
readonly SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
readonly PROJECT_ROOT="$(cd -- "${SCRIPT_DIR}/.." && pwd)"
readonly TOPICS=(computer-vision video-stabilization drone uav object-tracking opencv homography education)

for command_name in git gh uv; do
  command -v "${command_name}" >/dev/null || {
    echo "Required command not found: ${command_name}" >&2
    exit 1
  }
done

cd "${PROJECT_ROOT}"

if [[ "$(gh api user --jq .login)" != "${OWNER}" ]]; then
  echo "GitHub CLI must be authenticated as ${OWNER}." >&2
  exit 1
fi

uv run mkdocs build --strict

if [[ ! -d .git ]]; then
  git init --initial-branch=main
fi

git config user.name "${OWNER}"
git config user.email "${OWNER}@gmail.com"

if [[ "$(git config user.name)" != "${OWNER}" ]]; then
  echo "Refusing to commit with a Git user other than ${OWNER}." >&2
  exit 1
fi

git add --all
if ! git diff --cached --quiet; then
  git commit -m "${COMMIT_MESSAGE}"
fi

if gh repo view "${REPOSITORY}" >/dev/null 2>&1; then
  if ! git remote get-url origin >/dev/null 2>&1; then
    git remote add origin "${HTTPS_ORIGIN}"
  fi
else
  gh repo create "${REPOSITORY}" --public --source="${PROJECT_ROOT}" --remote=origin
fi

readonly ORIGIN_URL="$(git remote get-url origin)"
if [[ "${ORIGIN_URL}" == "git@github.com:${REPOSITORY}.git" ]]; then
  git remote set-url origin "${HTTPS_ORIGIN}"
elif [[ "${ORIGIN_URL}" != "${HTTPS_ORIGIN}" ]]; then
  echo "Refusing to push unexpected origin: ${ORIGIN_URL}" >&2
  exit 1
fi

topic_flags=()
for topic in "${TOPICS[@]}"; do
  topic_flags+=(--add-topic "${topic}")
done
gh repo edit "${REPOSITORY}" \
  --description "${DESCRIPTION}" \
  --homepage "${PAGES_URL}" \
  "${topic_flags[@]}"

git -c credential.helper= -c "credential.helper=!gh auth git-credential" \
  push --set-upstream origin main

if gh api "repos/${REPOSITORY}/pages" >/dev/null 2>&1; then
  gh api --method PUT "repos/${REPOSITORY}/pages" -f build_type=workflow >/dev/null
else
  gh api --method POST "repos/${REPOSITORY}/pages" -f build_type=workflow >/dev/null
fi

gh workflow run pages.yml --repo "${REPOSITORY}"

echo "Repository: https://github.com/${REPOSITORY}"
echo "Pages site: ${PAGES_URL}"
echo "GitHub Actions will publish the site after the Pages workflow finishes."
