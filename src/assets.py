"""Carregamento e cache de imagens, textos e brilhos.

Regra de carregamento de cada sprite (chave no formato "pasta/nome"):
  1. Se existir o arquivo assets/img/<chave>.png, ele é usado. O PNG é uma
     "tira" horizontal com todos os quadros da animação lado a lado.
  2. Se o arquivo não existir (ou estiver corrompido), o sprite é desenhado por
     código pelo módulo art.py. Assim o jogo nunca quebra por falta de imagem.

Os PNGs de assets/img/ foram gerados a partir de art.py por
tools/exportar_sprites.py; podem ser editados em qualquer editor de imagem.

Tudo é carregado uma única vez e guardado em cache.
"""
import pygame

from . import art
from . import settings as S

_frames = {}
_flipped = {}
_white = {}
_text = {}
_fonts = {}
_glow = {}
_COLORKEY = (255, 0, 255)


def _load_png(key):
    """Tenta ler a tira de quadros de um PNG. Devolve None se não existir."""
    path = S.IMAGES_DIR / (key + ".png")
    if not path.is_file():
        return None
    try:
        sheet = pygame.image.load(str(path))
    except (pygame.error, OSError):
        return None
    count = art.frame_count(key)
    width = sheet.get_width() // count
    height = sheet.get_height()
    if width <= 0:
        return None
    return [sheet.subsurface((i * width, 0, width, height)).copy() for i in range(count)]


def _prepare(key, surface):
    """Converte a imagem para o formato mais rápido de desenhar."""
    if key.startswith("backgrounds/"):
        if key.endswith("_0"):                      # céu: totalmente opaco
            return surface.convert()
        fast = pygame.Surface(surface.get_size()).convert()
        fast.fill(_COLORKEY)
        fast.blit(surface, (0, 0))
        fast.set_colorkey(_COLORKEY, pygame.RLEACCEL)   # transparência barata
        return fast
    return surface.convert_alpha()


def frames(key):
    """Lista de quadros (Surfaces) de um sprite."""
    result = _frames.get(key)
    if result is None:
        raw = _load_png(key) or art.generate(key)
        result = [_prepare(key, surface) for surface in raw]
        _frames[key] = result
    return result


def image(key, index=0):
    items = frames(key)
    return items[index % len(items)]


def flipped(key):
    """Mesmos quadros, espelhados horizontalmente (personagem olhando p/ esquerda)."""
    result = _flipped.get(key)
    if result is None:
        result = [pygame.transform.flip(surface, True, False) for surface in frames(key)]
        _flipped[key] = result
    return result


def white(surface):
    """Cópia esbranquiçada de um quadro (efeito de 'levou dano')."""
    result = _white.get(id(surface))
    if result is None:
        result = surface.copy()
        result.fill((170, 170, 170, 0), special_flags=pygame.BLEND_RGBA_ADD)
        _white[id(surface)] = result
    return result


def font(size):
    result = _fonts.get(size)
    if result is None:
        custom = S.FONTS_DIR / "fonte.ttf"       # opcional: fonte própria
        try:
            result = pygame.font.Font(str(custom) if custom.is_file() else None, size)
        except (pygame.error, OSError):
            result = pygame.font.Font(None, size)
        _fonts[size] = result
    return result


def text(message, size=20, color=S.WHITE, shadow=S.DARK, max_width=None):
    """Texto em estilo pixel, com sombra. O resultado fica em cache.

    max_width: se o texto passar dessa largura, é reduzido para caber.
    """
    key = (message, size, color, shadow, max_width)
    result = _text.get(key)
    if result is None:
        if len(_text) > 600:
            _text.clear()
        if size >= 24:      # títulos: fonte pequena ampliada 2x (visual de pixel art)
            small, zoom = font(size // 2 + 2), 2
        else:               # textos pequenos: tamanho real, para continuarem legíveis
            small, zoom = font(size + 4), 1
        base = small.render(message, False, color).convert_alpha()
        base = pygame.transform.scale(base, (base.get_width() * zoom, base.get_height() * zoom))
        if shadow is None:
            result = base.convert_alpha()
        else:
            dark = small.render(message, False, shadow).convert_alpha()
            dark = pygame.transform.scale(dark, (dark.get_width() * zoom, dark.get_height() * zoom))
            result = pygame.Surface((base.get_width() + 2, base.get_height() + 2), pygame.SRCALPHA)
            result.blit(dark, (2, 2))
            result.blit(base, (0, 0))
            result = result.convert_alpha()
        if max_width is not None and result.get_width() > max_width:
            height = max(1, result.get_height() * max_width // result.get_width())
            result = pygame.transform.scale(result, (max_width, height))
        _text[key] = result
    return result


def glow(radius, color):
    """Mancha de luz para desenhar com pygame.BLEND_RGB_ADD (efeito luminoso)."""
    key = (radius, color)
    result = _glow.get(key)
    if result is None:
        result = pygame.Surface((radius * 2, radius * 2)).convert()
        result.fill((0, 0, 0))
        for step in range(4, 0, -1):
            strength = (5 - step) / 9
            shade = tuple(int(channel * strength) for channel in color)
            pygame.draw.circle(result, shade, (radius, radius), radius * step // 4)
        _glow[key] = result
    return result


def draw_glow(target, center, radius, color):
    target.blit(glow(radius, color), (center[0] - radius, center[1] - radius),
                special_flags=pygame.BLEND_RGB_ADD)
