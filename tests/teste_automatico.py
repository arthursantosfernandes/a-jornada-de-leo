"""Teste automático do jogo (sem abrir janela e sem som).

Um "bot" joga as quatro fases do início ao fim e o script confere menus,
colisões, dano, moedas, fragmentos, chefes, salvamento e telas finais.

    python tests/teste_automatico.py

O progresso de teste é gravado em uma pasta temporária: o seu save não é alterado.
"""
import os
import sys
import tempfile
import time
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pygame  # noqa: E402

from src import art, save_system  # noqa: E402
from src import settings as S  # noqa: E402
from src.game import Game  # noqa: E402
from src.player import InputState  # noqa: E402

T = S.TILE
results = []


def check(condition, message):
    results.append((bool(condition), message))
    print(("  [ok]   " if condition else "  [FALHA] ") + message)


def press(game, key, frames=2):
    """Simula o toque de uma tecla e avança alguns quadros."""
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))
    for _ in range(frames):
        game.frame()


# =========================================================================== bot
def next_landing(level, pixel_x):
    """Primeiro chão à frente: (x em pixels, altura do topo em pixels)."""
    first = int(pixel_x) // T + 1
    for column in range(first, min(first + 10, level.cols)):
        for row in range(4, level.rows):
            if level.solid_at(column, row) and not level.solid_at(column, row - 1):
                return column * T, row * T
    return None


def make_bot():
    state = {"frame": 0}

    def bot(level):
        state["frame"] += 1
        frame = state["frame"]
        player = level.player
        rect = player.rect
        inp = InputState(shoot=True, jump_held=True)
        boss = level.boss

        if level.fragment is not None:                       # vai buscar o fragmento
            dx = level.fragment.rect.centerx - rect.centerx
            inp.right, inp.left = dx > 6, dx < -6
            inp.jump_pressed = player.on_ground and abs(dx) < 40 and frame % 30 == 0
            return inp
        if boss is None or level.complete_timer:
            return inp
        if level.fight:                                      # luta contra o chefe
            dx = boss.rect.centerx - rect.centerx
            toward = 1 if dx > 0 else -1
            move = toward if (abs(dx) > 260 or frame % 12 == 0) else 0
            inp.right, inp.left = move > 0, move < 0
            if player.on_ground and frame % 45 == 0:
                inp.jump_pressed = True
            elif not player.on_ground and player.can_double_jump and -1 < player.vy < 1:
                inp.jump_pressed = True
            return inp

        # ---------------- travessia da fase
        foot = rect.bottom // T
        platform = player.platform
        if player.on_ground and platform is not None:        # em cima de plataforma móvel
            landing = next_landing(level, rect.right)
            reachable = landing is not None and landing[0] - rect.right < 3.5 * T \
                and landing[1] >= rect.bottom - 3.5 * T
            if rect.right + 10 < platform.rect.right:
                inp.right = True
            elif reachable:
                inp.right = True
                inp.jump_pressed = True
            return inp
        if player.on_ground:
            inp.right = True
            ahead = (rect.right + 10) // T
            if level.solid_at(ahead, foot - 1):              # degrau ou parede
                inp.jump_pressed = True
            elif level.tile_at((rect.right + 24) // T, foot - 1) == "^":
                inp.jump_pressed = True                      # espinhos
            elif not any(level.solid_at(ahead, row) for row in range(foot, foot + 3)):
                landing = next_landing(level, rect.right)
                target = None
                for candidate in level.platforms:
                    gap = candidate.rect.left - rect.right
                    if -T < gap < 9 * T and (landing is None or candidate.rect.left < landing[0] + T * 6):
                        if candidate.base_x + max(0, candidate.range_x) + candidate.rect.width > rect.right:
                            target = candidate
                            break
                if target is not None:
                    gap = target.rect.left - rect.right
                    height_ok = rect.bottom - 3 * T <= target.rect.top <= rect.bottom + 6 * T
                    if gap < 2.5 * T and height_ok:
                        inp.jump_pressed = True
                    else:
                        inp.right = False                    # espera a plataforma chegar
                else:
                    inp.jump_pressed = True
            return inp
        # no ar
        inp.right = True
        for candidate in level.platforms:
            if candidate.rect.left + 12 <= rect.centerx <= candidate.rect.right - 12 \
                    and candidate.rect.top >= rect.bottom:
                inp.right = False                            # já está sobre a plataforma: só desce
                return inp
        if player.vy > 1.5 and player.can_double_jump:
            below = any(level.solid_at(column, row)
                        for column in (rect.left // T, (rect.right - 1) // T)
                        for row in range(rect.bottom // T, level.rows))
            if not below:
                inp.jump_pressed = True                      # salto duplo para alcançar o outro lado
        return inp

    return bot


# =========================================================================== testes
def test_assets():
    print("\n== Arte e arquivos ==")
    errors = []
    for key in art.all_keys():
        try:
            frames = art.generate(key)
            if len(frames) != art.frame_count(key):
                errors.append(key)
        except Exception as error:                           # noqa: BLE001
            errors.append(f"{key}: {error}")
    check(not errors, f"{len(art.all_keys())} sprites gerados sem erro {errors[:3] if errors else ''}")
    missing = [info["file"] for info in S.LEVELS if not (S.LEVELS_DIR / info["file"]).is_file()]
    check(not missing, "os quatro arquivos de fase existem")
    music = [name for name in ("menu", "forest", "volcano", "ice", "castle", "boss", "ending")
             if not any((S.MUSIC_DIR / (name + ext)).is_file() for ext in (".ogg", ".wav"))]
    check(not music, f"todas as músicas existem {music}")


def test_menus(game):
    print("\n== Menus ==")
    game.frame()
    check(type(game.screen).__name__ == "MainMenu", "o jogo abre no menu principal")
    press(game, pygame.K_DOWN)                               # CONTINUAR está desabilitado: pula
    check(game.screen.options[game.screen.selected][0] == "help", "opção desabilitada é pulada")
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "HowToPlayScreen", "COMO JOGAR explica os controles")
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "MainMenu", "COMO JOGAR volta ao menu")
    press(game, pygame.K_DOWN)
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "SettingsScreen", "CONFIGURAÇÕES abre")
    before = game.audio.music_volume
    press(game, pygame.K_LEFT)
    check(abs(game.audio.music_volume - (before - 0.1)) < 0.01, "volume da música ajustável")
    press(game, pygame.K_RIGHT)
    press(game, pygame.K_m)
    check(game.audio.muted, "tecla M silencia o áudio")
    press(game, pygame.K_m)
    press(game, pygame.K_ESCAPE)
    press(game, pygame.K_DOWN)
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "CreditsScreen", "CRÉDITOS abre")
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "MainMenu", "volta ao menu")
    game.screen.selected = 0
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "StoryScreen", "NOVO JOGO mostra a história")
    press(game, pygame.K_RETURN)
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "HowToPlayScreen", "os controles aparecem antes da fase 1")
    press(game, pygame.K_RETURN)
    check(game.level is not None and game.level.index == 0, "a primeira fase começa")


def test_mechanics(game):
    print("\n== Mecânicas (fase 1) ==")
    level = game.level
    player = level.player
    idle = InputState()
    enemies, level.enemies = level.enemies, []               # sem inimigos nos testes de movimento
    game.input_override = lambda _level: idle
    for _ in range(30):
        game.frame()
    ground = player.rect.bottom
    check(player.on_ground and ground == 13 * T, "gravidade e colisão com o chão")

    start_x = player.rect.x
    game.input_override = lambda _level: InputState(right=True)
    for _ in range(30):
        game.frame()
    walked = player.rect.x - start_x
    check(walked > 60, f"caminha para a direita ({walked} px em 30 quadros)")
    start_x = player.rect.x
    game.input_override = lambda _level: InputState(right=True, run=True)
    for _ in range(30):
        game.frame()
    check(player.rect.x - start_x > walked, "corre mais rápido com Shift")

    # salto simples e salto duplo
    heights = []
    for presses in (1, 2, 3):
        game.input_override = lambda _level: idle
        for _ in range(40):
            game.frame()
        frames_list = [0, 20, 30][:presses]
        top = player.rect.bottom
        for frame in range(90):
            pressed = frame in frames_list
            game.input_override = lambda _level, p=pressed: InputState(jump_pressed=p, jump_held=True)
            game.frame()
            top = min(top, player.rect.bottom)
        heights.append(ground - top)
    check(heights[0] > 100, f"pulo simples (altura {heights[0]} px)")
    check(heights[1] > heights[0] + 40, f"salto duplo sobe mais (altura {heights[1]} px)")
    check(heights[2] == heights[1], "não existe terceiro salto no ar")
    check(player.on_ground and player.can_double_jump, "salto duplo é restaurado ao tocar o chão")

    # ataque
    game.input_override = lambda _level: InputState(shoot=True)
    for _ in range(40):
        game.frame()
    fired = sum(1 for shot in level.projectiles if shot.friendly)
    check(0 < fired <= 3, f"disparo com intervalo entre ataques ({fired} projéteis em 40 quadros)")
    for _ in range(80):
        level.update(idle)
    check(not any(shot.friendly for shot in level.projectiles), "projéteis somem ao sair do alcance")

    # dano de inimigo
    level.enemies = enemies
    enemy = level.enemies[0]
    hp_enemy = enemy.hp
    player.place(enemy.rect.centerx - 120, enemy.rect.bottom)
    level.camera.snap_to(player.rect)
    game.input_override = lambda _level: InputState(shoot=True)
    for _ in range(25):
        game.frame()
    check(enemy.hp < hp_enemy or not enemy.alive, "a rajada estelar fere o inimigo")
    target = next(e for e in level.enemies if e.alive)
    player.place(target.rect.centerx, target.rect.bottom)
    player.invulnerable = 0
    game.input_override = lambda _level: idle
    for _ in range(5):
        game.frame()
    check(player.hp < player.max_hp, f"inimigos causam dano (vida {player.hp})")

    # moedas
    coins_before = game.progress["coins"]
    coin = level.coins[0]
    player.place(coin.rect.centerx, coin.rect.bottom + 10)
    for _ in range(3):
        game.frame()
    check(game.progress["coins"] == coins_before + 1 and coin.uid in level.collected,
          "moeda coletada some e aumenta o contador")

    # espinhos
    spike = next(((x, y) for y, row in enumerate(level.grid) for x, c in enumerate(row) if c == "^"))
    player.place(spike[0] * T + 16, spike[1] * T + 30)
    player.invulnerable = 0
    hp = player.hp
    for _ in range(3):
        game.frame()
    check(player.hp == hp - S.SPIKE_DAMAGE, "espinhos causam dano")

    # ponto de controle, queda no buraco, derrota e nova tentativa
    point = level.checkpoints[0]
    player.place(point.x, point.ground_y)
    for _ in range(3):
        game.frame()
    check(point.active and save_system.load_progress()["checkpoint"] == 0,
          "ponto de controle ativa e salva o progresso")
    deaths = game.progress["deaths"]
    player.place(26 * T, 13 * T)                             # dentro do primeiro buraco
    for _ in range(200):
        game.frame()
        if type(game.screen).__name__ == "GameOverScreen":
            break
    check(type(game.screen).__name__ == "GameOverScreen" and game.progress["deaths"] == deaths + 1,
          "cair no buraco leva à tela de derrota")
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "PlayScreen" and player.alive and player.hp == player.max_hp
          and abs(player.rect.centerx - point.x) < 4, "TENTAR NOVAMENTE volta ao ponto de controle")
    check(coin.uid in level.collected, "moedas coletadas não reaparecem após morrer")

    # pausa
    press(game, pygame.K_ESCAPE)
    check(type(game.screen).__name__ == "PauseScreen", "ESC pausa o jogo")
    tick = level.tick
    for _ in range(5):
        game.frame()
    check(level.tick == tick, "a fase fica congelada durante a pausa")
    press(game, pygame.K_ESCAPE)
    check(type(game.screen).__name__ == "PlayScreen", "ESC retoma o jogo")

    # continuar a partir do save
    saved = save_system.load_progress()
    game.go_to_menu()
    game.frame()
    check(game.screen.has_save, "CONTINUAR fica disponível com progresso salvo")
    game.continue_game()
    game.frame()
    check(game.level.index == 0 and game.level.checkpoint_index == 0
          and coin.uid not in [c.uid for c in game.level.coins] and game.progress["coins"] == saved["coins"],
          "CONTINUAR restaura fase, ponto de controle e moedas")


def play_level(game, index, limit=60 * 60 * 6):
    """O bot joga a fase inteira. Devolve True se a fase foi concluída."""
    name = S.LEVELS[index]["name"]
    print(f"\n== Fase {index + 1}: {name} ==")
    game.begin_level(index)
    level = game.level
    boss_name, boss_hp = level.boss.NAME, level.boss.MAX_HP
    game.god_mode = True
    game.input_override = make_bot()
    coins_start = game.progress["coins"]
    best_x, stalled, frames = 0, 0, 0
    reached_boss = boss_dead = False
    draw_every = 240
    started = time.perf_counter()
    while frames < limit:
        frames += 1
        if frames % draw_every == 0:
            game.frame()                                     # quadro completo (com desenho)
        else:
            game.screen.update()                             # só a lógica (mais rápido)
        if game.level is not level:
            break
        if type(game.screen).__name__ == "GameOverScreen":
            player = level.player.rect
            check(False, f"o bot morreu em x={player.centerx // T}, y={player.bottom // T}")
            return False
        if level.fight:
            reached_boss = True
        if level.boss is None:
            boss_dead = True
        x = level.player.rect.centerx
        if x > best_x + 4 or level.fight or level.boss is None:
            best_x, stalled = max(best_x, x), 0
        else:
            stalled += 1
            if stalled > 900:
                check(False, f"o bot ficou preso em x={x // T} (bloco), y={level.player.rect.bottom // T}")
                return False
    elapsed = time.perf_counter() - started
    check(reached_boss, "o caminho até a arena do chefe é transponível")
    check(boss_dead, f"{boss_name} ({boss_hp} de vida) pode ser derrotado")
    check(game.level is not level, f"fase concluída em {frames / 60:.0f} s de jogo")
    check(game.progress["coins"] > coins_start, f"moedas coletadas no caminho: {game.progress['coins'] - coins_start}")
    if index < 3:
        check(game.progress["fragments"] == index + 1, f"fragmento {index + 1} registrado no progresso")
        check(type(game.screen).__name__ == "LevelCompleteScreen", "tela de fase concluída")
        check(save_system.load_progress()["level"] == index + 1, "progresso salvo aponta para a próxima fase")
        game.frame()
    else:
        check(type(game.screen).__name__ == "EndingScreen", "sequência final após derrotar Mordrak")
    print(f"  (simulação: {frames} quadros em {elapsed:.1f} s)")
    game.god_mode = False
    game.input_override = None
    return True


def test_boss_damage(game):
    """Sem modo invencível: os chefes realmente ferem o jogador parado."""
    print("\n== Chefes causam dano ==")
    for index in range(4):
        game.begin_level(index)
        level = game.level
        level.player.place(level.arena[0] + 12 * T, level.boss_ground)
        game.input_override = lambda _level: InputState()
        hurt = False
        for _ in range(60 * 60):
            game.screen.update()
            if level.player.hp < level.player.max_hp or not level.player.alive:
                hurt = True
                break
        check(hurt, f"{level.boss.NAME if level.boss else 'chefe'} causa dano ao jogador")
    game.input_override = None


def test_ending(game):
    print("\n== Final ==")
    for _ in range(10):
        game.frame()
    press(game, pygame.K_RETURN)
    for _ in range(80):
        game.frame()
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "VictoryScreen", "tela de vitória final")
    check(not save_system.has_save(), "o save é encerrado ao zerar o jogo")
    press(game, pygame.K_RETURN)
    check(type(game.screen).__name__ == "MainMenu", "volta ao menu principal")


def test_missing_audio(game):
    print("\n== Áudio ausente ==")
    try:
        game.audio.play("som_que_nao_existe")
        game.audio.play_music("musica_que_nao_existe")
        game.frame()
        check(True, "o jogo continua funcionando sem os arquivos de áudio")
    except Exception as error:                               # noqa: BLE001
        check(False, f"erro com áudio ausente: {error}")


def test_performance(game):
    print("\n== Desempenho ==")
    for index in range(4):
        game.begin_level(index)
        game.input_override = make_bot()
        game.god_mode = True
        for _ in range(120):
            game.frame()
        started = time.perf_counter()
        count = 300
        for _ in range(count):
            game.frame()
        per_frame = (time.perf_counter() - started) / count * 1000
        check(per_frame < 16.6, f"{S.LEVELS[index]['name']}: {per_frame:.2f} ms por quadro "
                                f"(limite para 60 FPS: 16,6 ms)")
    game.god_mode = False
    game.input_override = None


def main():
    temp = Path(tempfile.mkdtemp(prefix="leo_teste_"))
    S.SAVE_DIR = temp
    save_system.PROGRESS_FILE = temp / "progresso.json"
    save_system.CONFIG_FILE = temp / "config.json"
    game = Game()
    test_assets()
    test_menus(game)
    test_mechanics(game)
    finished = all(play_level(game, index) for index in range(4))
    if finished:
        test_ending(game)
    test_boss_damage(game)
    test_missing_audio(game)
    if "--sem-desempenho" not in sys.argv:
        test_performance(game)
    failures = [message for ok, message in results if not ok]
    print(f"\nResultado: {len(results) - len(failures)} de {len(results)} verificações passaram.")
    for message in failures:
        print("  FALHOU:", message)
    pygame.quit()
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
