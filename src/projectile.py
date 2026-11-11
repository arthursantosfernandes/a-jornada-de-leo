"""Projéteis: a rajada estelar de Léo e os ataques à distância dos inimigos."""
import math

import pygame

from . import assets

# tipo: (sprite, tamanho da área de acerto, cor do brilho ou None, cor das partículas)
KINDS = {
    "star_shot": ("fx/star_shot", 16, (60, 150, 230), (150, 236, 255)),
    "fireball": ("fx/fireball", 14, (200, 90, 20), (255, 150, 40)),
    "ice_shard": ("fx/ice_shard", 12, (60, 120, 170), (200, 240, 255)),
    "dark_orb": ("fx/dark_orb", 16, (130, 50, 190), (200, 100, 255)),
    "seed": ("fx/seed", 14, None, (120, 70, 110)),
    "rock": ("fx/rock", 20, None, (104, 82, 86)),
    "shockwave": ("fx/shockwave", 24, None, (150, 110, 70)),
    "icicle": ("fx/icicle", 14, None, (200, 240, 255)),
    "magma_drop": ("fx/magma_drop", 14, (200, 90, 20), (255, 150, 40)),
}


class Projectile:
    def __init__(self, x, y, vx, vy, damage, kind, friendly=False, gravity=0.0, life=150,
                 through_walls=False, homing=0.0):
        sprite, size, self.glow_color, self.particle_color = KINDS[kind]
        self.kind = kind
        self.sprite = sprite
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = vx, vy
        self.damage = damage
        self.friendly = friendly
        self.gravity = gravity
        self.life = life
        self.through_walls = through_walls
        self.homing = homing
        self.alive = True
        self.frame = 0.0
        self.rect = pygame.Rect(0, 0, size, size)
        self.rect.center = (int(self.x), int(self.y))

    def update(self, level):
        if self.homing and level.player.alive:
            # projétil teleguiado: vira aos poucos na direção do jogador
            dx = level.player.rect.centerx - self.x
            dy = level.player.rect.centery - self.y
            distance = math.hypot(dx, dy) or 1.0
            speed = math.hypot(self.vx, self.vy) or 1.0
            self.vx += (dx / distance * speed - self.vx) * self.homing
            self.vy += (dy / distance * speed - self.vy) * self.homing
        self.vy += self.gravity
        self.x += self.vx
        self.y += self.vy
        self.life -= 1
        self.frame += 0.25
        self.rect.center = (int(self.x), int(self.y))
        if self.life <= 0 or self.y > level.pixel_height + 80:
            self.alive = False
        elif not self.through_walls and level.solid_at_pixel(self.x, self.y):
            self.destroy(level)

    def destroy(self, level):
        """Some com um pequeno estouro de partículas."""
        if self.alive:
            self.alive = False
            level.particles.emit(self.x, self.y, self.particle_color, count=7, speed=2.5, life=18)

    def draw(self, surface, cam_x, cam_y):
        images = assets.frames(self.sprite) if self.vx >= 0 else assets.flipped(self.sprite)
        image = images[int(self.frame) % len(images)]
        x, y = int(self.x) - cam_x, int(self.y) - cam_y
        if self.glow_color:
            assets.draw_glow(surface, (x, y), 18, self.glow_color)
        surface.blit(image, (x - image.get_width() // 2, y - image.get_height() // 2))
