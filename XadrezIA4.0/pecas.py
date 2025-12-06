# -*- coding: utf-8 -*-
"""
Definição das Peças de Xadrez
Autor: Luiz Tiago Wilcke
"""

from constantes import (
    SIMBOLOS_BRANCOS, SIMBOLOS_PRETOS, VALORES_PECAS,
    BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO
)


class Peca:
    """Classe base para todas as peças de xadrez."""
    
    def __init__(self, cor: str, tipo: str):
        """
        Inicializa uma peça.
        
        Args:
            cor: 'branco' ou 'preto'
            tipo: tipo da peça (rei, rainha, etc.)
        """
        self.cor = cor
        self.tipo = tipo
        self.moveu = False
        
        # Define o símbolo baseado na cor
        if cor == BRANCO:
            self.simbolo = SIMBOLOS_BRANCOS[tipo]
        else:
            self.simbolo = SIMBOLOS_PRETOS[tipo]
        
        # Valor da peça para avaliação
        self.valor = VALORES_PECAS[tipo]
    
    def __str__(self) -> str:
        return self.simbolo
    
    def __repr__(self) -> str:
        return f"{self.tipo.capitalize()}({self.cor})"
    
    def copia(self) -> 'Peca':
        """Cria uma cópia da peça."""
        nova_peca = self.__class__(self.cor)
        nova_peca.moveu = self.moveu
        return nova_peca
    
    def cor_oposta(self) -> str:
        """Retorna a cor oposta."""
        return PRETO if self.cor == BRANCO else BRANCO


class Rei(Peca):
    """Classe para o Rei."""
    
    def __init__(self, cor: str):
        super().__init__(cor, REI)
        self.em_xeque = False


class Rainha(Peca):
    """Classe para a Rainha."""
    
    def __init__(self, cor: str):
        super().__init__(cor, RAINHA)


class Torre(Peca):
    """Classe para a Torre."""
    
    def __init__(self, cor: str):
        super().__init__(cor, TORRE)


class Bispo(Peca):
    """Classe para o Bispo."""
    
    def __init__(self, cor: str):
        super().__init__(cor, BISPO)


class Cavalo(Peca):
    """Classe para o Cavalo."""
    
    def __init__(self, cor: str):
        super().__init__(cor, CAVALO)


class Peao(Peca):
    """Classe para o Peão."""
    
    def __init__(self, cor: str):
        super().__init__(cor, PEAO)
        self.pode_en_passant = False
        self.turno_duplo = None  # Turno em que fez movimento duplo


def criar_peca(tipo: str, cor: str) -> Peca:
    """
    Fábrica para criar peças.
    
    Args:
        tipo: tipo da peça
        cor: cor da peça
    
    Returns:
        Instância da peça apropriada
    """
    pecas = {
        REI: Rei,
        RAINHA: Rainha,
        TORRE: Torre,
        BISPO: Bispo,
        CAVALO: Cavalo,
        PEAO: Peao
    }
    return pecas[tipo](cor)


def peca_de_simbolo(simbolo: str) -> Peca:
    """
    Cria uma peça a partir de seu símbolo FEN.
    
    Args:
        simbolo: caractere FEN (K, Q, R, B, N, P para brancas, minúsculas para pretas)
    
    Returns:
        Instância da peça
    """
    mapa_fen = {
        'K': (REI, BRANCO),
        'Q': (RAINHA, BRANCO),
        'R': (TORRE, BRANCO),
        'B': (BISPO, BRANCO),
        'N': (CAVALO, BRANCO),
        'P': (PEAO, BRANCO),
        'k': (REI, PRETO),
        'q': (RAINHA, PRETO),
        'r': (TORRE, PRETO),
        'b': (BISPO, PRETO),
        'n': (CAVALO, PRETO),
        'p': (PEAO, PRETO)
    }
    
    if simbolo in mapa_fen:
        tipo, cor = mapa_fen[simbolo]
        return criar_peca(tipo, cor)
    return None


def simbolo_fen(peca: Peca) -> str:
    """
    Retorna o símbolo FEN de uma peça.
    
    Args:
        peca: instância de Peca
    
    Returns:
        Caractere FEN
    """
    mapa = {
        (REI, BRANCO): 'K',
        (RAINHA, BRANCO): 'Q',
        (TORRE, BRANCO): 'R',
        (BISPO, BRANCO): 'B',
        (CAVALO, BRANCO): 'N',
        (PEAO, BRANCO): 'P',
        (REI, PRETO): 'k',
        (RAINHA, PRETO): 'q',
        (TORRE, PRETO): 'r',
        (BISPO, PRETO): 'b',
        (CAVALO, PRETO): 'n',
        (PEAO, PRETO): 'p'
    }
    return mapa.get((peca.tipo, peca.cor), '?')
