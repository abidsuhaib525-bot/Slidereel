#!/usr/bin/env bash
# SlideReel installer for macOS / Linux (Claude Code, personal skills folder).
#   curl -fsSL https://raw.githubusercontent.com/abidsuhaib525-bot/Slidereel/main/install.sh | bash
#   ... | bash -s -- --project      # install into ./.claude/skills of the current project instead
# Env: SLIDEREEL_REF=v1.0.0 (tag/branch)  SLIDEREEL_NO_PIP=1 (skip Python packages)
set -euo pipefail
REPO="${SLIDEREEL_REPO:-abidsuhaib525-bot/Slidereel}"
REF="${SLIDEREEL_REF:-main}"
DEST="$HOME/.claude/skills"
[ "${1:-}" = "--project" ] && DEST="$(pwd)/.claude/skills"

echo "SlideReel: downloading $REPO@$REF"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
if [ -n "${SLIDEREEL_TARBALL:-}" ]; then tar -xzf "$SLIDEREEL_TARBALL" -C "$tmp"   # offline / testing
else curl -fsSL "https://codeload.github.com/$REPO/tar.gz/$REF" | tar -xz -C "$tmp"; fi
src="$(find "$tmp" -maxdepth 3 -type d -path '*/skills/slidereel' | head -n 1)"
[ -n "$src" ] || { echo "SlideReel: skills/slidereel not found in the download" >&2; exit 1; }

mkdir -p "$DEST"; rm -rf "$DEST/slidereel"; cp -R "$src" "$DEST/slidereel"
echo "SlideReel: installed to $DEST/slidereel"

if [ -z "${SLIDEREEL_NO_PIP:-}" ] && command -v python3 >/dev/null 2>&1; then
  echo "SlideReel: installing Python packages"
  python3 -m pip install --user -q -r "$DEST/slidereel/requirements.txt" \
    || python3 -m pip install --user -q --break-system-packages -r "$DEST/slidereel/requirements.txt" \
    || echo "SlideReel: pip failed — run: python3 -m pip install -r $DEST/slidereel/requirements.txt"
fi
echo "SlideReel: done. Restart Claude Code and ask for a cinematic morph presentation."
