#!/usr/bin/env bash
# Henter de eksterne skills ind i .claude/skills, låst til de commits der er gennemlæst.
# Kør kun efter Mads' ja (en opdatering er en ændring af agenternes værktøjer).
# Brug: scripts/vendor-skills.sh            (bruger commits nedenfor)
# Skift et commit nedenfor, kør scriptet, læs diffen, og lav en PR.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/.claude/skills"
LIC="$ROOT/third_party/licenses"
TMP="$(mktemp -d)"; trap 'rm -rf "$TMP"' EXIT

# navn | repo | commit | licens
SOURCES=(
  "ponytail|DietrichGebert/ponytail|c01848810e995f356b91dfcf5d1d24fa8c5dda67"
  "mattpocock|mattpocock/skills|665a2d04a818b88e57e5f535f958794134857c25"
  "marketing|coreyhaines31/marketingskills|913b9028f33948979784d5fe012f604d42eb9b7c"
  "apple-design|dickwu/apple-design-skill|244c4464ceac61de5aedbf5e406fe4734bade999"
  "humanizer|blader/humanizer|a7d8ee075f06e624024beac0d4485b179a5e16ab"
  "anthropic|anthropics/skills|c82f95bc9d46711013adb11f692bcd915f559ce0"
  "uupm|nextlevelbuilder/ui-ux-pro-max-skill|8b1c52645dde6310ec1e2635b26ee59cd54a28c1"
)

fetch() { # navn repo commit
  git -c advice.detachedHead=false clone -q https://github.com/$2.git "$TMP/$1"
  git -C "$TMP/$1" checkout -q "$3"
  mkdir -p "$LIC"
  if [ -f "$TMP/$1/LICENSE" ]; then cp "$TMP/$1/LICENSE" "$LIC/$1.LICENSE"; fi
}

# kopier én skill-mappe (med nyt navn, hvis det støder sammen med en anden skill)
put() { # kilde-mappe nyt-navn
  rm -rf "$DEST/$2"; cp -R "$1" "$DEST/$2"
  sed -i.bak -E "0,/^name:.*/s//name: $2/" "$DEST/$2/SKILL.md" && rm -f "$DEST/$2/SKILL.md.bak"
}

mkdir -p "$DEST"
for s in "${SOURCES[@]}"; do IFS='|' read -r n r c <<<"$s"; fetch "$n" "$r" "$c"; done

for d in "$TMP"/ponytail/skills/*/; do put "$d" "$(basename "$d")"; done
for d in "$TMP"/mattpocock/skills/engineering/*/; do
  n="$(basename "$d")"; [ "$n" = code-review ] && n=mp-code-review  # undgå sammenstød med indbygget /code-review
  put "$d" "$n"; done
for d in "$TMP"/marketing/skills/*/; do put "$d" "$(basename "$d")"; done
put "$TMP/apple-design/plugin/skills/apple-design" "apple-design"
put "$TMP/humanizer/skills/humanizer" "humanizer"
put "$TMP/anthropic/skills/webapp-testing" "webapp-testing"   # Apache-2.0, licens ligger i mappen (LICENSE.txt)
cp "$TMP/anthropic/skills/webapp-testing/LICENSE.txt" "$LIC/anthropic-webapp-testing.LICENSE"
put "$TMP/uupm/.claude/skills/ui-ux-pro-max" "ui-ux-pro-max"   # kun hoved-skillen; ingen hooks, kun lokale Python-scripts
echo "Færdig. Læs 'git diff --stat' og ændringerne, før du committer."
