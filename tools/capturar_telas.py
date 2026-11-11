"""Gera capturas de tela do jogo em docs/capturas/ (úteis para a apresentação).

    python tools/capturar_telas.py

Não abre janela: um bot joga as fases e o script salva imagens em momentos-chave.
"""
import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

import pygame  # noqa: E402

from src import menu, save_system  # noqa: E402
from src import settings as S  # noqa: E402
from src.game import Game  # noqa: E402
from teste_automatico import make_bot  # noqa: E402

OUT = ROOT / "docs" / "capturas"


def main():
    temp = Path(tempfile.mkdtemp(prefix="leo_capturas_"))
    S.SAVE_DIR = temp
    save_system.PROGRESS_FILE = temp / "progresso.json"
    save_system.CONFIG_FILE = temp / "config.json"
    OUT.mkdir(parents=True, exist_ok=True)
    game = Game()

    def snap(name):
        game.frame()
        pygame.image.save(game.canvas, str(OUT / (name + ".png")))
        print("  ", name + ".png")

    for _ in range(30):
        game.frame()
    snap("01_menu")
    game.screen = menu.SettingsScreen(game, game.screen)
    snap("02_configuracoes")
    game.screen = menu.StoryScreen(game)
    for _ in range(700):
        game.screen.update()
    snap("03_historia")

    number = 4
    for index, info in enumerate(S.LEVELS):
        game.begin_level(index)
        game.god_mode = True
        game.input_override = make_bot()
        level = game.level
        fight_frames = 0
        took_weak = took_fragment = False
        for frame in range(30000):
            game.screen.update()
            if game.level is not level:
                break
            if frame in (100, 900):
                snap(f"{number:02d}_{info['id']}_{'a' if frame == 100 else 'b'}")
                number += 1
            if level.fight and level.boss is not None:
                fight_frames += 1
                if fight_frames == 300:
                    snap(f"{number:02d}_{info['id']}_chefe")
                    number += 1
                if info["id"] == "castle" and level.boss.state == "exhausted" and not took_weak:
                    took_weak = True
                    snap(f"{number:02d}_mordrak_vulneravel")
                    number += 1
            if level.fragment is not None and level.fragment.tick > 40 and not took_fragment:
                took_fragment = True
                snap(f"{number:02d}_{info['id']}_fragmento")
                number += 1
        if index == 0:
            snap(f"{number:02d}_fase_concluida")
            number += 1
    game.input_override = None
    game.god_mode = False
    for _ in range(100):
        game.screen.update()
    snap(f"{number:02d}_final_fragmentos")
    for _ in range(450):
        game.screen.update()
    snap(f"{number + 1:02d}_final_coracao")
    game.screen = menu.VictoryScreen(game)
    snap(f"{number + 2:02d}_vitoria")
    game.begin_level(1)
    for _ in range(200):
        game.screen.update()
    game.screen = menu.PauseScreen(game, game.screen)
    snap(f"{number + 3:02d}_pausa")
    game.screen = game.screen.play
    game.level.player.die(game.level)
    for _ in range(120):
        game.screen.update()
    snap(f"{number + 4:02d}_derrota")
    game.screen = menu.CreditsScreen(game, None)
    snap(f"{number + 5:02d}_creditos")
    print(f"Capturas salvas em {OUT}")
    pygame.quit()


if __name__ == "__main__":
    main()
