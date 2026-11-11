"""Léo: movimentação, salto duplo, ataque, dano e animações."""
import pygame

from . import assets
from . import settings as S
from .projectile import Projectile

# velocidade de cada animação (quadros de jogo por quadro de animação)
ANIMATION_SPEED = {"idle": 14, "walk": 6, "run": 4, "jump": 8, "double_jump": 4, "fall": 8,
                   "attack": 4, "hurt": 6, "death": 9}


class InputState:
    """O que o jogador está pedindo neste quadro (teclado ou bot de teste)."""

    def __init__(self, left=False, right=False, run=False, jump_pressed=False,
                 jump_held=False, shoot=False):
        self.left = left
        self.right = right
        self.run = run
        self.jump_pressed = jump_pressed      # verdadeiro só no quadro em que a tecla desceu
        self.jump_held = jump_held
        self.shoot = shoot


class Player:
    WIDTH, HEIGHT = 22, 46

    def __init__(self, center_x, bottom_y):
        self.w, self.h = self.WIDTH, self.HEIGHT
        self.rect = pygame.Rect(0, 0, self.w, self.h)
        self.max_hp = S.PLAYER_MAX_HP
        self.place(center_x, bottom_y)

    def place(self, center_x, bottom_y):
        """Coloca o jogador em um ponto, com vida cheia (início ou retorno)."""
        self.x = float(center_x - self.w / 2)
        self.y = float(bottom_y - self.h)
        self.rect.topleft = (round(self.x), round(self.y))
        self.vx = self.vy = 0.0
        self.facing = 1
        self.on_ground = False
        self.hit_wall = False
        self.on_ice = False
        self.platform = None              # plataforma móvel em que está apoiado
        self.can_double_jump = True
        self.coyote = 0
        self.jump_buffer = 0
        self.jump_cut = False
        self.shoot_cooldown = 0
        self.attack_timer = 0
        self.hurt_timer = 0
        self.double_timer = 0
        self.invulnerable = 0
        self.hp = self.max_hp
        self.alive = True
        self.death_timer = 0
        self.death_done = False
        self.animation = "idle"
        self.anim_tick = 0

    # ----------------------------------------------------------------- atualização
    def update(self, inp, level):
        if not self.alive:
            self._update_dead(level)
            return
        audio = level.game.audio

        # --- movimento horizontal
        direction = (1 if inp.right else 0) - (1 if inp.left else 0)
        if self.hurt_timer > 8:
            direction = 0                                  # empurrão do dano: sem controle
        target = direction * (S.RUN_SPEED if inp.run else S.WALK_SPEED)
        if self.on_ground and self.on_ice:
            accel, friction = S.ICE_ACCEL, S.ICE_FRICTION
        else:
            accel, friction = S.ACCEL, S.FRICTION
        if direction:
            self.facing = direction
            if self.vx < target:
                self.vx = min(self.vx + accel, target)
            elif self.vx > target:
                self.vx = max(self.vx - accel, target)
        elif self.vx > 0:
            self.vx = max(0.0, self.vx - friction)
        elif self.vx < 0:
            self.vx = min(0.0, self.vx + friction)

        # --- pulo e salto duplo
        if self.on_ground:
            self.coyote = S.COYOTE_FRAMES
            self.can_double_jump = True                    # salto duplo volta ao tocar o chão
        elif self.coyote > 0:
            self.coyote -= 1
        if inp.jump_pressed:
            self.jump_buffer = S.JUMP_BUFFER_FRAMES
        if self.jump_buffer > 0:
            self.jump_buffer -= 1
            if self.coyote > 0:
                self.vy = -S.JUMP_SPEED
                self.coyote = 0
                self.jump_buffer = 0
                self.jump_cut = False
                self.platform = None
                audio.play("jump")
            elif self.can_double_jump and not self.on_ground:
                self.vy = -S.DOUBLE_JUMP_SPEED
                self.can_double_jump = False               # só uma vez no ar
                self.jump_buffer = 0
                self.jump_cut = False
                self.double_timer = 16
                audio.play("double_jump")
                level.particles.emit(self.rect.centerx, self.rect.bottom, S.CYAN, count=10,
                                     speed=2.5, life=20)
        if not inp.jump_held and self.vy < -4 and not self.jump_cut:
            self.vy *= 0.55                                # soltar o botão = pulo mais baixo
            self.jump_cut = True

        # --- gravidade e colisão
        self.vy = min(self.vy + S.GRAVITY, S.MAX_FALL_SPEED)
        if self.platform is not None:                      # acompanha a plataforma móvel
            self.x += self.platform.dx
            self.y += self.platform.dy
            self.rect.topleft = (round(self.x), round(self.y))
        previous_bottom = self.rect.bottom
        level.move_entity(self)
        self.platform = None
        if self.vy >= 0:
            for platform in level.platforms:
                top = platform.rect.top
                if (self.rect.right > platform.rect.left and self.rect.left < platform.rect.right
                        and previous_bottom <= top - platform.dy + 4 and self.rect.bottom >= top):
                    self.y = float(top - self.h)
                    self.rect.bottom = top
                    self.vy = 0.0
                    self.on_ground = True
                    self.platform = platform
                    break
        self.on_ice = self.on_ground and self.platform is None and level.is_ice_below(self.rect)

        # --- limites da arena do chefe
        if level.bounds is not None:
            left, right = level.bounds
            if self.rect.left < left:
                self.x, self.vx = float(left), 0.0
            elif self.rect.right > right:
                self.x, self.vx = float(right - self.w), 0.0
            self.rect.x = round(self.x)

        # --- ataque estelar
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        if inp.shoot and self.shoot_cooldown == 0 and self.hurt_timer == 0:
            self.shoot_cooldown = S.SHOOT_COOLDOWN
            self.attack_timer = 12
            level.projectiles.append(Projectile(
                self.rect.centerx + self.facing * 18, self.rect.centery - 1,
                self.facing * S.SHOT_SPEED, 0, S.SHOT_DAMAGE, "star_shot",
                friendly=True, life=S.SHOT_LIFE))
            audio.play("shoot", 0.7)

        # --- temporizadores e animação
        for name in ("attack_timer", "hurt_timer", "double_timer", "invulnerable"):
            value = getattr(self, name)
            if value > 0:
                setattr(self, name, value - 1)
        self._choose_animation()
        if self.animation == "run" and self.on_ground and level.tick % 8 == 0:
            level.particles.emit(self.rect.centerx - self.facing * 8, self.rect.bottom,
                                 (220, 220, 220), count=1, speed=1, life=12, size=3)

    def _update_dead(self, level):
        self.death_timer += 1
        self.vx *= 0.9
        self.vy = min(self.vy + S.GRAVITY, S.MAX_FALL_SPEED)
        if self.y < level.pixel_height + 100:
            level.move_entity(self)
        self.anim_tick += 1
        if self.death_timer > 95:
            self.death_done = True

    def _choose_animation(self):
        if self.hurt_timer > 0:
            name = "hurt"
        elif self.attack_timer > 0:
            name = "attack"
        elif not self.on_ground:
            if self.double_timer > 0:
                name = "double_jump"
            else:
                name = "jump" if self.vy < 0 else "fall"
        elif abs(self.vx) > S.WALK_SPEED + 0.6:
            name = "run"
        elif abs(self.vx) > 0.4:
            name = "walk"
        else:
            name = "idle"
        if name != self.animation:
            self.animation = name
            self.anim_tick = 0
        else:
            self.anim_tick += 1

    # ----------------------------------------------------------------- dano e morte
    def take_damage(self, amount, source_x, level):
        """Recebe dano (se não estiver invencível). Devolve True se o dano valeu."""
        if not self.alive or self.invulnerable > 0 or level.game.god_mode:
            return False
        self.hp -= amount
        self.invulnerable = S.INVULNERABLE_FRAMES
        self.hurt_timer = 18
        self.vx = -4.0 if source_x > self.rect.centerx else 4.0
        self.vy = -5.5
        self.platform = None
        level.particles.emit(self.rect.centerx, self.rect.centery, S.RED, count=8, speed=3, life=20)
        level.camera.shake(8, 3)
        if self.hp <= 0:
            self.die(level)
        else:
            level.game.audio.play("hurt")
        return True

    def die(self, level):
        if not self.alive:
            return
        self.hp = 0
        self.alive = False
        self.death_timer = 0
        self.animation = "death"
        self.anim_tick = 0
        self.vy = min(self.vy, -6.0)
        level.game.audio.play("death")
        level.game.progress["deaths"] += 1

    def heal(self, amount):
        self.hp = min(self.max_hp, self.hp + amount)

    # ----------------------------------------------------------------- desenho
    def draw(self, surface, cam_x, cam_y):
        if self.alive and self.invulnerable > 0 and (self.invulnerable // 4) % 2 == 0:
            return                                          # pisca enquanto está invencível
        key = "player/" + self.animation
        images = assets.frames(key) if self.facing > 0 else assets.flipped(key)
        index = self.anim_tick // ANIMATION_SPEED[self.animation]
        if self.animation in ("death", "attack"):
            index = min(index, len(images) - 1)             # não repete: para no último quadro
        image = images[index % len(images)]
        x = self.rect.centerx - image.get_width() // 2 + 3 * self.facing - cam_x
        y = self.rect.bottom - image.get_height() + 2 - cam_y
        surface.blit(image, (x, y))
