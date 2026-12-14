#!/bin/bash
# généré par le service ultrastar (github.com/zognic/ultrastar-batocera) — lance UltraStar pour le système Karaoké
CFG=/userdata/system/configs/ultrastar
ROMS=/userdata/roms/karaoke
APP="$CFG/UltraStarDeluxe.AppImage"
export LC_ALL=C

if [ ! -x "$APP" ]; then
    echo "AppImage absente : lancez « batocera-services start ultrastar » (connexion internet requise)" >&2
    exit 1
fi

# Options choisies dans EmulationStation -> config.ini, disposition de la manette
eval "$(python3 -I "$CFG/apply-options.py" "$(basename "${1:-UltraStar Deluxe.sh}")")"

cd "$CFG" || exit 1
exec "$APP" -SongPath "$ROMS"
