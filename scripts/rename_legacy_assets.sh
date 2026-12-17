#!/usr/bin/env bash
#
# rename_legacy_assets.sh
# ---------------------------------------------------------------------
# The old brand name survives in twelve filenames. Nothing in the app
# points at any of them any more — every reference in hooks.py, app.html,
# login.html, the SCSS and the JS bundles now resolves to a
# "nextoratheme-*" or "nx-*" file that already sits beside it.
#
# They were left in place because deleting files was out of scope. Run
# this only if you want the word gone from `ls` as well as from the code.
#
#   bash scripts/rename_legacy_assets.sh --dry-run   # show what would move
#   bash scripts/rename_legacy_assets.sh             # move them
#
# Files are moved to public/images/_legacy/ and public/css/_legacy/, not
# deleted, so a stale <img> in a Print Format or a Web Page can still be
# recovered. Delete those folders once you've confirmed nothing broke.
#
# Afterwards:  bench build --app nextora_theme && bench clear-cache
# ---------------------------------------------------------------------

set -euo pipefail

DRY=0
[[ "${1:-}" == "--dry-run" ]] && DRY=1

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
IMG="$ROOT/nextora_theme/public/images"
CSS="$ROOT/nextora_theme/public/css"
SCSS="$ROOT/nextora_theme/public/scss"

LEGACY_IMAGES=(
	"data-value-d-icon.jpg"
	"data-value-logo-md.png"
	"data-value-logo-sm.png"
	"data-value-logo.png"
	"datavalue-new-logo-light.svg"
	"datavalue-new-logo.png"
	"datavlue-new-icon-sm.png"
	"datavlue-new-icon-xs.png"
	"datavlue-new-icon.png"
)

LEGACY_CSS=(
	"dv-login.css"
	"dv-login.css.map"
)

LEGACY_SCSS=(
	"dv-login.scss"
)

move() {
	local src="$1" dest_dir="$2"
	[[ -f "$src" ]] || return 0

	if [[ $DRY -eq 1 ]]; then
		echo "  would move  $(basename "$src")  ->  $(basename "$dest_dir")/"
		return 0
	fi

	mkdir -p "$dest_dir"
	git -C "$ROOT" mv "$src" "$dest_dir/" 2>/dev/null || mv "$src" "$dest_dir/"
	echo "  moved  $(basename "$src")"
}

echo "Legacy images:"
for f in "${LEGACY_IMAGES[@]}"; do move "$IMG/$f" "$IMG/_legacy"; done

echo "Legacy stylesheets:"
for f in "${LEGACY_CSS[@]}"; do move "$CSS/$f" "$CSS/_legacy"; done
for f in "${LEGACY_SCSS[@]}"; do move "$SCSS/$f" "$SCSS/_legacy"; done

if [[ $DRY -eq 1 ]]; then
	echo
	echo "Dry run — nothing was moved."
else
	echo
	echo "Done. Now run:  bench build --app nextora_theme && bench clear-cache"
fi
