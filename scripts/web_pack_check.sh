#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
pnpm --dir "$root/web/packages/ui" pack --pack-destination "$work" >/dev/null
mkdir "$work/app"
cp -R "$root/web/pack-fixture/." "$work/app"
tarball="$(ls "$work"/odere_ds-*.tgz)"
astro="$(node -p "require('$root/web/package.json').dependencies.astro")"
typescript="$(node -p "require('$root/web/package.json').devDependencies.typescript")"
cd "$work/app"
pnpm add "$tarball" "astro@$astro" "typescript@$typescript" >/dev/null
pnpm exec astro build >/dev/null
grep -q 'data-tone="pass"' dist/index.html
grep -q 'data-ui-mode' dist/index.html
grep -q 'components/badge/' dist/design/index.html
grep -q '"layouts/frame/"' dist/design/workbench.json
grep -q 'id="props"' dist/design/components/badge/index.html
test -f dist/design/components/badge/pass/index.html
test -f dist/design/patterns/filtered-table/index.html
grep -q 'href="../text-style/"' dist/design/guidelines/principles/index.html
grep -q 'href="../../"' dist/design/site/index.html
test -f dist/design/changes/index.html
echo "web-pack-check: the fixture app builds / and /design/ from $(basename "$tarball")"
