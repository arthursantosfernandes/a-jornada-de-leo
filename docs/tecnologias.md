# Tecnologias e estrutura do código

## Tecnologias utilizadas

| Tecnologia | Uso |
|---|---|
| Python 3 | linguagem do projeto |
| Pygame-ce | janela, desenho 2D, teclado, mouse e áudio |
| JSON | mapas das fases, progresso salvo e configurações |
| NumPy e ffmpeg | usados **apenas** pela ferramenta que sintetiza o áudio (não são necessários para jogar) |

Para jogar, a única dependência é o Pygame-ce (`pip install -r requirements.txt`).

## Arquitetura

O código usa programação orientada a objetos, com um arquivo por responsabilidade:

| Arquivo | Classe principal | Responsabilidade |
|---|---|---|
| `main.py` | – | inicia o jogo |
| `src/settings.py` | – | constantes de tela, física, combate, fases e créditos |
| `src/game.py` | `Game` | janela, laço principal, troca de telas e de fases, salvamento |
| `src/menu.py` | `MainMenu`, `PauseScreen`... | todas as telas; cada uma tem `handle_event`, `update` e `draw` |
| `src/level.py` | `Level` | carrega o mapa, colisões, regras da fase e desenho |
| `src/player.py` | `Player` | movimento, salto duplo, ataque, dano e animações |
| `src/enemy.py` | `Enemy` | inimigos; cada tipo é uma linha de configuração |
| `src/boss.py` | `Boss` e subclasses | os quatro chefes (máquinas de estados) |
| `src/projectile.py` | `Projectile` | projéteis do jogador e dos inimigos |
| `src/platform.py` | `MovingPlatform`, `FlameTrap`... | plataformas móveis e armadilhas |
| `src/collectibles.py` | `Coin`, `Checkpoint`, `Fragment` | itens coletáveis |
| `src/camera.py` | `Camera` | câmera suave, limitada às bordas da fase |
| `src/hud.py` | `HUD` | interface durante a partida |
| `src/audio.py` | `AudioManager` | música e efeitos, tolerante a arquivos ausentes |
| `src/save_system.py` | – | leitura e gravação do progresso |
| `src/assets.py` | – | cache de imagens, textos e brilhos |
| `src/art.py` | – | pixel art gerada por código |

Fluxo de um quadro: `Game.frame()` lê os eventos, chama `update()` e `draw()` da tela
atual, amplia a imagem interna para a janela e a exibe. Durante a partida a tela atual é
`PlayScreen`, que atualiza e desenha o objeto `Level`.

## Formato das fases

Cada arquivo de `levels/` contém o mapa em texto (um caractere por bloco de 32 pixels)
e a lista de objetos:

| Caractere | Significado |
|---|---|
| `.` | vazio |
| `#` | chão ou parede |
| `I` | gelo liso (escorregadio) |
| `^` | espinhos |
| `~` | líquido mortal |

## Desempenho

O jogo foi pensado para computadores comuns, sem placa de vídeo dedicada:

- resolução interna de 960x540, ampliada para a janela (1280x720 por padrão), a 60 FPS;
- imagens e sons carregados uma única vez e mantidos em cache;
- só são desenhados os blocos e objetos visíveis na tela;
- inimigos e armadilhas longe da câmera ficam inativos;
- colisões apenas com retângulos, consultando somente os blocos vizinhos ao personagem;
- partículas limitadas a um número máximo;
- fundos com transparência por cor-chave, mais barata que transparência por pixel;
- áudio em OGG compactado (cerca de 1,4 MB no total).

A tecla F3 mostra o FPS durante o jogo, e `tests/teste_automatico.py` mede o tempo gasto por quadro.
