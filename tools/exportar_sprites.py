"""Exporta todos os sprites gerados por código para arquivos PNG.

    python tools/exportar_sprites.py

Os PNGs são gravados em assets/img/<pasta>/<nome>.png, que é de onde o jogo
carrega as imagens. Cada arquivo é uma tira horizontal com os quadros da
animação lado a lado.

Para usar arte própria: edite o PNG em qualquer editor de imagem, mantendo a
mesma quantidade de quadros. Se um PNG for apagado, o jogo volta a desenhar
aquele sprite por código (src/art.py).

Atenção: executar este script de novo SOBRESCREVE os PNGs de assets/img/.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame  # noqa: E402

from src import art  # noqa: E402
from src import settings as S  # noqa: E402


def main():
    pygame.init()
    pygame.display.set_mode((64, 64))
    target = S.IMAGES_DIR
    for key in art.all_keys():
        frames = art.generate(key)
        width = sum(frame.get_width() for frame in frames)
        height = max(frame.get_height() for frame in frames)
        sheet = pygame.Surface((width, height), pygame.SRCALPHA)
        x = 0
        for frame in frames:
            sheet.blit(frame, (x, 0))
            x += frame.get_width()
        path = target / (key + ".png")
        path.parent.mkdir(parents=True, exist_ok=True)
        pygame.image.save(sheet, str(path))
    print(f"{len(art.all_keys())} sprites exportados para {target}")
    pygame.quit()


if __name__ == "__main__":
    main()
