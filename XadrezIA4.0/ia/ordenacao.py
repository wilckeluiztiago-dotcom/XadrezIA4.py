# -*- coding: utf-8 -*-
"""
Ordenação de Movimentos para Otimização de Busca
Autor: Luiz Tiago Wilcke
"""

from typing import List
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import VALORES_PECAS, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO
from tabuleiro import Tabuleiro
from movimentos import Movimento


class OrdenadorMovimentos:
    """
    Ordena movimentos para melhorar eficiência da poda alpha-beta.
    
    Usa MVV-LVA (Most Valuable Victim - Least Valuable Attacker),
    killer moves e heurística de histórico.
    """
    
    # Pontuações base
    PONTUACAO_CAPTURA_BASE = 10000
    PONTUACAO_PROMOCAO = 9000
    PONTUACAO_KILLER = 8000
    PONTUACAO_XEQUE = 5000
    PONTUACAO_CASTELO = 500
    
    def __init__(self, tabela_killer=None, tabela_historico=None, tabela_tt=None):
        """
        Inicializa o ordenador.
        
        Args:
            tabela_killer: tabela de killer moves
            tabela_historico: tabela de histórico
            tabela_tt: tabela de transposição
        """
        self.killer = tabela_killer
        self.historico = tabela_historico
        self.tt = tabela_tt
        self.profundidade_atual = 0
    
    def ordenar(self, movimentos: List[Movimento], 
                tabuleiro: Tabuleiro = None,
                profundidade: int = 0,
                hash_pv: int = None) -> List[Movimento]:
        """
        Ordena movimentos por probabilidade de ser bom.
        
        Args:
            movimentos: lista de movimentos
            tabuleiro: tabuleiro atual
            profundidade: profundidade na árvore
            hash_pv: hash para buscar PV move
        
        Returns:
            Lista ordenada (melhores primeiro)
        """
        self.profundidade_atual = profundidade
        
        # Calcula pontuação para cada movimento
        for movimento in movimentos:
            movimento.pontuacao = self._calcular_pontuacao(
                movimento, tabuleiro, profundidade, hash_pv
            )
        
        # Ordena por pontuação (maior primeiro)
        movimentos.sort(key=lambda m: m.pontuacao, reverse=True)
        
        return movimentos
    
    def _calcular_pontuacao(self, movimento: Movimento, 
                            tabuleiro: Tabuleiro,
                            profundidade: int,
                            hash_pv: int) -> int:
        """
        Calcula pontuação de um movimento.
        
        Args:
            movimento: movimento a pontuar
            tabuleiro: tabuleiro
            profundidade: profundidade atual
            hash_pv: hash para PV
        
        Returns:
            Pontuação
        """
        pontuacao = 0
        
        # 1. PV move (da tabela de transposição)
        if hash_pv and self.tt:
            pv_move = self.tt.obter_melhor_movimento(hash_pv)
            if pv_move and pv_move == movimento:
                return 100000  # Prioridade máxima
        
        # 2. Capturas - MVV-LVA
        if movimento.captura:
            valor_vitima = VALORES_PECAS[movimento.captura.tipo]
            valor_atacante = VALORES_PECAS[movimento.peca.tipo]
            
            # MVV-LVA: prefere capturar peças valiosas com peças baratas
            mvv_lva = valor_vitima - valor_atacante // 10
            pontuacao += self.PONTUACAO_CAPTURA_BASE + mvv_lva
        
        # 3. Promoções
        if movimento.promocao:
            pontuacao += self.PONTUACAO_PROMOCAO
            if movimento.promocao == RAINHA:
                pontuacao += 500
        
        # 4. Killer moves
        if self.killer and self.killer.eh_killer(profundidade, movimento):
            pontuacao += self.PONTUACAO_KILLER
        
        # 5. Heurística de histórico
        if self.historico:
            pontuacao += self.historico.obter(movimento)
        
        # 6. Roque
        if movimento.roque:
            pontuacao += self.PONTUACAO_CASTELO
        
        # 7. Bônus posicionais básicos
        pontuacao += self._bonus_posicional(movimento)
        
        return pontuacao
    
    def _bonus_posicional(self, movimento: Movimento) -> int:
        """
        Calcula bônus posicionais simples.
        
        Args:
            movimento: movimento
        
        Returns:
            Bônus
        """
        bonus = 0
        destino = movimento.destino
        
        # Bônus para mover ao centro
        centro_linha = abs(destino[0] - 3.5)
        centro_coluna = abs(destino[1] - 3.5)
        distancia_centro = centro_linha + centro_coluna
        bonus += int(10 - distancia_centro * 2)
        
        # Cavalos preferem centro
        if movimento.peca.tipo == CAVALO:
            bonus += int((7 - distancia_centro) * 2)
        
        # Peões gostam de avançar
        if movimento.peca.tipo == PEAO:
            direcao = 1 if movimento.peca.cor == 'branco' else -1
            avanco = destino[0] if direcao == 1 else (7 - destino[0])
            bonus += avanco * 5
        
        return bonus
    
    def ordenar_capturas(self, movimentos: List[Movimento]) -> List[Movimento]:
        """
        Ordena apenas capturas usando MVV-LVA.
        
        Args:
            movimentos: lista de capturas
        
        Returns:
            Lista ordenada
        """
        def mvv_lva(mov):
            if mov.captura:
                return (
                    VALORES_PECAS[mov.captura.tipo] * 10 -
                    VALORES_PECAS[mov.peca.tipo]
                )
            return 0
        
        return sorted(movimentos, key=mvv_lva, reverse=True)
    
    def atualizar_killer(self, movimento: Movimento, profundidade: int):
        """Atualiza tabela de killer moves."""
        if self.killer:
            self.killer.adicionar(profundidade, movimento)
    
    def atualizar_historico(self, movimento: Movimento, profundidade: int):
        """Atualiza tabela de histórico."""
        if self.historico:
            self.historico.atualizar(movimento, profundidade)


def demonstrar_ordenacao():
    """Demonstra a ordenação de movimentos."""
    from tabuleiro import Tabuleiro
    from movimentos import GeradorMovimentos
    
    tabuleiro = Tabuleiro()
    tabuleiro.posicao_inicial()
    
    gerador = GeradorMovimentos(tabuleiro)
    movimentos = gerador.gerar_todos_movimentos('branco')
    
    ordenador = OrdenadorMovimentos()
    ordenados = ordenador.ordenar(movimentos, tabuleiro)
    
    print("Top 10 movimentos ordenados:")
    for i, mov in enumerate(ordenados[:10], 1):
        print(f"{i}. {mov.origem} -> {mov.destino} (pont: {mov.pontuacao})")


if __name__ == "__main__":
    demonstrar_ordenacao()
