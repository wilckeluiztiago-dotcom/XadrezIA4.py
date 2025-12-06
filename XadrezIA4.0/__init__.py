# -*- coding: utf-8 -*-
"""
XadrezIA - Jogo de Xadrez com IA Avançada
Autor: Luiz Tiago Wilcke
"""

from .constantes import *
from .pecas import Peca, Rei, Rainha, Torre, Bispo, Cavalo, Peao
from .tabuleiro import Tabuleiro
from .movimentos import Movimento, GeradorMovimentos
from .regras import GerenciadorRegras
from .validador import ValidadorMovimentos
from .estado_jogo import EstadoJogo
from .motor import MotorXadrez

__version__ = '4.0.0'
__author__ = 'Luiz Tiago Wilcke'
__all__ = [
    'Peca', 'Rei', 'Rainha', 'Torre', 'Bispo', 'Cavalo', 'Peao',
    'Tabuleiro', 'Movimento', 'GeradorMovimentos',
    'GerenciadorRegras', 'ValidadorMovimentos',
    'EstadoJogo', 'MotorXadrez'
]
