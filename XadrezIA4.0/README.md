# Jogo de Xadrez com IA Avançada

<div align="center">

```
    ╔═══════════════════════════════════════════╗
    ║                                           ║
    ║     ♔ ♕ ♖   XADREZ COM IA   ♜ ♛ ♚       ║
    ║                                           ║
    ╚═══════════════════════════════════════════╝
```

**Um jogo de xadrez completo em Python com múltiplas bibliotecas de IA sofisticada**

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

</div>

## 📋 Índice

- [Sobre](#sobre)
- [Características](#características)
- [Instalação](#instalação)
- [Como Jogar](#como-jogar)
- [Arquitetura](#arquitetura)
- [Módulos de IA](#módulos-de-ia)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Autor](#autor)

## 🎮 Sobre

Este é um jogo de xadrez completo implementado em Python, com uma IA sofisticada que combina múltiplas técnicas avançadas de busca e avaliação. O jogo utiliza caracteres Unicode para representar as peças e oferece uma interface colorida no terminal.

### Peças Unicode

| Peça | Branca | Preta |
|------|--------|-------|
| Rei | ♔ | ♚ |
| Rainha | ♕ | ♛ |
| Torre | ♖ | ♜ |
| Bispo | ♗ | ♝ |
| Cavalo | ♘ | ♞ |
| Peão | ♙ | ♟ |

## ✨ Características

- 🎯 **Interface colorida** no terminal com cores ANSI
- ♟️ **Peças em Unicode** para visualização elegante
- 🤖 **6 níveis de dificuldade** da IA
- 📚 **Livro de aberturas** com variantes clássicas
- 🧠 **Múltiplos algoritmos de IA**:
  - Minimax
  - Alpha-Beta Pruning
  - Monte Carlo Tree Search (MCTS)
  - Rede Neural
- 📝 **Exportação PGN** das partidas
- 🎮 **Modos de jogo**: Humano vs IA, 2 Jogadores, IA vs IA

## 🚀 Instalação

### Requisitos

- Python 3.8 ou superior
- Terminal com suporte a Unicode e cores ANSI

### Passos

```bash
# Clone ou baixe o projeto
cd XadrezIA

# Execute o jogo
python main.py
```

Nenhuma biblioteca externa é necessária! O projeto usa apenas a biblioteca padrão do Python.

## 🎯 Como Jogar

### Executando o Jogo

```bash
python main.py          # Inicia o menu principal
python main.py --demo   # Demonstra o tabuleiro
python main.py --test-ia # Testa a IA
```

### Formato de Movimentos

| Formato | Exemplo | Descrição |
|---------|---------|-----------|
| Coordenadas | `e2 e4` ou `e2e4` | Origem e destino |
| Roque pequeno | `O-O` ou `0-0` | Roque lado do rei |
| Roque grande | `O-O-O` ou `0-0-0` | Roque lado da rainha |
| Promoção | `e7e8q` | Promove a rainha (q/r/b/n) |

### Comandos Especiais

| Comando | Ação |
|---------|------|
| `ajuda` | Mostra instruções |
| `desistir` | Encerra a partida |
| `inverter` | Inverte o tabuleiro |
| `historico` | Mostra movimentos |
| `avaliar` | Mostra avaliação da IA |
| `salvar` | Salva partida em PGN |

## 🏗️ Arquitetura

```
XadrezIA/
├── main.py              # Ponto de entrada
├── motor.py             # Motor principal do jogo
├── tabuleiro.py         # Representação do tabuleiro
├── pecas.py             # Definição das peças
├── movimentos.py        # Geração de movimentos
├── regras.py            # Regras especiais
├── validador.py         # Validação de jogadas
├── estado_jogo.py       # Estado da partida
├── renderizador.py      # Desenho do tabuleiro
├── interface.py         # Interface do usuário
├── historico.py         # Registro de jogadas
├── notacao.py           # Conversões de notação
├── cores.py             # Cores ANSI
├── constantes.py        # Constantes globais
├── utilidades.py        # Funções auxiliares
└── ia/                  # Módulos de IA
    ├── __init__.py
    ├── motor_ia.py      # Motor de IA principal
    ├── avaliador.py     # Avaliação de posições
    ├── minimax.py       # Algoritmo Minimax
    ├── alpha_beta.py    # Alpha-Beta Pruning
    ├── transposicao.py  # Tabela de transposição
    ├── ordenacao.py     # Ordenação de movimentos
    ├── abertura.py      # Livro de aberturas
    ├── finais.py        # Avaliador de finais
    ├── heuristica.py    # Heurísticas avançadas
    ├── monte_carlo.py   # MCTS
    └── rede_neural.py   # Avaliação neural
```

## 🧠 Módulos de IA

### 1. Avaliador (`avaliador.py`)

Avalia posições considerando:
- **Material**: Valor das peças (P=100, N=320, B=330, R=500, Q=900)
- **Posicional**: Piece-Square Tables para cada tipo de peça
- **Mobilidade**: Número de movimentos disponíveis
- **Estrutura de peões**: Peões isolados, dobrados, passados
- **Segurança do rei**: Escudo de peões, exposição

### 2. Minimax (`minimax.py`)

Algoritmo clássico que explora a árvore de jogo assumindo jogo perfeito de ambos os lados.

### 3. Alpha-Beta (`alpha_beta.py`)

Otimização do Minimax com:
- **Poda Alpha-Beta**: Elimina ramos desnecessários
- **Busca iterativa**: Aprofundamento progressivo
- **Integração com tabela de transposição**

### 4. Tabela de Transposição (`transposicao.py`)

- **Hash Zobrist**: Identificação única de posições
- **Killer Moves**: Movimentos que causaram cortes
- **Heurística de histórico**: Estatísticas de sucesso

### 5. Ordenação (`ordenacao.py`)

- **MVV-LVA**: Most Valuable Victim - Least Valuable Attacker
- **PV Move**: Movimento da variação principal
- **Killer moves e histórico**

### 6. Livro de Aberturas (`abertura.py`)

Aberturas incluídas:
- Italiana, Ruy López, Escocesa
- Siciliana (Najdorf, Dragon, Scheveningen)
- Francesa, Caro-Kann, Escandinava
- Gambito da Dama, Índia do Rei, Eslava

### 7. Avaliador de Finais (`finais.py`)

Conhecimento especializado para:
- KQ vs K, KR vs K
- KBB vs K, KBN vs K
- KP vs K (regra do quadrado)
- Material insuficiente

### 8. Heurísticas (`heuristica.py`)

- **Null Move Pruning**: Poda movimentos nulos
- **Late Move Reductions**: Reduz busca de movimentos tardios
- **Quiescence Search**: Busca até posição calma
- **Static Exchange Evaluation**: Avalia trocas

### 9. Monte Carlo Tree Search (`monte_carlo.py`)

- **UCB1**: Upper Confidence Bound para exploração/exploitação
- **Simulações aleatórias** com viés para capturas
- **Retropropagação** de resultados

### 10. Rede Neural (`rede_neural.py`)

- **Arquitetura**: 768 → 256 → 128 → 64 → 1
- **Codificação one-hot** das peças
- **Ativações**: ReLU (ocultas), tanh (saída)
- **Inicialização Xavier**

## 📊 Níveis de Dificuldade

| Nível | Nome | Profundidade | Descrição |
|-------|------|--------------|-----------|
| 1 | Iniciante | 2 | Para aprender |
| 2 | Fácil | 3 | Jogador casual |
| 3 | Médio | 4 | Jogador regular |
| 4 | Difícil | 5 | Jogador experiente |
| 5 | Mestre | 6 | Usa rede neural |
| 6 | Grande Mestre | 7 | Todas as técnicas |

## 📄 Licença

Este projeto está sob a licença MIT.

## 👨‍💻 Autor

**Luiz Tiago Wilcke**

---

<div align="center">

♔ ♕ ♖ ♗ ♘ ♙ Bom jogo! ♟ ♞ ♝ ♜ ♛ ♚

</div>
