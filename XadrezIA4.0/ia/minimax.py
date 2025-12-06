# -*- coding: utf-8 -*-
"""
Algoritmo Minimax para Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Tuple, List, Optional
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import BRANCO, PRETO
from tabuleiro import Tabuleiro
from movimentos import Movimento, GeradorMovimentos
from regras import GerenciadorRegras
from validador import ValidadorMovimentos


class AlgoritmoMinimax:
    """
    Implementação do algoritmo Minimax para xadrez.
    
    O algoritmo explora todas as possibilidades até uma profundidade
    definida, assumindo jogo perfeito de ambos os lados.
    """
    
    INFINITO = 999999
    MATE = 100000
    
    def __init__(self, avaliador):
        """
        Inicializa o Minimax.
        
        Args:
            avaliador: instância do avaliador de posições
        """
        self.avaliador = avaliador
        self.nos_visitados = 0
        self.profundidade_maxima = 4
    
    def buscar_melhor_movimento(self, tabuleiro: Tabuleiro, 
                                 turno: str,
                                 profundidade: int = None) -> Tuple[Optional[Movimento], int]:
        """
        Busca o melhor movimento usando Minimax.
        
        Args:
            tabuleiro: posição atual
            turno: cor que vai jogar
            profundidade: profundidade da busca
        
        Returns:
            (melhor_movimento, avaliacao)
        """
        if profundidade is not None:
            self.profundidade_maxima = profundidade
        
        self.nos_visitados = 0
        
        regras = GerenciadorRegras(tabuleiro)
        validador = ValidadorMovimentos(tabuleiro, regras)
        
        movimentos = validador.movimentos_legais(turno)
        
        if not movimentos:
            # Xeque-mate ou afogamento
            gerador = GeradorMovimentos(tabuleiro)
            if gerador.rei_em_xeque(turno):
                return None, -self.MATE
            return None, 0
        
        melhor_movimento = None
        maximizando = (turno == BRANCO)
        
        if maximizando:
            melhor_valor = -self.INFINITO
            for movimento in movimentos:
                # Aplica movimento
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                
                # Busca recursiva
                valor = self._minimax(
                    tabuleiro_novo, 
                    self.profundidade_maxima - 1, 
                    False,
                    PRETO
                )
                
                if valor > melhor_valor:
                    melhor_valor = valor
                    melhor_movimento = movimento
        else:
            melhor_valor = self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                
                valor = self._minimax(
                    tabuleiro_novo, 
                    self.profundidade_maxima - 1, 
                    True,
                    BRANCO
                )
                
                if valor < melhor_valor:
                    melhor_valor = valor
                    melhor_movimento = movimento
        
        return melhor_movimento, melhor_valor
    
    def _minimax(self, tabuleiro: Tabuleiro, profundidade: int, 
                 maximizando: bool, turno: str) -> int:
        """
        Função recursiva do Minimax.
        
        Args:
            tabuleiro: posição atual
            profundidade: profundidade restante
            maximizando: se está maximizando
            turno: cor do turno atual
        
        Returns:
            Avaliação da posição
        """
        self.nos_visitados += 1
        
        # Condição de parada: profundidade zero
        if profundidade == 0:
            return self.avaliador.avaliar(tabuleiro, BRANCO)
        
        regras = GerenciadorRegras(tabuleiro)
        validador = ValidadorMovimentos(tabuleiro, regras)
        movimentos = validador.movimentos_legais(turno)
        
        # Sem movimentos: mate ou afogamento
        if not movimentos:
            gerador = GeradorMovimentos(tabuleiro)
            if gerador.rei_em_xeque(turno):
                # Xeque-mate
                if maximizando:
                    return -self.MATE + (self.profundidade_maxima - profundidade)
                else:
                    return self.MATE - (self.profundidade_maxima - profundidade)
            return 0  # Afogamento
        
        cor_proxima = PRETO if turno == BRANCO else BRANCO
        
        if maximizando:
            melhor = -self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                valor = self._minimax(tabuleiro_novo, profundidade - 1, False, cor_proxima)
                melhor = max(melhor, valor)
            return melhor
        else:
            melhor = self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                valor = self._minimax(tabuleiro_novo, profundidade - 1, True, cor_proxima)
                melhor = min(melhor, valor)
            return melhor
    
    def _aplicar_movimento(self, tabuleiro: Tabuleiro, movimento: Movimento) -> Tabuleiro:
        """
        Aplica um movimento a uma cópia do tabuleiro.
        
        Args:
            tabuleiro: tabuleiro original
            movimento: movimento a aplicar
        
        Returns:
            Novo tabuleiro com movimento aplicado
        """
        novo = tabuleiro.copia()
        
        if movimento.roque:
            # Roque
            regras = GerenciadorRegras(novo)
            regras.executar_roque(movimento)
        elif movimento.en_passant:
            # En passant
            novo.mover_peca(movimento.origem, movimento.destino)
            # Remove peão capturado
            novo.remover_peca(movimento.origem[0], movimento.destino[1])
        elif movimento.promocao:
            # Promoção
            from pecas import criar_peca
            novo.remover_peca(movimento.origem[0], movimento.origem[1])
            if movimento.captura:
                novo.remover_peca(movimento.destino[0], movimento.destino[1])
            nova_peca = criar_peca(movimento.promocao, movimento.peca.cor)
            novo.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            # Movimento normal
            novo.mover_peca(movimento.origem, movimento.destino)
        
        return novo
    
    def estatisticas(self) -> dict:
        """Retorna estatísticas da última busca."""
        return {
            'nos_visitados': self.nos_visitados,
            'profundidade': self.profundidade_maxima
        }
