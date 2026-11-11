"""Inimigos comuns das fases.

Cada tipo é só uma linha de configuração em ENEMY_TYPES; o comportamento vem
de três "cérebros" simples: walker (anda), hopper (pula) e flyer (voa).
"""
import math
import random

import pygame

from . import assets
from . import settings as S
from .projectile import Projectile

ENEMY_TYPES = {
    # Floresta Encantada
    "slime": dict(name="Slime", size=(28, 22), hp=20, damage=10, speed=1.6, behavior="hopper",
                  color=(84, 196, 96), score=20),
    "sprout": dict(name="Broto Corrompido", size=(26, 32), hp=30, damage=15, speed=1.2,
                   behavior="walker", charge=2.3, color=(150, 70, 190), score=30),
    # Montanha de Fogo
    "imp": dict(name="Diabrete de Fogo", size=(26, 26), hp=20, damage=15, speed=1.5,
                behavior="flyer", swoop=True, color=(255, 150, 40), score=30),
    "crawler": dict(name="Rastejante de Magma", size=(36, 22), hp=40, damage=15, speed=0.8,
                    behavior="walker", shoot="fireball", shoot_every=130, color=(255, 130, 40),
                    score=40),
    # Reino Congelado
    "wolf": dict(name="Lobo Congelado", size=(46, 28), hp=40, damage=20, speed=1.3,
                 behavior="walker", charge=4.0, color=(200, 230, 248), score=40),
    "icesprite": dict(name="Cristal Vivo", size=(24, 32), hp=30, damage=15, speed=1.0,
                      behavior="flyer", shoot="ice_shard", shoot_every=140, color=(150, 220, 250),
                      score=40),
    # Castelo das Sombras
    "guard": dict(name="Guarda das Sombras", size=(28, 50), hp=60, damage=20, speed=1.1,
                  behavior="walker", charge=3.0, color=(170, 80, 230), score=60),
    "eye": dict(name="Olho Arcano", size=(28, 28), hp=30, damage=15, speed=1.2,
                behavior="flyer", shoot="dark_orb", shoot_every=120, color=(200, 100, 255),
                score=50),
}


class Enemy:
    def __init__(self, kind, center_x, bottom_y, summoned=False):
        self.kind = kind
        self.cfg = ENEMY_TYPES[kind]
        self.sprite = "enemies/" + kind
        self.w, self.h = self.cfg["size"]
        self.x = float(center_x - self.w / 2)
        self.y = float(bottom_y - self.h)
        self.rect = pygame.Rect(round(self.x), round(self.y), self.w, self.h)
        self.home_x, self.home_y = self.x, self.y
        self.vx = self.vy = 0.0
        self.hp = self.cfg["hp"]
        self.damage = self.cfg["damage"]
        self.direction = -1
        self.on_ground = False
        self.hit_wall = False
        self.alive = True
        self.summoned = summoned            # criado por um chefe (some se a luta reiniciar)
        self.flash = 0
        self.tick = random.randint(0, 90)
        self.wait = random.randint(20, 60)

    # ----------------------------------------------------------------- comportamentos
    def update(self, level):
        self.tick += 1
        if self.flash > 0:
            self.flash -= 1
        behavior = self.cfg["behavior"]
        if behavior == "walker":
            self._walker(level)
        elif behavior == "hopper":
            self._hopper(level)
        else:
            self._flyer(level)
        self.rect.topleft = (round(self.x), round(self.y))
        if self.y > level.pixel_height + 120:
            self.alive = False

    def _player_offset(self, level):
        player = level.player.rect
        return player.centerx - self.rect.centerx, player.centery - self.rect.centery

    def _can_advance(self, level, reach=4):
        """Há chão seguro logo à frente? (evita cair em buracos e espinhos)"""
        front = self.rect.right + reach if self.direction > 0 else self.rect.left - reach
        if not self.summoned and self.direction > 0 and front >= level.arena[0] - 16:
            return False                  # inimigos comuns não entram na arena do chefe
        tx = front // S.TILE
        foot = (self.rect.bottom + 4) // S.TILE
        body = (self.rect.bottom - 4) // S.TILE
        if not level.solid_at(tx, foot):
            return False
        return not level.solid_at(tx, body) and level.tile_at(tx, body) == "."

    def _walker(self, level):
        dx, dy = self._player_offset(level)
        charge = self.cfg.get("charge")
        aggro = bool(charge) and level.player.alive and abs(dx) < 280 and abs(dy) < 60
        speed = self.cfg["speed"]
        if aggro:                                   # avistou o jogador: investe
            self.direction = 1 if dx > 0 else -1
            speed = charge
        if not aggro and abs(self.x - self.home_x) > 220:
            self.direction = 1 if self.home_x > self.x else -1   # patrulha perto de casa
        if self.on_ground and not self._can_advance(level):
            if aggro:
                speed = 0
            else:
                self.direction *= -1
        self.vx = self.direction * speed
        self.vy = min(self.vy + S.GRAVITY, S.MAX_FALL_SPEED)
        level.move_entity(self)
        if self.hit_wall and not aggro:
            self.direction *= -1
        if self.cfg.get("shoot") and level.player.alive and abs(dx) < 400 and abs(dy) < 90 \
                and self.tick % self.cfg["shoot_every"] == 0:
            self.direction = 1 if dx > 0 else -1
            level.projectiles.append(Projectile(
                self.rect.centerx + self.direction * 16, self.rect.centery - 2,
                self.direction * 4.2, 0, self.damage, self.cfg["shoot"], life=110))
            level.game.audio.play("enemy_shoot", 0.5)

    def _hopper(self, level):
        if self.on_ground:
            self.vx = 0.0
            self.wait -= 1
            if self.wait <= 0:
                dx, dy = self._player_offset(level)
                if level.player.alive and abs(dx) < 300 and abs(dy) < 100:
                    self.direction = 1 if dx > 0 else -1
                if not self._can_advance(level, reach=44):
                    self.direction *= -1
                if self._can_advance(level, reach=44):
                    self.vx = self.direction * self.cfg["speed"]
                    self.vy = -6.5
                self.wait = random.randint(35, 70)
        self.vy = min(self.vy + S.GRAVITY, S.MAX_FALL_SPEED)
        level.move_entity(self)
        if self.hit_wall:
            self.direction *= -1
            self.vx = 0.0

    def _flyer(self, level):
        dx, dy = self._player_offset(level)
        speed = self.cfg["speed"]
        near = level.player.alive and abs(level.player.rect.centerx - self.home_x) < 330 \
            and abs(dy) < 260
        if self.cfg.get("swoop") and near:          # persegue o jogador pelo ar
            self.x += max(-speed, min(speed, dx))
            self.y += max(-speed * 0.8, min(speed * 0.8, dy))
        else:                                       # patrulha em volta do ponto inicial
            target_x = self.home_x + math.sin(self.tick * 0.02 * speed) * 90
            target_y = self.home_y + math.sin(self.tick * 0.06) * 18
            self.x += max(-speed, min(speed, target_x - self.x))
            self.y += max(-speed, min(speed, target_y - self.y))
        if dx:
            self.direction = 1 if dx > 0 else -1
        if self.cfg.get("shoot") and level.player.alive and abs(dx) < 430 and abs(dy) < 300 \
                and self.tick % self.cfg["shoot_every"] == 0:
            distance = math.hypot(dx, dy) or 1.0
            level.projectiles.append(Projectile(
                self.rect.centerx, self.rect.centery, dx / distance * 3.8, dy / distance * 3.8,
                self.damage, self.cfg["shoot"], life=130))
            level.game.audio.play("enemy_shoot", 0.5)

    # ----------------------------------------------------------------- dano
    def take_damage(self, amount, level):
        self.hp -= amount
        self.flash = 8
        level.particles.emit(self.rect.centerx, self.rect.centery, self.cfg["color"], count=5,
                             speed=2.5, life=16)
        if self.hp <= 0:
            self.alive = False
            level.particles.emit(self.rect.centerx, self.rect.centery, self.cfg["color"],
                                 count=18, speed=4, life=30)
            level.particles.emit(self.rect.centerx, self.rect.centery, S.WHITE, count=6,
                                 speed=2, life=20)
            level.game.audio.play("enemy_die")
            level.game.progress["score"] += self.cfg["score"]
        else:
            level.game.audio.play("enemy_hit", 0.7)

    def draw(self, surface, cam_x, cam_y):
        images = assets.frames(self.sprite) if self.direction > 0 else assets.flipped(self.sprite)
        image = images[(self.tick // 8) % len(images)]
        if self.flash > 0:
            image = assets.white(image)
        surface.blit(image, (self.rect.centerx - image.get_width() // 2 - cam_x,
                             self.rect.bottom - image.get_height() + 2 - cam_y))
