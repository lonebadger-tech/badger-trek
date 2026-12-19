#!/usr/bin/env bash
# Prints the release notes for one version as plain text, for nuget.org (which shows them unformatted) and the
# GitHub release: the version's section of CHANGELOG.md, then the link to the full notes on the website.
# Usage: build/release-notes.sh <version>
set -euo pipefail

version="$1"
root="$(cd "$(dirname "$0")/.." && pwd)"
url="https://lonebadger.tech/badger-trek/releases/#v$version"

notes="$(awk -v v="$version" '
  /^## / { on = ($2 == v) ; next }
  on && (seen || NF) { seen = 1; print }
' "$root/CHANGELOG.md" \
  | sed -E -e 's/^### (.*)$/\1:/' -e 's/\[([^]]+)\]\([^)]+\)/\1/g' -e 's/`//g' -e 's/\*\*//g')"

if [[ -z "$notes" ]]; then
  echo "CHANGELOG.md has no section for $version: add one before releasing (nuget.org shows it as the release notes)." >&2
  exit 1
fi

printf 'Badger Trek %s\n\n%s\n\nFull release notes: %s\n' "$version" "$notes" "$url"
