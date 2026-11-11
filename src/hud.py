"""Interface durante o jogo: vida, moedas, fragmentos, barra do chefe e avisos."""
import pygame

from . import assets
from . import settings as S


def panel(surface, rect, border=S.CYAN):
    """Caixa escura com borda, usada no HUD e nos menus."""
    rect = pygame.Rect(rect)
    surface.fill(S.DARK, rect)
    pygame.draw.rect(surface, border, rect, 2)
    surface.fill((40, 36, 70), rect.inflate(-8, -8))


def bar(surface, x, y, width, height, fraction, color, back=(40, 30, 50)):
    surface.fill(S.DARK, (x - 3, y - 3, width + 6, height + 6))
    surface.fill(S.WHITE, (x - 2, y - 2, width + 4, height + 4))
    surface.fill(back, (x, y, width, height))
    filled = int(width * max(0.0, min(fraction, 1.0)))
    if filled > 0:
        surface.fill(color, (x, y, filled, height))
        lighter = tuple(min(255, channel + 70) for channel in color)
        surface.fill(lighter, (x, y, filled, max(2, height // 4)))


class HUD:
    def __init__(self, game):
        self.game = game
        self.message = ""
        self.message_timer = 0
        self._band = None

    def show_message(self, message, frames=170):
        self.message = message
        self.message_timer = frames

    def update(self):
        if self.message_timer > 0:
            self.message_timer -= 1

    def draw(self, surface, level):
        progress = self.game.progress
        player = level.player

        # vida
        surface.blit(assets.image("interface/heart"), (12, 10))
        fraction = player.hp / player.max_hp
        color = S.GREEN if fraction > 0.5 else (S.GOLD if fraction > 0.25 else S.RED)
        bar(surface, 46, 14, 200, 16, fraction, color)
        surface.blit(assets.text(str(max(0, player.hp)), 16), (254, 12))

        # moedas e fragmentos
        surface.blit(assets.image("items/coin"), (14, 42))
        surface.blit(assets.text(f"x {progress['coins']}", 20, S.GOLD), (46, 44))
        for index in range(3):
            key = "interface/fragment_on" if index < progress["fragments"] else "interface/fragment_off"
            icon = assets.image(key)
            surface.blit(icon, (140 + index * 34, 36))

        # pontuação e nome da fase
        score = assets.text(f"Pontos: {progress['score']}", 20)
        surface.blit(score, (S.WIDTH - score.get_width() - 14, 10))
        name = assets.text(f"Fase {level.index + 1} - {level.info['name']}", 16, S.CYAN)
        surface.blit(name, (S.WIDTH - name.get_width() - 14, 36))

        # barra do chefe
        boss = level.boss
        if boss is not None and boss.active:
            width = 520
            x = (S.WIDTH - width) // 2
            color = (150, 140, 170) if boss.invulnerable else (220, 60, 110)
            bar(surface, x, S.HEIGHT - 34, width, 14, boss.hp / boss.MAX_HP, color)
            label = boss.NAME + ("  (escudo ativo)" if boss.invulnerable else "")
            title = assets.text(label, 20, S.PURPLE)
            surface.blit(title, ((S.WIDTH - title.get_width()) // 2, S.HEIGHT - 64))

        # apresentação da fase
        if level.tick < 170:
            big = assets.text(level.info["name"].upper(), 48, S.GOLD)
            small = assets.text(f"FASE {level.index + 1}", 24, S.CYAN)
            surface.blit(small, ((S.WIDTH - small.get_width()) // 2, 150))
            surface.blit(big, ((S.WIDTH - big.get_width()) // 2, 182))
        elif self.message_timer > 0:
            if self._band is None:
                self._band = pygame.Surface((S.WIDTH, 44)).convert()
                self._band.fill(S.DARK)
                self._band.set_alpha(170)
            surface.blit(self._band, (0, 96))
            text = assets.text(self.message, 24, S.GOLD, max_width=S.WIDTH - 60)
            surface.blit(text, ((S.WIDTH - text.get_width()) // 2, 104))
