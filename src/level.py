"""Uma fase do jogo: cenário, objetos, colisões, chefe e desenho.

O mapa vem de levels/<fase>.json. Em "tiles", cada caractere é um bloco:
    .  vazio          #  chão/parede sólida      I  gelo liso (escorrega)
    ^  espinhos       ~  líquido mortal (lava, água gelada, energia sombria)
"""
import json
import math
import random

import pygame

from . import assets
from . import settings as S
from .boss import BOSS_TYPES
from .camera import Camera
from .collectibles import Checkpoint, Coin, Fragment, Potion
from .enemy import ENEMY_TYPES, Enemy
from .particles import Particles
from .platform import FlameTrap, MovingPlatform, RockSpawner, Stalactite
from .player import Player

T = S.TILE
SOLID = "#I"
ACTIVE_MARGIN = 220          # objetos além desta distância da tela ficam "dormindo"


class Level:
    def __init__(self, game, index, checkpoint=None, collected=()):
        self.game = game
        self.index = index
        self.info = S.LEVELS[index]
        with open(S.LEVELS_DIR / self.info["file"], "r", encoding="utf-8") as handle:
            data = json.load(handle)
        self.theme = data["theme"]
        self.grid = data["tiles"]
        self.rows = len(self.grid)
        self.cols = len(self.grid[0])
        self.pixel_width = self.cols * T
        self.pixel_height = self.rows * T
        self.tick = 0
        self.completed = False
        self.complete_timer = 0

        self.camera = Camera(self.pixel_width, self.pixel_height)
        self.particles = Particles()
        self.projectiles = []
        self.enemies = []
        self.hazards = []
        self.platforms = []
        self.coins = []
        self.checkpoints = []
        self.fragment = None
        self.collected = set(collected)
        self.bounds = None                # limites da arena durante a luta

        self._build_tiles()
        self._build_objects(data["objects"])
        self.backgrounds = [assets.image(f"backgrounds/{self.theme}_{i}") for i in range(3)]

        # chefe e arena
        self.arena = (data["arena"][0] * T, data["arena"][1] * T)
        boss = data["boss"]
        self.boss = BOSS_TYPES[boss["type"]](self, (boss["x"] + 0.5) * T, boss["y"] * T)
        self.boss_ground = boss["y"] * T
        self.fight = False

        # jogador
        self.start = ((data["start"][0] + 0.5) * T, data["start"][1] * T)
        self.checkpoint_index = None
        if checkpoint is not None and 0 <= checkpoint < len(self.checkpoints):
            self.checkpoint_index = checkpoint
            for point in self.checkpoints[:checkpoint + 1]:
                point.active = True
        self.player = Player(*self._spawn_point())
        self.camera.snap_to(self.player.rect)

    # ======================================================================= construção
    def _build_tiles(self):
        """Escolhe uma vez a imagem de cada bloco (nada é calculado durante o jogo)."""
        theme = self.theme
        tops = [assets.image(f"tiles/{theme}_top{i}") for i in range(3)]
        inners = [assets.image(f"tiles/{theme}_inner{i}") for i in range(2)]
        slick = assets.image("tiles/ice_slick")
        spike = assets.image(f"tiles/{theme}_spike")
        liquid = assets.image(f"tiles/{theme}_liquid")
        self.liquid_frames = assets.frames(f"tiles/{theme}_liquid_top")
        self.tile_images = []
        self.decor = []
        for ty, row in enumerate(self.grid):
            images = []
            for tx, char in enumerate(row):
                above = self.grid[ty - 1][tx] if ty > 0 else "."
                noise = (tx * 73856093 ^ ty * 19349663) % 100
                image = None
                if char in SOLID:
                    exposed = above not in SOLID
                    if char == "I" and exposed:
                        image = slick
                    elif exposed:
                        image = tops[noise % 3]
                        if char == "#" and above == "." and noise < 30:
                            self.decor.append((tx * T, ty * T, f"tiles/{theme}_decor{noise % 4}"))
                    else:
                        image = inners[noise % 2]
                elif char == "^":
                    image = spike
                elif char == "~":
                    image = "liquid_top" if above != "~" else liquid
                images.append(image)
            self.tile_images.append(images)

    def _build_objects(self, objects):
        theme = self.theme
        coin_id = 0
        for item in objects:
            kind = item["type"]
            x, y = item["x"], item["y"]
            center_x = int((x + 0.5) * T)
            if kind in ("coin", "potion"):
                uid = f"{kind[0]}{coin_id}"
                coin_id += 1
                if uid not in self.collected:
                    maker = Coin if kind == "coin" else Potion
                    self.coins.append(maker(uid, center_x, int((y + 0.5) * T)))
            elif kind == "checkpoint":
                self.checkpoints.append(Checkpoint(len(self.checkpoints), center_x, int(y * T)))
            elif kind in ENEMY_TYPES:
                if ENEMY_TYPES[kind]["behavior"] == "flyer":
                    bottom = (y + 0.5) * T + ENEMY_TYPES[kind]["size"][1] / 2
                else:
                    bottom = y * T
                self.enemies.append(Enemy(kind, center_x, bottom))
            elif kind == "platform":
                self.platforms.append(MovingPlatform(
                    int(x * T), int(y * T), item.get("w", 3), int(item.get("dx", 0) * T),
                    int(item.get("dy", 0) * T), item.get("speed", 0.02), theme, item.get("phase", 0.0)))
            elif kind == "flame":
                flame_theme = "volcano" if theme == "volcano" else "castle"
                self.hazards.append(FlameTrap(int(x * T), int(y * T), flame_theme,
                                              item.get("period", 200), item.get("offset", 0)))
            elif kind == "rocks":
                self.hazards.append(RockSpawner(center_x, item.get("period", 150), item.get("offset", 0)))
            elif kind == "stalactite":
                self.hazards.append(Stalactite(center_x, int(y * T)))
            else:
                raise ValueError(f"Objeto desconhecido no mapa: {kind}")

    def _spawn_point(self):
        if self.checkpoint_index is not None:
            point = self.checkpoints[self.checkpoint_index]
            return point.x, point.ground_y
        return self.start

    # ======================================================================= consultas do mapa
    def tile_at(self, tx, ty):
        if tx < 0 or tx >= self.cols:
            return "#"                    # as laterais da fase são paredes
        if ty < 0 or ty >= self.rows:
            return "."
        return self.grid[ty][tx]

    def solid_at(self, tx, ty):
        return self.tile_at(tx, ty) in SOLID

    def solid_at_pixel(self, x, y):
        return self.solid_at(int(x) // T, int(y) // T)

    def is_ice_below(self, rect):
        ty = rect.bottom // T
        return self.tile_at(rect.centerx // T, ty) == "I" or \
            (self.tile_at(rect.left // T, ty) == "I" and self.tile_at(rect.right // T, ty) == "I")

    def on_screen(self, x, margin=60):
        return -margin < x - self.camera.x < S.WIDTH + margin

    def move_entity(self, entity):
        """Move um personagem (x, y, vx, vy, rect) resolvendo colisão com os blocos."""
        rect = entity.rect
        entity.on_ground = False
        entity.hit_wall = False
        # --- eixo horizontal
        entity.x += entity.vx
        rect.x = round(entity.x)
        if entity.vx != 0:
            tx = (rect.right - 1) // T if entity.vx > 0 else rect.left // T
            for ty in range(rect.top // T, (rect.bottom - 1) // T + 1):
                if self.solid_at(tx, ty):
                    if entity.vx > 0:
                        rect.right = tx * T
                    else:
                        rect.left = (tx + 1) * T
                    entity.x = float(rect.x)
                    entity.vx = 0.0
                    entity.hit_wall = True
                    break
        # --- eixo vertical
        entity.y += entity.vy
        rect.y = round(entity.y)
        if entity.vy != 0:
            ty = (rect.bottom - 1) // T if entity.vy > 0 else rect.top // T
            for tx in range(rect.left // T, (rect.right - 1) // T + 1):
                if self.solid_at(tx, ty):
                    if entity.vy > 0:
                        rect.bottom = ty * T
                        entity.on_ground = True
                    else:
                        rect.top = (ty + 1) * T
                    entity.y = float(rect.y)
                    entity.vy = 0.0
                    break

    # ======================================================================= atualização
    def update(self, inp):
        self.tick += 1
        player = self.player
        for platform in self.platforms:
            platform.update()
        player.update(inp, self)
        if player.alive:
            self._check_tile_hazards()
        self.camera.update(player.rect, player.facing)

        left = self.camera.x - ACTIVE_MARGIN
        right = self.camera.x + S.WIDTH + ACTIVE_MARGIN
        for enemy in self.enemies:
            if left < enemy.rect.centerx < right:
                enemy.update(self)
        self._update_boss()
        for projectile in self.projectiles:
            projectile.update(self)
        for hazard in self.hazards:
            if hazard.always_active or left < hazard.x < right:
                hazard.update(self)
        if player.alive:
            self._check_combat(left, right)
            self._check_collectibles()
        self._ambient_particles()
        self.particles.update()

        self.enemies = [enemy for enemy in self.enemies if enemy.alive]
        self.projectiles = [shot for shot in self.projectiles if shot.alive]
        self.hazards = [hazard for hazard in self.hazards if hazard.alive]

        if self.complete_timer > 0:
            self.complete_timer -= 1
            if self.complete_timer == 0:
                self.completed = True

    def _check_tile_hazards(self):
        player = self.player
        rect = player.rect
        if rect.top > self.pixel_height + 40:
            player.die(self)              # caiu em um buraco
            return
        for ty in range(rect.top // T, (rect.bottom - 1) // T + 1):
            for tx in range((rect.left + 4) // T, (rect.right - 5) // T + 1):
                char = self.tile_at(tx, ty)
                if char == "~" and rect.bottom > ty * T + 14:
                    self.particles.emit(rect.centerx, rect.bottom, self.liquid_color(), count=20,
                                        speed=4, life=30, angle=-math.pi / 2, spread=1.6)
                    player.die(self)
                    return
                if char == "^" and rect.bottom > ty * T + 12:
                    if player.take_damage(S.SPIKE_DAMAGE, rect.centerx - player.facing, self):
                        player.vy = -7.5
                    return

    def liquid_color(self):
        return {"forest": (150, 230, 170), "volcano": (255, 150, 40), "ice": (176, 224, 255),
                "castle": (224, 130, 255)}[self.theme]

    def _update_boss(self):
        boss = self.boss
        if boss is None:
            return
        player = self.player
        if not self.fight and boss.alive and player.alive and player.rect.left > self.arena[0] + 2 * T:
            self.fight = True             # o jogador entrou na arena: começa a luta
            self.bounds = self.arena
            self.camera.lock(*self.arena)
            boss.activate()
            self.game.audio.play_music("boss")
            self.game.audio.play("boss_roar")
            self.game.hud.show_message(boss.NAME + " apareceu!")
        boss.update()
        if not boss.alive:
            self._on_boss_defeated()

    def on_boss_dying(self):
        """Chamado quando a vida do chefe chega a zero: limpa a arena."""
        for shot in self.projectiles:
            if not shot.friendly:
                shot.destroy(self)
        self.hazards = [hazard for hazard in self.hazards if not getattr(hazard, "from_boss", False)]
        for enemy in self.enemies:
            if enemy.summoned:
                enemy.take_damage(9999, self)
        self.game.audio.stop_music()

    def _on_boss_defeated(self):
        boss = self.boss
        self.boss = None
        self.fight = False
        self.game.progress["score"] += 500
        if self.index < 3:                # o chefe deixa cair o fragmento estelar
            self.fragment = Fragment(boss.rect.centerx, boss.rect.centery, self.boss_ground - 52)
            self.game.hud.show_message("O fragmento estelar foi libertado!")
        else:                             # Mordrak derrotado: fim de jogo
            self.complete_timer = 150
            self.game.hud.show_message("Mordrak foi derrotado!")

    def _check_combat(self, left, right):
        player = self.player
        hurtbox = player.rect.inflate(-6, -6)
        boss = self.boss if (self.boss and self.boss.active and not self.boss.dying) else None
        for shot in self.projectiles:
            if not shot.alive:
                continue
            if shot.friendly:
                if boss and shot.rect.colliderect(boss.rect):
                    if not boss.take_damage(shot.damage):
                        self.particles.emit(shot.x, shot.y, S.WHITE, count=5, speed=3, life=12)
                    shot.destroy(self)
                    continue
                for enemy in self.enemies:
                    if enemy.alive and shot.rect.colliderect(enemy.rect):
                        enemy.take_damage(shot.damage, self)
                        shot.destroy(self)
                        break
            elif shot.rect.colliderect(hurtbox):
                if player.take_damage(shot.damage, shot.x, self):
                    shot.destroy(self)
        for enemy in self.enemies:
            if enemy.alive and left < enemy.rect.centerx < right and enemy.rect.colliderect(hurtbox):
                player.take_damage(enemy.damage, enemy.rect.centerx, self)
        for hazard in self.hazards:
            area = hazard.hit_rect()
            if area is not None and area.colliderect(hurtbox):
                if player.take_damage(hazard.damage, area.centerx, self) and hasattr(hazard, "on_hit"):
                    hazard.on_hit(self)
        if boss and boss.rect.inflate(-16, -12).colliderect(hurtbox):
            player.take_damage(boss.CONTACT_DAMAGE, boss.rect.centerx, self)

    def _check_collectibles(self):
        game = self.game
        player = self.player
        for coin in self.coins:
            if coin.rect.colliderect(player.rect):
                self.collected.add(coin.uid)
                if isinstance(coin, Potion):
                    player.heal(S.POTION_HEAL)
                    game.audio.play("heal")
                    self.particles.emit(coin.rect.centerx, coin.rect.centery, (255, 120, 150),
                                        count=12, speed=3, life=24)
                else:
                    game.progress["coins"] += 1
                    game.progress["score"] += S.COIN_SCORE
                    game.audio.play("coin", 0.8)
                    self.particles.emit(coin.rect.centerx, coin.rect.centery, S.GOLD, count=6,
                                        speed=2.5, life=18)
        self.coins = [coin for coin in self.coins if coin.uid not in self.collected]

        for point in self.checkpoints:
            if not point.active and point.rect.colliderect(player.rect):
                for earlier in self.checkpoints[:point.index + 1]:
                    earlier.active = True
                self.checkpoint_index = point.index
                game.audio.play("checkpoint")
                game.hud.show_message("Ponto de controle ativado")
                self.particles.emit(point.x, point.ground_y - 50, S.CYAN, count=20, speed=3, life=30)
                game.on_checkpoint(self)

        if self.fragment is not None:
            self.fragment.update(self)
            if self.complete_timer == 0 and self.fragment.rect.colliderect(player.rect):
                x, y = self.fragment.rect.center
                self.fragment = None
                for color in (S.CYAN, S.GOLD, S.WHITE):
                    self.particles.emit(x, y, color, count=30, speed=6, life=45, gravity=0.02)
                self.camera.shake(14, 3)
                game.audio.play("fragment")
                game.on_fragment_collected(self)
                self.complete_timer = 150

    def _ambient_particles(self):
        """Clima de cada fase: vaga-lumes, brasas, neve ou poeira mágica."""
        if self.tick % 5:
            return
        x = self.camera.x + random.randint(0, S.WIDTH)
        if self.theme == "forest":
            self.particles.emit(x, random.randint(60, 420), (190, 255, 150), count=1, speed=0.7,
                                life=90, gravity=0, size=3)
        elif self.theme == "volcano":
            self.particles.emit(x, S.HEIGHT, (255, 150, 40), count=1, speed=2.2, life=110,
                                gravity=-0.01, size=3, angle=-math.pi / 2, spread=0.8)
        elif self.theme == "ice":
            self.particles.emit(x, 0, S.WHITE, count=2, speed=2.2, life=200, gravity=0, size=3,
                                angle=math.pi / 2 + 0.3, spread=0.5)
        else:
            self.particles.emit(x, random.randint(40, 460), (200, 120, 255), count=1, speed=0.6,
                                life=80, gravity=-0.005, size=3)

    def respawn(self):
        """Recomeça do último ponto de controle (moedas coletadas continuam coletadas)."""
        self.player.place(*self._spawn_point())
        self.projectiles.clear()
        self.hazards = [hazard for hazard in self.hazards if not getattr(hazard, "from_boss", False)]
        self.enemies = [enemy for enemy in self.enemies if not enemy.summoned]
        if self.boss is not None and not self.boss.dying:
            self.boss.reset()
        self.fight = False
        self.bounds = None
        self.camera.unlock()
        self.camera.snap_to(self.player.rect)
        self.game.audio.play_music(self.info["music"])

    # ======================================================================= desenho
    def draw(self, surface):
        camera = self.camera
        cam_x, cam_y = camera.view_x, camera.view_y
        tick = self.tick

        # fundo em três camadas (parallax)
        surface.blit(self.backgrounds[0], (0, 0))
        for layer, factor in ((1, 0.2), (2, 0.5)):
            offset = -int(camera.x * factor) % S.WIDTH
            surface.blit(self.backgrounds[layer], (offset - S.WIDTH, 0))
            surface.blit(self.backgrounds[layer], (offset, 0))

        left, right = cam_x - 64, cam_x + S.WIDTH + 64
        for x, y, key in self.decor:
            if left < x < right:
                image = assets.image(key, tick // 8)
                surface.blit(image, (x + 16 - image.get_width() // 2 - cam_x,
                                     y - image.get_height() + 2 - cam_y))

        # blocos visíveis
        first_col = max(0, cam_x // T)
        last_col = min(self.cols, (cam_x + S.WIDTH) // T + 1)
        liquid = self.liquid_frames[(tick // 10) % len(self.liquid_frames)]
        blit = surface.blit
        for ty in range(self.rows):
            row = self.tile_images[ty]
            y = ty * T - cam_y
            for tx in range(first_col, last_col):
                image = row[tx]
                if image is not None:
                    blit(liquid if image == "liquid_top" else image, (tx * T - cam_x, y))

        for hazard in self.hazards:
            if left - 100 < hazard.x < right + 100:
                hazard.draw(surface, cam_x, cam_y)
        for platform in self.platforms:
            if platform.rect.right > left and platform.rect.left < right:
                platform.draw(surface, cam_x, cam_y)
        for point in self.checkpoints:
            if left < point.x < right:
                point.draw(surface, cam_x, cam_y, tick)
        for coin in self.coins:
            if left < coin.rect.x < right:
                coin.draw(surface, cam_x, cam_y, tick)
        if self.fragment is not None:
            self.fragment.draw(surface, cam_x, cam_y, tick)
        for enemy in self.enemies:
            if left < enemy.rect.centerx < right:
                enemy.draw(surface, cam_x, cam_y)
        if self.boss is not None and left - 100 < self.boss.rect.centerx < right + 100:
            self.boss.draw(surface, cam_x, cam_y)
        self.player.draw(surface, cam_x, cam_y)
        for shot in self.projectiles:
            shot.draw(surface, cam_x, cam_y)
        self.particles.draw(surface, cam_x, cam_y)
