#!/usr/bin/env bash
# Run before a headless build on a Linux x64 worker. Writes an executable path to stdout.
set -euo pipefail
[[ "$(uname -s):$(uname -m)" == Linux:x86_64 ]] || { echo "This installer requires Linux x86_64." >&2; exit 2; }
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cache="${BLENDER_RUNTIME_CACHE:-$here/.runtime-cache}"
mkdir -p -- "$cache"
exec 9>"$cache/.blender-5.2.0.lock"
flock -x 9
archive="$cache/blender-5.2.0-linux-x64.tar.xz"
binary="$cache/blender-5.2.0-linux-x64/blender"
expected='96f6c181a30f4950607839dc84d42a354b250d8a0231b098b59b7bc69c351c48'
url='https://download.blender.org/release/Blender5.2/blender-5.2.0-linux-x64.tar.xz'
ready() {
 [[ -x "$1" ]] && "$1" --version 2>/dev/null | grep -m1 -E '^Blender 5\.2\.0( |$)' >/dev/null
}
valid() {
 [[ -s "$1" ]] && printf '%s  %s\n' "$expected" "$1" | sha256sum -c --status
}
if ! ready "$binary"; then
 if ! valid "$archive"; then
  part="$archive.part"
  if ! valid "$part"; then
   if [[ -e "$part" ]] && [[ "$(stat -c %s "$part")" -ge 384441228 ]]; then
    mv -- "$part" "$part.bad.$(date +%s)"
   fi
   curl --fail --show-error --silent --location -C - --connect-timeout 20 --max-time 1800 --output "$part" "$url"
   valid "$part" || { echo "Blender archive SHA-256 mismatch; no executable installed." >&2; exit 1; }
  fi
  mv -- "$part" "$archive"
 fi
 stage="$(mktemp -d "$cache/.install-XXXXXX")"
 trap 'rm -rf -- "$stage"' EXIT
 tar -xJf "$archive" -C "$stage"
 ready "$stage/blender-5.2.0-linux-x64/blender" || { echo "Installed Blender did not report 5.2.0." >&2; exit 1; }
 if [[ -e "$cache/blender-5.2.0-linux-x64" ]]; then
  mv -- "$cache/blender-5.2.0-linux-x64" "$cache/.invalid-$(date +%s)"
 fi
 mv -- "$stage/blender-5.2.0-linux-x64" "$cache/"
fi
if [[ $# -gt 0 ]]; then
 [[ -s "$1" ]] || { echo "Missing baseline: $1" >&2; exit 1; }
 "$binary" -b "$1" --python-exit-code 1 --python-expr 'import bpy; assert bpy.data.objects, "No baseline objects"' >&2
fi
printf '%s\n' "$binary"
