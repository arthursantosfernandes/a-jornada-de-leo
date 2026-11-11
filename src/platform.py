"""Plataformas móveis e obstáculos do cenário (pedras, estalactites, chamas...)."""
import math
import random

import pygame

from . import assets
from . import settings as S
from .projectile import Projectile


class MovingPlatform:
    """Plataforma que vai e volta. O jogador só colide com ela por cima."""

    def __init__(self, x, y, tiles, range_x, range_y, speed, theme, phase=0.0):
        self.base_x, self.base_y = x, y
        self.range_x, self.range_y = range_x, range_y
        self.speed = speed
        self.time = phase
        self.piece = assets.image(f"tiles/{theme}_platform")
        self.tiles = tiles
        self.rect = pygame.Rect(x, y, tiles * S.TILE, 14)
        self.dx = self.dy = 0
        self.update()
        self.dx = self.dy = 0

    def update(self):
        self.time += self.speed
        progress = 0.5 - 0.5 * math.cos(self.time)          # vai e volta suavemente
        new_x = int(self.base_x + self.range_x * progress)
        new_y = int(self.base_y + self.range_y * progress)
        self.dx, self.dy = new_x - self.rect.x, new_y - self.rect.y
        self.rect.topleft = (new_x, new_y)

    def draw(self, surface, cam_x, cam_y):
        for index in range(self.tiles):
            surface.blit(self.piece, (self.rect.x + index * S.TILE - cam_x, self.rect.y - cam_y))


class FlameTrap:
    """Jato de chamas que liga e desliga em intervalos (lava ou magia sombria)."""
    damage = 20
    always_active = False

    def __init__(self, x, ground_y, theme, period=200, offset=0):
        self.x, self.ground_y = x, ground_y
        self.period = period
        self.time = offset
        self.sprite = f"fx/flame_{theme}"
        self.vent = assets.image(f"fx/vent_{theme}")
        self.color = (255, 150, 40) if theme == "volcano" else (200, 100, 255)
        self.alive = True
        self.on = False
        self.rect = pygame.Rect(x + 6, ground_y - 92, 20, 92)

    def update(self, level):
        self.time = (self.time + 1) % self.period
        was_on = self.on
        self.on = self.time >= self.period - 70
        if self.on and not was_on and level.on_screen(self.x):
            level.game.audio.play("flame", 0.5)
        if self.period - 115 <= self.time < self.period - 70 and self.time % 5 == 0:
            # aviso: faíscas antes de a chama subir
            level.particles.emit(self.x + 16, self.ground_y - 4, self.color, count=2, speed=2.2,
                                 life=16, angle=-math.pi / 2, spread=0.8, gravity=0)

    def hit_rect(self):
        return self.rect if self.on else None

    def draw(self, surface, cam_x, cam_y):
        surface.blit(self.vent, (self.x - cam_x, self.ground_y - 12 - cam_y))
        if self.on:
            image = assets.image(self.sprite, self.time // 5)
            surface.blit(image, (self.x - cam_x, self.ground_y - 96 - cam_y))


class RockSpawner:
    """Ponto de onde caem pedras periodicamente (Montanha de Fogo)."""
    always_active = False

    def __init__(self, x, period=150, offset=0):
        self.x = x
        self.period = period
        self.time = offset
        self.alive = True

    def update(self, level):
        self.time = (self.time + 1) % self.period
        top = level.camera.y - 20
        if self.time == self.period - 35:
            level.particles.emit(self.x, top + 24, (104, 82, 86), count=6, speed=1.5, life=30,
                                 angle=math.pi / 2, spread=1.0)
        elif self.time == 0:
            level.projectiles.append(Projectile(self.x, top, 0, 2, 20, "rock", gravity=0.3, life=240))

    def hit_rect(self):
        return None

    def draw(self, surface, cam_x, cam_y):
        pass


class Stalactite:
    """Estalactite que treme e cai quando o jogador passa por baixo."""
    damage = 20
    always_active = False

    def __init__(self, x, top_y):
        self.x = x
        self.y = float(top_y)
        self.state = "hang"
        self.timer = 0
        self.vy = 0.0
        self.alive = True
        self.image = assets.image("fx/icicle")
        self.rect = pygame.Rect(x - 7, top_y, 14, 34)

    def update(self, level):
        player = level.player.rect
        if self.state == "hang":
            if abs(player.centerx - self.x) < 46 and 0 < player.top - self.y < 330:
                self.state, self.timer = "shake", 24
        elif self.state == "shake":
            self.timer -= 1
            if self.timer <= 0:
                self.state = "fall"
                level.game.audio.play("ice_crack", 0.6)
        else:
            self.vy = min(self.vy + 0.45, 12)
            self.y += self.vy
            self.rect.y = int(self.y)
            if level.solid_at_pixel(self.x, self.rect.bottom) or self.y > level.pixel_height:
                self.shatter(level)

    def shatter(self, level):
        self.alive = False
        level.particles.emit(self.x, self.rect.bottom - 6, (200, 240, 255), count=12, speed=3, life=24)
        if level.on_screen(self.x):
            level.game.audio.play("enemy_hit", 0.5)

    def hit_rect(self):
        return self.rect if self.state == "fall" else None

    def on_hit(self, level):
        self.shatter(level)

    def draw(self, surface, cam_x, cam_y):
        shake = random.randint(-1, 1) if self.state == "shake" else 0
        surface.blit(self.image, (self.x - self.image.get_width() // 2 + shake - cam_x,
                                  int(self.y) - 2 - cam_y))


class Strike:
    """Ataque de chefe com aviso: marca o chão e, após um tempo, acerta o local.

    kind="pillar": sobe uma coluna de energia.
    kind="drop":   cai um projétil do alto (estalactite, magma...).
    """
    always_active = True
    from_boss = True

    def __init__(self, x, ground_y, delay, kind="pillar", damage=25, color=(200, 100, 255),
                 projectile="icicle", duration=34):
        self.x, self.ground_y = x, ground_y
        self.delay = delay
        self.kind = kind
        self.damage = damage
        self.color = color
        self.projectile = projectile
        self.duration = duration
        self.time = 0
        self.alive = True
        self.rect = pygame.Rect(x - 20, ground_y - 180, 40, 180)

    def update(self, level):
        self.time += 1
        if self.time == self.delay:
            if self.kind == "drop":
                level.projectiles.append(Projectile(self.x, level.camera.y - 20, 0, 3, self.damage,
                                                    self.projectile, gravity=0.35, life=200))
                self.alive = False
            else:
                level.game.audio.play("flame", 0.6)
                level.camera.shake(6, 2)
        elif self.time > self.delay + self.duration:
            self.alive = False

    def hit_rect(self):
        if self.kind == "pillar" and self.time >= self.delay:
            return self.rect
        return None

    def draw(self, surface, cam_x, cam_y):
        x, ground = self.x - cam_x, self.ground_y - cam_y
        if self.time < self.delay:
            if (self.time // 4) % 2 == 0:                       # marca piscando no chão
                surface.fill(self.color, (x - 20, ground - 4, 40, 4))
                surface.fill(S.WHITE, (x - 8, ground - 4, 16, 2))
        elif self.kind == "pillar":
            wobble = (self.time % 6) - 3
            surface.fill(self.color, (x - 20 + wobble, ground - 180, 40 - wobble * 2, 180))
            surface.fill((255, 230, 255), (x - 8, ground - 180, 16, 180))
            assets.draw_glow(surface, (x, ground - 40), 48, (90, 40, 130))
