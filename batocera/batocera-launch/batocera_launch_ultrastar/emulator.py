# installed by the ultrastar service
# UltraStar Deluxe for batocera-launch. A game is a song file (.txt), sung right away; a .sh
# (UltraStar Deluxe itself, USDB Syncer) runs as with the "sh" emulator.
from __future__ import annotations

from typing import TYPE_CHECKING

from batocera_common.dataclasses import cached_dataclass, cached_property
from batocera_common.paths import CONFIGS
from batocera_launch import Command, Emulator

if TYPE_CHECKING:
    from batocera_launch import HotkeysContext


@cached_dataclass
class UltraStar(Emulator):
    needs_sdl_game_controller_config = True
    needs_sdl_controller_db = True

    @cached_property
    def hotkeygen_context(self) -> HotkeysContext:
        return {
            'name': 'UltraStar Deluxe',
            'keys': {'exit': ['KEY_LEFTALT', 'KEY_F4']},
        }

    @property
    def needs_mouse(self) -> bool:
        return True

    async def configure(self) -> Command:
        env = {'USDX_SYSTEM': self.system}
        if self.rom.suffix.lower() == '.txt':
            return Command([CONFIGS / 'ultrastar' / 'launch.sh', self.rom.name, self.rom], env=env)
        return Command(['/bin/bash', self.rom], env=env)
