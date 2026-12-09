#!/bin/bash
# Builds the 19 mock questions from the original CKA-PREP-2025-v2 labs with new names and values
set -e
cd "$(dirname "$0")"
SRC="$HOME/.cka-prep-src"
if [ ! -d "$SRC/.git" ]; then
  git clone -q -b custom-main https://github.com/markdjones82/CKA-PREP-2025-v2.git "$SRC"
fi
git -C "$SRC" checkout -q fae0c1b 2>/dev/null || echo "Note: pinned commit not found, using latest"
python3 build.py
