#!/bin/bash
# Builds the release files in dist/:
#   ultrastar-neon-theme.tar.gz : Neon theme + Inter font + fonts.ini + EmulationStation images
#                                 (downloaded by the service)
#   ultrastar-standalone        : the service with the theme built in (offline install)
# Usage: tools/build-release.sh   (from the repository root)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist

# archive without personal metadata (owner root, no macOS attributes)
if tar --version 2>/dev/null | grep -q bsdtar; then
    COPYFILE_DISABLE=1 tar --no-xattrs --uname root --gname root --uid 0 --gid 0 \
        -czf dist/ultrastar-neon-theme.tar.gz -C theme themes fonts media
else
    tar --owner=0 --group=0 --numeric-owner --sort=name \
        -czf dist/ultrastar-neon-theme.tar.gz -C theme themes fonts media
fi

{ cat service/ultrastar; echo "__PAYLOAD__"; base64 < dist/ultrastar-neon-theme.tar.gz | fold -w 76; } > dist/ultrastar-standalone
chmod 755 dist/ultrastar-standalone
bash -n dist/ultrastar-standalone

ls -l dist/
