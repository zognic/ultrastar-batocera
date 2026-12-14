#!/bin/bash
# installed by the ultrastar service (github.com/zognic/ultrastar-batocera) — starts UltraStar for the Karaoké system
CFG=/userdata/system/configs/ultrastar
ROMS=/userdata/roms/karaoke
APP="$CFG/UltraStarDeluxe.AppImage"
export LC_ALL=C

if [ ! -x "$APP" ]; then
    echo "AppImage missing: run \"batocera-services start ultrastar\" (internet connection required)" >&2
    exit 1
fi

# Options chosen in EmulationStation -> config.ini, gamepad layout, extra parameters (USDX_ARGS)
USDX_ARGS=()
eval "$(python3 -I "$CFG/apply-options.py" "$(basename "${1:-UltraStar Deluxe.sh}")")"

cd "$CFG" || exit 1
exec "$APP" -SongPath "$ROMS" "${USDX_ARGS[@]}"
