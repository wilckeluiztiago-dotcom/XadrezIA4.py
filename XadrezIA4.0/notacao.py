# -*- coding: utf-8 -*-
"""
Conversão de Notações de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Tuple, Optional
from constantes import COLUNAS_LETRAS, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO


def coordenada_para_algebrica(linha: int, coluna: int) -> str:
    """
    Converte coordenadas internas para notação algébrica.
    
    Args:
        linha: linha (0-7)
        coluna: coluna (0-7)
    
    Returns:
        Notação algébrica (ex: "e4")
    """
    if not (0 <= linha < 8 and 0 <= coluna < 8):
        return "??"
    
    letra = COLUNAS_LETRAS[coluna]
    numero = str(linha + 1)
    return letra + numero


def algebrica_para_coordenada(notacao: str) -> Optional[Tuple[int, int]]:
    """
    Converte notação algébrica para coordenadas internas.
    
    Args:
        notacao: notação algébrica (ex: "e4")
    
    Returns:
        Tupla (linha, coluna) ou None se inválido
    """
    if len(notacao) < 2:
        return None
    
    letra = notacao[0].lower()
    numero = notacao[1]
    
    if letra not in COLUNAS_LETRAS:
        return None
    
    try:
        coluna = COLUNAS_LETRAS.index(letra)
        linha = int(numero) - 1
        
        if not (0 <= linha < 8):
            return None
        
        return (linha, coluna)
    except ValueError:
        return None


def movimento_para_notacao(movimento) -> str:
    """
    Converte um movimento para notação algébrica padrão.
    
    Args:
        movimento: objeto Movimento
    
    Returns:
        Notação algébrica (ex: "e4", "Nf3", "O-O")
    """
    # Roque
    if movimento.roque == 'K':
        return "O-O"
    elif movimento.roque == 'Q':
        return "O-O-O"
    
    peca = movimento.peca
    origem = movimento.origem
    destino = movimento.destino
    
    # Símbolo da peça (exceto peão)
    simbolos_peca = {
        REI: 'K',
        RAINHA: 'Q',
        TORRE: 'R',
        BISPO: 'B',
        CAVALO: 'N'
    }
    
    notacao = ""
    
    # Adiciona letra da peça (exceto peão)
    if peca.tipo != PEAO:
        notacao += simbolos_peca.get(peca.tipo, '')
    
    # Para capturas de peão, adiciona coluna de origem
    if peca.tipo == PEAO and movimento.captura is not None:
        notacao += COLUNAS_LETRAS[origem[1]]
    
    # Símbolo de captura
    if movimento.captura is not None:
        notacao += 'x'
    
    # Casa de destino
    notacao += coordenada_para_algebrica(destino[0], destino[1])
    
    # Promoção
    if movimento.promocao:
        simbolo_promocao = simbolos_peca.get(movimento.promocao, 'Q')
        notacao += '=' + simbolo_promocao
    
    # En passant
    if movimento.en_passant:
        notacao += ' e.p.'
    
    return notacao


def movimento_para_uci(movimento) -> str:
    """
    Converte movimento para notação UCI.
    
    Args:
        movimento: objeto Movimento
    
    Returns:
        Notação UCI (ex: "e2e4", "e7e8q")
    """
    origem = coordenada_para_algebrica(movimento.origem[0], movimento.origem[1])
    destino = coordenada_para_algebrica(movimento.destino[0], movimento.destino[1])
    
    notacao = origem + destino
    
    if movimento.promocao:
        mapa = {RAINHA: 'q', TORRE: 'r', BISPO: 'b', CAVALO: 'n'}
        notacao += mapa.get(movimento.promocao, 'q')
    
    return notacao


def uci_para_coordenadas(uci: str) -> Optional[Tuple[Tuple[int, int], Tuple[int, int], Optional[str]]]:
    """
    Converte notação UCI para coordenadas.
    
    Args:
        uci: notação UCI (ex: "e2e4")
    
    Returns:
        Tupla ((origem), (destino), promocao) ou None
    """
    if len(uci) < 4:
        return None
    
    origem = algebrica_para_coordenada(uci[0:2])
    destino = algebrica_para_coordenada(uci[2:4])
    
    if origem is None or destino is None:
        return None
    
    promocao = None
    if len(uci) >= 5:
        mapa = {'q': RAINHA, 'r': TORRE, 'b': BISPO, 'n': CAVALO}
        promocao = mapa.get(uci[4].lower())
    
    return (origem, destino, promocao)


def formatar_tempo(segundos: float) -> str:
    """
    Formata tempo em formato legível.
    
    Args:
        segundos: tempo em segundos
    
    Returns:
        Tempo formatado (ex: "1:30")
    """
    if segundos < 60:
        return f"{segundos:.1f}s"
    
    minutos = int(segundos // 60)
    segs = int(segundos % 60)
    return f"{minutos}:{segs:02d}"


def formatar_avaliacao(pontos: int) -> str:
    """
    Formata avaliação de posição.
    
    Args:
        pontos: pontuação em centésimos de peão
    
    Returns:
        Avaliação formatada (ex: "+1.5", "-0.3", "#3")
    """
    if abs(pontos) > 15000:
        # Mate
        movimentos_para_mate = (20000 - abs(pontos)) // 2
        if pontos > 0:
            return f"#+{movimentos_para_mate}"
        else:
            return f"#-{movimentos_para_mate}"
    
    peoes = pontos / 100.0
    if peoes >= 0:
        return f"+{peoes:.2f}"
    else:
        return f"{peoes:.2f}"


def pgn_movimento(movimento, numero: int, turno_branco: bool, xeque: bool = False, mate: bool = False) -> str:
    """
    Formata movimento em estilo PGN.
    
    Args:
        movimento: objeto Movimento
        numero: número do movimento
        turno_branco: se é turno das brancas
        xeque: se dá xeque
        mate: se é xeque-mate
    
    Returns:
        Movimento em formato PGN
    """
    notacao = movimento_para_notacao(movimento)
    
    if mate:
        notacao += '#'
    elif xeque:
        notacao += '+'
    
    if turno_branco:
        return f"{numero}. {notacao}"
    else:
        return notacao


def fen_completo(tabuleiro, estado) -> str:
    """
    Gera FEN completo da posição.
    
    Args:
        tabuleiro: objeto Tabuleiro
        estado: objeto EstadoJogo
    
    Returns:
        String FEN completa
    """
    posicao = tabuleiro.para_fen()
    parcial = estado.obter_fen_parcial()
    return f"{posicao} {parcial}"
