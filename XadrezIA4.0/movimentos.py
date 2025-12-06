# -*- coding: utf-8 -*-
"""
Geração de Movimentos de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional
from constantes import (
    TAMANHO_TABULEIRO, BRANCO, PRETO,
    REI, RAINHA, TORRE, BISPO, CAVALO, PEAO,
    DIRECOES_TORRE, DIRECOES_BISPO, DIRECOES_RAINHA, DIRECOES_REI,
    MOVIMENTOS_CAVALO
)
from tabuleiro import Tabuleiro
from pecas import Peca


class Movimento:
    """Representa um movimento de xadrez."""
    
    def __init__(self, 
                 origem: Tuple[int, int], 
                 destino: Tuple[int, int],
                 peca: Peca,
                 captura: Optional[Peca] = None,
                 promocao: Optional[str] = None,
                 en_passant: bool = False,
                 roque: Optional[str] = None):
        """
        Inicializa um movimento.
        
        Args:
            origem: posição de origem (linha, coluna)
            destino: posição de destino (linha, coluna)
            peca: peça que está movendo
            captura: peça capturada, se houver
            promocao: tipo de peça para promoção de peão
            en_passant: se é captura en passant
            roque: 'K' (pequeno) ou 'Q' (grande) se for roque
        """
        self.origem = origem
        self.destino = destino
        self.peca = peca
        self.captura = captura
        self.promocao = promocao
        self.en_passant = en_passant
        self.roque = roque
        
        # Pontuação para ordenação de movimentos
        self.pontuacao = 0
    
    def __str__(self) -> str:
        """Representação textual do movimento."""
        from notacao import movimento_para_notacao
        return movimento_para_notacao(self)
    
    def __repr__(self) -> str:
        return f"Movimento({self.origem}->{self.destino})"
    
    def __eq__(self, outro) -> bool:
        if not isinstance(outro, Movimento):
            return False
        return (self.origem == outro.origem and 
                self.destino == outro.destino and
                self.promocao == outro.promocao)
    
    def __hash__(self):
        return hash((self.origem, self.destino, self.promocao))
    
    def eh_captura(self) -> bool:
        """Verifica se o movimento é uma captura."""
        return self.captura is not None or self.en_passant
    
    def eh_promocao(self) -> bool:
        """Verifica se o movimento é promoção de peão."""
        return self.promocao is not None
    
    def eh_roque(self) -> bool:
        """Verifica se o movimento é roque."""
        return self.roque is not None


class GeradorMovimentos:
    """Classe para gerar movimentos legais."""
    
    def __init__(self, tabuleiro: Tabuleiro):
        """
        Inicializa o gerador.
        
        Args:
            tabuleiro: instância do tabuleiro
        """
        self.tabuleiro = tabuleiro
    
    def gerar_movimentos_peca(self, linha: int, coluna: int, 
                               apenas_capturas: bool = False) -> List[Movimento]:
        """
        Gera todos os movimentos possíveis para uma peça.
        
        Args:
            linha: linha da peça
            coluna: coluna da peça
            apenas_capturas: se True, gera apenas capturas
        
        Returns:
            Lista de movimentos
        """
        peca = self.tabuleiro.obter_peca(linha, coluna)
        if peca is None:
            return []
        
        geradores = {
            REI: self._movimentos_rei,
            RAINHA: self._movimentos_rainha,
            TORRE: self._movimentos_torre,
            BISPO: self._movimentos_bispo,
            CAVALO: self._movimentos_cavalo,
            PEAO: self._movimentos_peao
        }
        
        gerador = geradores.get(peca.tipo)
        if gerador:
            movimentos = gerador(peca, linha, coluna)
            if apenas_capturas:
                movimentos = [m for m in movimentos if m.eh_captura()]
            return movimentos
        
        return []
    
    def gerar_todos_movimentos(self, cor: str, 
                                apenas_capturas: bool = False) -> List[Movimento]:
        """
        Gera todos os movimentos para uma cor.
        
        Args:
            cor: cor das peças
            apenas_capturas: se True, gera apenas capturas
        
        Returns:
            Lista de todos os movimentos
        """
        movimentos = []
        
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.tabuleiro.obter_peca(linha, coluna)
                if peca is not None and peca.cor == cor:
                    movimentos.extend(
                        self.gerar_movimentos_peca(linha, coluna, apenas_capturas)
                    )
        
        return movimentos
    
    def _adicionar_movimento(self, movimentos: List[Movimento],
                             peca: Peca, origem: Tuple[int, int],
                             destino: Tuple[int, int],
                             captura: Optional[Peca] = None) -> None:
        """Adiciona um movimento à lista, considerando promoção de peão."""
        linha_dest, coluna_dest = destino
        
        # Verifica promoção de peão
        if peca.tipo == PEAO:
            linha_promocao = 7 if peca.cor == BRANCO else 0
            if linha_dest == linha_promocao:
                # Gera movimentos de promoção
                for tipo_promocao in [RAINHA, TORRE, BISPO, CAVALO]:
                    movimentos.append(Movimento(
                        origem, destino, peca, captura, tipo_promocao
                    ))
                return
        
        movimentos.append(Movimento(origem, destino, peca, captura))
    
    def _movimentos_deslizantes(self, peca: Peca, linha: int, coluna: int,
                                 direcoes: List[Tuple[int, int]]) -> List[Movimento]:
        """Gera movimentos para peças deslizantes (torre, bispo, rainha)."""
        movimentos = []
        origem = (linha, coluna)
        
        for dl, dc in direcoes:
            nova_linha = linha + dl
            nova_coluna = coluna + dc
            
            while self.tabuleiro.posicao_valida(nova_linha, nova_coluna):
                peca_destino = self.tabuleiro.obter_peca(nova_linha, nova_coluna)
                
                if peca_destino is None:
                    # Casa vazia, pode mover
                    self._adicionar_movimento(
                        movimentos, peca, origem, (nova_linha, nova_coluna)
                    )
                elif peca_destino.cor != peca.cor:
                    # Peça inimiga, pode capturar
                    self._adicionar_movimento(
                        movimentos, peca, origem, (nova_linha, nova_coluna), peca_destino
                    )
                    break  # Não pode passar por cima
                else:
                    # Peça amiga, não pode mover
                    break
                
                nova_linha += dl
                nova_coluna += dc
        
        return movimentos
    
    def _movimentos_torre(self, peca: Peca, linha: int, coluna: int) -> List[Movimento]:
        """Gera movimentos da torre."""
        return self._movimentos_deslizantes(peca, linha, coluna, DIRECOES_TORRE)
    
    def _movimentos_bispo(self, peca: Peca, linha: int, coluna: int) -> List[Movimento]:
        """Gera movimentos do bispo."""
        return self._movimentos_deslizantes(peca, linha, coluna, DIRECOES_BISPO)
    
    def _movimentos_rainha(self, peca: Peca, linha: int, coluna: int) -> List[Movimento]:
        """Gera movimentos da rainha."""
        return self._movimentos_deslizantes(peca, linha, coluna, DIRECOES_RAINHA)
    
    def _movimentos_rei(self, peca: Peca, linha: int, coluna: int) -> List[Movimento]:
        """Gera movimentos do rei."""
        movimentos = []
        origem = (linha, coluna)
        
        for dl, dc in DIRECOES_REI:
            nova_linha = linha + dl
            nova_coluna = coluna + dc
            
            if not self.tabuleiro.posicao_valida(nova_linha, nova_coluna):
                continue
            
            peca_destino = self.tabuleiro.obter_peca(nova_linha, nova_coluna)
            
            if peca_destino is None:
                self._adicionar_movimento(
                    movimentos, peca, origem, (nova_linha, nova_coluna)
                )
            elif peca_destino.cor != peca.cor:
                self._adicionar_movimento(
                    movimentos, peca, origem, (nova_linha, nova_coluna), peca_destino
                )
        
        return movimentos
    
    def _movimentos_cavalo(self, peca: Peca, linha: int, coluna: int) -> List[Movimento]:
        """Gera movimentos do cavalo."""
        movimentos = []
        origem = (linha, coluna)
        
        for dl, dc in MOVIMENTOS_CAVALO:
            nova_linha = linha + dl
            nova_coluna = coluna + dc
            
            if not self.tabuleiro.posicao_valida(nova_linha, nova_coluna):
                continue
            
            peca_destino = self.tabuleiro.obter_peca(nova_linha, nova_coluna)
            
            if peca_destino is None:
                self._adicionar_movimento(
                    movimentos, peca, origem, (nova_linha, nova_coluna)
                )
            elif peca_destino.cor != peca.cor:
                self._adicionar_movimento(
                    movimentos, peca, origem, (nova_linha, nova_coluna), peca_destino
                )
        
        return movimentos
    
    def _movimentos_peao(self, peca: Peca, linha: int, coluna: int,
                          en_passant_coluna: int = -1) -> List[Movimento]:
        """Gera movimentos do peão."""
        movimentos = []
        origem = (linha, coluna)
        
        # Direção do movimento (branco sobe, preto desce)
        direcao = 1 if peca.cor == BRANCO else -1
        linha_inicial = 1 if peca.cor == BRANCO else 6
        
        # Movimento para frente (1 casa)
        nova_linha = linha + direcao
        if self.tabuleiro.posicao_valida(nova_linha, coluna):
            if self.tabuleiro.casa_vazia(nova_linha, coluna):
                self._adicionar_movimento(
                    movimentos, peca, origem, (nova_linha, coluna)
                )
                
                # Movimento duplo da posição inicial
                if linha == linha_inicial:
                    nova_linha_duplo = linha + 2 * direcao
                    if self.tabuleiro.casa_vazia(nova_linha_duplo, coluna):
                        movimento_duplo = Movimento(
                            origem, (nova_linha_duplo, coluna), peca
                        )
                        movimentos.append(movimento_duplo)
        
        # Capturas diagonais
        for dc in [-1, 1]:
            nova_coluna = coluna + dc
            nova_linha = linha + direcao
            
            if not self.tabuleiro.posicao_valida(nova_linha, nova_coluna):
                continue
            
            peca_destino = self.tabuleiro.obter_peca(nova_linha, nova_coluna)
            
            if peca_destino is not None and peca_destino.cor != peca.cor:
                self._adicionar_movimento(
                    movimentos, peca, origem, (nova_linha, nova_coluna), peca_destino
                )
            
            # En passant
            if nova_coluna == en_passant_coluna:
                linha_en_passant = 4 if peca.cor == BRANCO else 3
                if linha == linha_en_passant:
                    peca_capturada = self.tabuleiro.obter_peca(linha, nova_coluna)
                    if peca_capturada and peca_capturada.tipo == PEAO:
                        movimentos.append(Movimento(
                            origem, (nova_linha, nova_coluna), peca,
                            peca_capturada, en_passant=True
                        ))
        
        return movimentos
    
    def casas_atacadas(self, cor: str) -> set:
        """
        Retorna todas as casas atacadas por uma cor.
        
        Args:
            cor: cor das peças atacantes
        
        Returns:
            Conjunto de posições atacadas
        """
        atacadas = set()
        
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.tabuleiro.obter_peca(linha, coluna)
                if peca is not None and peca.cor == cor:
                    if peca.tipo == PEAO:
                        # Peão ataca diagonais
                        direcao = 1 if cor == BRANCO else -1
                        for dc in [-1, 1]:
                            nova_linha = linha + direcao
                            nova_coluna = coluna + dc
                            if self.tabuleiro.posicao_valida(nova_linha, nova_coluna):
                                atacadas.add((nova_linha, nova_coluna))
                    else:
                        movimentos = self.gerar_movimentos_peca(linha, coluna)
                        for mov in movimentos:
                            atacadas.add(mov.destino)
        
        return atacadas
    
    def rei_em_xeque(self, cor: str) -> bool:
        """
        Verifica se o rei de uma cor está em xeque.
        
        Args:
            cor: cor do rei
        
        Returns:
            True se o rei está em xeque
        """
        pos_rei = self.tabuleiro.encontrar_rei(cor)
        if pos_rei is None:
            return False
        
        cor_inimiga = PRETO if cor == BRANCO else BRANCO
        casas_inimigas = self.casas_atacadas(cor_inimiga)
        
        return pos_rei in casas_inimigas
