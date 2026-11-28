"""Configurações gerais do jogo.

Tudo o que é "número mágico" (tamanho da tela, física, vida, velocidades)
fica aqui, para ser fácil de ajustar sem procurar pelo código.
"""
import sys
from pathlib import Path

# --------------------------------------------------------------------------- tela
TITLE = "A Jornada de Léo - O Guardião das Estrelas"
WIDTH, HEIGHT = 960, 540          # resolução interna (o jogo é desenhado aqui)
WINDOW_SIZE = (1280, 720)         # tamanho inicial da janela (a imagem é ampliada)
FPS = 60
TILE = 32                         # tamanho de um bloco do cenário, em pixels

# Verdadeiro quando o jogo roda dentro do navegador (versão web feita com pygbag)
WEB = sys.platform == "emscripten"

# --------------------------------------------------------------------------- pastas
if getattr(sys, "frozen", False):
    # jogo empacotado como .exe: assets/ e levels/ ficam ao lado do executável
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent.parent
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "img"                  # sprites, cenários e interface (PNG)
MUSIC_DIR = ASSETS_DIR / "sons" / "musicas"       # trilhas em loop (OGG)
EFFECTS_DIR = ASSETS_DIR / "sons" / "efeitos"     # efeitos sonoros (OGG)
FONTS_DIR = ASSETS_DIR / "fonts"
LEVELS_DIR = BASE_DIR / "levels"
SAVE_DIR = BASE_DIR / "dados"

# --------------------------------------------------------------------------- física do jogador
GRAVITY = 0.55
MAX_FALL_SPEED = 13.0
WALK_SPEED = 3.4
RUN_SPEED = 5.4
ACCEL = 0.6                # aceleração no chão normal
FRICTION = 0.5
ICE_ACCEL = 0.10           # no gelo o personagem demora a acelerar...
ICE_FRICTION = 0.035       # ...e a parar (escorrega)
JUMP_SPEED = 11.5          # altura do primeiro salto (maior = mais alto)
DOUBLE_JUMP_SPEED = 10.0   # altura do salto duplo
COYOTE_FRAMES = 6          # tolerância para pular logo após sair da borda
JUMP_BUFFER_FRAMES = 7     # tolerância para apertar pulo um pouco antes de tocar o chão

# --------------------------------------------------------------------------- combate
PLAYER_MAX_HP = 100
INVULNERABLE_FRAMES = 70   # tempo de invencibilidade após levar dano
SHOOT_COOLDOWN = 16        # intervalo entre disparos (em quadros)
SHOT_SPEED = 9.0
SHOT_DAMAGE = 10
SHOT_LIFE = 55             # alcance do disparo (em quadros)
SPIKE_DAMAGE = 20
COIN_SCORE = 10
POTION_HEAL = 35

# --------------------------------------------------------------------------- fases
LEVELS = [
    {"id": "forest", "file": "forest.json", "name": "Floresta Encantada", "music": "forest"},
    {"id": "volcano", "file": "volcano.json", "name": "Montanha de Fogo", "music": "volcano"},
    {"id": "ice", "file": "ice.json", "name": "Reino Congelado", "music": "ice"},
    {"id": "castle", "file": "castle.json", "name": "Castelo das Sombras", "music": "castle"},
]

# --------------------------------------------------------------------------- cores
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK = (20, 16, 36)
GOLD = (255, 214, 90)
CYAN = (130, 230, 255)
RED = (235, 70, 80)
GREEN = (110, 220, 120)
PURPLE = (200, 120, 255)
GRAY = (150, 150, 170)

# --------------------------------------------------------------------------- créditos
# Preencha aqui os nomes que aparecem na tela de CRÉDITOS.
CREDITS = [
    ("Grupo G14", "Arthur, Murilo, Heitor, João Vitor, Diogo e Felipe"),
    ("Curso", "Engenharia de Software"),
    ("Instituição", "Universidade São Judas Tadeu"),
    ("Professor", "Fabio Tadeu Doro"),
    ("Tecnologias", "Python 3 e Pygame-ce"),
    ("Arte e trilha sonora", "Geradas por código (originais)"),
    ("Uso de IA", "Claude (Anthropic) - detalhes no README"),
]
