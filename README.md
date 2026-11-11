# A Jornada de Léo – O Guardião das Estrelas

Jogo de plataforma 2D em pixel art, feito em **Python 3** com **Pygame-ce**.
Léo precisa atravessar quatro regiões de Eldoria, recuperar os três fragmentos do
Coração Celestial e derrotar o feiticeiro Mordrak.

## Como instalar e jogar (Windows)

1. Instale o [Python 3.10 ou mais novo](https://www.python.org/downloads/) marcando a opção **"Add Python to PATH"**.
2. Abra a pasta do projeto no VS Code (ou no Prompt de Comando) e execute:

```
pip install -r requirements.txt
python main.py
```

Se você já tiver o `pygame` antigo instalado, remova-o antes (`pip uninstall pygame`),
pois ele e o `pygame-ce` usam o mesmo nome de módulo.

## Controles

| Ação | Tecla |
|---|---|
| Andar | A / D ou setas esquerda / direita |
| Correr | Shift (segurando) |
| Pular / salto duplo | Espaço (também W ou seta para cima) |
| Rajada estelar | X (também J) |
| Pausar | ESC (também P) |
| Silenciar o som | M |
| Tela cheia | F11 |
| Mostrar FPS | F3 |

Nos menus: setas (ou mouse) para escolher, Enter para confirmar, setas esquerda/direita para ajustar o volume.

## O que o jogo tem

- 4 fases com cenário, inimigos e obstáculos próprios: Floresta Encantada, Montanha de Fogo, Reino Congelado e Castelo das Sombras.
- 4 chefes: Guardião Corrompido, Golem de Magma, Dragão de Gelo e Mordrak (batalha final em três etapas, com escudo e períodos de vulnerabilidade).
- Salto duplo, corrida, ataque à distância, barra de vida, moedas, poções, pontos de controle e fragmentos estelares.
- Menu principal, configurações de volume, créditos, pausa, tela de derrota, tela de fase concluída, sequência final e tela de vitória.
- Salvamento automático nos pontos de controle e ao concluir cada fase (opção CONTINUAR).
- Música própria para cada fase e efeitos sonoros.

## Estrutura do projeto

```
A_Jornada_de_Leo/
├── main.py               ponto de entrada
├── requirements.txt
├── src/
│   ├── settings.py       todas as constantes (tela, física, vida, créditos)
│   ├── game.py           janela, laço principal e troca de telas/fases
│   ├── menu.py           todas as telas (menu, pausa, derrota, vitória...)
│   ├── hud.py            vida, moedas, fragmentos e barra do chefe
│   ├── level.py          carrega a fase, colisões, regras e desenho
│   ├── player.py         Léo: movimento, salto duplo, ataque, dano
│   ├── enemy.py          inimigos comuns
│   ├── boss.py           os quatro chefes
│   ├── projectile.py     projéteis do jogador e dos inimigos
│   ├── platform.py       plataformas móveis e armadilhas
│   ├── collectibles.py   moedas, poções, pontos de controle, fragmentos
│   ├── camera.py         câmera com acompanhamento suave
│   ├── particles.py      partículas (efeitos visuais)
│   ├── audio.py          música e efeitos sonoros
│   ├── save_system.py    progresso e configurações em JSON
│   ├── assets.py         carregamento e cache de imagens e textos
│   └── art.py            pixel art gerada por código
├── levels/               mapas das fases (JSON)
├── assets/               sons, músicas e (opcionalmente) imagens e fonte
├── tools/                geradores de fases, de áudio e exportador de sprites
├── tests/                teste automático (um bot joga o jogo inteiro)
├── docs/                 documentação para a apresentação
└── dados/                save e configurações (criados ao jogar)
```

## Sobre os gráficos e os sons

Toda a arte é **original e gerada por código** (`src/art.py`): os sprites são desenhados
em baixa resolução e ampliados, no estilo pixel art. Não há imagens de terceiros, portanto
não há problema de licença.

Para trocar qualquer gráfico por arte própria:

1. Execute `python tools/exportar_sprites.py` para gerar os PNGs atuais em `assets/images/_exportados/`.
2. Edite o PNG desejado (cada arquivo é uma tira com os quadros da animação lado a lado).
3. Copie-o para `assets/images/<pasta>/<nome>.png` (por exemplo `assets/images/player/idle.png`).

O jogo usa o PNG quando ele existe e volta ao desenho por código quando não existe.
Para usar outra fonte, coloque um arquivo `fonte.ttf` em `assets/fonts/`.

As músicas e os efeitos (`assets/sounds/`) foram sintetizados por `tools/gerar_audio.py`.
Se algum arquivo de áudio for apagado, o jogo continua funcionando, apenas sem aquele som.

## Como editar as fases

As fases são descritas em `tools/gerar_fases.py` com comandos simples (chão, buraco,
plataforma, inimigo...). Depois de editar, execute `python tools/gerar_fases.py` para
recriar os arquivos de `levels/`.

## Teste automático

```
python tests/teste_automatico.py
```

Um bot joga as quatro fases do início ao fim (sem abrir janela) e o script confere menus,
movimentação, salto duplo, colisões, dano, moedas, fragmentos, chefes, salvamento, telas
finais e o tempo gasto por quadro.

## Documentação

- [docs/historia.md](docs/historia.md) – apresentação, história, objetivos e personagens
- [docs/mecanicas.md](docs/mecanicas.md) – mecânicas, controles e descrição das quatro fases
- [docs/tecnologias.md](docs/tecnologias.md) – tecnologias, arquitetura do código e desempenho
- [docs/integrantes.md](docs/integrantes.md) – autoria e responsabilidades
