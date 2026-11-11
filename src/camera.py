"""Câmera horizontal que acompanha o jogador suavemente."""
import random

from . import settings as S


class Camera:
    def __init__(self, level_width, level_height):
        self.level_width = level_width
        self.x = 0.0
        self.y = float(max(0, level_height - S.HEIGHT))
        self.min_x = 0
        self.max_x = level_width
        self.look = 0.0            # deslocamento para mostrar o caminho à frente
        self.shake_frames = 0
        self.shake_power = 0
        self.offset_x = 0
        self.offset_y = 0

    def lock(self, min_x, max_x):
        """Prende a câmera em um trecho (arena do chefe)."""
        self.min_x, self.max_x = min_x, max_x

    def unlock(self):
        self.min_x, self.max_x = 0, self.level_width

    def shake(self, frames=12, power=4):
        self.shake_frames = max(self.shake_frames, frames)
        self.shake_power = max(self.shake_power, power)

    def snap_to(self, rect):
        self.x = rect.centerx - S.WIDTH / 2
        self._clamp()

    def _clamp(self):
        self.x = max(self.min_x, min(self.x, self.max_x - S.WIDTH))

    def update(self, target_rect, facing):
        self.look += (facing * 90 - self.look) * 0.04
        target = target_rect.centerx - S.WIDTH / 2 + self.look
        self.x += (target - self.x) * 0.12
        self._clamp()
        if self.shake_frames > 0:
            self.shake_frames -= 1
            self.offset_x = random.randint(-self.shake_power, self.shake_power)
            self.offset_y = random.randint(-self.shake_power, self.shake_power)
            if self.shake_frames == 0:
                self.shake_power = 0
        else:
            self.offset_x = self.offset_y = 0

    @property
    def view_x(self):
        return int(self.x) + self.offset_x

    @property
    def view_y(self):
        return int(self.y) + self.offset_y
