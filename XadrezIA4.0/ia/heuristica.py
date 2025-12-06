# -*- coding: utf-8 -*-
"""
Heurísticas Avançadas de Busca
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO
from tabuleiro import Tabuleiro
from movimentos import Movimento, GeradorMovimentos


class HeuristicasAvancadas:
    """
    Heurísticas avançadas para otimizar a busca.
    
    Inclui: Null Move Pruning, Late Move Reductions,
    Quiescence Search e extensões de busca.
    """
    
    # Parâmetros
    NULL_MOVE_REDUCAO = 2
    LMR_LIMITE_MOVIMENTOS = 4
    LMR_LIMITE_PROFUNDIDADE = 3
    QUIESCENCE_PROFUNDIDADE = 4
    
    def __init__(self, avaliador):
        """
        Inicializa as heurísticas.
        
        Args:
            avaliador: avaliador de posições
        """
        self.avaliador = avaliador
    
    def null_move_permitido(self, tabuleiro: Tabuleiro, cor: str, 
                            profundidade: int, em_xeque: bool) -> bool:
        """
        Verifica se null move pruning é aplicável.
        
        Null move não deve ser usado se:
        - Estiver em xeque
        - Posição de zugzwang provável (final com poucos peões)
        - Profundidade muito baixa
        
        Args:
            tabuleiro: posição atual
            cor: cor que joga
            profundidade: profundidade restante
            em_xeque: se está em xeque
        
        Returns:
            True se null move é permitido
        """
        if em_xeque:
            return False
        
        if profundidade <= self.NULL_MOVE_REDUCAO:
            return False
        
        # Evita zugzwang - verifica se tem peças além de rei e peões
        pecas = tabuleiro.encontrar_pecas(cor)
        pecas_grandes = sum(1 for p, _, _ in pecas 
                          if p.tipo not in [REI, PEAO])
        
        if pecas_grandes < 2:
            return False
        
        return True
    
    def lmr_aplicavel(self, movimento: Movimento, numero_movimento: int,
                      profundidade: int, em_xeque: bool) -> bool:
        """
        Verifica se Late Move Reduction é aplicável.
        
        LMR reduz profundidade de busca para movimentos ordenados
        mais tarde, que provavelmente são piores.
        
        Args:
            movimento: movimento a avaliar
            numero_movimento: posição na lista ordenada
            profundidade: profundidade restante
            em_xeque: se dá xeque
        
        Returns:
            True se LMR é aplicável
        """
        # Não aplica em capturas
        if movimento.captura:
            return False
        
        # Não aplica em promoções
        if movimento.promocao:
            return False
        
        # Não aplica se dá xeque
        if em_xeque:
            return False
        
        # Não aplica nos primeiros movimentos
        if numero_movimento < self.LMR_LIMITE_MOVIMENTOS:
            return False
        
        # Não aplica em profundidade baixa
        if profundidade < self.LMR_LIMITE_PROFUNDIDADE:
            return False
        
        return True
    
    def calcular_reducao_lmr(self, profundidade: int, 
                              numero_movimento: int) -> int:
        """
        Calcula a redução para LMR.
        
        Args:
            profundidade: profundidade atual
            numero_movimento: posição na lista
        
        Returns:
            Número de níveis a reduzir
        """
        # Fórmula logarítmica
        import math
        
        reducao = int(math.log2(profundidade) + math.log2(numero_movimento))
        reducao = min(reducao, profundidade - 1)
        return max(reducao, 1)
    
    def extensao_xeque(self, em_xeque: bool) -> int:
        """
        Extensão de busca quando há xeque.
        
        Args:
            em_xeque: se está em xeque
        
        Returns:
            Extensão (0 ou 1)
        """
        return 1 if em_xeque else 0
    
    def extensao_captura_recaptura(self, movimento: Movimento,
                                    ultimo_movimento: Movimento = None) -> int:
        """
        Extensão para recapturas na mesma casa.
        
        Args:
            movimento: movimento atual
            ultimo_movimento: movimento anterior
        
        Returns:
            Extensão (0 ou 1)
        """
        if ultimo_movimento is None:
            return 0
        
        if movimento.captura and ultimo_movimento.captura:
            if movimento.destino == ultimo_movimento.destino:
                return 1
        
        return 0
    
    def extensao_peao_setima(self, movimento: Movimento) -> int:
        """
        Extensão para peão chegando na sétima fila.
        
        Args:
            movimento: movimento
        
        Returns:
            Extensão (0 ou 1)
        """
        if movimento.peca.tipo != PEAO:
            return 0
        
        linha_destino = movimento.destino[0]
        
        if movimento.peca.cor == BRANCO and linha_destino == 6:
            return 1
        if movimento.peca.cor == PRETO and linha_destino == 1:
            return 1
        
        return 0
    
    def quiescence_search(self, tabuleiro: Tabuleiro, turno: str,
                          alpha: int, beta: int,
                          profundidade: int = 0) -> int:
        """
        Busca de quiescência - avalia capturas até posição calma.
        
        Args:
            tabuleiro: posição
            turno: cor que joga
            alpha: limite inferior
            beta: limite superior
            profundidade: profundidade da quiescence
        
        Returns:
            Avaliação
        """
        # Avaliação estática
        stand_pat = self.avaliador.avaliar(tabuleiro, turno)
        
        if profundidade >= self.QUIESCENCE_PROFUNDIDADE:
            return stand_pat
        
        if turno == BRANCO:
            if stand_pat >= beta:
                return beta
            if stand_pat > alpha:
                alpha = stand_pat
        else:
            if stand_pat <= alpha:
                return alpha
            if stand_pat < beta:
                beta = stand_pat
        
        # Gera apenas capturas
        gerador = GeradorMovimentos(tabuleiro)
        capturas = gerador.gerar_todos_movimentos(turno, apenas_capturas=True)
        
        # Ordena por MVV-LVA
        capturas.sort(
            key=lambda m: (
                VALORES_PECAS.get(m.captura.tipo, 0) if m.captura else 0
            ) - VALORES_PECAS.get(m.peca.tipo, 0) // 10,
            reverse=True
        )
        
        cor_proxima = PRETO if turno == BRANCO else BRANCO
        
        for captura in capturas:
            # Delta pruning - poda se ganho máximo não melhora alpha
            delta = VALORES_PECAS.get(captura.captura.tipo, 0) if captura.captura else 0
            if turno == BRANCO and stand_pat + delta + 200 < alpha:
                continue
            if turno == PRETO and stand_pat - delta - 200 > beta:
                continue
            
            # Aplica captura
            novo_tabuleiro = self._aplicar_movimento(tabuleiro, captura)
            
            # Busca recursiva
            valor = self.quiescence_search(
                novo_tabuleiro, cor_proxima,
                alpha, beta, profundidade + 1
            )
            
            if turno == BRANCO:
                if valor >= beta:
                    return beta
                if valor > alpha:
                    alpha = valor
            else:
                if valor <= alpha:
                    return alpha
                if valor < beta:
                    beta = valor
        
        return alpha if turno == BRANCO else beta
    
    def see(self, tabuleiro: Tabuleiro, movimento: Movimento) -> int:
        """
        Static Exchange Evaluation - avalia troca de peças.
        
        Args:
            tabuleiro: posição
            movimento: captura a avaliar
        
        Returns:
            Valor esperado da troca
        """
        if not movimento.captura:
            return 0
        
        destino = movimento.destino
        valor_captura = VALORES_PECAS[movimento.captura.tipo]
        
        # Simula sequência de capturas
        valores = [valor_captura]
        atacante_atual = movimento.peca.tipo
        cor_atual = PRETO if movimento.peca.cor == BRANCO else BRANCO
        
        # Encontra menores atacantes de cada lado
        tabuleiro_temp = tabuleiro.copia()
        tabuleiro_temp.mover_peca(movimento.origem, destino)
        
        for _ in range(16):  # Máximo de capturas
            menor_atacante = self._menor_atacante(tabuleiro_temp, destino, cor_atual)
            
            if menor_atacante is None:
                break
            
            valores.append(VALORES_PECAS[atacante_atual])
            atacante_atual = menor_atacante[0].tipo
            
            # Aplica captura
            tabuleiro_temp.mover_peca(menor_atacante[1], destino)
            cor_atual = BRANCO if cor_atual == PRETO else PRETO
        
        # Calcula valor minimax da sequência
        while len(valores) > 1:
            if len(valores) % 2 == 0:
                valores[-2] = min(valores[-2], valores[-2] - valores[-1])
            else:
                valores[-2] = max(valores[-2], valores[-2] - valores[-1])
            valores.pop()
        
        return valores[0]
    
    def _menor_atacante(self, tabuleiro: Tabuleiro, 
                        destino: Tuple[int, int], 
                        cor: str) -> Optional[Tuple]:
        """Encontra o menor atacante de uma casa."""
        gerador = GeradorMovimentos(tabuleiro)
        
        menor = None
        menor_valor = float('inf')
        
        for linha in range(8):
            for coluna in range(8):
                peca = tabuleiro.obter_peca(linha, coluna)
                if peca and peca.cor == cor:
                    movimentos = gerador.gerar_movimentos_peca(linha, coluna)
                    for mov in movimentos:
                        if mov.destino == destino:
                            valor = VALORES_PECAS[peca.tipo]
                            if valor < menor_valor:
                                menor_valor = valor
                                menor = (peca, (linha, coluna))
        
        return menor
    
    def _aplicar_movimento(self, tabuleiro: Tabuleiro, 
                           movimento: Movimento) -> Tabuleiro:
        """Aplica movimento e retorna novo tabuleiro."""
        novo = tabuleiro.copia()
        novo.mover_peca(movimento.origem, movimento.destino)
        return novo


# Variáveis para import
from constantes import VALORES_PECAS
