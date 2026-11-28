"""Música e efeitos sonoros.

O jogo NUNCA quebra por causa de áudio: se não houver placa de som, ou se um
arquivo estiver faltando, o som simplesmente não toca.

Arquivos esperados:
  assets/sons/musicas/<nome>.ogg   (menu, forest, volcano, ice, castle, boss, ending)
  assets/sons/efeitos/<nome>.ogg   (jump, shoot, coin, ...)

Efeitos tocam com pygame.mixer.Sound e as trilhas com pygame.mixer.music.
"""
import pygame

from . import settings as S

EXTENSIONS = (".ogg", ".wav", ".mp3")


class AudioManager:
    def __init__(self, music_volume=0.6, sfx_volume=0.8):
        self.music_volume = music_volume
        self.sfx_volume = sfx_volume
        self.muted = False
        self.current_music = None
        self._sounds = {}
        self.enabled = True
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(12)
        except pygame.error:
            self.enabled = False

    @staticmethod
    def _find(folder, name):
        for extension in EXTENSIONS:
            path = folder / (name + extension)
            if path.is_file():
                return path
        return None

    def _sound(self, name):
        if name not in self._sounds:
            sound = None
            path = self._find(S.EFFECTS_DIR, name)
            if path is not None:
                try:
                    sound = pygame.mixer.Sound(str(path))
                except pygame.error:
                    sound = None
            self._sounds[name] = sound
        return self._sounds[name]

    def play(self, name, volume=1.0):
        """Toca um efeito sonoro (carregado uma única vez e mantido em cache)."""
        if not self.enabled or self.muted or self.sfx_volume <= 0:
            return
        sound = self._sound(name)
        if sound is not None:
            sound.set_volume(self.sfx_volume * volume)
            sound.play()

    def play_music(self, name, loop=True):
        if name == self.current_music:
            return
        self.current_music = name
        if not self.enabled:
            return
        try:
            pygame.mixer.music.stop()
            path = self._find(S.MUSIC_DIR, name) if name else None
            if path is not None:
                pygame.mixer.music.load(str(path))
                pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)
                pygame.mixer.music.play(-1 if loop else 0)
        except pygame.error:
            pass

    def stop_music(self):
        self.play_music(None)

    def set_music_volume(self, value):
        self.music_volume = max(0.0, min(value, 1.0))
        self._apply()

    def set_sfx_volume(self, value):
        self.sfx_volume = max(0.0, min(value, 1.0))

    def toggle_mute(self):
        self.muted = not self.muted
        self._apply()
        return self.muted

    def _apply(self):
        if self.enabled:
            try:
                pygame.mixer.music.set_volume(0 if self.muted else self.music_volume)
            except pygame.error:
                pass
