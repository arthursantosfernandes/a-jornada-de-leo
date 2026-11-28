"""Telas do jogo: menu principal, configurações, créditos, história, pausa,
derrota, fase concluída, final e vitória.

Cada tela tem três métodos: handle_event (teclas/mouse), update e draw.
"""
import math
import random

import pygame

from . import assets
from . import save_system
from . import settings as S
from .hud import panel

STORY = [
    "O mundo de Eldoria era protegido pelo Coração Celestial,",
    "uma estrela ancestral que mantinha o equilíbrio do reino.",
    "",
    "Mordrak, um antigo feiticeiro, invadiu o Santuário Celestial",
    "e roubou a estrela. Na fuga, ela se partiu em três fragmentos.",
    "",
    "Sem a sua luz, as florestas perderam as cores, os vulcões",
    "despertaram e os rios congelaram.",
    "",
    "Léo, um jovem aventureiro ligado às estrelas, encontrou um",
    "cristal luminoso e despertou o poder da energia estelar.",
    "",
    "Sua missão: recuperar os fragmentos e derrotar Mordrak.",
]
ENDING = [
    "Os três fragmentos se uniram outra vez.",
    "O Coração Celestial voltou a brilhar sobre Eldoria.",
    "As florestas recuperaram as cores, os vulcões adormeceram",
    "e os rios voltaram a correr.",
    "Léo, o Guardião das Estrelas, cumpriu a sua missão.",
]
_dim_surface = None


def dim(surface, alpha=150):
    """Escurece a tela (usado atrás da pausa e da derrota)."""
    global _dim_surface
    if _dim_surface is None:
        _dim_surface = pygame.Surface((S.WIDTH, S.HEIGHT)).convert()
        _dim_surface.fill((8, 6, 20))
    _dim_surface.set_alpha(alpha)
    surface.blit(_dim_surface, (0, 0))


def centered(surface, image, y):
    surface.blit(image, ((S.WIDTH - image.get_width()) // 2, y))


def draw_night_sky(surface, tick):
    """Fundo estrelado dos menus, com estrelas piscando."""
    surface.blit(assets.image("backgrounds/menu_0"), (0, 0))
    rng = random.Random(11)
    for _ in range(26):
        x, y, phase = rng.randrange(S.WIDTH), rng.randrange(380), rng.randrange(100)
        if (tick + phase) % 100 < 50:
            surface.fill(S.WHITE, (x, y, 3, 3))


def draw_heart_star(surface, center, tick, scale_glow=1.0):
    image = assets.image("interface/heart_star")
    y = center[1] + int(math.sin(tick * 0.04) * 6)
    radius = int((84 + math.sin(tick * 0.08) * 8) * scale_glow)
    assets.draw_glow(surface, (center[0], y), radius, (60, 110, 170))
    assets.draw_glow(surface, (center[0], y), radius // 2, (150, 130, 60))
    surface.blit(image, (center[0] - image.get_width() // 2, y - image.get_height() // 2))


class Screen:
    def __init__(self, game):
        self.game = game
        self.tick = 0

    def handle_event(self, event):
        pass

    def update(self):
        self.tick += 1

    def draw(self, surface):
        pass


class OptionMenu(Screen):
    """Tela com uma lista de opções navegável por teclado e mouse."""
    top = 250
    spacing = 46
    size = 28

    def __init__(self, game, options):
        super().__init__(game)
        self.options = options            # lista de (identificador, texto)
        self.selected = 0
        while not self.enabled(self.options[self.selected][0]):
            self.selected += 1

    def enabled(self, option):
        return True

    def label(self, option, text):
        return text

    def choose(self, option):
        raise NotImplementedError

    def adjust(self, option, direction):
        pass

    def option_rect(self, index):
        return pygame.Rect(S.WIDTH // 2 - 230, self.top + index * self.spacing - 6, 460, self.spacing - 4)

    def _move(self, step):
        for _ in range(len(self.options)):
            self.selected = (self.selected + step) % len(self.options)
            if self.enabled(self.options[self.selected][0]):
                break
        self.game.audio.play("menu_move", 0.6)

    def _confirm(self):
        option = self.options[self.selected][0]
        if self.enabled(option):
            self.game.audio.play("menu_select", 0.7)
            self.choose(option)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self._move(-1)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self._move(1)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.adjust(self.options[self.selected][0], -1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.adjust(self.options[self.selected][0], 1)
            elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                self._confirm()
            elif event.key == pygame.K_ESCAPE:
                self.on_escape()
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            position = self.game.mouse_position(event.pos)
            for index, (option, _text) in enumerate(self.options):
                if self.option_rect(index).collidepoint(position) and self.enabled(option):
                    if index != self.selected:
                        self.selected = index
                        self.game.audio.play("menu_move", 0.4)
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        self._confirm()

    def on_escape(self):
        pass

    def draw_options(self, surface):
        for index, (option, text) in enumerate(self.options):
            rect = self.option_rect(index)
            chosen = index == self.selected
            if not self.enabled(option):
                color = (90, 90, 110)
            else:
                color = S.GOLD if chosen else S.WHITE
            image = assets.text(self.label(option, text), self.size, color, max_width=rect.width - 24)
            if chosen:
                surface.fill((40, 36, 86), rect)
                pygame.draw.rect(surface, S.CYAN, rect, 2)
                if image.get_width() < rect.width - 110:      # estrela ao lado da opção escolhida
                    bounce = int(math.sin(self.tick * 0.15) * 3)
                    star = assets.image("fx/star_shot", self.tick // 6)
                    surface.blit(star, (rect.x + 12 + bounce, rect.centery - star.get_height() // 2))
            surface.blit(image, (rect.centerx - image.get_width() // 2,
                                 rect.centery - image.get_height() // 2))


# =========================================================================== menu principal
class MainMenu(OptionMenu):
    top = 222
    spacing = 42

    def __init__(self, game):
        self.has_save = save_system.has_save()
        options = [("new", "NOVO JOGO"), ("continue", "CONTINUAR"), ("help", "COMO JOGAR"),
                   ("settings", "CONFIGURAÇÕES"), ("credits", "CRÉDITOS"), ("quit", "SAIR")]
        if S.WEB:
            options.pop()                 # no navegador não existe "sair": basta fechar a aba
        super().__init__(game, options)
        if self.has_save:
            self.selected = 1
        game.audio.play_music("menu")

    def enabled(self, option):
        return option != "continue" or self.has_save

    def choose(self, option):
        game = self.game
        if option == "new":
            game.new_game()
        elif option == "continue":
            game.continue_game()
        elif option == "help":
            game.screen = HowToPlayScreen(game, self)
        elif option == "settings":
            game.screen = SettingsScreen(game, self)
        elif option == "credits":
            game.screen = CreditsScreen(game, self)
        else:
            game.running = False

    def draw(self, surface):
        draw_night_sky(surface, self.tick)
        draw_heart_star(surface, (790, 300), self.tick)
        leo = assets.image("player/idle", self.tick // 14)
        surface.blit(leo, (150, 396))
        centered(surface, assets.text("A JORNADA DE LÉO", 72, S.GOLD, max_width=S.WIDTH - 60), 54)
        centered(surface, assets.text("O GUARDIÃO DAS ESTRELAS", 32, S.CYAN, max_width=S.WIDTH - 60), 138)
        self.draw_options(surface)
        hint = "Setas: escolher   Enter: confirmar   M: silenciar"
        if not S.WEB:
            hint += "   F11: tela cheia"
        centered(surface, assets.text(hint, 16, S.GRAY, max_width=S.WIDTH - 60), S.HEIGHT - 30)


class SettingsScreen(OptionMenu):
    top = 210
    spacing = 54

    def __init__(self, game, back):
        options = [("music", "Música"), ("sfx", "Efeitos"),
                   ("fullscreen", "Tela cheia"), ("back", "VOLTAR")]
        if S.WEB:
            options.pop(2)                # tela cheia é controlada pela página
        super().__init__(game, options)
        self.back = back

    def label(self, option, text):
        audio = self.game.audio
        if option in ("music", "sfx"):
            value = audio.music_volume if option == "music" else audio.sfx_volume
            steps = int(round(value * 10))
            return f"{text}:  < {'#' * steps}{'-' * (10 - steps)} >  {steps * 10}%"
        if option == "fullscreen":
            return f"{text}:  {'Sim' if self.game.config['fullscreen'] else 'Não'}"
        return text

    def adjust(self, option, direction):
        audio = self.game.audio
        if option == "music":
            audio.set_music_volume(round(audio.music_volume + direction * 0.1, 1))
        elif option == "sfx":
            audio.set_sfx_volume(round(audio.sfx_volume + direction * 0.1, 1))
            audio.play("coin")
        elif option == "fullscreen":
            self.game.toggle_fullscreen()
        else:
            return
        self.game.save_config()

    def choose(self, option):
        if option == "back":
            self.game.screen = self.back
        elif option == "fullscreen":
            self.adjust(option, 1)
        else:                             # Enter sobe 10% (e volta a 0 depois de 100%)
            audio = self.game.audio
            value = audio.music_volume if option == "music" else audio.sfx_volume
            if value >= 0.95:
                (audio.set_music_volume if option == "music" else audio.set_sfx_volume)(0.0)
                self.game.save_config()
            else:
                self.adjust(option, 1)

    def on_escape(self):
        self.game.screen = self.back

    def draw(self, surface):
        draw_night_sky(surface, self.tick)
        centered(surface, assets.text("CONFIGURAÇÕES", 48, S.GOLD, max_width=S.WIDTH - 60), 90)
        self.draw_options(surface)
        hint = "Setas esquerda/direita ajustam o volume. Volume em 0% = silenciado."
        centered(surface, assets.text(hint, 16, S.GRAY, max_width=S.WIDTH - 60), S.HEIGHT - 60)


class CreditsScreen(Screen):
    def __init__(self, game, back):
        super().__init__(game)
        self.back = back

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN or (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1):
            self.game.audio.play("menu_select", 0.7)
            self.game.screen = self.back

    def draw(self, surface):
        draw_night_sky(surface, self.tick)
        centered(surface, assets.text("CRÉDITOS", 48, S.GOLD, max_width=S.WIDTH - 60), 50)
        y = 130
        for role, name in S.CREDITS:
            centered(surface, assets.text(role, 16, S.CYAN, max_width=S.WIDTH - 60), y)
            centered(surface, assets.text(name, 24, max_width=S.WIDTH - 60), y + 20)
            y += 52
        centered(surface, assets.text("Pressione qualquer tecla para voltar", 16, S.GRAY, max_width=S.WIDTH - 60), S.HEIGHT - 30)


class HowToPlayScreen(Screen):
    """Explica controles e regras. Aparece antes da fase 1 e pela opção COMO JOGAR."""

    def __init__(self, game, back, start_game=False):
        super().__init__(game)
        self.back = back                  # tela para onde voltar (menu ou pausa)
        self.start_game = start_game      # True = ao confirmar, começa a fase 1

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE,
                                                          pygame.K_ESCAPE, pygame.K_KP_ENTER):
            self.game.audio.play("menu_select", 0.7)
            if self.start_game:
                self.game.begin_level(0)
            else:
                self.game.screen = self.back

    def draw(self, surface):
        draw_night_sky(surface, self.tick)
        dim(surface, 120)
        centered(surface, assets.text("COMO JOGAR", 48, S.GOLD, max_width=S.WIDTH - 60), 30)
        controls = [("Andar", "A / D  ou  setas"), ("Correr", "Shift (segurando)"),
                    ("Pular e salto duplo", "Espaço (de novo no ar)"), ("Rajada estelar", "X"),
                    ("Pausar", "ESC  ou  P"), ("Silenciar o som", "M")]
        if not S.WEB:
            controls.append(("Tela cheia", "F11"))
        y = 104
        for action, key in controls:
            label = assets.text(action, 20, S.CYAN)
            surface.blit(label, (S.WIDTH // 2 - 24 - label.get_width(), y))
            surface.blit(assets.text(key, 20), (S.WIDTH // 2 + 24, y))
            y += 32
        rules = ["Vença o chefe de cada fase e recupere os 3 fragmentos estelares.",
                 "Moedas dão pontos. Poções recuperam vida. Cristais azuis salvam o progresso.",
                 "Espinhos tiram vida; buracos, lava e água gelada derrotam na hora.",
                 "Mordrak só leva dano quando o escudo dele cai."]
        y += 14
        for line in rules:
            centered(surface, assets.text(line, 16, max_width=S.WIDTH - 60), y)
            y += 26
        if (self.tick // 30) % 2 == 0:
            hint = "Enter: começar a aventura" if self.start_game else "Enter: voltar"
            centered(surface, assets.text(hint, 16, S.GOLD, max_width=S.WIDTH - 60), S.HEIGHT - 34)


class StoryScreen(Screen):
    """Introdução com a história, antes da primeira fase."""

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE,
                                                          pygame.K_ESCAPE, pygame.K_KP_ENTER):
            if self.tick < len(STORY) * 45:
                self.tick = len(STORY) * 45         # 1º toque: mostra todo o texto
            else:                                   # 2º toque: explica os controles
                self.game.screen = HowToPlayScreen(self.game, None, start_game=True)

    def draw(self, surface):
        draw_night_sky(surface, self.tick)
        dim(surface, 110)
        draw_heart_star(surface, (S.WIDTH // 2, 66), self.tick, 0.6)
        visible = min(len(STORY), self.tick // 45 + 1)
        for index in range(visible):
            if STORY[index]:
                centered(surface, assets.text(STORY[index], 20, max_width=S.WIDTH - 60), 126 + index * 27)
        if (self.tick // 30) % 2 == 0:
            centered(surface, assets.text("Enter: continuar", 16, S.GOLD, max_width=S.WIDTH - 60), S.HEIGHT - 34)


# =========================================================================== durante o jogo
class PlayScreen(Screen):
    """A partida em si: lê o teclado, atualiza a fase e desenha o HUD."""

    def __init__(self, game):
        super().__init__(game)
        self.jump_pressed = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_w, pygame.K_UP):
                self.jump_pressed = True
            elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.game.audio.play("menu_select", 0.6)
                self.game.screen = PauseScreen(self.game, self)
        elif event.type == pygame.WINDOWFOCUSLOST:
            self.game.screen = PauseScreen(self.game, self)

    def update(self):
        self.tick += 1
        game = self.game
        level = game.level
        inp = game.read_input(self.jump_pressed)
        self.jump_pressed = False
        level.update(inp)
        game.hud.update()
        game.progress["frames"] += 1
        if level.player.death_done:
            game.screen = GameOverScreen(game, self)
        elif level.completed:
            game.level_completed()

    def draw(self, surface):
        self.game.level.draw(surface)
        self.game.hud.draw(surface, self.game.level)


class PauseScreen(OptionMenu):
    top = 230

    def __init__(self, game, play):
        super().__init__(game, [("resume", "CONTINUAR"), ("settings", "CONFIGURAÇÕES"),
                                ("menu", "MENU PRINCIPAL")])
        self.play = play

    def choose(self, option):
        if option == "resume":
            self.game.screen = self.play
        elif option == "settings":
            self.game.screen = SettingsScreen(self.game, self)
        else:
            self.game.go_to_menu()

    def on_escape(self):
        self.game.screen = self.play

    def draw(self, surface):
        self.play.draw(surface)
        dim(surface)
        panel(surface, (S.WIDTH // 2 - 270, 120, 540, 290))
        centered(surface, assets.text("JOGO PAUSADO", 48, S.GOLD, max_width=S.WIDTH - 60), 146)
        self.draw_options(surface)
        centered(surface, assets.text("O progresso é salvo nos pontos de controle", 16, S.GRAY, max_width=S.WIDTH - 60), 420)


class GameOverScreen(OptionMenu):
    top = 290

    def __init__(self, game, play):
        super().__init__(game, [("retry", "TENTAR NOVAMENTE"), ("menu", "MENU PRINCIPAL")])
        self.play = play
        game.audio.stop_music()

    def choose(self, option):
        if option == "retry":
            self.game.level.respawn()
            self.game.screen = self.play
        else:
            self.game.go_to_menu()

    def draw(self, surface):
        self.play.draw(surface)
        dim(surface, 180)
        panel(surface, (S.WIDTH // 2 - 290, 130, 580, 270), S.RED)
        centered(surface, assets.text("VOCÊ FOI DERROTADO", 48, S.RED, max_width=S.WIDTH - 60), 156)
        centered(surface, assets.text("Eldoria ainda precisa de você. Não desista!", 20, max_width=S.WIDTH - 60), 226)
        self.draw_options(surface)


class LevelCompleteScreen(OptionMenu):
    top = 400

    def __init__(self, game, finished_index):
        super().__init__(game, [("next", "PRÓXIMA FASE"), ("menu", "MENU PRINCIPAL")])
        self.finished = finished_index
        game.audio.stop_music()
        game.audio.play("victory")

    def choose(self, option):
        if option == "next":
            self.game.begin_level(self.finished + 1)
        else:
            self.game.go_to_menu()

    def draw(self, surface):
        progress = self.game.progress
        draw_night_sky(surface, self.tick)
        centered(surface, assets.text("FASE CONCLUÍDA!", 56, S.GOLD, max_width=S.WIDTH - 60), 50)
        centered(surface, assets.text(S.LEVELS[self.finished]["name"], 28, S.CYAN, max_width=S.WIDTH - 60), 120)
        for index in range(3):
            key = "interface/fragment_on" if index < progress["fragments"] else "interface/fragment_off"
            icon = assets.image(key)
            x = S.WIDTH // 2 - 80 + index * 60
            if index < progress["fragments"]:
                assets.draw_glow(surface, (x + icon.get_width() // 2, 200), 34, (50, 120, 170))
            surface.blit(icon, (x, 200 - icon.get_height() // 2))
        centered(surface, assets.text(f"Fragmentos estelares: {progress['fragments']} de 3", 24, max_width=S.WIDTH - 60), 240)
        centered(surface, assets.text(f"Moedas: {progress['coins']}     Pontos: {progress['score']}", 24, max_width=S.WIDTH - 60), 276)
        if progress["fragments"] >= 3:
            message = "Com os três fragmentos, os portões do Castelo das Sombras se abrem!"
        else:
            message = "Próximo destino: " + S.LEVELS[self.finished + 1]["name"]
        centered(surface, assets.text(message, 20, S.GOLD, max_width=S.WIDTH - 60), 330)
        self.draw_options(surface)


class EndingScreen(Screen):
    """Sequência final: os fragmentos se unem e o Coração Celestial renasce."""
    MERGE = 200                           # quadro em que os fragmentos se fundem

    def __init__(self, game):
        super().__init__(game)
        game.audio.play_music("ending")
        self.flash = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE,
                                                          pygame.K_KP_ENTER, pygame.K_ESCAPE):
            if self.tick > self.MERGE + 60:
                self.game.screen = VictoryScreen(self.game)
            else:
                self.tick = self.MERGE - 1

    def update(self):
        self.tick += 1
        if self.tick == self.MERGE:
            self.flash = 40
            self.game.audio.play("fragment")
        if self.flash > 0:
            self.flash -= 1

    def draw(self, surface):
        center = (S.WIDTH // 2, 190)
        if self.tick < self.MERGE:
            surface.blit(assets.image("backgrounds/castle_0"), (0, 0))
            dim(surface, 120)
            radius = 170 * (1 - self.tick / self.MERGE) + 6
            icon = assets.image("items/fragment", self.tick // 8)
            for index in range(3):
                angle = self.tick * 0.06 + index * math.tau / 3
                x = center[0] + math.cos(angle) * radius
                y = center[1] + math.sin(angle) * radius * 0.7
                assets.draw_glow(surface, (int(x), int(y)), 36, (50, 120, 170))
                surface.blit(icon, (int(x) - icon.get_width() // 2, int(y) - icon.get_height() // 2))
            centered(surface, assets.text("Os fragmentos respondem ao chamado de Léo...", 24, max_width=S.WIDTH - 60), 420)
        else:
            draw_night_sky(surface, self.tick)
            elapsed = self.tick - self.MERGE
            for ray in range(12):                # raios de luz girando
                angle = ray * math.tau / 12 + self.tick * 0.01
                length = 120 + 30 * math.sin(self.tick * 0.05 + ray)
                end = (center[0] + math.cos(angle) * length, center[1] + math.sin(angle) * length)
                pygame.draw.line(surface, (255, 240, 170), center, end, 3)
            draw_heart_star(surface, center, self.tick, 1.4)
            visible = min(len(ENDING), elapsed // 80 + 1)
            for index in range(visible):
                centered(surface, assets.text(ENDING[index], 20, max_width=S.WIDTH - 60), 330 + index * 28)
            if elapsed > 60 and (self.tick // 30) % 2 == 0:
                centered(surface, assets.text("Enter: continuar", 16, S.GOLD, max_width=S.WIDTH - 60), S.HEIGHT - 30)
        if self.flash > 0:
            white = pygame.Surface((S.WIDTH, S.HEIGHT)).convert()
            white.fill(S.WHITE)
            white.set_alpha(int(255 * self.flash / 40))
            surface.blit(white, (0, 0))


class VictoryScreen(OptionMenu):
    top = 440

    def __init__(self, game):
        super().__init__(game, [("menu", "MENU PRINCIPAL")])
        self.stats = dict(game.progress)
        game.audio.play("victory")
        save_system.clear_progress()      # a aventura terminou: o próximo jogo começa do zero

    def choose(self, option):
        self.game.go_to_menu()

    def draw(self, surface):
        stats = self.stats
        draw_night_sky(surface, self.tick)
        draw_heart_star(surface, (S.WIDTH // 2, 110), self.tick, 0.8)
        centered(surface, assets.text("VITÓRIA!", 72, S.GOLD, max_width=S.WIDTH - 60), 170)
        centered(surface, assets.text("Eldoria está em paz outra vez.", 24, S.CYAN, max_width=S.WIDTH - 60), 250)
        seconds = stats["frames"] // S.FPS
        lines = [f"Moedas coletadas: {stats['coins']}", f"Pontuação final: {stats['score']}",
                 f"Derrotas: {stats['deaths']}", f"Tempo de jogo: {seconds // 60} min {seconds % 60:02d} s"]
        for index, line in enumerate(lines):
            centered(surface, assets.text(line, 24, max_width=S.WIDTH - 60), 296 + index * 30)
        self.draw_options(surface)
        centered(surface, assets.text("Obrigado por jogar!", 20, S.GOLD, max_width=S.WIDTH - 60), S.HEIGHT - 34)
