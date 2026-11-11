# Mecânicas e fases

## Controles

| Ação | Tecla |
|---|---|
| Andar | A / D ou setas |
| Correr | Shift |
| Pular e salto duplo | Espaço (W ou seta para cima) |
| Rajada estelar | X (ou J) |
| Pausar | ESC (ou P) |
| Silenciar | M |
| Tela cheia | F11 |

## Movimentação

- **Gravidade** constante e velocidade máxima de queda.
- **Aceleração e atrito**: o personagem ganha e perde velocidade aos poucos; no gelo liso, muito mais devagar (escorrega).
- **Pulo de altura variável**: soltar o botão cedo faz um pulo mais baixo.
- **Salto duplo**: um único salto extra no ar, restaurado ao tocar o chão.
- **Tolerâncias** que deixam o controle mais responsivo: é possível pular alguns instantes depois de sair de uma borda e apertar o pulo um pouco antes de tocar o chão.
- **Colisão por retângulos** com os blocos do cenário, resolvida separadamente nos eixos horizontal e vertical.
- **Plataformas móveis** carregam o jogador e só colidem por cima.

## Combate e vida

- A **rajada estelar** sai na direção em que Léo olha, causa 10 de dano e tem alcance limitado. Há um intervalo entre os disparos.
- Léo tem **100 pontos de vida**. Cada inimigo causa um dano diferente (10 a 25). Após ser atingido, Léo é empurrado e fica invencível por pouco mais de um segundo.
- **Espinhos** causam 20 de dano; **buracos, lava, água gelada e energia sombria** derrotam na hora.
- Quando a vida chega a zero aparece a tela de derrota; "Tentar novamente" recomeça do último ponto de controle com a vida cheia.
- **Poções** recuperam 35 pontos de vida.

## Coletáveis e progresso

- **Moedas**: somem ao serem tocadas, tocam um som, aumentam o contador e a pontuação. Moedas já coletadas não reaparecem ao morrer.
- **Pontos de controle**: cristais que se acendem ao toque. Salvam o progresso em disco.
- **Fragmentos estelares**: um em cada uma das três primeiras fases, liberado ao derrotar o chefe. Coletar um fragmento gera efeito visual, som, mensagem na tela e atualiza o contador do HUD. Os três são necessários para chegar a Mordrak.
- **Salvamento**: automático nos pontos de controle e ao concluir cada fase. A opção CONTINUAR do menu retoma do último ponto salvo.

## As quatro fases

### Fase 1 – Floresta Encantada
Floresta mágica noturna com árvores gigantes e cogumelos luminosos (verde e azul).
Obstáculos: buracos, espinhos e plataformas suspensas; há uma área alta, difícil de alcançar, com uma poção.
Chefe: **Guardião Corrompido** – pisa o chão criando ondas de choque (pule sobre elas) e arremessa sementes. Com metade da vida fica mais rápido e invoca slimes.

### Fase 2 – Montanha de Fogo
Região vulcânica (vermelho, laranja e preto). Obstáculos: rios de lava, plataformas móveis horizontais e verticais, pedras que caem e jatos de chamas que ligam e desligam.
Chefe: **Golem de Magma** – arremessa rochas, provoca chuva de magma com aviso no chão e, na segunda etapa, investe pela arena.

### Fase 3 – Reino Congelado
Montanhas nevadas e cavernas de gelo (azul, branco e ciano). Obstáculos: superfícies escorregadias, estalactites que caem quando o jogador passa por baixo, água gelada e espinhos de gelo.
Chefe: **Dragão de Gelo** – voa, sopra rajadas de gelo, mergulha pela arena e depois pousa cansado (melhor momento para atacar). Na segunda etapa faz chover estalactites.

### Fase 4 – Castelo das Sombras
Castelo medieval sombrio (preto, roxo e cinza), com tochas de chama mágica. Obstáculos: fossos de energia sombria, espinhos, chamas, elevador e plataformas móveis. Reúne inimigos novos e os mais fortes das fases anteriores.
Chefe final: **Mordrak** – a batalha mais elaborada do jogo:

- Possui barra de vida própria e um **escudo**: enquanto conjura, é invulnerável.
- Teleporta-se pela arena e usa **orbes sombrios**, **anel de orbes**, **pilares de energia** com aviso no chão e, na etapa final, **orbes teleguiados**.
- Depois de alguns feitiços ele se cansa, desce ao chão e fica **vulnerável** por alguns segundos.
- O comportamento muda em **três etapas** conforme a vida diminui: mais projéteis, ataques novos, invocação de Olhos Arcanos e menos tempo de vulnerabilidade.

Ao derrotá-lo, uma sequência final mostra os três fragmentos se unindo e o Coração Celestial restaurado.
