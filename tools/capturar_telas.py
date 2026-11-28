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

    # Nomes fixos: o README.md aponta para estes arquivos.
    for _ in range(30):
        game.frame()
    snap("menu")
    game.screen = menu.HowToPlayScreen(game, game.screen)
    snap("como_jogar")
    game.screen = menu.StoryScreen(game)
    for _ in range(700):
        game.screen.update()
    snap("historia")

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
            if frame == 700:
                snap(f"fase_{info['id']}")
            if level.fight and level.boss is not None:
                fight_frames += 1
                if fight_frames == 300:
                    snap(f"chefe_{info['id']}")
                if info["id"] == "castle" and level.boss.state == "exhausted" and not took_weak:
                    took_weak = True
                    snap("mordrak_vulneravel")
            if level.fragment is not None and level.fragment.tick > 40 and not took_fragment:
                took_fragment = True
                snap(f"fragmento_{info['id']}")
        if index == 0:
            snap("fase_concluida")
    game.input_override = None
    game.god_mode = False
    for _ in range(550):
        game.screen.update()
    snap("final")
    game.screen = menu.VictoryScreen(game)
    snap("vitoria")
    game.begin_level(1)
    for _ in range(200):
        game.screen.update()
    game.screen = menu.PauseScreen(game, game.screen)
    snap("pausa")
    game.screen = game.screen.play
    game.level.player.die(game.level)
    for _ in range(120):
        game.screen.update()
    snap("derrota")
    print(f"Capturas salvas em {OUT}")
    pygame.quit()


if __name__ == "__main__":
    main()
