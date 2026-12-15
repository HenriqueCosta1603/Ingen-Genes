#!/usr/bin/env bash
# Every version: copies this source tree into the GitHub clone, commits, tags and pushes. Run it after the builds.
#   bash scripts/backup-github.sh "short description"
# Only touches ingen-genes/ on the branch "ingen-genes-1.21.1"; main and the other folders are left alone.
set -euo pipefail
SRC="$(cd "$(dirname "$0")/.." && pwd)"
REPO="$SRC/../_github-Ingen-Genes"
BRANCH="ingen-genes-1.21.1"
VERSION="$(sed -n 's/^mod_version=//p' "$SRC/gradle.properties" | tr -d '\r ')"
[ -n "$VERSION" ] && [ -d "$REPO/.git" ] && [ -f "$SRC/.gitignore" ]
cd "$REPO"
git fetch -q origin
if git show-ref -q "refs/remotes/origin/$BRANCH"; then git checkout -q -B "$BRANCH" "origin/$BRANCH"
else git checkout -q -B "$BRANCH" origin/main; fi
# mirror: drop the previous copy (it is in git history) and unpack the current one
rm -rf "$REPO/ingen-genes"; mkdir "$REPO/ingen-genes"
tar -C "$SRC" --exclude=./.gradle --exclude=build --exclude=run --exclude=./dist-curseforge --exclude=./references \
    --exclude=./docs/audit --exclude=./docs/boards --exclude=./docs/showcase -cf - . | tar -C "$REPO/ingen-genes" -xf -
git add -A ingen-genes
git -c user.name="Henrique Costa" -c user.email="214027610+HenriqueCosta1603@users.noreply.github.com" \
    commit -q -m "InGen Genes $VERSION: ${1:-backup}" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" || echo "nothing new to commit"
git tag -f "v$VERSION" >/dev/null
if [ "${NOPUSH:-}" = 1 ]; then echo "committed, not pushed"; exit 0; fi
git push -q -u origin "$BRANCH"
git push -q origin "v$VERSION"
echo "pushed $BRANCH $(git rev-parse --short HEAD) tag v$VERSION"
