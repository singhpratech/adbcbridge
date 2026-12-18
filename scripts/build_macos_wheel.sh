#!/usr/bin/env bash
# Copyright 2026 the adbcbridge authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0

# Turn a built libadbc_driver_odbc.dylib into the macOS wheel a release ships,
# for the architecture of the machine it runs on (arm64 or x86_64), then install
# that wheel into a fresh environment and load the bundled library.
#
#   scripts/build_macos_wheel.sh [path/to/libadbc_driver_odbc.dylib] [output-dir]
#
# The release workflow and CI both run this, so the packaging steps are tried
# on every pull request and not only on a tag.

set -euo pipefail

repo="$(cd "$(dirname "$0")/.." && pwd)"
lib="${1:-$repo/build/libadbc_driver_odbc.dylib}"
out="${2:-$repo/wheelhouse}"
py="${PYTHON:-python3}"
target="${MACOSX_DEPLOYMENT_TARGET:-14.0}"
arch="$(uname -m)"

[ -f "$lib" ] || { echo "no library at $lib" >&2; exit 1; }
lib="$(cd "$(dirname "$lib")" && pwd)/$(basename "$lib")"

built_for="$(lipo -archs "$lib")"
if [ "$built_for" != "$arch" ]; then
  echo "$lib is built for '$built_for', this machine is '$arch'" >&2
  exit 1
fi

# The link step records unixODBC by Homebrew's absolute path
# (/opt/homebrew/opt/unixodbc/lib/libodbc.2.dylib on Apple Silicon,
# /usr/local/opt/unixodbc/lib/libodbc.2.dylib on Intel), so the shipped library
# loaded on a Mac with unixODBC anywhere else failed with "Library not loaded"
# before the driver manager even got a say.  Refer to it by name and search the
# usual prefixes instead; the library is deliberately not bundled, because a
# foreign libodbc would change which odbcinst.ini the user's drivers are read from.
linked="$(otool -L "$lib" | awk '/libodbc/ {print $1}')"
echo "linked: $linked"
if [ "${linked#@rpath/}" = "$linked" ]; then
  install_name_tool -change "$linked" @rpath/libodbc.2.dylib "$lib"
  for p in /opt/homebrew/opt/unixodbc/lib /opt/homebrew/lib /usr/local/opt/unixodbc/lib /usr/local/lib /opt/local/lib; do
    install_name_tool -add_rpath "$p" "$lib"
  done
  codesign --force --sign - "$lib"
fi
otool -L "$lib" | grep libodbc
otool -l "$lib" | grep -A2 LC_RPATH | grep path

# The interpreter is often a universal2 build, which would tag the wheel
# universal2 and make delocate demand a slice the library does not have; the
# library is built for one architecture, so say which.
work="$(mktemp -d)"
"$py" -m pip install --upgrade build delocate
_PYTHON_HOST_PLATFORM="macosx-${target}-${arch}" ADBCBRIDGE_LIBRARY="$lib" \
  "$py" -m build --wheel "$repo/python" -o "$work/raw"
mkdir -p "$out"
delocate-wheel --exclude libodbc --require-archs "$arch" -w "$out" -v "$work"/raw/*.whl

wheel="$(ls "$out"/adbcbridge-*-py3-none-macosx_"${target//./_}"_"${arch}".whl)"
echo "wheel: $wheel"

# Install it the way a user would and load the library it carries.
"$py" -m venv "$work/venv"
"$work/venv/bin/python" -m pip install --no-deps "$wheel"
( cd "$work" && "$work/venv/bin/python" - "$arch" <<'PY'
import ctypes
import pathlib
import platform
import sys

import adbcbridge

want = sys.argv[1]
path = pathlib.Path(adbcbridge.driver_path())
package = pathlib.Path(adbcbridge.__file__).resolve().parent
assert platform.machine() == want, (platform.machine(), want)
assert path.resolve().parent == package, "not the bundled library: %s" % path
library = ctypes.CDLL(str(path))
assert hasattr(library, "AdbcDriverInit")
print("loaded", path, "on", platform.machine())
PY
)
rm -rf "$work"
