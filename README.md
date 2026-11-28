# A Jornada de Léo – O Guardião das Estrelas

![Fase 1 – Floresta Encantada](docs/capturas/fase_forest.png)

## 1. Identificação

| Item | Informação |
|---|---|
| Jogo | A Jornada de Léo – O Guardião das Estrelas |
| Grupo | G14 |
| Integrante | Arthur dos Santos Oliveira – RA 8261106059 |
| Integrante | Murilo Peliteiro Pinto – RA 826173606 |
| Integrante | Heitor Crevelaire de Castro – RA 826173607 |
| Integrante | João Vitor Miranda de Castro – RA 826140854 |
| Integrante | Diogo Crisante de Almeida – RA 82619554 |
| Integrante | Felipe Bartolomeu – RA 8261102709 |
| Curso | Engenharia de Software – Universidade São Judas Tadeu |
| Unidade curricular | Usabilidade, desenvolvimento web, mobile e jogos |
| Professor | Fabio Tadeu Doro |
| Avaliação | A3 – Desenvolvimento de um Jogo |

## 2. Descrição

Jogo de plataforma 2D de aventura e ação, em pixel art, com quatro fases, quatro chefes e uma
sequência final. O jogador controla Léo, que corre, pula, faz salto duplo e dispara rajadas de
energia estelar contra as criaturas que dominaram o reino. Cada fase tem cenário, inimigos,
obstáculos e música próprios, e a dificuldade cresce até a batalha contra o feiticeiro Mordrak.

**Premissa da história.** O mundo de Eldoria era protegido pelo Coração Celestial, uma estrela
ancestral. O feiticeiro Mordrak a roubou, e ela se partiu em três fragmentos. Léo, um jovem de
17 anos ligado às estrelas, desperta o poder da energia estelar e parte para recuperar os
fragmentos e derrotar Mordrak em seu castelo.

A história aparece dentro do jogo: tela de introdução, nome de cada fase ao começar, mensagens
ao vencer chefes e recuperar fragmentos, texto de próximo destino entre as fases, tela de derrota
("Eldoria ainda precisa de você") e sequência final em que o Coração Celestial é restaurado.

## 3. Como rodar

**Pré-requisitos:** Python 3.10 ou mais novo (testado com Python 3.15 no Windows 10) e acesso à
internet para instalar a dependência.

```
git clone https://github.com/arthursantosfernandes/a-jornada-de-leo.git
cd a-jornada-de-leo
pip install -r requirements.txt
python main.py
```

No Windows também é possível dar dois cliques em `jogar.bat` depois de instalar a dependência.
Se o comando `pip` não for reconhecido, use `python -m pip install -r requirements.txt`.
Se já houver o `pygame` antigo instalado, remova-o antes (`pip uninstall pygame`), pois ele e o
`pygame-ce` usam o mesmo nome de módulo.

**Sem Python instalado:** `criar_executavel.bat` gera a pasta `dist/A_Jornada_de_Leo`, que roda
em outro computador com Windows abrindo `A_Jornada_de_Leo.exe` (copie a pasta inteira).

**Teste automático:** `python tests/teste_automatico.py` faz um bot jogar as quatro fases do
início ao fim e confere 71 itens (menus, colisões, salto duplo, dano, moedas, fragmentos, chefes,
salvamento, telas finais e tempo por quadro).

## 4. Controles

Os controles também são explicados dentro do jogo, na tela **COMO JOGAR** (menu principal) e
antes da primeira fase.

| Tecla | Ação |
|---|---|
| A / D ou setas esquerda / direita | Andar |
| Shift (segurando) | Correr |
| Espaço (também W ou seta para cima) | Pular; no ar, salto duplo |
| X (também J) | Disparar a rajada estelar |
| ESC ou P | Pausar e retomar |
| M | Silenciar ou reativar o som |
| F11 | Tela cheia |
| F3 | Mostrar o FPS |
| Setas e Enter (ou mouse) | Navegar nos menus |
| Setas esquerda / direita (em Configurações) | Ajustar o volume |

## 5. Regras

**Como ganhar.** Atravesse as fases 1 a 3, derrote o chefe de cada uma e toque o fragmento
estelar que ele deixa. Com os três fragmentos, vença Mordrak no Castelo das Sombras. A vitória
mostra moedas, pontuação, derrotas e tempo de jogo.

**Como perder.** Léo tem 100 pontos de vida. Inimigos, projéteis, armadilhas e chefes tiram de
10 a 25 pontos; espinhos tiram 20. Buracos, lava, água gelada e energia sombria derrotam na hora.
Com a vida em zero aparece a tela de derrota: **Tentar novamente** volta ao último ponto de
controle com a vida cheia, ou **Menu principal** encerra a partida.

**Como pontuar.**

| Ação | Pontos |
|---|---|
| Coletar uma moeda | 10 |
| Derrotar um inimigo comum | 20 a 60, conforme o inimigo |
| Derrotar um chefe | 500 |
| Recuperar um fragmento estelar | 1000 |

**Outras regras.** Poções recuperam 35 de vida. Cristais azuis são pontos de controle e salvam o
progresso; moedas já coletadas não voltam ao morrer. Depois de levar dano, Léo pisca e fica
invencível por cerca de 1 segundo. Cada chefe muda de comportamento ao perder metade da vida.
Mordrak é protegido por um escudo enquanto conjura e só leva dano quando desce ao chão, cansado.

## 6. Divisão de tarefas

Projeto do grupo G14, desenvolvido com auxílio de inteligência artificial (ver item 9).

| Integrante | RA | O que fez |
|---|---|---|
| Arthur dos Santos Oliveira | 8261106059 | Desenvolvimento da história; concepção do jogo e requisitos técnicos; condução do desenvolvimento por etapas; publicação no GitHub |
| Murilo Peliteiro Pinto | 826173606 | Desenvolvimento da história; criação dos personagens: Léo, inimigos e chefes |
| Heitor Crevelaire de Castro | 826173607 | Desenvolvimento da história; definição das quatro fases e de seus obstáculos |
| João Vitor Miranda de Castro | 826140854 | Desenvolvimento da história; definição das mecânicas: movimento, salto duplo, combate e pontuação |
| Diogo Crisante de Almeida | 82619554 | Desenvolvimento da história; testes de jogabilidade e geração do executável |
| Felipe Bartolomeu | 8261102709 | Desenvolvimento da história; documentação e apresentação |

## 7. Créditos

Nenhuma imagem, música ou efeito sonoro de terceiros foi usado. Todos os recursos foram criados
para este projeto.

| Recurso | Arquivo | Autoria | Licença |
|---|---|---|---|
| Sprites, cenários, itens e interface (108 imagens) | `assets/img/` (desenhados por código em `src/art.py` e exportados para PNG) | Criado no projeto | Própria |
| Músicas (7) e efeitos sonoros (24) | `assets/sons/` (sintetizados por `tools/gerar_audio.py`) | Criado no projeto | Própria |
| Mapas das quatro fases | `levels/*.json` (gerados por `tools/gerar_fases.py`) | Criado no projeto | Própria |
| Fonte dos textos | fonte padrão embutida no Pygame-ce (FreeSansBold, GNU FreeFont) | [GNU FreeFont](https://www.gnu.org/software/freefont/) | GPL com exceção para fontes |
| Biblioteca Pygame-ce | dependência em `requirements.txt` | [pyga.me](https://pyga.me) | LGPL 2.1 |

## 8. Tecnologia

- **Linguagem:** Python 3.
- **Biblioteca:** Pygame-ce (`pip install pygame-ce`), a mesma base das aulas: `pygame.mixer.Sound`
  para os efeitos e `pygame.mixer.music` para a trilha.
- **Dados:** JSON para os mapas das fases, o progresso salvo e as configurações.
- **Ferramentas de apoio (não necessárias para jogar):** NumPy e ffmpeg para sintetizar o áudio;
  PyInstaller para gerar o executável; pygbag para a versão de navegador.

Estrutura do código:

```
main.py                 ponto de entrada (laço principal assíncrono)
src/settings.py         constantes: tela, física, vida, dano, fases, créditos
src/game.py             janela, laço principal (entrada, atualização, desenho) e troca de estados
src/menu.py             telas: menu, como jogar, história, pausa, derrota, fase concluída, final, vitória
src/hud.py              vida, moedas, fragmentos, pontos e barra do chefe
src/level.py            carrega a fase, colisões, regras e desenho
src/player.py           Léo: movimento, salto duplo, ataque, dano e animações
src/enemy.py            inimigos comuns (um tipo por linha de configuração)
src/boss.py             os quatro chefes (máquinas de estados)
src/projectile.py       projéteis
src/platform.py         plataformas móveis e armadilhas
src/collectibles.py     moedas, poções, pontos de controle e fragmentos
src/camera.py           câmera com acompanhamento suave
src/particles.py        partículas
src/audio.py            música e efeitos (o jogo continua se um som faltar)
src/save_system.py      progresso e configurações
src/assets.py           carregamento e cache de imagens e textos
src/art.py              pixel art gerada por código
levels/                 mapas das fases (JSON)
assets/img/             sprites, cenários e interface em PNG (tiras com os quadros de cada animação)
assets/sons/musicas/    músicas em loop (OGG)
assets/sons/efeitos/    efeitos sonoros (OGG)
tools/                  geradores de fases e de áudio, exportador de sprites, capturas de tela
tests/                  teste automático
docs/                   documentação complementar e capturas de tela
```

Código e recursos ficam separados: o código em `src/`, as imagens em `assets/img/` e os sons em
`assets/sons/`. As imagens foram desenhadas por código em `src/art.py` e exportadas para PNG
por `tools/exportar_sprites.py`; se um PNG faltar, o jogo desenha aquele sprite por código.

## 9. Uso de IA

Foi utilizada inteligência artificial neste projeto.

- **Ferramenta:** Claude, da Anthropic, usado pelo aplicativo Claude.
- **Para quê:** gerar a arquitetura e o código do jogo, a arte por código, a síntese das músicas e
  dos efeitos, o desenho das fases, o teste automático, os scripts auxiliares e a documentação.
- **Em quais arquivos:** todos os arquivos de `src/`, `tools/`, `tests/` e `levels/`, os áudios de
  `assets/sons/`, as imagens de `assets/img/`, `main.py`, os arquivos `.bat`, este `README.md` e a pasta `docs/`.
- **O que foi feito sem IA:** a definição do jogo (conceito, história, personagens, fases,
  mecânicas e requisitos), a condução do desenvolvimento, os testes de jogabilidade no computador,
  a geração do executável e a publicação no GitHub.

Os integrantes do grupo se responsabilizam por saber explicar qualquer trecho do código gerado.

## 10. Capturas de tela

| | |
|---|---|
| ![Menu principal](docs/capturas/menu.png) | ![Como jogar](docs/capturas/como_jogar.png) |
| Menu principal | Tela de controles e regras |
| ![Introdução](docs/capturas/historia.png) | ![Montanha de Fogo](docs/capturas/fase_volcano.png) |
| Introdução da história | Fase 2 – Montanha de Fogo |
| ![Reino Congelado](docs/capturas/fase_ice.png) | ![Dragão de Gelo](docs/capturas/chefe_ice.png) |
| Fase 3 – Reino Congelado | Chefe da fase 3 – Dragão de Gelo |
| ![Castelo das Sombras](docs/capturas/fase_castle.png) | ![Mordrak vulnerável](docs/capturas/mordrak_vulneravel.png) |
| Fase 4 – Castelo das Sombras | Batalha final contra Mordrak |
| ![Derrota](docs/capturas/derrota.png) | ![Vitória](docs/capturas/vitoria.png) |
| Tela de derrota | Tela de vitória |

Para gerar as capturas de novo: `python tools/capturar_telas.py` (salva em `docs/capturas/`).

## Documentação complementar

- [docs/historia.md](docs/historia.md) – história, objetivos e personagens
- [docs/mecanicas.md](docs/mecanicas.md) – mecânicas e descrição das quatro fases
- [docs/tecnologias.md](docs/tecnologias.md) – arquitetura do código e desempenho
- [docs/integrantes.md](docs/integrantes.md) – autoria e responsabilidades
