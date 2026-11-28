"""Classe principal: janela, laço do jogo e troca de telas/fases."""
import asyncio

import pygame

from . import assets
from . import save_system
from . import settings as S
from .audio import AudioManager
from .hud import HUD
from .level import Level
from .menu import EndingScreen, LevelCompleteScreen, MainMenu, PlayScreen, StoryScreen
from .player import InputState


class Game:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 2, 512)
        pygame.init()
        pygame.display.set_caption(S.TITLE)
        self.config = save_system.load_config()
        self.window = None
        self.view = pygame.Rect(0, 0, *S.WINDOW_SIZE)       # área da janela onde o jogo aparece
        self._create_window()
        self.canvas = pygame.Surface((S.WIDTH, S.HEIGHT)).convert()   # resolução interna
        self.clock = pygame.time.Clock()
        self.audio = AudioManager(self.config["music_volume"], self.config["sfx_volume"])
        self.hud = HUD(self)
        self.progress = save_system.new_progress()
        self.level = None
        self.running = True
        self.show_fps = False
        self.god_mode = False             # usado apenas pelos testes automáticos
        self.input_override = None        # idem: função que substitui o teclado
        self.screen = MainMenu(self)

    # ----------------------------------------------------------------- janela
    def _create_window(self):
        if S.WEB:       # no navegador a página cuida do tamanho: sem ampliação por software
            self.window = pygame.display.set_mode((S.WIDTH, S.HEIGHT))
        elif self.config["fullscreen"]:
            self.window = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.window = pygame.display.set_mode(S.WINDOW_SIZE, pygame.RESIZABLE)
        self._update_view()

    def _update_view(self):
        """Calcula a maior área 16:9 que cabe na janela (com faixas pretas se preciso)."""
        self.window = pygame.display.get_surface()
        width, height = self.window.get_size()
        scale = min(width / S.WIDTH, height / S.HEIGHT)
        size = (max(1, int(S.WIDTH * scale)), max(1, int(S.HEIGHT * scale)))
        self.view = pygame.Rect((width - size[0]) // 2, (height - size[1]) // 2, *size)
        self.window.fill(S.BLACK)

    def toggle_fullscreen(self):
        if S.WEB:
            return      # no navegador use o botão de tela cheia da própria página
        self.config["fullscreen"] = not self.config["fullscreen"]
        self._create_window()
        self.save_config()

    def mouse_position(self, position):
        """Converte a posição do mouse na janela para a resolução interna."""
        x = (position[0] - self.view.x) * S.WIDTH / self.view.width
        y = (position[1] - self.view.y) * S.HEIGHT / self.view.height
        return int(x), int(y)

    def save_config(self):
        self.config["music_volume"] = self.audio.music_volume
        self.config["sfx_volume"] = self.audio.sfx_volume
        save_system.save_config(self.config)

    # ----------------------------------------------------------------- fluxo do jogo
    def new_game(self):
        self.progress = save_system.new_progress()
        save_system.clear_progress()
        self.screen = StoryScreen(self)

    def continue_game(self):
        self.progress = save_system.load_progress()
        self.begin_level(self.progress["level"], self.progress["checkpoint"], self.progress["collected"])

    def begin_level(self, index, checkpoint=None, collected=()):
        self.progress["level"] = index
        self.progress["checkpoint"] = checkpoint
        self.progress["collected"] = list(collected)
        self.level = Level(self, index, checkpoint, collected)
        self.hud.message_timer = 0
        self.audio.play_music(self.level.info["music"])
        self.screen = PlayScreen(self)
        save_system.save_progress(self.progress)

    def on_checkpoint(self, level):
        """Ponto de controle ativado: grava o progresso em disco."""
        self.progress["checkpoint"] = level.checkpoint_index
        self.progress["collected"] = sorted(level.collected)
        save_system.save_progress(self.progress)

    def on_fragment_collected(self, level):
        self.progress["fragments"] = max(self.progress["fragments"], level.index + 1)
        self.progress["score"] += 1000
        self.hud.show_message(f"Fragmento estelar recuperado! ({self.progress['fragments']} de 3)", 150)

    def level_completed(self):
        finished = self.level.index
        if finished + 1 < len(S.LEVELS):
            self.progress["level"] = finished + 1
            self.progress["checkpoint"] = None
            self.progress["collected"] = []
            save_system.save_progress(self.progress)
            self.level = None
            self.screen = LevelCompleteScreen(self, finished)
        else:
            self.level = None
            self.screen = EndingScreen(self)

    def go_to_menu(self):
        self.level = None
        self.screen = MainMenu(self)

    # ----------------------------------------------------------------- entrada
    def read_input(self, jump_pressed):
        if self.input_override is not None:
            return self.input_override(self.level)
        keys = pygame.key.get_pressed()
        return InputState(
            left=keys[pygame.K_a] or keys[pygame.K_LEFT],
            right=keys[pygame.K_d] or keys[pygame.K_RIGHT],
            run=keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT],
            jump_pressed=jump_pressed,
            jump_held=keys[pygame.K_SPACE] or keys[pygame.K_w] or keys[pygame.K_UP],
            shoot=keys[pygame.K_x] or keys[pygame.K_j],
        )

    # ----------------------------------------------------------------- laço principal
    def frame(self):
        """Processa um quadro: eventos, lógica e desenho."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.VIDEORESIZE:
                self._update_view()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11:
                self.toggle_fullscreen()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                self.show_fps = not self.show_fps
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                self.audio.toggle_mute()
            else:
                self.screen.handle_event(event)
        self.screen.update()
        self.screen.draw(self.canvas)
        if self.show_fps:
            self.canvas.blit(assets.text(f"FPS: {self.clock.get_fps():.0f}", 16, S.GREEN), (S.WIDTH - 90, S.HEIGHT - 24))
        if self.audio.muted:
            self.canvas.blit(assets.text("SOM DESLIGADO (M)", 16, S.GRAY), (12, S.HEIGHT - 24))
        if self.view.size == (S.WIDTH, S.HEIGHT):
            self.window.blit(self.canvas, self.view)
        else:
            try:        # amplia direto para dentro da janela (mais rápido)
                pygame.transform.scale(self.canvas, self.view.size, self.window.subsurface(self.view))
            except (ValueError, pygame.error):
                self.window.blit(pygame.transform.scale(self.canvas, self.view.size), self.view)
        pygame.display.flip()

    async def run(self):
        """Laço principal. É assíncrono para também funcionar no navegador (pygbag):
        o 'await asyncio.sleep(0)' devolve o controle à página a cada quadro."""
        while self.running:
            self.frame()
            self.clock.tick(S.FPS)
            await asyncio.sleep(0)
        save_system.save_config(self.config)
        pygame.quit()
