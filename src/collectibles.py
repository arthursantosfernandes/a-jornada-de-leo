"""Itens coletáveis: moedas, poções, pontos de controle e fragmentos estelares."""
import math

import pygame

from . import assets


class Coin:
    sprite = "items/coin"

    def __init__(self, uid, x, y):
        self.uid = uid                      # identificador usado pelo salvamento
        self.rect = pygame.Rect(0, 0, 20, 20)
        self.rect.center = (x, y)
        self.phase = (x // 16) % 6          # moedas vizinhas giram defasadas

    def draw(self, surface, cam_x, cam_y, tick):
        image = assets.image(self.sprite, tick // 6 + self.phase)
        surface.blit(image, (self.rect.centerx - image.get_width() // 2 - cam_x,
                             self.rect.centery - image.get_height() // 2 - cam_y))


class Potion(Coin):
    """Poção que recupera parte da vida."""
    sprite = "items/potion"

    def draw(self, surface, cam_x, cam_y, tick):
        image = assets.image(self.sprite, tick // 20)
        bob = int(math.sin(tick * 0.08) * 3)
        surface.blit(image, (self.rect.centerx - image.get_width() // 2 - cam_x,
                             self.rect.centery - image.get_height() // 2 + bob - cam_y))


class Checkpoint:
    """Cristal que, ao ser tocado, vira o ponto de retorno do jogador."""

    def __init__(self, index, x, ground_y):
        self.index = index
        self.x, self.ground_y = x, ground_y
        self.active = False
        self.rect = pygame.Rect(x - 14, ground_y - 64, 28, 64)

    def draw(self, surface, cam_x, cam_y, tick):
        image = assets.image("items/checkpoint", 1 if self.active else 0)
        x = self.x - image.get_width() // 2 - cam_x
        y = self.ground_y - image.get_height() + 2 - cam_y
        if self.active:
            assets.draw_glow(surface, (self.x - cam_x, y + 14), 22 + (tick // 10) % 3, (40, 110, 150))
        surface.blit(image, (x, y))


class Fragment:
    """Fragmento do Coração Celestial, deixado pelo chefe da fase."""

    def __init__(self, x, y, target_y):
        self.x, self.y = float(x), float(y)
        self.target_y = target_y
        self.tick = 0
        self.rect = pygame.Rect(0, 0, 30, 40)
        self.rect.center = (int(x), int(y))

    def update(self, level):
        self.tick += 1
        self.y += (self.target_y - self.y) * 0.05          # flutua até a altura de coleta
        self.rect.center = (int(self.x), int(self.y + math.sin(self.tick * 0.06) * 6))
        if self.tick % 5 == 0:
            level.particles.emit(self.rect.centerx, self.rect.centery, (150, 236, 255),
                                 count=1, speed=1.6, life=30, gravity=-0.02, size=3)

    def draw(self, surface, cam_x, cam_y, tick):
        image = assets.image("items/fragment", tick // 8)
        x, y = self.rect.centerx - cam_x, self.rect.centery - cam_y
        assets.draw_glow(surface, (x, y), 40 + (tick // 8) % 4 * 2, (50, 120, 170))
        surface.blit(image, (x - image.get_width() // 2, y - image.get_height() // 2))
