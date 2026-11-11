"""Gera os arquivos levels/*.json das quatro fases.

As fases são descritas aqui com comandos simples (chão, buraco, plataforma,
inimigo...). Para alterar uma fase, edite a função dela e execute:

    python tools/gerar_fases.py

Coordenadas em blocos (1 bloco = 32 pixels). A fase tem 17 linhas de altura;
a linha 13 é o nível normal do chão. Linhas menores ficam mais ALTO na tela.
"""
import json
from pathlib import Path

LEVELS_DIR = Path(__file__).resolve().parent.parent / "levels"
H = 17      # altura da fase em blocos
G = 13      # linha do chão padrão
SOLID = "#I"


class Builder:
    def __init__(self, name, theme, width):
        self.name, self.theme, self.width = name, theme, width
        self.grid = [["."] * width for _ in range(H)]
        self.objects = []
        self.start_at = (3, G)
        self.arena = None
        self.boss = None

    # ---------------------------------------------------------------- terreno
    def ground(self, x0, x1, top=G, slick=False):
        """Chão do bloco x0 ao x1 (inclusive). slick=True cria gelo escorregadio."""
        for x in range(x0, x1 + 1):
            for y in range(top, H):
                self.grid[y][x] = "#"
            if slick:
                self.grid[top][x] = "I"

    def block(self, x0, y0, x1, y1, char="#"):
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                self.grid[y][x] = char

    def plat(self, x0, x1, y, slick=False):
        """Plataforma fixa de 1 bloco de espessura."""
        self.block(x0, y, x1, y, "I" if slick else "#")

    def spikes(self, x0, x1, y=G - 1):
        self.block(x0, y, x1, y, "^")

    def liquid(self, x0, x1, top=G + 1):
        """Lava / água gelada / energia sombria no fundo de um buraco."""
        self.block(x0, top, x1, H - 1, "~")

    def top(self, x):
        """Linha do chão na coluna x (ignora tetos nas 4 primeiras linhas)."""
        for y in range(4, H):
            if self.grid[y][x] in SOLID:
                return y
        raise ValueError(f"{self.name}: não há chão na coluna {x}")

    # ---------------------------------------------------------------- objetos
    def add(self, kind, x, y, **extra):
        self.objects.append({"type": kind, "x": x, "y": y, **extra})

    def coins(self, x0, x1, y):
        for x in range(x0, x1 + 1):
            self.add("coin", x, y)

    def coin_arc(self, x0, y, count=4):
        """Arco de moedas (bom para marcar o caminho de um pulo)."""
        for index in range(count):
            edge = index in (0, count - 1)
            self.add("coin", x0 + index, y + (1 if edge else 0))

    def potion(self, x, y=None):
        self.add("potion", x, (self.top(x) - 1) if y is None else y)

    def checkpoint(self, x):
        self.add("checkpoint", x, self.top(x))

    def enemy(self, kind, x, y=None):
        """Inimigo de chão (y automático) ou voador (informe a linha y)."""
        self.add(kind, x, self.top(x) if y is None else y)

    def moving(self, x, y, dx=0, dy=0, w=3, speed=0.02, phase=0.0):
        self.add("platform", x, y, w=w, dx=dx, dy=dy, speed=speed, phase=phase)

    def flame(self, x, period=200, offset=0):
        self.add("flame", x, self.top(x), period=period, offset=offset)

    def rocks(self, x, period=150, offset=0):
        self.add("rocks", x, 0, period=period, offset=offset)

    def stalactite(self, x, y=4):
        self.add("stalactite", x, y)

    def set_boss(self, kind, x, arena_start):
        self.arena = [arena_start, self.width]
        self.boss = {"type": kind, "x": x, "y": self.top(x)}

    # ---------------------------------------------------------------- saída
    def check(self):
        """Confere erros comuns de montagem antes de salvar."""
        grid = self.grid
        assert self.arena[1] - self.arena[0] == 30, "a arena precisa ter 30 blocos (uma tela)"
        for x in range(self.arena[0], self.arena[1]):
            assert grid[G][x] == "#", f"{self.name}: arena sem chão na coluna {x}"
        ground_kinds = ("checkpoint", "slime", "sprout", "crawler", "wolf", "guard", "flame")
        for item in self.objects:
            x, y = int(item["x"]), int(item["y"])
            if item["type"] in ground_kinds:
                assert grid[y][x] in SOLID and grid[y - 1][x] == ".", \
                    f"{self.name}: {item['type']} em ({x},{y}) não está sobre o chão"
            elif item["type"] in ("coin", "potion"):
                assert grid[y][x] == ".", f"{self.name}: {item['type']} dentro de bloco em ({x},{y})"
        sx, sy = self.start_at
        assert grid[sy][sx] in SOLID and grid[sy - 1][sx] == "."

    def save(self, filename):
        self.check()
        data = {
            "name": self.name,
            "theme": self.theme,
            "start": list(self.start_at),
            "arena": self.arena,
            "boss": self.boss,
            "tiles": ["".join(row) for row in self.grid],
            "objects": self.objects,
        }
        LEVELS_DIR.mkdir(exist_ok=True)
        with open(LEVELS_DIR / filename, "w", encoding="utf-8") as handle:
            handle.write("{\n")
            for key in ("name", "theme", "start", "arena", "boss"):
                handle.write(f'  "{key}": {json.dumps(data[key], ensure_ascii=False)},\n')
            handle.write('  "tiles": [\n')
            handle.write(",\n".join(f'    "{row}"' for row in data["tiles"]))
            handle.write('\n  ],\n  "objects": [\n')
            handle.write(",\n".join("    " + json.dumps(item) for item in self.objects))
            handle.write("\n  ]\n}\n")
        coins = sum(1 for item in self.objects if item["type"] == "coin")
        print(f"{filename}: {self.width} blocos, {len(self.objects)} objetos, {coins} moedas")


# =========================================================================== FASE 1
def forest():
    b = Builder("Floresta Encantada", "forest", 214)
    b.ground(0, 24)
    b.coins(8, 12, 11)
    b.enemy("slime", 16)
    b.plat(18, 21, 10); b.coins(18, 21, 9)
    # buraco 25-27
    b.coin_arc(24, 9, 5)
    b.ground(28, 44)
    b.enemy("sprout", 33)
    b.spikes(38, 39)
    b.coin_arc(37, 9, 4)
    b.ground(45, 58, top=11)                       # degrau
    b.coins(47, 50, 9)
    b.enemy("slime", 53)
    # buraco 59-64 com uma pequena plataforma no meio
    b.plat(61, 62, 11); b.coins(61, 62, 9)
    b.ground(65, 88)
    b.checkpoint(67)
    b.enemy("slime", 72)
    b.plat(74, 76, 10); b.coins(74, 76, 9)
    b.plat(79, 82, 7); b.coins(79, 81, 6); b.potion(82, 6)     # área alta, difícil de alcançar
    b.enemy("sprout", 84)
    # buraco 89-92
    b.coin_arc(88, 9, 6)
    b.ground(93, 112)
    b.spikes(98, 100)
    b.plat(97, 101, 9); b.coins(97, 101, 8)
    b.enemy("sprout", 105)
    b.enemy("slime", 110)
    # buraco 113-120 com duas plataformas suspensas
    b.plat(114, 115, 12); b.coins(114, 115, 10)
    b.plat(118, 119, 11); b.coins(118, 119, 9)
    b.ground(121, 138, top=11)
    b.enemy("sprout", 126)
    b.coins(128, 131, 9)
    b.enemy("slime", 134)
    # buraco 139-143
    b.coin_arc(139, 9, 5)
    b.ground(144, 164)
    b.checkpoint(146)
    b.enemy("slime", 151)
    b.spikes(155, 156)
    b.coin_arc(154, 9, 4)
    b.enemy("sprout", 160)
    # buraco 165-168
    b.ground(169, 213)
    b.coins(171, 174, 11)
    b.potion(176)
    b.checkpoint(180)
    b.set_boss("guardian", 204, 184)
    b.save("forest.json")


# =========================================================================== FASE 2
def volcano():
    b = Builder("Montanha de Fogo", "volcano", 230)
    b.ground(0, 20)
    b.coins(7, 11, 11)
    b.enemy("crawler", 15)
    b.liquid(21, 25)                               # rio de lava
    b.coin_arc(21, 9, 5)
    b.ground(26, 40)
    b.rocks(30, 160)
    b.enemy("imp", 33, 8)
    b.flame(36)
    b.coins(37, 39, 11)
    b.liquid(41, 50)                               # lava larga: plataforma móvel
    b.moving(42, 12, dx=5)
    b.coins(44, 47, 9)
    b.ground(51, 66, top=12)
    b.checkpoint(53)
    b.enemy("crawler", 58)
    b.rocks(61, 150, 60)
    b.flame(64, 200, 100)
    b.liquid(67, 71)
    b.coin_arc(67, 8, 5)
    b.ground(72, 90)
    b.plat(75, 78, 9); b.coins(75, 78, 8)
    b.enemy("imp", 77, 5)
    b.spikes(81, 82)
    b.enemy("crawler", 86)
    b.liquid(91, 98)
    b.moving(92, 12, dx=3)
    b.coins(93, 96, 9)
    b.ground(99, 118)
    b.checkpoint(101)
    b.rocks(105, 140)
    b.enemy("crawler", 108)
    b.rocks(112, 140, 70)
    b.enemy("imp", 115, 8)
    b.ground(119, 126, top=11)                     # escadaria de pedra
    b.flame(123)
    b.ground(127, 134, top=9)
    b.coins(128, 132, 7)
    b.enemy("imp", 131, 4)
    b.liquid(135, 142)                             # plataforma que sobe e desce
    b.moving(137, 10, dy=3)
    b.coins(137, 139, 7)
    b.ground(143, 165, top=12)
    b.checkpoint(145)
    b.enemy("crawler", 150)
    b.rocks(153, 150)
    b.spikes(155, 156, 11)
    b.enemy("crawler", 160)
    b.flame(163, 200, 60)
    b.liquid(166, 170)
    b.coin_arc(166, 8, 5)
    b.ground(171, 229)
    b.coins(173, 176, 11)
    b.rocks(180, 150, 30)
    b.rocks(186, 150, 100)
    b.potion(190)
    b.checkpoint(195)
    b.set_boss("golem", 220, 200)
    b.save("volcano.json")


# =========================================================================== FASE 3
def ice():
    b = Builder("Reino Congelado", "ice", 236)
    b.ground(0, 18)
    b.coins(7, 11, 11)
    b.ground(19, 34, slick=True)                   # primeiro lago congelado
    b.coins(22, 26, 11)
    b.enemy("wolf", 30)
    # buraco 35-38 com água gelada
    b.liquid(35, 38)
    b.coin_arc(35, 9, 4)
    b.ground(39, 58)
    b.block(42, 0, 56, 3)                          # teto de caverna com estalactites
    for x in (45, 49, 53):
        b.stalactite(x)
    b.enemy("icesprite", 50, 8)
    b.coins(46, 52, 11)
    b.ground(59, 72, top=11, slick=True)
    b.enemy("wolf", 66)
    b.liquid(73, 78)
    b.plat(75, 76, 11, slick=True); b.coins(75, 76, 9)
    b.ground(79, 100)
    b.checkpoint(81)
    b.block(84, 0, 98, 3)
    for x in (86, 90, 96):
        b.stalactite(x)
    b.enemy("wolf", 88)
    b.spikes(92, 93)
    b.enemy("icesprite", 95, 8)
    b.liquid(101, 108)
    b.moving(102, 12, dx=3)
    b.coins(103, 106, 9)
    b.ground(109, 117, slick=True)
    b.enemy("wolf", 113)
    b.ground(118, 128, top=11, slick=True)
    b.coins(120, 125, 9)
    b.enemy("icesprite", 123, 6)
    # buraco 129-133
    b.coin_arc(129, 8, 5)
    b.ground(134, 156)
    b.checkpoint(136)
    b.block(140, 0, 154, 3)
    for x in (143, 147, 151):
        b.stalactite(x)
    b.enemy("wolf", 142)
    b.enemy("wolf", 150)
    b.coins(144, 150, 11)
    b.liquid(157, 162)
    b.plat(159, 160, 12, slick=True); b.coins(159, 160, 10)
    b.ground(163, 180, top=12, slick=True)
    b.enemy("icesprite", 168, 7)
    b.enemy("wolf", 174)
    # buraco 181-184
    b.coin_arc(181, 8, 4)
    b.ground(185, 235)
    b.coins(187, 190, 11)
    b.potion(193)
    b.checkpoint(200)
    b.plat(211, 214, 9); b.plat(227, 230, 9)       # apoios para alcançar o dragão
    b.set_boss("dragon", 224, 206)
    b.save("ice.json")


# =========================================================================== FASE 4
def castle():
    b = Builder("Castelo das Sombras", "castle", 250)
    b.ground(0, 22)
    b.coins(6, 10, 11)
    b.enemy("guard", 15)
    b.flame(19)
    # fosso 23-26
    b.liquid(23, 26, top=15)
    b.coin_arc(23, 9, 4)
    b.ground(27, 44)
    b.enemy("eye", 33, 8)
    b.spikes(37, 38)
    b.coin_arc(36, 9, 4)
    b.enemy("guard", 41)
    b.liquid(45, 53, top=15)                       # fosso largo: plataforma móvel
    b.moving(46, 12, dx=4)
    b.coins(48, 51, 9)
    b.ground(54, 70, top=11)
    b.checkpoint(56)
    b.enemy("sprout", 61)
    b.flame(64)
    b.enemy("wolf", 67)
    b.ground(71, 80, top=9)
    b.coins(72, 78, 7)
    b.enemy("eye", 75, 4)
    b.liquid(81, 88, top=15)                       # elevador
    b.moving(83, 9, dy=4)
    b.ground(89, 112)
    b.enemy("guard", 94)
    b.flame(97)
    b.plat(98, 101, 9); b.coins(98, 101, 8)
    b.enemy("crawler", 101)
    b.spikes(104, 105)
    b.enemy("imp", 107, 8)
    b.flame(109, 200, 100)
    # fosso 113-117
    b.coin_arc(113, 8, 5)
    b.ground(118, 140)
    b.checkpoint(120)
    b.flame(123)
    b.enemy("guard", 126)
    b.spikes(129, 130)
    b.enemy("eye", 131, 7)
    b.enemy("guard", 134)
    b.flame(137, 200, 100)
    b.liquid(141, 152, top=15)                     # fosso com plataforma e pilar
    b.moving(142, 12, dx=2)
    b.ground(147, 148, top=12)
    b.coins(143, 146, 9)
    b.coin_arc(149, 8, 4)
    b.ground(153, 175, top=12)
    b.checkpoint(155)
    b.enemy("wolf", 160)
    b.flame(163)
    b.enemy("guard", 167)
    b.enemy("eye", 170, 6)
    b.flame(172, 200, 100)
    # fosso 176-180
    b.coin_arc(176, 8, 5)
    b.ground(181, 249)
    b.enemy("guard", 187)
    b.enemy("eye", 192, 8)
    b.coins(196, 200, 11)
    b.potion(204)
    b.checkpoint(212)
    b.plat(224, 227, 9); b.plat(241, 244, 9)       # apoios para desviar dos pilares
    b.set_boss("mordrak", 236, 220)
    b.save("castle.json")


if __name__ == "__main__":
    forest()
    volcano()
    ice()
    castle()
