"""Chefes das quatro fases.

Todos herdam de Boss, que cuida de vida, dano, morte e desenho. Cada chefe só
implementa think(): uma pequena máquina de estados (self.state + self.timer).
"""
import math
import random

import pygame

from . import assets
from . import settings as S
from .enemy import Enemy
from .platform import Strike
from .projectile import Projectile


class Boss:
    NAME = "Chefe"
    SPRITE = ""
    MAX_HP = 300
    SIZE = (70, 90)
    CONTACT_DAMAGE = 20
    COLOR = (255, 255, 255)

    def __init__(self, level, center_x, ground_y):
        self.level = level
        self.spawn_x = center_x
        self.ground_y = ground_y
        self.w, self.h = self.SIZE
        self.rect = pygame.Rect(0, 0, self.w, self.h)
        self.reset()

    def reset(self):
        """Volta ao estado inicial (usado quando o jogador morre na luta)."""
        self.cx = float(self.spawn_x)       # centro horizontal
        self.bottom = float(self.ground_y)  # base do corpo
        self.hp = self.MAX_HP
        self.active = False
        self.alive = True
        self.dying = 0
        self.state = "intro"
        self.timer = 0
        self.tick = 0
        self.frame = 0
        self.facing = -1
        self.flash = 0
        self.phase = 1
        self.invulnerable = False
        self.alpha = 255
        self.attack = ""
        self._sync()

    def _sync(self):
        self.rect.midbottom = (int(self.cx), int(self.bottom))

    def activate(self):
        self.active = True
        self.set_state("intro", 75)

    def set_state(self, state, time):
        self.state, self.timer = state, time

    # ----------------------------------------------------------------- utilidades
    def arena(self):
        return self.level.arena

    def clamp_to_arena(self, margin=50):
        left, right = self.arena()
        self.cx = max(left + margin, min(self.cx, right - margin))

    def player_dx(self):
        return self.level.player.rect.centerx - self.cx

    def face_player(self):
        self.facing = 1 if self.player_dx() > 0 else -1

    def shoot(self, x, y, vx, vy, damage, kind, **options):
        self.level.projectiles.append(Projectile(x, y, vx, vy, damage, kind, **options))

    def shoot_at_player(self, x, y, speed, damage, kind, spread=0.0, **options):
        player = self.level.player.rect
        angle = math.atan2(player.centery - y, player.centerx - x) + random.uniform(-spread, spread)
        self.shoot(x, y, math.cos(angle) * speed, math.sin(angle) * speed, damage, kind, **options)

    def summon(self, kind, offsets):
        for offset in offsets:
            left, right = self.arena()
            x = max(left + 60, min(self.cx + offset, right - 60))
            self.level.enemies.append(Enemy(kind, x, self.ground_y - 120, summoned=True))
            self.level.particles.emit(x, self.ground_y - 130, self.COLOR, count=14, speed=3, life=26)

    # ----------------------------------------------------------------- dano e morte
    def take_damage(self, amount):
        """Devolve True se o golpe causou dano (False se bateu no escudo)."""
        if self.dying or not self.active:
            return False
        audio = self.level.game.audio
        if self.invulnerable:
            audio.play("shield", 0.5)
            return False
        self.hp -= amount
        self.flash = 6
        audio.play("boss_hit", 0.7)
        if self.hp <= 0:
            self.hp = 0
            self.dying = 110
            self.level.on_boss_dying()
            audio.play("boss_defeat")
        else:
            self.on_damage()
        return True

    def on_damage(self):
        pass

    def update(self):
        self.tick += 1
        if self.flash > 0:
            self.flash -= 1
        if not self.active:
            self.frame = (self.tick // 20) % 2
            return
        if self.dying:
            self.dying -= 1
            if self.dying % 6 == 0:
                x = random.randint(self.rect.left, self.rect.right)
                y = random.randint(self.rect.top, self.rect.bottom)
                self.level.particles.emit(x, y, self.COLOR, count=10, speed=4, life=30)
                self.level.particles.emit(x, y, S.WHITE, count=4, speed=2, life=20)
                self.level.camera.shake(6, 3)
            if self.dying == 0:
                self.alive = False
            return
        self.timer -= 1
        self.think()
        self._sync()

    def think(self):
        raise NotImplementedError

    def draw(self, surface, cam_x, cam_y):
        images = assets.frames(self.SPRITE) if self.facing > 0 else assets.flipped(self.SPRITE)
        image = images[self.frame % len(images)]
        if self.flash > 0 or (self.dying and (self.dying // 3) % 2):
            image = assets.white(image)
        x = self.rect.centerx - image.get_width() // 2 - cam_x
        y = self.rect.bottom - image.get_height() + 2 - cam_y
        if self.alpha < 255:
            image.set_alpha(self.alpha)
            surface.blit(image, (x, y))
            image.set_alpha(255)
        else:
            surface.blit(image, (x, y))


# =========================================================================== FASE 1
class Guardian(Boss):
    """Guardião Corrompido: pisa o chão (ondas de choque) e arremessa sementes."""
    NAME = "Guardião Corrompido"
    SPRITE = "bosses/guardian"
    MAX_HP = 260
    SIZE = (64, 100)
    COLOR = (180, 80, 220)

    def think(self):
        level = self.level
        dx = self.player_dx()
        if self.phase == 1 and self.hp <= self.MAX_HP // 2:
            self.phase = 2                                   # fúria: mais rápido e chama slimes
            self.summon("slime", (-150, 150))
            level.camera.shake(20, 4)
            level.game.audio.play("boss_roar")
        if self.state == "intro":
            self.frame = (self.tick // 16) % 2
            if self.timer <= 0:
                self.set_state("walk", 100)
        elif self.state == "walk":
            self.face_player()
            if abs(dx) > 70:
                self.cx += self.facing * (1.0 if self.phase == 1 else 1.7)
            self.clamp_to_arena()
            self.frame = (self.tick // 14) % 2
            if self.timer <= 0:
                self.attack = "slam" if abs(dx) < 200 or random.random() < 0.4 else "seeds"
                self.set_state("windup", 34)
        elif self.state == "windup":
            self.frame = 2
            if self.timer <= 0:
                if self.attack == "slam":
                    for direction in (-1, 1):
                        self.shoot(self.cx + direction * 40, self.ground_y - 14, direction * 5.5, 0,
                                   20, "shockwave", life=90, through_walls=True)
                    level.camera.shake(14, 5)
                    level.game.audio.play("slam")
                    level.particles.emit(self.cx, self.ground_y, (150, 110, 70), count=20, speed=4,
                                         life=26, angle=-math.pi / 2, spread=2.6)
                else:
                    amount = 3 if self.phase == 1 else 5
                    for index in range(amount):
                        self.shoot(self.cx, self.rect.top + 30, self.facing * (2.5 + index * 1.4),
                                   -8.5, 15, "seed", gravity=0.3, life=200)
                    level.game.audio.play("enemy_shoot")
                self.set_state("strike", 34)
        elif self.state == "strike":
            self.frame = 3
            if self.timer <= 0:
                self.set_state("walk", 100 if self.phase == 1 else 60)


# =========================================================================== FASE 2
class Golem(Boss):
    """Golem de Magma: arremessa rochas, provoca erupções e investe (fase 2)."""
    NAME = "Golem de Magma"
    SPRITE = "bosses/golem"
    MAX_HP = 320
    SIZE = (76, 100)
    CONTACT_DAMAGE = 25
    COLOR = (255, 130, 40)

    def think(self):
        level = self.level
        dx = self.player_dx()
        if self.phase == 1 and self.hp <= self.MAX_HP // 2:
            self.phase = 2
            level.camera.shake(20, 4)
            level.game.audio.play("boss_roar")
        if self.state == "intro":
            self.frame = (self.tick // 16) % 2
            if self.timer <= 0:
                self.set_state("walk", 90)
        elif self.state == "walk":
            self.face_player()
            if abs(dx) > 80:
                self.cx += self.facing * (0.8 if self.phase == 1 else 1.2)
            self.clamp_to_arena()
            self.frame = (self.tick // 16) % 2
            if self.timer <= 0:
                options = ["throw", "eruption"] + (["charge"] if self.phase == 2 else [])
                if self.attack in options and len(options) > 1:
                    options.remove(self.attack)             # não repete o mesmo ataque
                self.attack = random.choice(options)
                self.set_state("windup", 40)
        elif self.state == "windup":
            self.frame = 2
            if self.attack != "throw" and self.timer % 6 == 0:
                level.camera.shake(4, 2)
            if self.timer <= 0:
                self._attack(dx)
        elif self.state == "strike":
            self.frame = 3
            if self.timer <= 0:
                self.set_state("walk", 90 if self.phase == 1 else 60)
        elif self.state == "charge":
            self.frame = 3
            self.cx += self.facing * 6.5
            left, right = self.arena()
            if self.tick % 4 == 0:
                level.particles.emit(self.cx, self.ground_y, self.COLOR, count=3, speed=2, life=16)
            if self.cx <= left + 50 or self.cx >= right - 50 or self.timer <= 0:
                self.clamp_to_arena()
                level.camera.shake(12, 4)
                level.game.audio.play("slam")
                self.set_state("strike", 70)                 # fica atordoado após a investida

    def _attack(self, dx):
        level = self.level
        if self.attack == "throw":
            amount = 1 if self.phase == 1 else 2
            for index in range(amount):
                target = dx + index * random.choice((-120, 120))
                vx = max(-9, min(9, target / 60))            # cai onde o jogador está
                self.shoot(self.cx, self.rect.top + 10, vx, -9, 20, "rock", gravity=0.3, life=200)
            level.game.audio.play("enemy_shoot")
            self.set_state("strike", 30)
        elif self.attack == "eruption":
            left, right = self.arena()
            amount = 5 if self.phase == 1 else 7
            spots = [level.player.rect.centerx] + \
                [random.randint(left + 40, right - 40) for _ in range(amount - 1)]
            for index, x in enumerate(spots):
                level.hazards.append(Strike(x, self.ground_y, 45 + index * 12, kind="drop",
                                            damage=20, color=self.COLOR, projectile="magma_drop"))
            level.game.audio.play("slam")
            self.set_state("strike", 60)
        else:
            self.face_player()
            self.set_state("charge", 160)


# =========================================================================== FASE 3
class Dragon(Boss):
    """Dragão de Gelo: voa, sopra gelo, mergulha e depois pousa cansado."""
    NAME = "Dragão de Gelo"
    SPRITE = "bosses/dragon"
    MAX_HP = 360
    SIZE = (112, 60)
    CONTACT_DAMAGE = 25
    COLOR = (150, 220, 250)
    HOVER = 140                       # altura (da base do corpo) acima do chão

    def reset(self):
        super().reset()
        self.bottom = float(self.ground_y - self.HOVER)
        self.cycle = 0
        self.dive_from = self.dive_to = 0.0
        self._sync()

    def think(self):
        level = self.level
        hover = self.ground_y - self.HOVER
        left, right = self.arena()
        fast = self.phase == 2
        if self.phase == 1 and self.hp <= self.MAX_HP // 2:
            self.phase = 2
            level.camera.shake(20, 4)
            level.game.audio.play("boss_roar")
        self.frame = (self.tick // 7) % 4
        if self.state == "intro":
            if self.timer <= 0:
                self.set_state("hover", 110)
        elif self.state == "hover":
            self.face_player()
            player_x = level.player.rect.centerx
            target = player_x + (250 if self.cx > player_x else -250)
            target = max(left + 80, min(target, right - 80))
            speed = 3.0 if fast else 2.2
            self.cx += max(-speed, min(speed, target - self.cx))
            self.bottom = hover + math.sin(self.tick * 0.05) * 14
            if self.timer <= 0:
                attacks = ["breath", "dive", "breath", "icicles" if fast else "dive"]
                self.attack = attacks[self.cycle % len(attacks)]
                self.cycle += 1
                self.set_state("windup", 30)
        elif self.state == "windup":
            self.bottom -= 1.0
            if self.timer <= 0:
                if self.attack == "breath":
                    self.set_state("breath", 54)
                elif self.attack == "dive":
                    self.dive_from = self.cx
                    self.dive_to = left + 100 if self.cx > (left + right) / 2 else right - 100
                    self.facing = 1 if self.dive_to > self.cx else -1
                    level.game.audio.play("boss_roar", 0.6)
                    self.set_state("dive", 90)
                else:
                    spots = [level.player.rect.centerx] + \
                        [random.randint(left + 40, right - 40) for _ in range(6)]
                    for index, x in enumerate(spots):
                        level.hazards.append(Strike(x, self.ground_y, 40 + index * 10, kind="drop",
                                                    damage=20, color=self.COLOR, projectile="icicle"))
                    self.set_state("hover", 110)
        elif self.state == "breath":
            self.face_player()
            if self.timer % (5 if fast else 7) == 0:
                self.shoot_at_player(self.cx + self.facing * 50, self.rect.centery - 6, 5.5, 15,
                                     "ice_shard", spread=0.22, life=130)
                level.game.audio.play("enemy_shoot", 0.4)
            if self.timer <= 0:
                self.set_state("hover", 100 if fast else 130)
        elif self.state == "dive":
            progress = 1 - self.timer / 90
            self.cx = self.dive_from + (self.dive_to - self.dive_from) * progress
            self.bottom = hover + (self.ground_y - hover) * math.sin(math.pi * progress)
            if self.timer <= 0:
                self.set_state("rest", 110 if fast else 150)
        elif self.state == "rest":                           # pousado: momento de atacar
            self.frame = 2
            self.bottom += (self.ground_y - self.bottom) * 0.15
            if self.timer <= 0:
                self.set_state("takeoff", 40)
        elif self.state == "takeoff":
            self.bottom += (hover - self.bottom) * 0.1
            if self.timer <= 0:
                self.set_state("hover", 90)


# =========================================================================== FASE 4
class Mordrak(Boss):
    """Mordrak: protegido por um escudo enquanto conjura; vulnerável ao se cansar.

    Três etapas conforme a vida diminui: novos ataques, mais projéteis e menos
    tempo de vulnerabilidade.
    """
    NAME = "Mordrak"
    SPRITE = "bosses/mordrak"
    MAX_HP = 480
    SIZE = (56, 96)
    CONTACT_DAMAGE = 25
    COLOR = (200, 100, 255)
    FLOAT = 110

    def reset(self):
        super().reset()
        self.bottom = float(self.ground_y - self.FLOAT)
        self.invulnerable = True
        self.casts = 0
        self.step = 0
        self.spot = 1
        self._sync()

    def spots(self):
        left, right = self.arena()
        return [left + 170, (left + right) // 2, right - 170]

    def on_damage(self):
        new_phase = 1 if self.hp > self.MAX_HP * 2 / 3 else (2 if self.hp > self.MAX_HP / 3 else 3)
        if new_phase != self.phase:
            self.phase = new_phase
            level = self.level
            level.camera.shake(24, 5)
            level.game.audio.play("boss_roar")
            level.particles.emit(self.cx, self.rect.centery, self.COLOR, count=40, speed=6, life=40)
            level.game.hud.show_message("Mordrak fica mais poderoso!" if new_phase == 2
                                        else "Mordrak libera toda a sua fúria!")
            if new_phase == 3:
                self.summon("eye", (-200, 200))
            self.invulnerable = True                         # interrompe a vulnerabilidade
            self.casts = 0
            self.set_state("teleport_out", 20)

    def think(self):
        level = self.level
        float_y = self.ground_y - self.FLOAT
        self.frame = (self.tick // 18) % 2
        if self.state == "intro":
            if self.timer <= 0:
                self.set_state("teleport_out", 20)
        elif self.state == "teleport_out":
            self.alpha = max(0, int(255 * self.timer / 20))
            if self.timer <= 0:
                choices = [index for index in range(3) if index != self.spot]
                self.spot = random.choice(choices)
                self.cx = float(self.spots()[self.spot])
                self.bottom = float(float_y)
                level.particles.emit(self.cx, float_y - 50, self.COLOR, count=16, speed=3, life=24)
                level.game.audio.play("teleport", 0.6)
                self.set_state("teleport_in", 20)
        elif self.state == "teleport_in":
            self.alpha = min(255, int(255 * (1 - self.timer / 20)))
            self.face_player()
            if self.timer <= 0:
                self.alpha = 255
                options = {1: ["orbs", "pillars"], 2: ["orbs", "ring", "pillars"],
                           3: ["orbs", "ring", "pillars", "homing"]}[self.phase]
                if self.attack in options:
                    options.remove(self.attack)
                self.attack = random.choice(options)
                self.step = 0
                self.set_state("cast", {"orbs": 120, "ring": 70, "pillars": 110, "homing": 80}[self.attack])
        elif self.state == "cast":
            self.frame = 2
            self.face_player()
            self.bottom = float_y + math.sin(self.tick * 0.08) * 6
            self.step += 1
            self._cast()
            if self.timer <= 0:
                self.casts += 1
                if self.casts >= (2 if self.phase == 1 else 3):
                    self.set_state("descend", 34)
                else:
                    self.set_state("teleport_out", 20)
        elif self.state == "descend":
            self.bottom += (self.ground_y - self.bottom) * 0.14
            if self.timer <= 0:
                self.invulnerable = False                    # escudo cai: hora de atacar!
                self.casts = 0
                level.game.audio.play("shield_down")
                level.game.hud.show_message("Mordrak está vulnerável! Ataque!")
                self.set_state("exhausted", {1: 240, 2: 200, 3: 170}[self.phase])
        elif self.state == "exhausted":
            self.frame = 3
            self.bottom += (self.ground_y - self.bottom) * 0.2
            if self.timer <= 0:
                self.invulnerable = True
                self.set_state("teleport_out", 20)

    def _cast(self):
        """Dispara os ataques ao longo do estado 'cast' (self.step conta os quadros)."""
        level = self.level
        step = self.step
        hand = (self.cx + self.facing * 30, self.rect.top + 12)
        if step < 30:                                        # preparação
            if step % 4 == 0:
                level.particles.emit(hand[0], hand[1], self.COLOR, count=2, speed=2, life=14)
            return
        if self.attack == "orbs":
            amount = 2 + self.phase
            index = (step - 30) // 18
            if (step - 30) % 18 == 0 and index < amount:
                self.shoot_at_player(hand[0], hand[1], 4.2 + self.phase * 0.5, 15, "dark_orb",
                                     life=170, through_walls=True)
                level.game.audio.play("enemy_shoot", 0.6)
        elif self.attack == "ring" and step == 30:
            amount = (10, 12, 16)[self.phase - 1]
            offset = random.uniform(0, math.tau)
            for index in range(amount):
                angle = offset + math.tau * index / amount
                self.shoot(self.cx, self.rect.centery, math.cos(angle) * 3.3, math.sin(angle) * 3.3,
                           15, "dark_orb", life=170, through_walls=True)
            level.game.audio.play("enemy_shoot")
        elif self.attack == "pillars" and step == 30:
            left, right = self.arena()
            player_x = level.player.rect.centerx
            if self.phase == 1:
                spots = [(player_x, 45), (player_x - 130, 60), (player_x + 130, 60)]
            else:                                            # varredura pela arena
                direction = random.choice((-1, 1))
                start = left + 60 if direction > 0 else right - 60
                count = 6 if self.phase == 2 else 8
                gap = (right - left - 120) / (count - 1)
                spots = [(start + direction * gap * index, 40 + index * 9) for index in range(count)]
                spots.append((player_x, 60))
            for x, delay in spots:
                if left + 20 < x < right - 20:
                    level.hazards.append(Strike(int(x), self.ground_y, delay, kind="pillar",
                                                damage=25, color=self.COLOR))
        elif self.attack == "homing" and (step - 30) % 20 == 0 and (step - 30) // 20 < 2:
            self.shoot_at_player(hand[0], hand[1], 3.0, 15, "dark_orb", life=260,
                                 through_walls=True, homing=0.035)
            level.game.audio.play("enemy_shoot", 0.6)

    def draw(self, surface, cam_x, cam_y):
        super().draw(surface, cam_x, cam_y)
        if self.invulnerable and self.active and not self.dying and self.alpha > 120:
            center = (self.rect.centerx - cam_x, self.rect.centery - cam_y)
            radius = 62 + (self.tick // 6) % 3 * 2
            pygame.draw.circle(surface, (200, 100, 255), center, radius, 2)
            pygame.draw.circle(surface, (255, 220, 255), center, radius - 5, 1)


BOSS_TYPES = {"guardian": Guardian, "golem": Golem, "dragon": Dragon, "mordrak": Mordrak}
