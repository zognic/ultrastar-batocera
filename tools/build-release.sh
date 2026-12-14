#!/bin/bash
# Fabrique les fichiers d'une release dans dist/ :
#   ultrastar-neon-theme.tar.gz : thème Neon + police Inter + fonts.ini + images de la fiche ES
#                                 (téléchargé par le service)
#   ultrastar-standalone        : le service avec le thème intégré (installation sans internet)
# Usage : tools/build-release.sh   (depuis la racine du dépôt)
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p dist

# archive sans métadonnées personnelles (propriétaire root, pas d'attributs macOS)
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
