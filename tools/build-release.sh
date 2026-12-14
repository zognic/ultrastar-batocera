#!/bin/bash
# Builds the release files in dist/:
#   ultrastar-batocera.tar.gz   : everything the service installs (downloaded by the service):
#                                 VERSION, service/ultrastar, batocera/ (EmulationStation files, launcher,
#                                 options script), themes/, fonts/, media/
#   ultrastar-neon-theme.tar.gz : theme only (themes/, fonts/, media/), for services v1.0.x
#   ultrastar-standalone        : the service with ultrastar-batocera.tar.gz built in (offline install)
# Usage: tools/build-release.sh v1.1.0   (from the repository root)
set -euo pipefail
cd "$(dirname "$0")/.."
VERSION=${1:?usage: tools/build-release.sh vX.Y.Z}

grep -q "^SERVICE_VERSION=$VERSION$" service/ultrastar \
    || { echo "SERVICE_VERSION in service/ultrastar is not $VERSION" >&2; exit 1; }
bash -n service/ultrastar
for f in batocera/*.cfg; do python3 -c "import sys, xml.dom.minidom as m; m.parse(sys.argv[1])" "$f"; done
python3 -m py_compile batocera/apply-options.py && rm -rf batocera/__pycache__

rm -rf dist && mkdir -p dist/stage
cp -a theme/themes theme/fonts theme/media batocera dist/stage/
mkdir -p dist/stage/service && cp -a service/ultrastar dist/stage/service/
echo "$VERSION" > dist/stage/VERSION

# archives without personal metadata (owner root, no macOS attributes)
mktar() {  # mktar <archive> <files...>  (relative to dist/stage)
    local out=$1; shift
    if tar --version 2>/dev/null | grep -q bsdtar; then
        COPYFILE_DISABLE=1 tar --no-xattrs --uname root --gname root --uid 0 --gid 0 -czf "$out" -C dist/stage "$@"
    else
        tar --owner=0 --group=0 --numeric-owner --sort=name -czf "$out" -C dist/stage "$@"
    fi
}
mktar dist/ultrastar-batocera.tar.gz VERSION service batocera themes fonts media
mktar dist/ultrastar-neon-theme.tar.gz themes fonts media

{ cat service/ultrastar; echo "__PAYLOAD__"; base64 < dist/ultrastar-batocera.tar.gz | fold -w 76; } > dist/ultrastar-standalone
chmod 755 dist/ultrastar-standalone
bash -n dist/ultrastar-standalone
rm -rf dist/stage

ls -l dist/
