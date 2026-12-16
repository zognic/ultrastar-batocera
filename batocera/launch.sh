#!/bin/bash
# installed by the ultrastar service (github.com/zognic/ultrastar-batocera) — starts UltraStar for the Karaoké system
CFG=/userdata/system/configs/ultrastar
ROMS=/userdata/roms/karaoke
APP="$CFG/UltraStarDeluxe.AppImage"
export LC_ALL=C

# A song of the list (second argument: its .txt): sung right away by the
# UltraStar build that knows -song. If the song or that build is missing, UltraStar opens as usual.
SONG_ARGS=()
SONG=${2:-}
[[ -n "$SONG" && "$SONG" != /* ]] && SONG="$ROMS/$SONG"
if [ -n "$SONG" ] && [ -f "$SONG" ] && [ -x "$CFG/UltraStarDeluxe-song.AppImage" ]; then
    APP="$CFG/UltraStarDeluxe-song.AppImage"
    SONG_ARGS=(-song "$SONG")
fi

if [ ! -x "$APP" ]; then
    echo "AppImage missing: run \"batocera-services start ultrastar\" (internet connection required)" >&2
    exit 1
fi

# Options chosen in EmulationStation -> config.ini, gamepad layout, extra parameters (USDX_ARGS)
USDX_ARGS=()
eval "$(python3 -I "$CFG/apply-options.py" "$(basename "${1:-UltraStar Deluxe.sh}")")"

[ ${#SONG_ARGS[@]} -gt 0 ] && [ "$USDX_ASK" = on ] && SONG_ARGS+=(-askplayers)

cd "$CFG" || exit 1
# lyrics on the DMD (option DMD LYRICS; needs the DMD server, service dmd_real or dmd_simulator); it quits with UltraStar
if [ "$USDX_DMD" = on ] && [ -f "$CFG/dmd-lyrics.py" ]; then
    mkdir -p "$CFG/logs"
    DMD_ARGS=(--pid $$ --offset "${USDX_DMD_OFFSET:-0}")
    [ "$USDX_DMD_SYNC" = timing ] && DMD_ARGS+=(--no-listen)
    python3 -I "$CFG/dmd-lyrics.py" "${DMD_ARGS[@]}" >"$CFG/logs/dmd-lyrics.log" 2>&1 </dev/null &
fi
exec "$APP" -SongPath "$ROMS" "${SONG_ARGS[@]}" "${USDX_ARGS[@]}"
