#!/bin/bash
# Publishes the pacman repository built by tools/build-pacman.py (dist/pacman/) to the gh-pages
# branch, served by GitHub Pages at https://zognic.github.io/ultrastar-batocera/pacman/
# Usage (from the repository root, after a release): python3 tools/build-pacman.py && tools/publish-pacman.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f dist/pacman/ultrastar-batocera.db ] || { echo "run tools/build-pacman.py first" >&2; exit 1; }
wt=$(mktemp -d)
trap 'git worktree remove --force "$wt" >/dev/null 2>&1 || true' EXIT
if git fetch -q origin gh-pages 2>/dev/null; then
    git worktree add -q -B gh-pages "$wt" origin/gh-pages
else                                   # first publication: empty branch
    git worktree add -q --detach "$wt"
    git -C "$wt" checkout -q --orphan gh-pages
    git -C "$wt" rm -rqf .
fi
rm -rf "$wt/pacman"
mkdir -p "$wt/pacman"
cp dist/pacman/* "$wt/pacman/"
touch "$wt/.nojekyll"                  # serve the files as they are
cat > "$wt/index.html" <<'HTML'
<!DOCTYPE html>
<html lang="en"><meta charset="utf-8"><title>ultrastar-batocera pacman repository</title>
<p>pacman repository of <a href="https://github.com/zognic/ultrastar-batocera">ultrastar-batocera</a>
for Batocera's content downloader. See the README to add it.</p></html>
HTML
git -C "$wt" add -A
if git -C "$wt" diff --cached --quiet; then echo "nothing to publish"; exit 0; fi
git -C "$wt" commit -q -m "pacman repository: $(cd dist/pacman && ls *.pkg.tar.zst)"
git -C "$wt" push -q origin gh-pages
echo "published: https://zognic.github.io/ultrastar-batocera/pacman/"
