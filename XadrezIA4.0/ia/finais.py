# -*- coding: utf-8 -*-
"""
Avaliador de Finais de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Optional, Tuple
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO
from tabuleiro import Tabuleiro


class AvaliadorFinais:
    """
    Conhecimento especializado para finais de partida.
    
    Implementa técnicas conhecidas para finais básicos.
    """
    
    # Valores especiais
    VITORIA = 50000
    EMPATE = 0
    
    def __init__(self):
        """Inicializa o avaliador de finais."""
        pass
    
    def avaliar_final(self, tabuleiro: Tabuleiro, turno: str) -> Optional[int]:
        """
        Avalia posição de final se aplicável.
        
        Args:
            tabuleiro: posição
            turno: cor que joga
        
        Returns:
            Avaliação ou None se não for final conhecido
        """
        # Identifica o tipo de final
        pecas = self._contar_pecas(tabuleiro)
        
        # KQ vs K
        if self._eh_final_kq_vs_k(pecas):
            return self._avaliar_kq_vs_k(tabuleiro, pecas)
        
        # KR vs K
        if self._eh_final_kr_vs_k(pecas):
            return self._avaliar_kr_vs_k(tabuleiro, pecas)
        
        # KBB vs K
        if self._eh_final_kbb_vs_k(pecas):
            return self._avaliar_kbb_vs_k(tabuleiro, pecas)
        
        # KBN vs K
        if self._eh_final_kbn_vs_k(pecas):
            return self._avaliar_kbn_vs_k(tabuleiro, pecas)
        
        # KP vs K (peão vs rei)
        if self._eh_final_kp_vs_k(pecas):
            return self._avaliar_kp_vs_k(tabuleiro, pecas)
        
        # Material insuficiente
        if self._material_insuficiente(pecas):
            return self.EMPATE
        
        return None
    
    def _contar_pecas(self, tabuleiro: Tabuleiro) -> dict:
        """Conta peças no tabuleiro."""
        pecas = {
            BRANCO: {REI: 0, RAINHA: 0, TORRE: 0, BISPO: 0, CAVALO: 0, PEAO: 0},
            PRETO: {REI: 0, RAINHA: 0, TORRE: 0, BISPO: 0, CAVALO: 0, PEAO: 0}
        }
        
        posicoes = {BRANCO: {}, PRETO: {}}
        
        for linha in range(8):
            for coluna in range(8):
                peca = tabuleiro.obter_peca(linha, coluna)
                if peca:
                    pecas[peca.cor][peca.tipo] += 1
                    if peca.tipo not in posicoes[peca.cor]:
                        posicoes[peca.cor][peca.tipo] = []
                    posicoes[peca.cor][peca.tipo].append((linha, coluna))
        
        return {'contagem': pecas, 'posicoes': posicoes}
    
    def _eh_final_kq_vs_k(self, pecas: dict) -> bool:
        """Verifica se é KQ vs K."""
        for cor in [BRANCO, PRETO]:
            outro = PRETO if cor == BRANCO else BRANCO
            c = pecas['contagem']
            
            # Cor tem K + Q, outro tem apenas K
            if (c[cor][RAINHA] == 1 and 
                c[cor][TORRE] == 0 and c[cor][BISPO] == 0 and
                c[cor][CAVALO] == 0 and c[cor][PEAO] == 0 and
                c[outro][RAINHA] == 0 and c[outro][TORRE] == 0 and
                c[outro][BISPO] == 0 and c[outro][CAVALO] == 0 and
                c[outro][PEAO] == 0):
                return True
        return False
    
    def _avaliar_kq_vs_k(self, tabuleiro: Tabuleiro, pecas: dict) -> int:
        """Avalia KQ vs K - sempre ganho para o lado com rainha."""
        # Identifica quem tem a rainha
        for cor in [BRANCO, PRETO]:
            if pecas['contagem'][cor][RAINHA] == 1:
                outro = PRETO if cor == BRANCO else BRANCO
                
                # Encontra posições
                pos_rei_fraco = pecas['posicoes'][outro][REI][0]
                pos_rei_forte = pecas['posicoes'][cor][REI][0]
                
                # Bônus por empurrar rei fraco para borda
                borda = self._distancia_borda(pos_rei_fraco)
                
                # Bônus por aproximar reis
                dist_reis = self._distancia_chebyshev(pos_rei_fraco, pos_rei_forte)
                
                valor = self.VITORIA - 100 + (borda * 10) + ((8 - dist_reis) * 5)
                
                return valor if cor == BRANCO else -valor
        
        return 0
    
    def _eh_final_kr_vs_k(self, pecas: dict) -> bool:
        """Verifica se é KR vs K."""
        for cor in [BRANCO, PRETO]:
            outro = PRETO if cor == BRANCO else BRANCO
            c = pecas['contagem']
            
            if (c[cor][TORRE] == 1 and
                c[cor][RAINHA] == 0 and c[cor][BISPO] == 0 and
                c[cor][CAVALO] == 0 and c[cor][PEAO] == 0 and
                c[outro][RAINHA] == 0 and c[outro][TORRE] == 0 and
                c[outro][BISPO] == 0 and c[outro][CAVALO] == 0 and
                c[outro][PEAO] == 0):
                return True
        return False
    
    def _avaliar_kr_vs_k(self, tabuleiro: Tabuleiro, pecas: dict) -> int:
        """Avalia KR vs K - sempre ganho para o lado com torre."""
        for cor in [BRANCO, PRETO]:
            if pecas['contagem'][cor][TORRE] == 1:
                outro = PRETO if cor == BRANCO else BRANCO
                
                pos_rei_fraco = pecas['posicoes'][outro][REI][0]
                pos_rei_forte = pecas['posicoes'][cor][REI][0]
                
                borda = self._distancia_borda(pos_rei_fraco)
                dist_reis = self._distancia_chebyshev(pos_rei_fraco, pos_rei_forte)
                
                valor = self.VITORIA - 200 + (borda * 10) + ((8 - dist_reis) * 5)
                
                return valor if cor == BRANCO else -valor
        
        return 0
    
    def _eh_final_kbb_vs_k(self, pecas: dict) -> bool:
        """Verifica se é KBB vs K."""
        for cor in [BRANCO, PRETO]:
            outro = PRETO if cor == BRANCO else BRANCO
            c = pecas['contagem']
            
            if (c[cor][BISPO] == 2 and
                c[cor][RAINHA] == 0 and c[cor][TORRE] == 0 and
                c[cor][CAVALO] == 0 and c[cor][PEAO] == 0 and
                c[outro][RAINHA] == 0 and c[outro][TORRE] == 0 and
                c[outro][BISPO] == 0 and c[outro][CAVALO] == 0 and
                c[outro][PEAO] == 0):
                return True
        return False
    
    def _avaliar_kbb_vs_k(self, tabuleiro: Tabuleiro, pecas: dict) -> int:
        """Avalia KBB vs K - ganho se bispos de cores diferentes."""
        for cor in [BRANCO, PRETO]:
            if pecas['contagem'][cor][BISPO] == 2:
                posicoes_bispo = pecas['posicoes'][cor][BISPO]
                
                # Verifica cores das casas dos bispos
                cor1 = (posicoes_bispo[0][0] + posicoes_bispo[0][1]) % 2
                cor2 = (posicoes_bispo[1][0] + posicoes_bispo[1][1]) % 2
                
                if cor1 != cor2:  # Bispos de cores diferentes - ganho
                    outro = PRETO if cor == BRANCO else BRANCO
                    pos_rei_fraco = pecas['posicoes'][outro][REI][0]
                    borda = self._distancia_borda(pos_rei_fraco)
                    
                    valor = self.VITORIA - 300 + (borda * 10)
                    return valor if cor == BRANCO else -valor
                else:
                    return self.EMPATE  # Bispos da mesma cor - empate teórico
        
        return 0
    
    def _eh_final_kbn_vs_k(self, pecas: dict) -> bool:
        """Verifica se é KBN vs K."""
        for cor in [BRANCO, PRETO]:
            outro = PRETO if cor == BRANCO else BRANCO
            c = pecas['contagem']
            
            if (c[cor][BISPO] == 1 and c[cor][CAVALO] == 1 and
                c[cor][RAINHA] == 0 and c[cor][TORRE] == 0 and
                c[cor][PEAO] == 0 and
                c[outro][RAINHA] == 0 and c[outro][TORRE] == 0 and
                c[outro][BISPO] == 0 and c[outro][CAVALO] == 0 and
                c[outro][PEAO] == 0):
                return True
        return False
    
    def _avaliar_kbn_vs_k(self, tabuleiro: Tabuleiro, pecas: dict) -> int:
        """Avalia KBN vs K - ganho mas difícil."""
        for cor in [BRANCO, PRETO]:
            if pecas['contagem'][cor][BISPO] == 1 and pecas['contagem'][cor][CAVALO] == 1:
                outro = PRETO if cor == BRANCO else BRANCO
                
                pos_rei_fraco = pecas['posicoes'][outro][REI][0]
                pos_bispo = pecas['posicoes'][cor][BISPO][0]
                
                # Bispo em casa clara ou escura
                cor_bispo = (pos_bispo[0] + pos_bispo[1]) % 2
                
                # Rei fraco deve ir para canto da cor do bispo
                if cor_bispo == 0:  # Casa escura
                    cantos = [(0, 0), (7, 7)]
                else:  # Casa clara
                    cantos = [(0, 7), (7, 0)]
                
                # Distância ao canto mais próximo da cor do bispo
                dist_canto = min(
                    self._distancia_chebyshev(pos_rei_fraco, c) 
                    for c in cantos
                )
                
                valor = self.VITORIA - 400 + ((7 - dist_canto) * 15)
                return valor if cor == BRANCO else -valor
        
        return 0
    
    def _eh_final_kp_vs_k(self, pecas: dict) -> bool:
        """Verifica se é KP vs K."""
        for cor in [BRANCO, PRETO]:
            outro = PRETO if cor == BRANCO else BRANCO
            c = pecas['contagem']
            
            if (c[cor][PEAO] == 1 and
                c[cor][RAINHA] == 0 and c[cor][TORRE] == 0 and
                c[cor][BISPO] == 0 and c[cor][CAVALO] == 0 and
                c[outro][RAINHA] == 0 and c[outro][TORRE] == 0 and
                c[outro][BISPO] == 0 and c[outro][CAVALO] == 0 and
                c[outro][PEAO] == 0):
                return True
        return False
    
    def _avaliar_kp_vs_k(self, tabuleiro: Tabuleiro, pecas: dict) -> int:
        """Avalia KP vs K - depende da oposição e regra do quadrado."""
        for cor in [BRANCO, PRETO]:
            if pecas['contagem'][cor][PEAO] == 1:
                outro = PRETO if cor == BRANCO else BRANCO
                
                pos_peao = pecas['posicoes'][cor][PEAO][0]
                pos_rei_defensor = pecas['posicoes'][outro][REI][0]
                pos_rei_atacante = pecas['posicoes'][cor][REI][0]
                
                linha_peao = pos_peao[0]
                coluna_peao = pos_peao[1]
                
                # Linha de promoção
                linha_promocao = 7 if cor == BRANCO else 0
                dist_promocao = abs(linha_promocao - linha_peao)
                
                # Regra do quadrado
                dist_rei_defensor = max(
                    abs(pos_rei_defensor[0] - linha_promocao),
                    abs(pos_rei_defensor[1] - coluna_peao)
                )
                
                # Se rei defensor dentro do quadrado, pode ser empate
                if dist_rei_defensor <= dist_promocao:
                    # Verifica oposição
                    valor = 1000 + (7 - dist_promocao) * 100
                else:
                    # Rei fora do quadrado - provavelmente ganho
                    valor = self.VITORIA - dist_promocao * 100
                
                return valor if cor == BRANCO else -valor
        
        return 0
    
    def _material_insuficiente(self, pecas: dict) -> bool:
        """Verifica material insuficiente para mate."""
        c_b = pecas['contagem'][BRANCO]
        c_p = pecas['contagem'][PRETO]
        
        # Apenas reis
        total_b = sum(c_b.values()) - c_b[REI]
        total_p = sum(c_p.values()) - c_p[REI]
        
        if total_b == 0 and total_p == 0:
            return True
        
        # K vs K+B ou K vs K+N
        if total_b == 0 and (c_p[BISPO] == 1 or c_p[CAVALO] == 1) and total_p == 1:
            return True
        if total_p == 0 and (c_b[BISPO] == 1 or c_b[CAVALO] == 1) and total_b == 1:
            return True
        
        # K+B vs K+B (mesma cor)
        if c_b[BISPO] == 1 and c_p[BISPO] == 1 and total_b == 1 and total_p == 1:
            # Precisaria verificar cores das casas
            pass
        
        return False
    
    def _distancia_borda(self, pos: Tuple[int, int]) -> int:
        """Calcula distância à borda mais próxima (0=centro, 3=borda)."""
        linha, coluna = pos
        dist_linha = min(linha, 7 - linha)
        dist_coluna = min(coluna, 7 - coluna)
        return 3 - min(dist_linha, dist_coluna)
    
    def _distancia_chebyshev(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Distância de Chebyshev (movimentos de rei)."""
        return max(abs(pos1[0] - pos2[0]), abs(pos1[1] - pos2[1]))
