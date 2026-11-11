"""A Jornada de Léo - O Guardião das Estrelas.

Para jogar:   python main.py
Dependência:  pip install pygame-ce   (veja requirements.txt e README.md)
"""
import sys

try:
    import pygame  # noqa: F401
except ImportError:
    print("O Pygame-ce não está instalado. Execute:  pip install pygame-ce")
    sys.exit(1)

from src.game import Game


def main():
    Game().run()


if __name__ == "__main__":
    main()
