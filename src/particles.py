"""Sistema simples e leve de partículas (quadradinhos em estilo pixel)."""
import math
import random

MAX_PARTICLES = 450


class Particles:
    def __init__(self):
        # cada partícula: [x, y, vx, vy, vida, vida_total, cor, tamanho, gravidade]
        self.items = []

    def emit(self, x, y, color, count=8, speed=2.5, life=28, gravity=0.1, size=4,
             angle=None, spread=math.tau):
        room = MAX_PARTICLES - len(self.items)
        for _ in range(min(count, room)):
            direction = random.uniform(0, math.tau) if angle is None else \
                angle + random.uniform(-spread / 2, spread / 2)
            velocity = random.uniform(speed * 0.3, speed)
            total = random.randint(int(life * 0.6), life)
            self.items.append([x, y, math.cos(direction) * velocity,
                               math.sin(direction) * velocity, total, total,
                               color, size, gravity])

    def update(self):
        alive = []
        for particle in self.items:
            particle[4] -= 1
            if particle[4] > 0:
                particle[3] += particle[8]
                particle[0] += particle[2]
                particle[1] += particle[3]
                alive.append(particle)
        self.items = alive

    def draw(self, surface, cam_x, cam_y):
        fill = surface.fill
        for x, y, _vx, _vy, life, total, color, size, _g in self.items:
            current = max(1, int(size * life / total + 0.5))
            fill(color, (int(x) - cam_x, int(y) - cam_y, current, current))
