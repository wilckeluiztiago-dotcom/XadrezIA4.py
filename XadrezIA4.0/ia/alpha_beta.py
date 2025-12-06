# -*- coding: utf-8 -*-
"""
Algoritmo Alpha-Beta Pruning para Xadrez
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


class AlgoritmoAlphaBeta:
    """
    Algoritmo Minimax com poda Alpha-Beta.
    
    Otimização do Minimax que elimina ramos que não precisam
    ser explorados, reduzindo drasticamente o número de nós.
    """
    
    INFINITO = 999999
    MATE = 100000
    
    def __init__(self, avaliador, ordenador=None, tabela_transposicao=None):
        """
        Inicializa o Alpha-Beta.
        
        Args:
            avaliador: avaliador de posições
            ordenador: ordenador de movimentos (opcional)
            tabela_transposicao: tabela de transposição (opcional)
        """
        self.avaliador = avaliador
        self.ordenador = ordenador
        self.tabela_tt = tabela_transposicao
        
        self.nos_visitados = 0
        self.nos_podados = 0
        self.profundidade_maxima = 4
    
    def buscar_melhor_movimento(self, tabuleiro: Tabuleiro,
                                 turno: str,
                                 profundidade: int = None,
                                 alpha: int = None,
                                 beta: int = None) -> Tuple[Optional[Movimento], int]:
        """
        Busca o melhor movimento usando Alpha-Beta.
        
        Args:
            tabuleiro: posição atual
            turno: cor que vai jogar
            profundidade: profundidade da busca
            alpha: valor alpha inicial
            beta: valor beta inicial
        
        Returns:
            (melhor_movimento, avaliacao)
        """
        if profundidade is not None:
            self.profundidade_maxima = profundidade
        
        if alpha is None:
            alpha = -self.INFINITO
        if beta is None:
            beta = self.INFINITO
        
        self.nos_visitados = 0
        self.nos_podados = 0
        
        regras = GerenciadorRegras(tabuleiro)
        validador = ValidadorMovimentos(tabuleiro, regras)
        movimentos = validador.movimentos_legais(turno)
        
        if not movimentos:
            gerador = GeradorMovimentos(tabuleiro)
            if gerador.rei_em_xeque(turno):
                return None, -self.MATE
            return None, 0
        
        # Ordena movimentos se ordenador disponível
        if self.ordenador:
            movimentos = self.ordenador.ordenar(movimentos, tabuleiro)
        
        melhor_movimento = movimentos[0]
        maximizando = (turno == BRANCO)
        
        if maximizando:
            melhor_valor = -self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                valor = self._alpha_beta(
                    tabuleiro_novo,
                    self.profundidade_maxima - 1,
                    alpha, beta,
                    False,
                    PRETO
                )
                
                if valor > melhor_valor:
                    melhor_valor = valor
                    melhor_movimento = movimento
                
                alpha = max(alpha, valor)
                if beta <= alpha:
                    self.nos_podados += 1
                    break
        else:
            melhor_valor = self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                valor = self._alpha_beta(
                    tabuleiro_novo,
                    self.profundidade_maxima - 1,
                    alpha, beta,
                    True,
                    BRANCO
                )
                
                if valor < melhor_valor:
                    melhor_valor = valor
                    melhor_movimento = movimento
                
                beta = min(beta, valor)
                if beta <= alpha:
                    self.nos_podados += 1
                    break
        
        return melhor_movimento, melhor_valor
    
    def _alpha_beta(self, tabuleiro: Tabuleiro, profundidade: int,
                    alpha: int, beta: int,
                    maximizando: bool, turno: str) -> int:
        """
        Função recursiva Alpha-Beta.
        
        Args:
            tabuleiro: posição atual
            profundidade: profundidade restante
            alpha: limite inferior
            beta: limite superior
            maximizando: se está maximizando
            turno: cor do turno
        
        Returns:
            Avaliação da posição
        """
        self.nos_visitados += 1
        
        # Verifica tabela de transposição
        if self.tabela_tt:
            entrada = self.tabela_tt.consultar(tabuleiro.hash_zobrist)
            if entrada and entrada['profundidade'] >= profundidade:
                if entrada['tipo'] == 'EXACT':
                    return entrada['valor']
                elif entrada['tipo'] == 'LOWER' and entrada['valor'] >= beta:
                    return entrada['valor']
                elif entrada['tipo'] == 'UPPER' and entrada['valor'] <= alpha:
                    return entrada['valor']
        
        # Profundidade zero: avalia
        if profundidade == 0:
            return self.avaliador.avaliar(tabuleiro, BRANCO)
        
        regras = GerenciadorRegras(tabuleiro)
        validador = ValidadorMovimentos(tabuleiro, regras)
        movimentos = validador.movimentos_legais(turno)
        
        # Sem movimentos
        if not movimentos:
            gerador = GeradorMovimentos(tabuleiro)
            if gerador.rei_em_xeque(turno):
                if maximizando:
                    return -self.MATE + (self.profundidade_maxima - profundidade)
                else:
                    return self.MATE - (self.profundidade_maxima - profundidade)
            return 0
        
        # Ordena movimentos
        if self.ordenador:
            movimentos = self.ordenador.ordenar(movimentos, tabuleiro)
        
        cor_proxima = PRETO if turno == BRANCO else BRANCO
        alpha_original = alpha
        
        if maximizando:
            valor = -self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                valor = max(valor, self._alpha_beta(
                    tabuleiro_novo, profundidade - 1,
                    alpha, beta,
                    False, cor_proxima
                ))
                
                alpha = max(alpha, valor)
                if beta <= alpha:
                    self.nos_podados += 1
                    break
        else:
            valor = self.INFINITO
            for movimento in movimentos:
                tabuleiro_novo = self._aplicar_movimento(tabuleiro, movimento)
                valor = min(valor, self._alpha_beta(
                    tabuleiro_novo, profundidade - 1,
                    alpha, beta,
                    True, cor_proxima
                ))
                
                beta = min(beta, valor)
                if beta <= alpha:
                    self.nos_podados += 1
                    break
        
        # Guarda na tabela de transposição
        if self.tabela_tt:
            if valor <= alpha_original:
                tipo = 'UPPER'
            elif valor >= beta:
                tipo = 'LOWER'
            else:
                tipo = 'EXACT'
            
            self.tabela_tt.guardar(
                tabuleiro.hash_zobrist,
                profundidade,
                valor,
                tipo,
                None
            )
        
        return valor
    
    def _aplicar_movimento(self, tabuleiro: Tabuleiro, movimento: Movimento) -> Tabuleiro:
        """Aplica movimento e retorna novo tabuleiro."""
        novo = tabuleiro.copia()
        
        if movimento.roque:
            regras = GerenciadorRegras(novo)
            regras.executar_roque(movimento)
        elif movimento.en_passant:
            novo.mover_peca(movimento.origem, movimento.destino)
            novo.remover_peca(movimento.origem[0], movimento.destino[1])
        elif movimento.promocao:
            from pecas import criar_peca
            novo.remover_peca(movimento.origem[0], movimento.origem[1])
            if movimento.captura:
                novo.remover_peca(movimento.destino[0], movimento.destino[1])
            nova_peca = criar_peca(movimento.promocao, movimento.peca.cor)
            novo.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            novo.mover_peca(movimento.origem, movimento.destino)
        
        return novo
    
    def buscar_iterativo(self, tabuleiro: Tabuleiro, turno: str,
                         profundidade_max: int = 6,
                         tempo_limite: float = None) -> Tuple[Optional[Movimento], int]:
        """
        Busca iterativa com aprofundamento progressivo.
        
        Args:
            tabuleiro: posição atual
            turno: cor que vai jogar
            profundidade_max: profundidade máxima
            tempo_limite: limite de tempo em segundos
        
        Returns:
            (melhor_movimento, avaliacao)
        """
        import time
        
        inicio = time.time()
        melhor_movimento = None
        melhor_valor = 0
        
        for prof in range(1, profundidade_max + 1):
            self.profundidade_maxima = prof
            
            movimento, valor = self.buscar_melhor_movimento(tabuleiro, turno, prof)
            
            if movimento:
                melhor_movimento = movimento
                melhor_valor = valor
            
            # Verifica tempo
            if tempo_limite and (time.time() - inicio) > tempo_limite:
                break
            
            # Para se encontrou mate
            if abs(valor) > self.MATE - 100:
                break
        
        return melhor_movimento, melhor_valor
    
    def estatisticas(self) -> dict:
        """Retorna estatísticas da última busca."""
        return {
            'nos_visitados': self.nos_visitados,
            'nos_podados': self.nos_podados,
            'profundidade': self.profundidade_maxima,
            'eficiencia_poda': (
                self.nos_podados / max(1, self.nos_visitados) * 100
            )
        }
