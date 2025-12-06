# -*- coding: utf-8 -*-
"""
Funções Utilitárias para o Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional
import copy
import time

from constantes import TAMANHO_TABULEIRO, BRANCO, PRETO
from tabuleiro import Tabuleiro
from pecas import Peca


def copiar_tabuleiro(tabuleiro: Tabuleiro) -> Tabuleiro:
    """
    Cria uma cópia profunda do tabuleiro.
    
    Args:
        tabuleiro: tabuleiro a copiar
    
    Returns:
        Nova instância do tabuleiro
    """
    return tabuleiro.copia()


def inverter_cor(cor: str) -> str:
    """
    Retorna a cor oposta.
    
    Args:
        cor: BRANCO ou PRETO
    
    Returns:
        Cor oposta
    """
    return PRETO if cor == BRANCO else BRANCO


def posicao_valida(linha: int, coluna: int) -> bool:
    """
    Verifica se uma posição está no tabuleiro.
    
    Args:
        linha: linha (0-7)
        coluna: coluna (0-7)
    
    Returns:
        True se válida
    """
    return 0 <= linha < TAMANHO_TABULEIRO and 0 <= coluna < TAMANHO_TABULEIRO


def distancia_manhattan(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """
    Calcula a distância de Manhattan entre duas posições.
    
    Args:
        pos1: primeira posição
        pos2: segunda posição
    
    Returns:
        Distância
    """
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


def distancia_chebyshev(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
    """
    Calcula a distância de Chebyshev (movimentos de rei).
    
    Args:
        pos1: primeira posição
        pos2: segunda posição
    
    Returns:
        Distância
    """
    return max(abs(pos1[0] - pos2[0]), abs(pos1[1] - pos2[1]))


def posicoes_entre(pos1: Tuple[int, int], pos2: Tuple[int, int]) -> List[Tuple[int, int]]:
    """
    Retorna posições entre duas casas (para peças deslizantes).
    
    Args:
        pos1: primeira posição
        pos2: segunda posição
    
    Returns:
        Lista de posições intermediárias
    """
    l1, c1 = pos1
    l2, c2 = pos2
    
    dl = 0 if l1 == l2 else (1 if l2 > l1 else -1)
    dc = 0 if c1 == c2 else (1 if c2 > c1 else -1)
    
    posicoes = []
    l, c = l1 + dl, c1 + dc
    
    while (l, c) != pos2:
        posicoes.append((l, c))
        l += dl
        c += dc
    
    return posicoes


def bit_para_posicao(bit: int) -> Tuple[int, int]:
    """
    Converte índice de bit para posição.
    
    Args:
        bit: índice (0-63)
    
    Returns:
        Tupla (linha, coluna)
    """
    return (bit // 8, bit % 8)


def posicao_para_bit(linha: int, coluna: int) -> int:
    """
    Converte posição para índice de bit.
    
    Args:
        linha: linha (0-7)
        coluna: coluna (0-7)
    
    Returns:
        Índice de bit (0-63)
    """
    return linha * 8 + coluna


def espelhar_posicao(pos: Tuple[int, int]) -> Tuple[int, int]:
    """
    Espelha uma posição (para avaliação simétrica).
    
    Args:
        pos: posição original
    
    Returns:
        Posição espelhada
    """
    return (7 - pos[0], pos[1])


def tempo_formatado(segundos: float) -> str:
    """
    Formata tempo em string legível.
    
    Args:
        segundos: tempo em segundos
    
    Returns:
        String formatada
    """
    if segundos < 1:
        return f"{segundos*1000:.0f}ms"
    elif segundos < 60:
        return f"{segundos:.1f}s"
    else:
        mins = int(segundos // 60)
        segs = int(segundos % 60)
        return f"{mins}:{segs:02d}"


class Cronometro:
    """Classe para medir tempo."""
    
    def __init__(self):
        """Inicializa o cronômetro."""
        self.inicio = None
        self.tempo_acumulado = 0.0
    
    def iniciar(self):
        """Inicia a contagem."""
        self.inicio = time.time()
    
    def parar(self) -> float:
        """
        Para a contagem.
        
        Returns:
            Tempo decorrido
        """
        if self.inicio is not None:
            tempo = time.time() - self.inicio
            self.tempo_acumulado += tempo
            self.inicio = None
            return tempo
        return 0.0
    
    def tempo_corrente(self) -> float:
        """
        Retorna tempo atual sem parar.
        
        Returns:
            Tempo decorrido
        """
        if self.inicio is not None:
            return time.time() - self.inicio + self.tempo_acumulado
        return self.tempo_acumulado
    
    def reset(self):
        """Reseta o cronômetro."""
        self.inicio = None
        self.tempo_acumulado = 0.0


class GeradorAleatorio:
    """Gerador de números pseudoaleatórios determinístico."""
    
    def __init__(self, semente: int = 42):
        """
        Inicializa o gerador.
        
        Args:
            semente: semente para reprodutibilidade
        """
        self.estado = semente
    
    def proximo(self) -> int:
        """
        Gera próximo número.
        
        Returns:
            Número pseudoaleatório
        """
        # Xorshift
        self.estado ^= (self.estado << 13) & 0xFFFFFFFF
        self.estado ^= (self.estado >> 17) & 0xFFFFFFFF
        self.estado ^= (self.estado << 5) & 0xFFFFFFFF
        return self.estado
    
    def intervalo(self, minimo: int, maximo: int) -> int:
        """
        Gera número em intervalo.
        
        Args:
            minimo: valor mínimo
            maximo: valor máximo
        
        Returns:
            Número no intervalo
        """
        return minimo + (self.proximo() % (maximo - minimo + 1))
    
    def escolher(self, lista: list):
        """
        Escolhe elemento aleatório de uma lista.
        
        Args:
            lista: lista de elementos
        
        Returns:
            Elemento escolhido
        """
        if not lista:
            return None
        indice = self.proximo() % len(lista)
        return lista[indice]
    
    def embaralhar(self, lista: list):
        """
        Embaralha uma lista in-place.
        
        Args:
            lista: lista a embaralhar
        """
        for i in range(len(lista) - 1, 0, -1):
            j = self.proximo() % (i + 1)
            lista[i], lista[j] = lista[j], lista[i]


def media(valores: List[float]) -> float:
    """
    Calcula a média de uma lista.
    
    Args:
        valores: lista de valores
    
    Returns:
        Média
    """
    if not valores:
        return 0.0
    return sum(valores) / len(valores)


def clamp(valor: float, minimo: float, maximo: float) -> float:
    """
    Limita um valor a um intervalo.
    
    Args:
        valor: valor a limitar
        minimo: valor mínimo
        maximo: valor máximo
    
    Returns:
        Valor limitado
    """
    return max(minimo, min(maximo, valor))


def sigmoide(x: float) -> float:
    """
    Função sigmóide.
    
    Args:
        x: valor de entrada
    
    Returns:
        Valor entre 0 e 1
    """
    import math
    return 1.0 / (1.0 + math.exp(-x))


def tanh(x: float) -> float:
    """
    Tangente hiperbólica.
    
    Args:
        x: valor de entrada
    
    Returns:
        Valor entre -1 e 1
    """
    import math
    return math.tanh(x)
