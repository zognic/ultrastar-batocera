#!/bin/bash
# Builds the release files in dist/:
#   ultrastar-batocera.tar.gz   : everything the service installs (downloaded by the service):
#                                 VERSION, service/ultrastar, batocera/ (EmulationStation files, launcher,
#                                 options script), syncer/ (USDB Syncer launcher, add-ons, keys,
#                                 game entry), themes/ (Neon, Carbon, Noel), fonts/, media/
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
python3 -m py_compile batocera/apply-options.py batocera/dmd-lyrics.py batocera/songs.py batocera/mics.py syncer/addons/*.py && rm -rf batocera/__pycache__ syncer/addons/__pycache__
for f in batocera/*.keys syncer/*.keys; do python3 -m json.tool "$f" >/dev/null; done
python3 -c "import sys, xml.dom.minidom as m; m.parse(sys.argv[1])" syncer/gamelist-entry.xml
bash -n syncer/launch.sh && bash -n "syncer/USDB Syncer.sh"
# the shipped keys must be known to the service, or the next release would keep them as "edited by hand"
grep -q "$(md5 -q "batocera/UltraStar Deluxe.sh.keys" 2>/dev/null || md5sum < "batocera/UltraStar Deluxe.sh.keys" | cut -d' ' -f1)" service/ultrastar \
    || { echo "md5 of batocera/UltraStar Deluxe.sh.keys missing from SHIPPED_KEYS" >&2; exit 1; }
grep -q "$(md5 -q "syncer/USDB Syncer.sh.keys" 2>/dev/null || md5sum < "syncer/USDB Syncer.sh.keys" | cut -d' ' -f1)" service/ultrastar \
    || { echo "md5 of syncer/USDB Syncer.sh.keys missing from SYNCER_SHIPPED_KEYS" >&2; exit 1; }

# Carbon is generated from Neon (tools/make_carbon.py): same layout and same set of files
python3 - <<'PY' || { echo "the Carbon theme is out of date: run python3 tools/make_carbon.py" >&2; exit 1; }
import os, re, sys
strip = lambda t: [l for l in t.splitlines()
                   if not re.match(r"(Name|DefaultSkin|Creator|Neon\w+|S?B?G?D?Int|S?B?G?DColor) = ", l)]
n, c = (open(f"theme/themes/{x}.ini", encoding="utf-8").read() for x in ("Neon", "Carbon"))
c = c.replace("Tex = NeonLogo\nColor = ColorDark\nType = Colorized", "Tex = NeonLogo\nColor = White\nType = Transparent")
files = lambda d, skin: sorted(f for f in os.listdir(f"theme/themes/{d}") if f != skin)
sys.exit(strip(n) != strip(c) or files("Neon", "Nuit.ini") != files("Carbon", "Fibre.ini"))
PY

# Noel is generated from Neon too (tools/make_noel.py), with a video in place of the menu background
python3 - <<'PY' || { echo "the Noel theme is out of date: run python3 tools/make_noel.py" >&2; exit 1; }
import os, sys
files = lambda d, out: {f for f in os.listdir(f"theme/themes/{d}") if f not in out}
sys.exit(files("Neon", {"Nuit.ini", "[bg-main]neon.jpg"}) != files("Noel", {"Sapin.ini", "[bg-main]noel.mp4", "[bg-main]noel-menu.mp4"}))
PY

rm -rf dist && mkdir -p dist/stage
cp -a theme/themes theme/fonts theme/media batocera syncer dist/stage/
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
mktar dist/ultrastar-batocera.tar.gz VERSION service batocera syncer themes fonts media
mktar dist/ultrastar-neon-theme.tar.gz themes fonts media

{ cat service/ultrastar; echo "__PAYLOAD__"; base64 < dist/ultrastar-batocera.tar.gz | fold -w 76; } > dist/ultrastar-standalone
chmod 755 dist/ultrastar-standalone
bash -n dist/ultrastar-standalone
rm -rf dist/stage

ls -l dist/
