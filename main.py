"""A Jornada de Léo - O Guardião das Estrelas.

Para jogar:   python main.py
Dependência:  pip install pygame-ce   (veja requirements.txt e README.md)

O laço principal é assíncrono (asyncio) para que o mesmo código rode também
no navegador, na versão web gerada com pygbag (veja criar_versao_web.bat).
"""
import asyncio
import sys

try:
    import pygame  # noqa: F401
except ImportError:
    print("O Pygame-ce não está instalado. Execute:  python -m pip install pygame-ce")
    sys.exit(1)

from src.game import Game


async def main():
    game = Game()
    await game.run()


asyncio.run(main())
