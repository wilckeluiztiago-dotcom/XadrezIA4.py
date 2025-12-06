# -*- coding: utf-8 -*-
"""
Representação do Tabuleiro de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Optional, Tuple
import copy

from constantes import (
    TAMANHO_TABULEIRO, BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO,
    ZOBRIST_PECAS, ZOBRIST_TURNO, ZOBRIST_ROQUE, ZOBRIST_EN_PASSANT
)
from pecas import Peca, Rei, Rainha, Torre, Bispo, Cavalo, Peao, criar_peca


class Tabuleiro:
    """Classe que representa o tabuleiro de xadrez 8x8."""
    
    def __init__(self):
        """Inicializa o tabuleiro vazio."""
        self.casas: List[List[Optional[Peca]]] = [
            [None for _ in range(TAMANHO_TABULEIRO)]
            for _ in range(TAMANHO_TABULEIRO)
        ]
        self.hash_zobrist = 0
    
    def __str__(self) -> str:
        """Representação textual simples do tabuleiro."""
        linhas = []
        for linha in range(7, -1, -1):
            fila = f"{linha + 1} "
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is None:
                    fila += ". "
                else:
                    fila += f"{peca.simbolo} "
            linhas.append(fila)
        linhas.append("  a b c d e f g h")
        return "\n".join(linhas)
    
    def posicao_inicial(self):
        """Configura o tabuleiro na posição inicial."""
        # Limpa o tabuleiro
        self.casas = [
            [None for _ in range(TAMANHO_TABULEIRO)]
            for _ in range(TAMANHO_TABULEIRO)
        ]
        
        # Ordem das peças na primeira fila
        ordem_pecas = [TORRE, CAVALO, BISPO, RAINHA, REI, BISPO, CAVALO, TORRE]
        
        # Coloca peças brancas (linha 0 e 1)
        for coluna, tipo in enumerate(ordem_pecas):
            self.colocar_peca(criar_peca(tipo, BRANCO), 0, coluna)
        for coluna in range(TAMANHO_TABULEIRO):
            self.colocar_peca(Peao(BRANCO), 1, coluna)
        
        # Coloca peças pretas (linha 7 e 6)
        for coluna, tipo in enumerate(ordem_pecas):
            self.colocar_peca(criar_peca(tipo, PRETO), 7, coluna)
        for coluna in range(TAMANHO_TABULEIRO):
            self.colocar_peca(Peao(PRETO), 6, coluna)
        
        # Calcula hash inicial
        self._calcular_hash_inicial()
    
    def _calcular_hash_inicial(self):
        """Calcula o hash Zobrist inicial do tabuleiro."""
        self.hash_zobrist = 0
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is not None:
                    self.hash_zobrist ^= ZOBRIST_PECAS[
                        (peca.tipo, peca.cor, linha, coluna)
                    ]
    
    def posicao_valida(self, linha: int, coluna: int) -> bool:
        """Verifica se uma posição está dentro do tabuleiro."""
        return 0 <= linha < TAMANHO_TABULEIRO and 0 <= coluna < TAMANHO_TABULEIRO
    
    def obter_peca(self, linha: int, coluna: int) -> Optional[Peca]:
        """Obtém a peça em uma posição."""
        if self.posicao_valida(linha, coluna):
            return self.casas[linha][coluna]
        return None
    
    def colocar_peca(self, peca: Optional[Peca], linha: int, coluna: int):
        """Coloca uma peça em uma posição."""
        if not self.posicao_valida(linha, coluna):
            return
        
        # Atualiza hash Zobrist
        peca_antiga = self.casas[linha][coluna]
        if peca_antiga is not None:
            self.hash_zobrist ^= ZOBRIST_PECAS[
                (peca_antiga.tipo, peca_antiga.cor, linha, coluna)
            ]
        
        if peca is not None:
            self.hash_zobrist ^= ZOBRIST_PECAS[
                (peca.tipo, peca.cor, linha, coluna)
            ]
        
        self.casas[linha][coluna] = peca
    
    def remover_peca(self, linha: int, coluna: int) -> Optional[Peca]:
        """Remove e retorna a peça de uma posição."""
        peca = self.obter_peca(linha, coluna)
        if peca is not None:
            self.hash_zobrist ^= ZOBRIST_PECAS[
                (peca.tipo, peca.cor, linha, coluna)
            ]
            self.casas[linha][coluna] = None
        return peca
    
    def mover_peca(self, origem: Tuple[int, int], destino: Tuple[int, int]) -> Optional[Peca]:
        """
        Move uma peça de uma posição para outra.
        
        Returns:
            Peça capturada, se houver
        """
        linha_orig, coluna_orig = origem
        linha_dest, coluna_dest = destino
        
        peca = self.remover_peca(linha_orig, coluna_orig)
        if peca is None:
            return None
        
        capturada = self.remover_peca(linha_dest, coluna_dest)
        self.colocar_peca(peca, linha_dest, coluna_dest)
        peca.moveu = True
        
        return capturada
    
    def encontrar_rei(self, cor: str) -> Optional[Tuple[int, int]]:
        """Encontra a posição do rei de uma cor."""
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is not None and peca.tipo == REI and peca.cor == cor:
                    return (linha, coluna)
        return None
    
    def encontrar_pecas(self, cor: str) -> List[Tuple[Peca, int, int]]:
        """Encontra todas as peças de uma cor."""
        pecas = []
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is not None and peca.cor == cor:
                    pecas.append((peca, linha, coluna))
        return pecas
    
    def casa_vazia(self, linha: int, coluna: int) -> bool:
        """Verifica se uma casa está vazia."""
        return self.obter_peca(linha, coluna) is None
    
    def casa_ocupada_por(self, linha: int, coluna: int, cor: str) -> bool:
        """Verifica se uma casa está ocupada por uma peça de determinada cor."""
        peca = self.obter_peca(linha, coluna)
        return peca is not None and peca.cor == cor
    
    def copia(self) -> 'Tabuleiro':
        """Cria uma cópia profunda do tabuleiro."""
        novo = Tabuleiro()
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is not None:
                    novo.casas[linha][coluna] = peca.copia()
        novo.hash_zobrist = self.hash_zobrist
        return novo
    
    def contar_pecas(self, cor: str = None) -> dict:
        """Conta as peças no tabuleiro."""
        contagem = {
            REI: 0, RAINHA: 0, TORRE: 0, BISPO: 0, CAVALO: 0, PEAO: 0
        }
        
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is not None:
                    if cor is None or peca.cor == cor:
                        contagem[peca.tipo] += 1
        
        return contagem
    
    def material_total(self, cor: str) -> int:
        """Calcula o material total de uma cor."""
        from constantes import VALORES_PECAS
        total = 0
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is not None and peca.cor == cor:
                    total += VALORES_PECAS[peca.tipo]
        return total
    
    def carregar_fen(self, fen: str):
        """Carrega uma posição a partir de notação FEN."""
        from pecas import peca_de_simbolo
        
        partes = fen.split(' ')
        posicao = partes[0]
        
        # Limpa o tabuleiro
        self.casas = [
            [None for _ in range(TAMANHO_TABULEIRO)]
            for _ in range(TAMANHO_TABULEIRO)
        ]
        
        linha = 7
        coluna = 0
        
        for char in posicao:
            if char == '/':
                linha -= 1
                coluna = 0
            elif char.isdigit():
                coluna += int(char)
            else:
                peca = peca_de_simbolo(char)
                if peca:
                    self.colocar_peca(peca, linha, coluna)
                coluna += 1
        
        self._calcular_hash_inicial()
    
    def para_fen(self) -> str:
        """Converte a posição atual para notação FEN (apenas posição das peças)."""
        from pecas import simbolo_fen
        
        linhas_fen = []
        
        for linha in range(7, -1, -1):
            linha_str = ""
            vazios = 0
            
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.casas[linha][coluna]
                if peca is None:
                    vazios += 1
                else:
                    if vazios > 0:
                        linha_str += str(vazios)
                        vazios = 0
                    linha_str += simbolo_fen(peca)
            
            if vazios > 0:
                linha_str += str(vazios)
            
            linhas_fen.append(linha_str)
        
        return '/'.join(linhas_fen)
    
    def eh_final_jogo(self) -> bool:
        """Verifica se é posição de final de jogo (pouco material)."""
        pecas_brancas = self.contar_pecas(BRANCO)
        pecas_pretas = self.contar_pecas(PRETO)
        
        # Se ambos os lados têm apenas rei
        if sum(pecas_brancas.values()) == 1 and sum(pecas_pretas.values()) == 1:
            return True
        
        # Se há poucas peças no tabuleiro
        total = sum(pecas_brancas.values()) + sum(pecas_pretas.values())
        return total <= 6
