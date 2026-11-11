"""Pixel art gerada por código.

Cada sprite do jogo tem uma função aqui que o desenha em baixa resolução e
depois amplia 2x (visual de pixel art). Estes desenhos são os gráficos
"provisórios" do projeto: para trocar qualquer um por arte própria, basta
colocar um PNG em assets/images/<chave>.png (veja assets.py e o README).

Uso:  art.generate("player/idle")  ->  lista de Surfaces (quadros da animação)
      art.frame_count("player/idle") -> quantidade de quadros
"""
import math
import random
import zlib

import pygame

PX = 2                       # fator de ampliação dos sprites
OUTLINE = (24, 18, 36)
E = pygame.draw.ellipse
P = pygame.draw.polygon
L = pygame.draw.line
C = pygame.draw.circle


# =========================================================================== utilidades
def _canvas(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


def _outlined(surface, color=OUTLINE):
    """Adiciona contorno escuro de 1 pixel em volta do desenho."""
    width, height = surface.get_size()
    mask = pygame.mask.from_surface(surface, 40)
    silhouette = mask.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))
    result = _canvas(width + 2, height + 2)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        result.blit(silhouette, (dx, dy))
    result.blit(surface, (1, 1))
    return result


def _fin(surface, outline=True, scale=PX):
    if outline:
        surface = _outlined(surface)
    size = (surface.get_width() * scale, surface.get_height() * scale)
    return pygame.transform.scale(surface, size)


def _silhouette(surface, color):
    mask = pygame.mask.from_surface(surface, 40)
    return mask.to_surface(setcolor=color, unsetcolor=(0, 0, 0, 0))


def _speckle(surface, rng, colors, amount, rect=None):
    x0, y0, width, height = rect or surface.get_rect()
    for _ in range(amount):
        surface.set_at((x0 + rng.randrange(width), y0 + rng.randrange(height)),
                       rng.choice(colors))


def _fixed_seed(*parts):
    """Semente fixa (o hash() do Python muda a cada execução)."""
    return zlib.crc32(repr(parts).encode())


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# =========================================================================== LÉO
SKIN, SKIN_D = (242, 202, 160), (206, 160, 124)
HAIR, HAIR_D = (124, 68, 34), (88, 46, 24)
TUNIC, TUNIC_L, TUNIC_D = (44, 98, 212), (96, 168, 255), (28, 62, 150)
PANTS, PANTS_D = (40, 46, 92), (28, 32, 66)
BOOT, BOOT_D = (134, 86, 46), (98, 62, 34)
BELT = (156, 108, 54)
SCARF, SCARF_D = (70, 196, 255), (40, 140, 220)
GLOW = (150, 236, 255)
STAR = (255, 238, 140)


def _leo(bob=0, la=(0, 0), lb=(0, 0), arm="down", scarf=0, rise=0.0, lean=0, blink=False):
    """Desenha Léo (olhando para a direita) em uma pose. Tela lógica de 32x32."""
    s = _canvas(32, 32)
    f = s.fill
    cx = 14 + lean
    b = bob
    # cachecol luminoso (atrás do corpo)
    for i in range(8):
        y = 16 + b + int(round(math.sin((i + scarf) * 0.9) * 1.3 - i * rise))
        f(SCARF if i < 6 else SCARF_D, (cx - 5 - i, y, 1, 2))
    # braço de trás
    if arm == "a":
        f(TUNIC_D, (cx - 5, 17 + b, 2, 3)); f(TUNIC_D, (cx - 6, 19 + b, 2, 3))
        f(SKIN_D, (cx - 6, 22 + b, 2, 1))
    elif arm == "b":
        f(TUNIC_D, (cx + 3, 17 + b, 2, 3)); f(TUNIC_D, (cx + 4, 19 + b, 2, 3))
        f(SKIN_D, (cx + 4, 22 + b, 2, 1))
    elif arm == "up":
        f(TUNIC_D, (cx - 5, 10 + b, 2, 8)); f(SKIN_D, (cx - 5, 9 + b, 2, 1))
    # pernas (trás e frente)
    for (dx, lift), x0, pants, boot in ((la, cx - 3, PANTS_D, BOOT_D), (lb, cx, PANTS, BOOT)):
        x = x0 + dx
        f(pants, (x, 24, 3, max(1, 6 - lift)))
        f(boot, (x, 30 - lift, 4, 2))
    # tronco
    f(TUNIC, (cx - 4, 16 + b, 8, 9))
    f(TUNIC_L, (cx - 4, 16 + b, 8, 1))
    f(TUNIC_D, (cx - 4, 23 + b, 8, 2))
    f(BELT, (cx - 4, 22 + b, 8, 1))
    f(STAR, (cx + 1, 18 + b, 2, 2))
    # cabeça
    f(SKIN, (cx - 4, 8 + b, 8, 8))
    f(SKIN_D, (cx - 4, 15 + b, 8, 1))
    f(HAIR, (cx - 5, 6 + b, 9, 3))
    f(HAIR, (cx - 5, 9 + b, 2, 5))
    f(HAIR_D, (cx - 5, 12 + b, 2, 2))
    f(HAIR, (cx - 3, 5 + b, 2, 1)); f(HAIR, (cx + 1, 5 + b, 2, 1))
    f(HAIR, (cx + 3, 7 + b, 1, 2))
    f(GLOW, (cx - 3, 9 + b, 7, 1))                       # faixa luminosa na testa
    f((30, 28, 52), (cx + 2, 11 + b, 1, 1 if blink else 2))
    # braço da frente
    if arm == "down":
        f(TUNIC_L, (cx - 1, 17 + b, 2, 5)); f(SKIN, (cx - 1, 22 + b, 2, 1))
    elif arm == "a":
        f(TUNIC_L, (cx, 17 + b, 2, 3)); f(TUNIC_L, (cx + 1, 19 + b, 2, 3))
        f(SKIN, (cx + 2, 22 + b, 2, 1))
    elif arm == "b":
        f(TUNIC_L, (cx - 2, 17 + b, 2, 3)); f(TUNIC_L, (cx - 3, 19 + b, 2, 3))
        f(SKIN, (cx - 4, 22 + b, 2, 1))
    elif arm == "forward":
        f(TUNIC_L, (cx, 17 + b, 7, 2)); f(SKIN, (cx + 7, 17 + b, 2, 2))
        f(GLOW, (cx + 10, 16 + b, 2, 4)); f(STAR, (cx + 10, 17 + b, 3, 2))
    elif arm == "up":
        f(TUNIC_L, (cx + 2, 10 + b, 2, 8)); f(SKIN, (cx + 2, 9 + b, 2, 1))
    return s


def _rotated(surface, angle, alpha=255):
    """Gira um desenho mantendo-o apoiado na base da tela de 32x32."""
    turned = pygame.transform.rotate(surface, angle)
    box = turned.get_bounding_rect()
    result = _canvas(32, 32)
    result.blit(turned, (16 - box.centerx, 32 - box.bottom))
    if alpha < 255:
        result.set_alpha(alpha)
        faded = _canvas(32, 32)
        faded.blit(result, (0, 0))
        return faded
    return result


def _player(animation):
    walk = [((-2, 0), (2, 0), "b"), ((-1, 1), (1, 0), "down"), ((0, 2), (0, 0), "down"),
            ((2, 0), (-2, 0), "a"), ((1, 0), (-1, 1), "down"), ((0, 0), (0, 2), "down")]
    run = [((-3, 0), (3, 0), "b"), ((-2, 2), (2, 0), "b"), ((0, 3), (0, 0), "down"),
           ((3, 0), (-3, 0), "a"), ((2, 0), (-2, 2), "a"), ((0, 0), (0, 3), "down")]
    if animation == "idle":
        poses = [_leo(scarf=0), _leo(scarf=1), _leo(bob=1, scarf=2),
                 _leo(bob=1, scarf=3, blink=True)]
    elif animation == "walk":
        poses = [_leo(la=a, lb=b, arm=arm, scarf=i, bob=i % 2) for i, (a, b, arm) in enumerate(walk)]
    elif animation == "run":
        poses = [_leo(la=a, lb=b, arm=arm, scarf=i * 2, rise=0.15, lean=1, bob=i % 2)
                 for i, (a, b, arm) in enumerate(run)]
    elif animation == "jump":
        poses = [_leo(la=(-1, 2), lb=(1, 3), arm="up", scarf=i, rise=-0.3) for i in range(2)]
    elif animation == "double_jump":
        base = _leo(la=(-1, 3), lb=(1, 3), arm="b", scarf=1)
        poses = []
        for i in range(4):
            pose = _rotated(base, -90 * i)
            for dx, dy in ((4, 6), (26, 10), (8, 26), (24, 24)):
                if (dx + i) % 2:
                    pose.fill(STAR, (dx, dy, 1, 1))
                    pose.fill(GLOW, (dx + 1, dy + 1, 1, 1))
            poses.append(pose)
    elif animation == "fall":
        poses = [_leo(la=(-2, 0), lb=(2, 1), arm="up", scarf=i, rise=0.5) for i in range(2)]
    elif animation == "attack":
        poses = [_leo(arm="forward", scarf=i, la=(-1, 0), lb=(1, 0)) for i in range(3)]
    elif animation == "hurt":
        poses = [_leo(arm="up", lean=-1, la=(-2, 1), lb=(1, 0), blink=True, scarf=i) for i in range(2)]
    else:  # death
        base = _leo(arm="down", blink=True)
        poses = [_rotated(base, 0), _rotated(base, 30), _rotated(base, 60), _rotated(base, 90),
                 _rotated(base, 90, 170), _rotated(base, 90, 90)]
    return [_fin(pose) for pose in poses]


# =========================================================================== INIMIGOS
def _slime():
    frames = []
    for squash in (0, 1, 2, 1):
        s = _canvas(20, 14)
        body = pygame.Rect(3 - squash, 2 + squash * 2, 14 + squash * 2, 12 - squash * 2)
        E(s, (84, 196, 96), body)
        E(s, (52, 150, 84), (body.x, body.y + body.h // 2, body.w, body.h - body.h // 2))
        E(s, (84, 196, 96), (body.x + 1, body.y + 2, body.w - 2, body.h - 5))
        s.fill((190, 250, 190), (body.x + 3, body.y + 2, 3, 1))
        s.fill((150, 70, 190), (body.x + 2, body.bottom - 4, 2, 2))      # manchas de corrupção
        s.fill((150, 70, 190), (body.right - 5, body.bottom - 5, 2, 1))
        for ex in (body.centerx - 1, body.centerx + 3):
            s.fill((30, 30, 50), (ex, body.y + 4, 2, 3))
            s.fill((255, 255, 255), (ex, body.y + 4, 1, 1))
        frames.append(_fin(s))
    return frames


def _sprout():
    frames = []
    for i in range(4):
        s = _canvas(18, 20)
        lift = (i % 2)
        s.fill((60, 38, 60), (5, 17, 3, 3 - (lift if i < 2 else 0)))       # pés
        s.fill((60, 38, 60), (10, 17, 3, 3 - (lift if i >= 2 else 0)))
        E(s, (104, 66, 92), (3, 6 + lift, 12, 12))
        E(s, (132, 88, 110), (5, 10 + lift, 8, 7))
        P(s, (48, 110, 70), [(9, 0 + lift), (5, 7 + lift), (9, 5 + lift)])  # folhas
        P(s, (70, 40, 110), [(9, 0 + lift), (13, 7 + lift), (9, 5 + lift)])
        P(s, (48, 110, 70), [(2, 4 + lift), (7, 8 + lift), (4, 9 + lift)])
        P(s, (70, 40, 110), [(16, 4 + lift), (11, 8 + lift), (14, 9 + lift)])
        s.fill((255, 90, 210), (6, 10 + lift, 2, 2)); s.fill((255, 90, 210), (11, 10 + lift, 2, 2))
        s.fill((255, 220, 250), (6, 10 + lift, 1, 1)); s.fill((255, 220, 250), (11, 10 + lift, 1, 1))
        for mx in (6, 8, 10):
            s.fill((36, 20, 40), (mx, 14 + lift, 2, 1 + (mx // 2) % 2))
        s.fill((170, 70, 200), (4, 13 + lift, 1, 3))
        frames.append(_fin(s))
    return frames


def _imp():
    frames = []
    for i in range(4):
        s = _canvas(20, 18)
        flap = (-3, 0, 3, 0)[i]
        P(s, (150, 40, 40), [(6, 9), (0, 6 + flap), (2, 12)])                # asas
        P(s, (150, 40, 40), [(14, 9), (20, 6 + flap), (18, 12)])
        tip = (9, 10, 11, 10)[i]
        P(s, (255, 120, 40), [(tip, 0), (15, 8), (15, 14), (10, 17), (5, 14), (5, 8)])
        P(s, (255, 190, 60), [(tip, 4), (13, 9), (13, 14), (10, 16), (7, 14), (7, 9)])
        E(s, (255, 240, 150), (8, 10, 4, 5))
        s.fill((50, 20, 30), (7, 9, 2, 2)); s.fill((50, 20, 30), (11, 9, 2, 2))
        s.fill((50, 20, 30), (8, 13, 4, 1))
        frames.append(_fin(s))
    return frames


def _crawler():
    frames = []
    for i in range(4):
        s = _canvas(22, 14)
        for n, lx in enumerate((4, 9, 14)):
            s.fill((40, 30, 36), (lx + (1 if (n + i) % 2 else 0), 11, 2, 3))
        E(s, (66, 50, 56), (1, 2, 19, 18))
        s.fill((0, 0, 0, 0), (0, 12, 22, 2))
        s.fill((66, 50, 56), (2, 10, 18, 2))
        E(s, (96, 76, 80), (4, 3, 9, 4))
        L(s, (255, 130, 40), (6, 5), (9, 8)); L(s, (255, 130, 40), (9, 8), (8, 11))
        L(s, (255, 190, 70), (13, 4), (12, 8)); L(s, (255, 130, 40), (12, 8), (15, 10))
        s.fill((255, 230, 120), (17, 7, 2, 2))
        s.fill((255, 120, 40), (18, 10, 3, 1))
        frames.append(_fin(s))
    return frames


def _wolf():
    frames = []
    legs = [((5, 0), (8, 1), (17, 1), (20, 0)), ((4, 1), (9, 0), (16, 0), (21, 1)),
            ((6, 1), (8, 0), (18, 0), (20, 1)), ((5, 0), (9, 1), (17, 1), (21, 0))]
    for i in range(4):
        s = _canvas(30, 18)
        for lx, lift in legs[i]:
            s.fill((150, 190, 225), (lx, 12, 2, 6 - lift))
        P(s, (190, 225, 245), [(0, 5 + i % 2), (6, 8), (6, 11), (2, 9 + i % 2)])    # cauda
        E(s, (200, 230, 248), (4, 6, 18, 8))
        E(s, (160, 200, 235), (5, 10, 16, 4))
        s.fill((200, 230, 248), (19, 4, 7, 7))                                       # cabeça
        s.fill((220, 242, 255), (25, 7, 4, 3))
        s.fill((40, 50, 80), (28, 7, 1, 1))
        P(s, (200, 230, 248), [(19, 4), (20, 1), (22, 4)])
        P(s, (200, 230, 248), [(23, 4), (24, 1), (26, 4)])
        s.fill((60, 220, 255), (23, 6, 2, 1))
        s.fill((255, 255, 255), (25, 10, 1, 1)); s.fill((255, 255, 255), (27, 10, 1, 1))
        for sx in (8, 12, 16):
            P(s, (255, 255, 255), [(sx, 6), (sx + 1, 3), (sx + 2, 6)])               # gelo no dorso
        frames.append(_fin(s))
    return frames


def _icesprite():
    frames = []
    for i in range(4):
        s = _canvas(16, 20)
        y = (0, 1, 2, 1)[i]
        P(s, (120, 210, 245), [(8, y), (15, 8 + y), (8, 17 + y), (1, 8 + y)])
        P(s, (200, 240, 255), [(8, y + 1), (8, 16 + y), (2, 8 + y)])
        P(s, (255, 255, 255), [(8, y + 2), (6, 7 + y), (8, 7 + y)])
        s.fill((30, 50, 100), (5, 8 + y, 2, 2)); s.fill((30, 50, 100), (10, 8 + y, 2, 2))
        s.fill((255, 255, 255), ((1, 13, 14, 3)[i], (3, 15, 4, 16)[i], 1, 1))
        frames.append(_fin(s))
    return frames


def _guard():
    frames = []
    for i in range(4):
        s = _canvas(22, 28)
        b = i % 2
        L(s, (150, 150, 170), (18, 2), (18, 24))                                     # lança
        P(s, (210, 120, 255), [(18, 0), (16, 4), (20, 4)])
        s.fill((30, 26, 46), (6 + (1 if i == 1 else 0), 20, 4, 8 - (2 if i == 3 else 0)))
        s.fill((30, 26, 46), (11 - (1 if i == 3 else 0), 20, 4, 8 - (2 if i == 1 else 0)))
        s.fill((60, 52, 86), (5, 10 + b, 11, 11))
        s.fill((92, 82, 124), (7, 11 + b, 7, 5))
        s.fill((170, 80, 230), (10, 13 + b, 1, 3)); s.fill((170, 80, 230), (9, 14 + b, 3, 1))
        s.fill((44, 38, 66), (3, 10 + b, 4, 4)); s.fill((44, 38, 66), (14, 10 + b, 4, 4))
        s.fill((60, 52, 86), (15, 14 + b, 3, 6))
        s.fill((60, 52, 86), (6, 2 + b, 9, 9))                                       # elmo
        s.fill((92, 82, 124), (6, 2 + b, 9, 2))
        P(s, (92, 82, 124), [(6, 3 + b), (3, 0 + b), (7, 2 + b)])
        P(s, (92, 82, 124), [(14, 3 + b), (17, 0 + b), (13, 2 + b)])
        s.fill((16, 12, 26), (8, 6 + b, 7, 2))
        s.fill((220, 110, 255), (10, 6 + b, 2, 1)); s.fill((220, 110, 255), (13, 6 + b, 2, 1))
        frames.append(_fin(s))
    return frames


def _eye():
    frames = []
    for i in range(4):
        s = _canvas(18, 20)
        for n, tx in enumerate((4, 8, 12)):
            s.fill((90, 40, 130), (tx + ((n + i) % 2), 14, 2, 4 + ((n + i) % 3)))
        E(s, (120, 60, 170), (1, 1, 16, 15))
        E(s, (84, 36, 124), (1, 8, 16, 8))
        E(s, (245, 240, 255), (4, 4, 11, 9))
        ix = (7, 8, 9, 8)[i]
        E(s, (230, 70, 200), (ix, 5, 6, 7))
        s.fill((30, 10, 40), (ix + 2, 7, 2, 3))
        s.fill((255, 255, 255), (ix + 1, 6, 1, 1))
        E(s, (84, 36, 124), (3, 1, 12, 4))
        frames.append(_fin(s))
    return frames


# =========================================================================== CHEFES
def _guardian():
    """Guardião Corrompido: quadros 0-1 parado/andando, 2 preparando, 3 golpe."""
    frames = []
    for i in range(4):
        s = _canvas(52, 58)
        b = 1 if i == 1 else 0
        bark, bark_d, vein = (92, 62, 46), (64, 42, 34), (180, 80, 220)
        if i < 2:
            arms = [((12, 26), (2, 38 + b), (5, 42 + b)), ((40, 26), (50, 38 + b), (47, 42 + b))]
        elif i == 2:
            arms = [((12, 26), (2, 8), (7, 6)), ((40, 26), (50, 8), (45, 6))]
        else:
            arms = [((12, 28), (0, 52), (6, 54)), ((40, 28), (52, 52), (46, 54))]
        for (sx, sy), (ex, ey), (fx, fy) in arms:
            P(s, bark_d, [(sx - 3, sy), (sx + 3, sy + 4), (fx, fy), (ex, ey)])
            s.fill(vein, (ex - 1, ey - 1, 3, 2))
        P(s, bark, [(11, 57), (41, 57), (37, 20 + b), (15, 20 + b)])
        for lx in (17, 23, 30, 35):
            L(s, bark_d, (lx, 24 + b), (lx - 1, 56))
        s.fill(bark_d, (11, 54, 8, 3)); s.fill(bark_d, (33, 54, 8, 3))
        L(s, vein, (20, 44), (24, 48)); L(s, vein, (24, 48), (22, 53))
        L(s, vein, (33, 40), (30, 45)); L(s, vein, (30, 45), (33, 50))
        for cx, cy, r in ((16, 14, 9), (27, 9, 11), (38, 14, 9), (22, 17, 8), (32, 17, 8)):
            C(s, (40, 96, 62), (cx, cy + b), r)
        for cx, cy, r in ((14, 11, 4), (28, 5, 5), (39, 12, 4)):
            C(s, (78, 46, 120), (cx, cy + b), r)
        for cx, cy in ((20, 8), (33, 6), (24, 15), (36, 17)):
            s.fill((70, 150, 90), (cx, cy + b, 2, 2))
        P(s, (30, 18, 26), [(16, 27 + b), (23, 29 + b), (23, 31 + b), (16, 30 + b)])
        P(s, (30, 18, 26), [(36, 27 + b), (29, 29 + b), (29, 31 + b), (36, 30 + b)])
        glow = (255, 90, 210) if i < 3 else (255, 220, 250)
        s.fill(glow, (18, 30 + b, 5, 3)); s.fill(glow, (29, 30 + b, 5, 3))
        s.fill((255, 230, 250), (19, 30 + b, 2, 1)); s.fill((255, 230, 250), (30, 30 + b, 2, 1))
        mouth = 4 if i >= 2 else 2
        s.fill((30, 18, 26), (19, 39 + b, 14, mouth))
        for tx in (20, 24, 28):
            s.fill((220, 200, 170), (tx, 39 + b, 2, 1))
        frames.append(_fin(s))
    return frames


def _golem():
    """Golem de Magma: quadros 0-1 andando, 2 preparando, 3 ataque."""
    frames = []
    rock, rock_l, rock_d = (70, 54, 60), (104, 82, 86), (46, 34, 40)
    lava, hot = (255, 120, 30), (255, 220, 110)
    for i in range(4):
        s = _canvas(54, 54)
        b = 1 if i == 1 else 0
        for lx, lift in ((13, b), (31, 1 - b if i < 2 else 0)):
            s.fill(rock_d, (lx, 40, 11, 14 - lift)); s.fill(rock, (lx, 40, 11, 3))
        arm_y = 18 if i < 2 else (2 if i == 2 else 22)
        arm_h = 24 if i != 2 else 20
        for ax in (1, 43):
            s.fill(rock, (ax, arm_y + b, 10, arm_h)); s.fill(rock_l, (ax, arm_y + b, 10, 3))
            s.fill(rock_d, (ax, arm_y + b + arm_h - 6, 10, 6))
            L(s, lava, (ax + 3, arm_y + b + 5), (ax + 6, arm_y + b + 12))
        s.fill(rock, (10, 16 + b, 34, 26)); s.fill(rock_l, (10, 16 + b, 34, 4))
        s.fill(rock_d, (10, 38 + b, 34, 4))
        s.fill(rock_l, (12, 14 + b, 8, 4)); s.fill(rock_l, (34, 14 + b, 8, 4))
        for points in ([(15, 22), (20, 28), (17, 34), (22, 39)], [(38, 22), (33, 27), (36, 33), (31, 38)],
                       [(24, 30), (27, 34), (30, 30)]):
            for a, c in zip(points, points[1:]):
                L(s, lava, (a[0], a[1] + b), (c[0], c[1] + b))
        C(s, lava, (27, 27 + b), 4); C(s, hot, (27, 27 + b), 2)
        s.fill(rock, (19, 3 + b, 16, 13)); s.fill(rock_l, (19, 3 + b, 16, 3))
        eye = hot if i < 3 else (255, 255, 255)
        s.fill(eye, (22, 8 + b, 4, 3)); s.fill(eye, (29, 8 + b, 4, 3))
        s.fill(lava, (23, 13 + b, 9, 1 if i < 2 else 2))
        frames.append(_fin(s))
    return frames


def _dragon():
    """Dragão de Gelo (olhando para a direita), 4 quadros de bater de asas."""
    frames = []
    body, belly, dark = (110, 184, 238), (214, 240, 255), (64, 124, 196)
    for i in range(4):
        s = _canvas(76, 46)
        wing = (-14, -6, 6, -6)[i]
        P(s, dark, [(30, 22), (14, 12 + wing), (34, 14 + wing // 2), (44, 22)])      # asa de trás
        P(s, body, [(0, 26), (8, 22), (26, 22), (26, 31), (10, 29)])                 # cauda
        P(s, (255, 255, 255), [(0, 26), (3, 21), (5, 26)])
        E(s, body, (20, 17, 34, 17))
        E(s, belly, (24, 26, 26, 8))
        for sx in (26, 32, 38, 44):
            P(s, (255, 255, 255), [(sx, 18), (sx + 2, 13), (sx + 4, 18)])
        s.fill(dark, (28, 32, 4, 7)); s.fill(dark, (44, 32, 4, 7))
        s.fill((255, 255, 255), (28, 38, 5, 1)); s.fill((255, 255, 255), (44, 38, 5, 1))
        P(s, body, [(48, 20), (58, 8), (66, 10), (56, 28)])                          # pescoço
        E(s, body, (56, 4, 18, 12))
        s.fill(body, (66, 9, 9, 6)); s.fill(belly, (66, 13, 9, 2))
        P(s, (255, 255, 255), [(58, 6), (50, 0), (60, 4)])
        P(s, (255, 255, 255), [(62, 5), (57, -1), (65, 4)])
        s.fill((255, 240, 120), (65, 7, 3, 2)); s.fill((30, 40, 80), (66, 7, 1, 2))
        s.fill((30, 40, 80), (73, 10, 1, 1))
        s.fill((255, 255, 255), (68, 15, 1, 2)); s.fill((255, 255, 255), (71, 15, 1, 2))
        P(s, body, [(34, 20), (20, 8 + wing), (42, 10 + wing // 2), (50, 20)])       # asa da frente
        P(s, belly, [(36, 19), (26, 11 + wing), (40, 12 + wing // 2), (46, 19)])
        L(s, dark, (34, 20), (20, 8 + wing))
        frames.append(_fin(s))
    return frames


def _mordrak():
    """Mordrak: quadros 0-1 flutuando, 2 conjurando, 3 exausto (vulnerável)."""
    frames = []
    robe, robe_l, hood = (56, 32, 92), (92, 54, 140), (36, 20, 62)
    for i in range(4):
        s = _canvas(44, 54)
        b = 1 if i == 1 else 0
        weak = i == 3
        dy = 4 if weak else b
        staff_top = 2 if i == 2 else 8 + dy
        L(s, (120, 84, 60), (37, staff_top), (37, 50)); L(s, (120, 84, 60), (38, staff_top), (38, 50))
        orb = (240, 150, 255) if not weak else (120, 80, 140)
        C(s, orb, (37, staff_top), 4 if i == 2 else 3); s.fill((255, 240, 255), (36, staff_top - 1, 2, 2))
        hem = [(8, 52), (12, 48), (16, 52), (20, 48), (24, 52), (28, 48), (32, 52)]
        P(s, robe, [(13, 18 + dy), (27, 18 + dy), (33, 50)] + hem[::-1] + [(7, 50)])
        L(s, robe_l, (17, 24 + dy), (14, 49)); L(s, robe_l, (23, 24 + dy), (26, 49))
        s.fill((200, 110, 255), (19, 26 + dy, 2, 2)); s.fill((120, 60, 170), (16, 33 + dy, 8, 1))
        if i == 2:
            P(s, robe_l, [(12, 20), (3, 6), (7, 5), (16, 22)])
            P(s, robe_l, [(28, 20), (36, 6), (33, 4), (24, 22)])
            s.fill((220, 200, 230), (3, 3, 3, 3))
        else:
            P(s, robe_l, [(12, 20 + dy), (5, 34 + dy), (9, 36 + dy), (16, 24 + dy)])
            P(s, robe_l, [(28, 20 + dy), (36, 30 + dy), (34, 34 + dy), (25, 24 + dy)])
            s.fill((220, 200, 230), (5, 35 + dy, 3, 2))
        E(s, hood, (10, 3 + dy, 20, 19))
        P(s, hood, [(12, 6 + dy), (20, 0 + dy), (28, 6 + dy)])
        E(s, (10, 6, 18), (14, 8 + dy, 12, 11))
        eye = (255, 60, 70) if not weak else (130, 50, 60)
        s.fill(eye, (16, 13 + dy, 3, 2)); s.fill(eye, (22, 13 + dy, 3, 2))
        if not weak:
            s.fill((255, 200, 200), (17, 13 + dy, 1, 1)); s.fill((255, 200, 200), (23, 13 + dy, 1, 1))
        frames.append(_fin(s))
    return frames


# =========================================================================== BLOCOS DO CENÁRIO
THEMES = {
    "forest": dict(body=(104, 70, 44), body_d=(80, 52, 36), body_l=(128, 90, 58),
                   cap=(72, 176, 76), cap_l=(132, 224, 108), cap_d=(44, 128, 62),
                   liquid=((50, 140, 110), (150, 230, 170), (30, 96, 80)),
                   spike=((120, 86, 56), (214, 184, 132))),
    "volcano": dict(body=(60, 46, 52), body_d=(42, 32, 38), body_l=(84, 64, 68),
                    cap=(102, 78, 76), cap_l=(136, 104, 96), cap_d=(74, 54, 58),
                    liquid=((246, 104, 28), (255, 214, 80), (196, 52, 20)),
                    spike=((54, 36, 52), (176, 96, 96))),
    "ice": dict(body=(98, 152, 216), body_d=(72, 120, 190), body_l=(152, 202, 242),
                cap=(238, 247, 255), cap_l=(255, 255, 255), cap_d=(192, 222, 246),
                liquid=((56, 116, 200), (176, 224, 255), (38, 80, 160)),
                spike=((150, 210, 245), (255, 255, 255))),
    "castle": dict(body=(74, 68, 96), body_d=(48, 44, 68), body_l=(100, 92, 126),
                   cap=(112, 104, 140), cap_l=(146, 136, 176), cap_d=(86, 80, 112),
                   liquid=((108, 40, 160), (224, 130, 255), (60, 22, 100)),
                   spike=((130, 130, 152), (236, 236, 246))),
}


def _tile_body(theme, rng):
    t = THEMES[theme]
    s = _canvas(16, 16)
    s.fill(t["body"])
    if theme == "castle":                                   # tijolos
        for y in (0, 8):
            s.fill(t["body_d"], (0, y + 7, 16, 1))
            offset = 0 if y == 0 else 8
            s.fill(t["body_d"], ((offset + 3) % 16, y, 1, 7))
            s.fill(t["body_d"], ((offset + 11) % 16, y, 1, 7))
            s.fill(t["body_l"], (0, y, 16, 1))
        _speckle(s, rng, [t["body_d"], t["body_l"]], 8)
    else:
        _speckle(s, rng, [t["body_d"]], 26)
        _speckle(s, rng, [t["body_l"]], 14)
        if theme == "volcano" and rng.random() < 0.5:
            x, y = rng.randrange(3, 12), rng.randrange(6, 12)
            L(s, (255, 130, 40), (x, y), (x + 2, y + 3))
            s.set_at((x + 1, y + 1), (255, 220, 110))
        if theme == "ice":
            for _ in range(2):
                x, y = rng.randrange(2, 12), rng.randrange(6, 12)
                L(s, t["body_l"], (x, y + 3), (x + 3, y))
    return s


def _tile(theme, top, seed):
    rng = random.Random(_fixed_seed(theme, top, seed))
    t = THEMES[theme]
    s = _tile_body(theme, rng)
    if top:
        if theme == "castle":
            s.fill(t["cap"], (0, 0, 16, 3)); s.fill(t["cap_l"], (0, 0, 16, 1))
            s.fill(t["body_d"], (0, 3, 16, 1))
        else:
            s.fill(t["cap"], (0, 0, 16, 4))
            for x in range(16):
                depth = rng.choice((0, 1, 1, 2))
                if depth:
                    s.fill(t["cap_d"], (x, 4, 1, depth))
                if rng.random() < 0.6:
                    s.set_at((x, 0), t["cap_l"])
            s.fill(t["cap_l"], (rng.randrange(12), 1, 3, 1))
    return _fin(s, outline=False)


def _tile_slick():
    """Gelo liso (escorregadio)."""
    s = _canvas(16, 16)
    s.fill((126, 200, 240))
    for x0 in (-6, 2, 10):
        L(s, (178, 228, 250), (x0, 15), (x0 + 10, 5))
    s.fill((255, 255, 255), (0, 0, 16, 1))
    s.fill((214, 244, 255), (0, 1, 16, 2))
    s.fill((255, 255, 255), (3, 4, 4, 1)); s.fill((255, 255, 255), (10, 8, 3, 1))
    s.fill((90, 160, 220), (0, 15, 16, 1))
    return [_fin(s, outline=False)]


def _spike(theme):
    dark, light = THEMES[theme]["spike"]
    s = _canvas(16, 16)
    for x0 in (0, 5, 10):
        P(s, dark, [(x0, 15), (x0 + 2, 5), (x0 + 3, 5), (x0 + 5, 15)])
        L(s, light, (x0 + 2, 6), (x0 + 1, 14))
        P(s, OUTLINE, [(x0, 15), (x0 + 2, 5), (x0 + 3, 5), (x0 + 5, 15)], 1)
    return [_fin(s, outline=False)]


def _liquid_top(theme):
    main, light, _dark = THEMES[theme]["liquid"]
    frames = []
    for frame in range(4):
        s = _canvas(16, 16)
        for x in range(16):
            top = 5 + int(round(1.5 * math.sin((x + frame * 4) / 16 * math.tau) + 1.5))
            s.fill(main, (x, top, 1, 16 - top))
            s.fill(light, (x, top, 1, 2))
        s.fill(light, ((3 + frame * 3) % 14, 12, 2, 1))
        frames.append(_fin(s, outline=False))
    return frames


def _liquid_body(theme):
    main, light, dark = THEMES[theme]["liquid"]
    rng = random.Random(7)
    s = _canvas(16, 16)
    s.fill(main)
    for _ in range(4):
        s.fill(dark, (rng.randrange(13), rng.randrange(15), 3, 1))
    for _ in range(3):
        s.fill(light, (rng.randrange(14), rng.randrange(15), 2, 1))
    return [_fin(s, outline=False)]


def _platform(theme):
    """Pedaço (1 bloco de largura) das plataformas móveis."""
    t = THEMES[theme]
    s = _canvas(16, 8)
    if theme == "forest":
        s.fill((150, 104, 60)); s.fill((186, 138, 84), (0, 0, 16, 2))
        s.fill((104, 70, 44), (0, 6, 16, 2)); s.fill((104, 70, 44), (7, 0, 1, 8))
        s.fill((72, 176, 76), (2, 0, 4, 1)); s.fill((72, 176, 76), (11, 0, 3, 1))
    elif theme == "volcano":
        s.fill(t["body_l"]); s.fill(t["cap_l"], (0, 0, 16, 2)); s.fill(t["body_d"], (0, 6, 16, 2))
        L(s, (255, 130, 40), (3, 3), (7, 5)); L(s, (255, 130, 40), (10, 2), (13, 5))
    elif theme == "ice":
        s.fill((150, 215, 245)); s.fill((255, 255, 255), (0, 0, 16, 2))
        s.fill((96, 160, 220), (0, 6, 16, 2)); s.fill((255, 255, 255), (4, 4, 3, 1))
    else:
        s.fill(t["body"]); s.fill(t["cap_l"], (0, 0, 16, 2)); s.fill(t["body_d"], (0, 6, 16, 2))
        s.fill((200, 110, 255), (7, 3, 2, 2)); s.fill((200, 110, 255), (2, 4, 1, 1))
        s.fill((200, 110, 255), (13, 4, 1, 1))
    s.fill(OUTLINE, (0, 7, 16, 1))
    return [_fin(s, outline=False)]


# =========================================================================== DECORAÇÃO
def _decor(theme, index):
    frames = []
    count = 4 if (theme, index) == ("castle", 0) else 1
    for frame in range(count):
        s = _canvas(16, 16)
        if theme == "forest":
            if index == 0:      # cogumelo luminoso
                s.fill((236, 226, 200), (7, 9, 2, 7))
                E(s, (80, 214, 230), (2, 4, 12, 7)); s.fill((0, 0, 0, 0), (2, 10, 12, 1))
                s.fill((230, 255, 255), (5, 6, 2, 1)); s.fill((230, 255, 255), (10, 7, 1, 1))
            elif index == 1:    # tufo de grama
                for x, h in ((3, 5), (5, 8), (7, 6), (9, 9), (11, 5), (13, 7)):
                    L(s, (60, 160, 70) if x % 2 else (110, 210, 100), (x, 15), (x + (x % 3) - 1, 15 - h))
            elif index == 2:    # flor
                L(s, (60, 160, 70), (8, 15), (8, 8)); s.fill((60, 160, 70), (9, 11, 2, 1))
                for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
                    s.fill((255, 150, 200), (7 + dx, 6 + dy, 2, 2))
                s.fill((255, 236, 130), (7, 6, 2, 2))
            else:               # arbusto
                E(s, (40, 120, 62), (1, 7, 9, 9)); E(s, (56, 150, 74), (6, 5, 9, 11))
                s.fill((130, 220, 110), (8, 7, 2, 1)); s.fill((255, 120, 150), (4, 10, 2, 2))
        elif theme == "volcano":
            if index == 0:      # pedras
                E(s, (70, 54, 60), (1, 9, 9, 7)); E(s, (92, 72, 76), (7, 6, 8, 10))
                s.fill((120, 96, 96), (9, 7, 3, 1))
            elif index == 1:    # cristal de brasa
                P(s, (255, 120, 40), [(5, 15), (7, 4), (10, 15)])
                P(s, (255, 210, 90), [(7, 6), (7, 14), (6, 14)])
                P(s, (220, 70, 30), [(9, 15), (12, 8), (14, 15)])
            elif index == 2:    # arbusto seco
                for x, ex, ey in ((8, 3, 6), (8, 8, 3), (8, 13, 7), (8, 5, 10), (8, 11, 11)):
                    L(s, (60, 40, 36), (x, 15), (ex, ey))
            else:               # toco queimado
                s.fill((48, 36, 38), (5, 8, 6, 8)); s.fill((30, 22, 26), (5, 8, 6, 2))
                s.fill((255, 130, 40), (7, 11, 1, 2))
        elif theme == "ice":
            if index == 0:      # monte de neve
                E(s, (240, 248, 255), (0, 9, 16, 12)); s.fill((200, 226, 248), (4, 13, 6, 1))
            elif index == 1:    # cristais de gelo
                P(s, (130, 214, 246), [(4, 15), (6, 5), (9, 15)])
                P(s, (220, 246, 255), [(6, 6), (6, 14), (5, 14)])
                P(s, (100, 180, 232), [(9, 15), (12, 9), (14, 15)])
            elif index == 2:    # arbusto congelado
                E(s, (190, 222, 244), (1, 7, 9, 9)); E(s, (224, 242, 255), (6, 5, 9, 11))
                s.fill((255, 255, 255), (8, 6, 3, 1))
            else:               # boneco de neve
                C(s, (244, 250, 255), (8, 12), 4); C(s, (244, 250, 255), (8, 6), 3)
                s.fill((30, 40, 70), (7, 5, 1, 1)); s.fill((30, 40, 70), (9, 5, 1, 1))
                s.fill((255, 140, 50), (9, 7, 2, 1)); s.fill((220, 60, 70), (6, 8, 5, 1))
        else:
            if index == 0:      # tocha de chama mágica (animada)
                s.fill((90, 70, 60), (7, 8, 2, 8)); s.fill((130, 130, 150), (5, 7, 6, 2))
                tip = (8, 7, 8, 9)[frame]
                P(s, (190, 100, 255), [(5, 7), (tip, 0 + frame % 2), (11, 7)])
                P(s, (255, 210, 255), [(7, 7), (8, 3 + frame % 2), (9, 7)])
            elif index == 1:    # ossos
                E(s, (226, 220, 204), (3, 9, 7, 6)); s.fill((30, 24, 40), (5, 11, 1, 2))
                s.fill((30, 24, 40), (7, 11, 1, 2)); s.fill((226, 220, 204), (9, 13, 6, 1))
                s.fill((226, 220, 204), (9, 12, 1, 3)); s.fill((226, 220, 204), (14, 12, 1, 3))
            elif index == 2:    # coluna quebrada
                s.fill((110, 102, 140), (4, 6, 8, 10)); s.fill((146, 136, 176), (4, 6, 2, 10))
                s.fill((86, 80, 112), (3, 14, 10, 2))
                P(s, (0, 0, 0, 0), [(4, 6), (8, 9), (12, 5), (12, 4), (4, 4)])
            else:               # caixote
                s.fill((120, 84, 54), (3, 7, 10, 9)); s.fill((84, 58, 40), (3, 7, 10, 1))
                s.fill((84, 58, 40), (3, 15, 10, 1)); L(s, (84, 58, 40), (3, 7), (12, 15))
                s.fill((84, 58, 40), (3, 7, 1, 9)); s.fill((84, 58, 40), (12, 7, 1, 9))
        frames.append(_fin(s))
    return frames


# =========================================================================== ITENS E EFEITOS
def _coin():
    frames = []
    for width in (10, 8, 4, 2, 4, 8):
        s = _canvas(12, 12)
        x = 6 - width // 2
        E(s, (196, 134, 32), (x, 1, width, 10))
        if width > 2:
            E(s, (255, 208, 62), (x, 1, width - 1, 9))
            s.fill((255, 240, 150), (x + 1, 3, 1, 4))
        if width >= 8:
            s.fill((196, 134, 32), (5, 4, 2, 4)); s.fill((255, 240, 150), (5, 5, 2, 2))
        frames.append(_fin(s))
    return frames


def _fragment_shape(frame=0):
    s = _canvas(18, 22)
    P(s, (110, 224, 255), [(9, 0), (16, 8), (11, 21), (5, 17), (2, 7)])
    P(s, (214, 250, 255), [(9, 1), (9, 19), (5, 16), (3, 7)])
    P(s, (60, 150, 240), [(11, 20), (15, 9), (12, 12)])
    s.fill((255, 238, 140), (8, 8, 3, 4)); s.fill((255, 255, 255), (9, 9, 1, 2))
    sparkle = ((3, 2), (15, 4), (14, 17), (2, 14))[frame % 4]
    s.fill((255, 255, 255), (sparkle[0], sparkle[1], 1, 1))
    return s


def _checkpoint():
    frames = []
    for lit in (False, True):
        s = _canvas(14, 30)
        s.fill((96, 92, 110), (1, 25, 12, 5)); s.fill((130, 126, 146), (1, 25, 12, 1))
        s.fill((112, 108, 128), (5, 12, 4, 13)); s.fill((146, 142, 162), (5, 12, 1, 13))
        s.fill((96, 92, 110), (3, 11, 8, 2))
        main, light = ((110, 224, 255), (236, 252, 255)) if lit else ((84, 92, 116), (120, 128, 150))
        P(s, main, [(7, 0), (11, 5), (7, 10), (3, 5)])
        P(s, light, [(7, 1), (7, 9), (4, 5)])
        if lit:
            s.fill((110, 224, 255), (6, 14, 2, 2)); s.fill((110, 224, 255), (6, 19, 2, 2))
        frames.append(_fin(s))
    return frames


def _potion():
    frames = []
    for frame in range(2):
        s = _canvas(12, 14)
        s.fill((150, 104, 60), (5, 0, 2, 2)); s.fill((214, 236, 250), (5, 2, 2, 3))
        E(s, (214, 236, 250), (1, 4, 10, 10))
        E(s, (255, 84, 120), (2, 7, 8, 6))
        s.fill((255, 84, 120), (2, 8, 8, 2))
        s.fill((255, 255, 255), (3 + frame, 6, 1, 3)); s.fill((255, 190, 205), (6, 9 + frame, 2, 1))
        frames.append(_fin(s))
    return frames


def _star_shot():
    frames = []
    for i in range(4):
        s = _canvas(14, 14)
        if i % 2 == 0:
            P(s, (70, 150, 255), [(7, 0), (9, 5), (14, 7), (9, 9), (7, 14), (5, 9), (0, 7), (5, 5)])
            P(s, (150, 236, 255), [(7, 2), (8, 6), (12, 7), (8, 8), (7, 12), (6, 8), (2, 7), (6, 6)])
        else:
            P(s, (70, 150, 255), [(2, 2), (7, 5), (12, 2), (9, 7), (12, 12), (7, 9), (2, 12), (5, 7)])
            P(s, (150, 236, 255), [(4, 4), (7, 6), (10, 4), (8, 7), (10, 10), (7, 8), (4, 10), (6, 7)])
        s.fill((255, 255, 255), (6, 6, 2, 2))
        frames.append(_fin(s, outline=False))
    return frames


def _fireball():
    frames = []
    for i in range(4):
        s = _canvas(16, 12)
        tail = (0, 2, 1, 3)[i]
        P(s, (230, 70, 30), [(tail, 6), (7, 1), (15, 6), (7, 11)])
        E(s, (255, 150, 40), (6, 1, 10, 10)); E(s, (255, 230, 120), (9, 3, 5, 6))
        s.fill((255, 150, 40), (3 - tail // 2, 3 + i % 2 * 5, 2, 1))
        frames.append(_fin(s, outline=False))
    return frames


def _ice_shard():
    frames = []
    for i in range(2):
        s = _canvas(16, 8)
        P(s, (120, 210, 246), [(0, 4), (10, 0 + i), (16, 4), (10, 8 - i)])
        P(s, (230, 250, 255), [(3, 4), (10, 2), (14, 4)])
        frames.append(_fin(s, outline=False))
    return frames


def _dark_orb():
    frames = []
    for i in range(4):
        s = _canvas(14, 14)
        C(s, (88, 30, 140), (7, 7), 7); C(s, (200, 90, 250), (7, 7), 4)
        hx, hy = ((5, 5), (8, 5), (8, 8), (5, 8))[i]
        s.fill((255, 230, 255), (hx, hy, 2, 2))
        s.fill((230, 130, 255), ((0, 12, 12, 0)[i], (1, 1, 12, 12)[i], 1, 1))
        frames.append(_fin(s, outline=False))
    return frames


def _seed():
    frames = []
    for i in range(2):
        s = _canvas(10, 10)
        C(s, (96, 56, 92), (5, 5), 4); s.fill((170, 80, 200), (4, 4, 2, 2))
        for x, y in (((5, 0), (9, 5), (5, 9), (0, 5)) if i == 0 else ((1, 1), (8, 1), (8, 8), (1, 8))):
            s.fill((60, 150, 80), (x, y, 1, 1))
        frames.append(_fin(s))
    return frames


def _rock():
    frames = []
    for i in range(2):
        s = _canvas(14, 14)
        P(s, (70, 54, 60), [(4, 0), (11, 1), (14, 7), (10, 13), (3, 12), (0, 6)])
        P(s, (104, 82, 86), [(4, 1), (10, 2), (6, 5), (2, 6)])
        if i == 0:
            L(s, (255, 130, 40), (5, 6), (8, 9)); L(s, (255, 130, 40), (8, 9), (11, 7))
        else:
            L(s, (255, 130, 40), (4, 9), (7, 6)); L(s, (255, 130, 40), (7, 6), (10, 10))
        frames.append(_fin(s))
    return frames


def _shockwave():
    frames = []
    for i in range(4):
        s = _canvas(20, 18)
        height = (10, 14, 17, 13)[i]
        P(s, (120, 84, 56), [(0, 18), (8, 18 - height), (20, 18), (12, 18), (8, 18 - height + 6)])
        P(s, (190, 150, 100), [(8, 18 - height), (14, 12), (20, 18), (16, 18)])
        s.fill((170, 80, 200), (9, 18 - height + 2, 2, 2))
        s.fill((120, 84, 56), ((2, 15, 4, 17)[i], (6, 4, 9, 8)[i], 2, 2))
        frames.append(_fin(s, outline=False))
    return frames


def _icicle():
    s = _canvas(10, 18)
    P(s, (130, 214, 246), [(0, 0), (10, 0), (5, 18)])
    P(s, (230, 250, 255), [(1, 0), (4, 0), (5, 14)])
    return [_fin(s)]


def _magma_drop():
    frames = []
    for i in range(2):
        s = _canvas(10, 14)
        P(s, (230, 70, 30), [(5, 0), (9, 8), (5, 14), (1, 8)])
        E(s, (255, 150, 40), (1, 5, 8, 9)); E(s, (255, 230, 120), (3, 8 - i, 4, 4))
        frames.append(_fin(s, outline=False))
    return frames


def _flame(theme):
    outer, inner, core = ((230, 70, 30), (255, 150, 40), (255, 236, 130)) if theme == "volcano" \
        else ((110, 40, 180), (200, 100, 255), (255, 220, 255))
    frames = []
    for i in range(3):
        s = _canvas(16, 48)
        wobble = (0, 2, -2)[i]
        P(s, outer, [(2, 48), (1, 30), (5 + wobble, 14), (8 + wobble, 0), (11 + wobble, 16), (15, 30), (14, 48)])
        P(s, inner, [(4, 48), (4, 32), (7 + wobble, 18), (8 + wobble, 8), (10 + wobble, 20), (12, 32), (12, 48)])
        P(s, core, [(6, 48), (6, 36), (8, 24 + i * 2), (10, 36), (10, 48)])
        frames.append(_fin(s, outline=False))
    return frames


def _vent(theme):
    s = _canvas(16, 6)
    color = (60, 46, 52) if theme == "volcano" else (48, 44, 68)
    s.fill(color, (1, 2, 14, 4)); s.fill(OUTLINE, (3, 2, 10, 2))
    s.fill((255, 130, 40) if theme == "volcano" else (200, 100, 255), (5, 3, 6, 1))
    return [_fin(s, outline=False)]


def _heart():
    s = _canvas(11, 10)
    P(s, (235, 70, 90), [(0, 3), (2, 0), (5, 2), (8, 0), (10, 3), (5, 9)])
    s.fill((255, 170, 180), (2, 2, 2, 1))
    return [_fin(s)]


def _heart_star():
    """O Coração Celestial (menu e final do jogo)."""
    s = _canvas(48, 48)
    P(s, (90, 200, 255), [(24, 4), (30, 18), (44, 24), (30, 30), (24, 44), (18, 30), (4, 24), (18, 18)])
    P(s, (130, 230, 255), [(10, 10), (24, 18), (38, 10), (30, 24), (38, 38), (24, 30), (10, 38), (18, 24)])
    P(s, (255, 240, 170), [(24, 0), (28, 20), (48, 24), (28, 28), (24, 48), (20, 28), (0, 24), (20, 20)])
    P(s, (255, 255, 230), [(24, 10), (26, 22), (38, 24), (26, 26), (24, 38), (22, 26), (10, 24), (22, 22)])
    C(s, (255, 255, 255), (24, 24), 4)
    return [_fin(s, outline=False)]


# =========================================================================== CENÁRIOS DE FUNDO
BW, BH = 480, 270


def _sky(top, bottom, band=6):
    s = pygame.Surface((BW, BH))
    for y in range(0, BH, band):
        s.fill(_lerp(top, bottom, y / BH), (0, y, BW, band))
    return s


def _stars(surface, rng, amount, max_y, color=(255, 255, 255)):
    for _ in range(amount):
        x, y = rng.randrange(BW), rng.randrange(max_y)
        surface.fill(color, (x, y, 1, 1))
        if rng.random() < 0.15:
            surface.fill(color, (x - 1, y, 3, 1)); surface.fill(color, (x, y - 1, 1, 3))


def _wrap(rng, draw, x, *args):
    """Desenha em x e também nas cópias fora da tela (para o fundo emendar)."""
    state = rng.getstate()
    for offset in (-BW, 0, BW):
        rng.setstate(state)          # as três cópias precisam ser idênticas
        draw(x + offset, *args)


def _background(theme, layer):
    rng = random.Random(_fixed_seed(theme, layer))
    if layer == 0:
        if theme == "forest":
            s = _sky((20, 44, 78), (70, 150, 136))
            _stars(s, rng, 40, 120, (200, 240, 230))
            C(s, (220, 250, 230), (380, 54), 20); C(s, (160, 220, 200), (386, 50), 18)
        elif theme == "volcano":
            s = _sky((26, 8, 18), (150, 44, 20))
            _stars(s, rng, 25, 90, (255, 180, 120))
        elif theme == "ice":
            s = _sky((40, 70, 150), (190, 226, 250))
            _stars(s, rng, 50, 110)
            for i, color in enumerate(((110, 230, 190), (130, 200, 250), (170, 160, 250))):
                for x in range(0, BW, 2):
                    y = 40 + i * 14 + int(10 * math.sin(x / BW * math.tau * 2 + i))
                    s.fill(color, (x, y, 2, 2))
        elif theme == "castle":
            s = _sky((12, 6, 28), (64, 30, 86))
            _stars(s, rng, 70, 170, (220, 200, 255))
            C(s, (236, 226, 255), (372, 62), 28)
            for cx, cy, r in ((364, 54, 5), (382, 70, 4), (376, 48, 2)):
                C(s, (204, 192, 236), (cx, cy), r)
        else:  # menu
            s = _sky((8, 10, 34), (54, 40, 110))
            _stars(s, rng, 110, 200)
            for x in range(BW):
                y = 214 + int(14 * math.sin(x / BW * math.tau * 1.5) + 6 * math.sin(x / 20))
                s.fill((22, 20, 56), (x, y, 1, BH - y))
            for x in range(BW):
                y = 238 + int(10 * math.sin(x / BW * math.tau * 2.5 + 1))
                s.fill((12, 12, 36), (x, y, 1, BH - y))
            s.fill((22, 20, 56), (396, 170, 34, 60)); s.fill((22, 20, 56), (404, 150, 8, 24))
            s.fill((22, 20, 56), (422, 156, 8, 20))
            P(s, (22, 20, 56), [(402, 150), (408, 138), (414, 150)])
            P(s, (22, 20, 56), [(420, 156), (426, 144), (432, 156)])
            s.fill((255, 200, 110), (406, 160, 2, 3)); s.fill((255, 200, 110), (412, 184, 3, 4))
        return [pygame.transform.scale(s, (BW * 2, BH * 2))]

    s = _canvas(BW, BH)
    if theme == "forest":
        if layer == 1:
            color = (34, 92, 98)
            for x in range(BW):
                y = 196 + int(18 * math.sin(x / BW * math.tau * 2) + 9 * math.sin(x / BW * math.tau * 5))
                s.fill(color, (x, y, 1, BH - y))

            def tree(x, width, top):
                s.fill((30, 82, 90), (x, top, width, 232 - top))
                for _ in range(5):
                    C(s, (38, 106, 100), (x + rng.randint(-14, 14 + width), top + rng.randint(-12, 14)),
                      rng.randint(12, 20))
            for _ in range(9):
                _wrap(rng, tree, rng.randrange(BW), rng.randint(6, 10), rng.randint(70, 130))
        else:
            trunk, leaf = (20, 54, 60), (18, 70, 62)

            def trunk_draw(x, width):
                s.fill(trunk, (x, 0, width, BH))
                s.fill((28, 70, 74), (x + 2, 0, 2, BH))
                for _ in range(3):
                    my = rng.randint(70, 220)
                    s.fill((90, 220, 230), (x + rng.randint(0, width - 3), my, 3, 2))
            for x in (30, 150, 262, 398):
                _wrap(rng, trunk_draw, x + rng.randint(-10, 10), rng.randint(22, 34))

            def blob(x, y, r):
                C(s, leaf, (x, y), r)
            for _ in range(26):
                _wrap(rng, blob, rng.randrange(BW), rng.randint(-6, 34), rng.randint(16, 30))
            for _ in range(16):
                _wrap(rng, blob, rng.randrange(BW), rng.randint(258, 276), rng.randint(10, 20))
    elif theme == "volcano":
        if layer == 1:
            color = (64, 24, 36)

            def volcano(x, height):
                half = int(height * 0.9)
                P(s, color, [(x - half, BH), (x - 12, BH - height), (x + 12, BH - height), (x + half, BH)])
                s.fill((255, 140, 40), (x - 10, BH - height, 20, 3))
                L(s, (255, 110, 30), (x - 2, BH - height + 3), (x - 12, BH - height + 50), 2)
                L(s, (255, 110, 30), (x + 5, BH - height + 3), (x + 14, BH - height + 34), 2)
                for n in range(4):
                    C(s, (70, 44, 54), (x + n * 7 - 6, BH - height - 12 - n * 13), 10 + n * 2)
            _wrap(rng, volcano, 110, 170)
            _wrap(rng, volcano, 340, 130)
            s.fill(color, (0, 236, BW, 40))
        else:
            dark = (28, 14, 22)

            def spire(x, width, height):
                P(s, dark, [(x, BH), (x + width // 3, BH - height), (x + width // 2, BH - height + 12),
                            (x + width, BH)])
                L(s, (200, 80, 30), (x + width // 3, BH - height), (x + 1, BH - 2))
            for _ in range(11):
                _wrap(rng, spire, rng.randrange(BW), rng.randint(34, 70), rng.randint(50, 150))
            for _ in range(5):
                x = rng.randrange(BW - 30)
                s.fill((255, 120, 30), (x, 264, 26, 6)); s.fill((255, 210, 90), (x + 4, 264, 12, 2))
    elif theme == "ice":
        if layer == 1:
            def mountain(x, width, height):
                P(s, (150, 186, 226), [(x - width, BH), (x, BH - height), (x + width, BH)])
                P(s, (184, 210, 240), [(x - width, BH), (x, BH - height), (x - width // 4, BH)])
                cap = height // 3
                P(s, (255, 255, 255), [(x, BH - height), (x - width * cap // height, BH - height + cap),
                                       (x - 6, BH - height + cap - 8), (x + 4, BH - height + cap + 4),
                                       (x + width * cap // height, BH - height + cap)])
            for x, width, height in ((60, 120, 180), (210, 150, 220), (350, 110, 160), (450, 90, 130)):
                _wrap(rng, mountain, x, width, height)
        else:
            def pine(x, height):
                s.fill((90, 100, 130), (x - 2, BH - 30, 4, 22))
                for n in range(4):
                    width = 10 + n * 6
                    top = BH - 14 - height + n * height // 4
                    P(s, (126, 170, 214), [(x, top), (x - width, top + height // 3), (x + width, top + height // 3)])
                    P(s, (232, 244, 255), [(x, top), (x - width, top + height // 3), (x - width // 3, top + height // 4)])
            for _ in range(10):
                _wrap(rng, pine, rng.randrange(BW), rng.randint(60, 120))
            for x in range(BW):
                y = 252 + int(5 * math.sin(x / BW * math.tau * 3))
                s.fill((228, 242, 254), (x, y, 1, BH - y))
    else:  # castle
        if layer == 1:
            color = (38, 26, 66)
            s.fill(color, (0, 176, BW, BH - 176))
            for x in range(0, BW, 16):
                s.fill(color, (x, 168, 8, 8))

            def tower(x, width, height):
                s.fill(color, (x, BH - height, width, height))
                P(s, color, [(x - 4, BH - height), (x + width // 2, BH - height - 30), (x + width + 4, BH - height)])
                for n in range(3):
                    lit = (255, 190, 90) if (x + n) % 2 else (200, 110, 255)
                    s.fill(lit, (x + width // 2 - 2, BH - height + 14 + n * 30, 4, 7))
            for x, width, height in ((40, 30, 170), (160, 40, 210), (300, 28, 150), (410, 36, 190)):
                _wrap(rng, tower, x, width, height)
        else:
            dark, lighter = (18, 12, 34), (30, 22, 52)
            s.fill(dark, (0, 0, BW, 34))
            for x in range(0, BW, 120):
                E(s, (0, 0, 0, 0), (x + 14, 14, 92, 44))
                s.fill(dark, (x - 13, 0, 26, BH)); s.fill(lighter, (x - 9, 0, 4, BH))
                s.fill(dark, (x - 18, 30, 36, 8)); s.fill(dark, (x - 18, 250, 36, 20))
                s.fill((255, 170, 70), (x - 2, 120, 4, 6)); s.fill((255, 230, 150), (x - 1, 122, 2, 3))
                s.fill(lighter, (x - 4, 126, 8, 3))
                for y in range(40, 110, 6):
                    s.fill(lighter, (x + 60, y, 2, 4))
            s.fill(dark, (BW - 13, 0, 13, BH))
    return [pygame.transform.scale(s, (BW * 2, BH * 2))]


# =========================================================================== REGISTRO
GENERATORS = {}


def _register(key, count, function, *args):
    GENERATORS[key] = (count, function, args)


for _name, _count in (("idle", 4), ("walk", 6), ("run", 6), ("jump", 2), ("double_jump", 4),
                      ("fall", 2), ("attack", 3), ("hurt", 2), ("death", 6)):
    _register("player/" + _name, _count, _player, _name)
for _name, _function in (("slime", _slime), ("sprout", _sprout), ("imp", _imp), ("crawler", _crawler),
                         ("wolf", _wolf), ("icesprite", _icesprite), ("guard", _guard), ("eye", _eye)):
    _register("enemies/" + _name, 4, _function)
for _name, _function in (("guardian", _guardian), ("golem", _golem), ("dragon", _dragon),
                         ("mordrak", _mordrak)):
    _register("bosses/" + _name, 4, _function)
for _theme in THEMES:
    for _variant in range(3):
        _register(f"tiles/{_theme}_top{_variant}", 1, lambda t, v: [_tile(t, True, v)], _theme, _variant)
    for _variant in range(2):
        _register(f"tiles/{_theme}_inner{_variant}", 1, lambda t, v: [_tile(t, False, v)], _theme, _variant)
    _register(f"tiles/{_theme}_spike", 1, _spike, _theme)
    _register(f"tiles/{_theme}_liquid_top", 4, _liquid_top, _theme)
    _register(f"tiles/{_theme}_liquid", 1, _liquid_body, _theme)
    _register(f"tiles/{_theme}_platform", 1, _platform, _theme)
    for _index in range(4):
        _register(f"tiles/{_theme}_decor{_index}", 4 if (_theme, _index) == ("castle", 0) else 1,
                  _decor, _theme, _index)
    for _layer in range(3):
        _register(f"backgrounds/{_theme}_{_layer}", 1, _background, _theme, _layer)
_register("tiles/ice_slick", 1, _tile_slick)
_register("backgrounds/menu_0", 1, _background, "menu", 0)
_register("items/coin", 6, _coin)
_register("items/fragment", 4, lambda: [_fin(_fragment_shape(i)) for i in range(4)])
_register("items/checkpoint", 2, _checkpoint)
_register("items/potion", 2, _potion)
_register("fx/star_shot", 4, _star_shot)
_register("fx/fireball", 4, _fireball)
_register("fx/ice_shard", 2, _ice_shard)
_register("fx/dark_orb", 4, _dark_orb)
_register("fx/seed", 2, _seed)
_register("fx/rock", 2, _rock)
_register("fx/shockwave", 4, _shockwave)
_register("fx/icicle", 1, _icicle)
_register("fx/magma_drop", 2, _magma_drop)
_register("fx/flame_volcano", 3, _flame, "volcano")
_register("fx/flame_castle", 3, _flame, "castle")
_register("fx/vent_volcano", 1, _vent, "volcano")
_register("fx/vent_castle", 1, _vent, "castle")
_register("interface/heart", 1, _heart)
_register("interface/fragment_on", 1, lambda: [_fin(_fragment_shape(0))])
_register("interface/fragment_off", 1,
          lambda: [_fin(_silhouette(_fragment_shape(0), (58, 64, 92)))])
_register("interface/heart_star", 1, _heart_star)


def frame_count(key):
    return GENERATORS[key][0]


def generate(key):
    """Desenha o sprite pedido. Levanta KeyError se a chave não existir."""
    _count, function, args = GENERATORS[key]
    return function(*args)


def all_keys():
    return sorted(GENERATORS)
