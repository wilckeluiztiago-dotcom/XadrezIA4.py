# -*- coding: utf-8 -*-
"""
Avaliador de Posições de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Tuple, List, Optional
from dataclasses import dataclass
import sys
import os

# Adiciona o diretório pai ao path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import (
    BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO,
    VALORES_PECAS, TABELAS_POSICAO, TABELA_REI_FINAL,
    TAMANHO_TABULEIRO
)
from tabuleiro import Tabuleiro
from pecas import Peca


@dataclass
class AvaliacaoPosicao:
    """Resultado detalhado da avaliação."""
    pontuacao_total: int
    material_branco: int
    material_preto: int
    posicional_branco: int
    posicional_preto: int
    mobilidade: int
    seguranca_rei: int
    estrutura_peoes: int
    eh_final: bool


class Avaliador:
    """
    Avalia posições de xadrez.
    
    Utiliza múltiplos fatores: material, posição, mobilidade, 
    estrutura de peões e segurança do rei.
    """
    
    # Constantes de avaliação
    BONUS_BISPO_PAR = 30
    PENALIDADE_PEAO_ISOLADO = -15
    PENALIDADE_PEAO_DOBRADO = -10
    BONUS_PEAO_PASSADO = 50
    BONUS_TORRE_COLUNA_ABERTA = 25
    BONUS_TORRE_COLUNA_SEMI_ABERTA = 15
    BONUS_CAVALO_POSTO_AVANCADO = 20
    PENALIDADE_REI_EXPOSTO = -40
    BONUS_CONTROLE_CENTRO = 10
    
    def __init__(self):
        """Inicializa o avaliador."""
        self._cache = {}
    
    def avaliar(self, tabuleiro: Tabuleiro, turno: str) -> int:
        """
        Avalia a posição do ponto de vista do turno atual.
        
        Args:
            tabuleiro: posição a avaliar
            turno: cor cujo ponto de vista usar
        
        Returns:
            Pontuação em centésimos de peão (positivo = bom para turno)
        """
        # Verifica cache
        hash_pos = tabuleiro.hash_zobrist
        if hash_pos in self._cache:
            valor = self._cache[hash_pos]
            return valor if turno == BRANCO else -valor
        
        # Calcula avaliação
        avaliacao = self._avaliar_completo(tabuleiro)
        
        # Guarda no cache
        self._cache[hash_pos] = avaliacao.pontuacao_total
        
        # Retorna do ponto de vista correto
        if turno == BRANCO:
            return avaliacao.pontuacao_total
        else:
            return -avaliacao.pontuacao_total
    
    def avaliar_detalhado(self, tabuleiro: Tabuleiro) -> AvaliacaoPosicao:
        """
        Retorna avaliação detalhada da posição.
        
        Args:
            tabuleiro: posição a avaliar
        
        Returns:
            Objeto AvaliacaoPosicao com detalhes
        """
        return self._avaliar_completo(tabuleiro)
    
    def _avaliar_completo(self, tabuleiro: Tabuleiro) -> AvaliacaoPosicao:
        """Avaliação completa da posição."""
        # Verifica se é final
        eh_final = tabuleiro.eh_final_jogo()
        
        # Material
        material_branco = self._avaliar_material(tabuleiro, BRANCO)
        material_preto = self._avaliar_material(tabuleiro, PRETO)
        
        # Posicional (piece-square tables)
        posicional_branco = self._avaliar_posicional(tabuleiro, BRANCO, eh_final)
        posicional_preto = self._avaliar_posicional(tabuleiro, PRETO, eh_final)
        
        # Mobilidade
        mobilidade = self._avaliar_mobilidade(tabuleiro)
        
        # Estrutura de peões
        estrutura = self._avaliar_estrutura_peoes(tabuleiro)
        
        # Segurança do rei
        seguranca = self._avaliar_seguranca_rei(tabuleiro)
        
        # Bônus diversos
        bonus = self._avaliar_bonus(tabuleiro)
        
        # Pontuação total (do ponto de vista das brancas)
        pontuacao = (
            (material_branco - material_preto) +
            (posicional_branco - posicional_preto) +
            mobilidade +
            estrutura +
            seguranca +
            bonus
        )
        
        return AvaliacaoPosicao(
            pontuacao_total=pontuacao,
            material_branco=material_branco,
            material_preto=material_preto,
            posicional_branco=posicional_branco,
            posicional_preto=posicional_preto,
            mobilidade=mobilidade,
            seguranca_rei=seguranca,
            estrutura_peoes=estrutura,
            eh_final=eh_final
        )
    
    def _avaliar_material(self, tabuleiro: Tabuleiro, cor: str) -> int:
        """Avalia o material de uma cor."""
        total = 0
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = tabuleiro.obter_peca(linha, coluna)
                if peca is not None and peca.cor == cor:
                    total += VALORES_PECAS[peca.tipo]
        return total
    
    def _avaliar_posicional(self, tabuleiro: Tabuleiro, cor: str, eh_final: bool) -> int:
        """Avalia bônus posicionais usando piece-square tables."""
        total = 0
        
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = tabuleiro.obter_peca(linha, coluna)
                if peca is None or peca.cor != cor:
                    continue
                
                # Obtém tabela apropriada
                if peca.tipo == REI and eh_final:
                    tabela = TABELA_REI_FINAL
                else:
                    tabela = TABELAS_POSICAO.get(peca.tipo)
                
                if tabela is None:
                    continue
                
                # Para pretas, espelha a tabela
                if cor == BRANCO:
                    total += tabela[linha][coluna]
                else:
                    total += tabela[7 - linha][coluna]
        
        return total
    
    def _avaliar_mobilidade(self, tabuleiro: Tabuleiro) -> int:
        """Avalia mobilidade das peças."""
        from movimentos import GeradorMovimentos
        
        gerador = GeradorMovimentos(tabuleiro)
        
        movimentos_branco = len(gerador.gerar_todos_movimentos(BRANCO))
        movimentos_preto = len(gerador.gerar_todos_movimentos(PRETO))
        
        # 2 pontos por movimento disponível
        return 2 * (movimentos_branco - movimentos_preto)
    
    def _avaliar_estrutura_peoes(self, tabuleiro: Tabuleiro) -> int:
        """Avalia a estrutura de peões."""
        pontuacao = 0
        
        for cor in [BRANCO, PRETO]:
            fator = 1 if cor == BRANCO else -1
            
            # Encontra peões
            peoes_coluna = [[] for _ in range(8)]
            for linha in range(TAMANHO_TABULEIRO):
                for coluna in range(TAMANHO_TABULEIRO):
                    peca = tabuleiro.obter_peca(linha, coluna)
                    if peca and peca.tipo == PEAO and peca.cor == cor:
                        peoes_coluna[coluna].append(linha)
            
            for coluna in range(8):
                peoes = peoes_coluna[coluna]
                
                # Peões dobrados
                if len(peoes) > 1:
                    pontuacao += fator * self.PENALIDADE_PEAO_DOBRADO * (len(peoes) - 1)
                
                for linha in peoes:
                    # Peão isolado (sem peões nas colunas adjacentes)
                    tem_vizinho = False
                    for c_adj in [coluna - 1, coluna + 1]:
                        if 0 <= c_adj < 8 and peoes_coluna[c_adj]:
                            tem_vizinho = True
                            break
                    
                    if not tem_vizinho:
                        pontuacao += fator * self.PENALIDADE_PEAO_ISOLADO
                    
                    # Peão passado
                    if self._eh_peao_passado(tabuleiro, linha, coluna, cor):
                        # Bônus maior quanto mais avançado
                        if cor == BRANCO:
                            rank = linha
                        else:
                            rank = 7 - linha
                        pontuacao += fator * self.BONUS_PEAO_PASSADO * rank // 4
        
        return pontuacao
    
    def _eh_peao_passado(self, tabuleiro: Tabuleiro, linha: int, coluna: int, cor: str) -> bool:
        """Verifica se um peão é passado."""
        direcao = 1 if cor == BRANCO else -1
        cor_inimiga = PRETO if cor == BRANCO else BRANCO
        
        # Verifica se não há peões inimigos na frente
        l = linha + direcao
        while 0 <= l < 8:
            for c in [coluna - 1, coluna, coluna + 1]:
                if 0 <= c < 8:
                    peca = tabuleiro.obter_peca(l, c)
                    if peca and peca.tipo == PEAO and peca.cor == cor_inimiga:
                        return False
            l += direcao
        
        return True
    
    def _avaliar_seguranca_rei(self, tabuleiro: Tabuleiro) -> int:
        """Avalia a segurança do rei."""
        pontuacao = 0
        
        for cor in [BRANCO, PRETO]:
            fator = 1 if cor == BRANCO else -1
            pos_rei = tabuleiro.encontrar_rei(cor)
            
            if pos_rei is None:
                continue
            
            linha, coluna = pos_rei
            
            # Penaliza rei no centro do tabuleiro
            if 2 <= coluna <= 5:
                # Verifica se ainda há rainhas no tabuleiro
                for l in range(8):
                    for c in range(8):
                        peca = tabuleiro.obter_peca(l, c)
                        if peca and peca.tipo == RAINHA:
                            pontuacao += fator * self.PENALIDADE_REI_EXPOSTO
                            break
            
            # Bônus por escudo de peões
            direcao = 1 if cor == BRANCO else -1
            for dc in [-1, 0, 1]:
                c_frente = coluna + dc
                l_frente = linha + direcao
                if 0 <= c_frente < 8 and 0 <= l_frente < 8:
                    peca = tabuleiro.obter_peca(l_frente, c_frente)
                    if peca and peca.tipo == PEAO and peca.cor == cor:
                        pontuacao += fator * 10
        
        return pontuacao
    
    def _avaliar_bonus(self, tabuleiro: Tabuleiro) -> int:
        """Avalia bônus diversos."""
        pontuacao = 0
        
        bispos_branco = 0
        bispos_preto = 0
        
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = tabuleiro.obter_peca(linha, coluna)
                if peca is None:
                    continue
                
                fator = 1 if peca.cor == BRANCO else -1
                
                # Par de bispos
                if peca.tipo == BISPO:
                    if peca.cor == BRANCO:
                        bispos_branco += 1
                    else:
                        bispos_preto += 1
                
                # Torre em coluna aberta
                if peca.tipo == TORRE:
                    aberta, semi_aberta = self._coluna_aberta(tabuleiro, coluna, peca.cor)
                    if aberta:
                        pontuacao += fator * self.BONUS_TORRE_COLUNA_ABERTA
                    elif semi_aberta:
                        pontuacao += fator * self.BONUS_TORRE_COLUNA_SEMI_ABERTA
                
                # Controle do centro
                if peca.tipo in [CAVALO, BISPO]:
                    if 2 <= linha <= 5 and 2 <= coluna <= 5:
                        pontuacao += fator * self.BONUS_CONTROLE_CENTRO
        
        # Bônus par de bispos
        if bispos_branco >= 2:
            pontuacao += self.BONUS_BISPO_PAR
        if bispos_preto >= 2:
            pontuacao -= self.BONUS_BISPO_PAR
        
        return pontuacao
    
    def _coluna_aberta(self, tabuleiro: Tabuleiro, coluna: int, cor: str) -> Tuple[bool, bool]:
        """
        Verifica se uma coluna está aberta ou semi-aberta.
        
        Returns:
            (aberta, semi_aberta)
        """
        tem_peao_proprio = False
        tem_peao_inimigo = False
        cor_inimiga = PRETO if cor == BRANCO else BRANCO
        
        for linha in range(8):
            peca = tabuleiro.obter_peca(linha, coluna)
            if peca and peca.tipo == PEAO:
                if peca.cor == cor:
                    tem_peao_proprio = True
                else:
                    tem_peao_inimigo = True
        
        aberta = not tem_peao_proprio and not tem_peao_inimigo
        semi_aberta = not tem_peao_proprio and tem_peao_inimigo
        
        return aberta, semi_aberta
    
    def limpar_cache(self):
        """Limpa o cache de avaliações."""
        self._cache.clear()
    
    @staticmethod
    def avaliar_material_simples(tabuleiro: Tabuleiro) -> int:
        """
        Avaliação rápida apenas de material.
        
        Útil para ordenação de movimentos.
        """
        total = 0
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = tabuleiro.obter_peca(linha, coluna)
                if peca:
                    valor = VALORES_PECAS[peca.tipo]
                    if peca.cor == BRANCO:
                        total += valor
                    else:
                        total -= valor
        return total
