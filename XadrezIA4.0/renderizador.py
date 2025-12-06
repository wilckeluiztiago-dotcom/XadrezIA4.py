# -*- coding: utf-8 -*-
"""
Renderizador do Tabuleiro de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional, Set
from constantes import TAMANHO_TABULEIRO, BRANCO, PRETO, COLUNAS_LETRAS
from tabuleiro import Tabuleiro
from cores import (
    Cores, CoresXadrez, colorir, colorir_casa, colorir_peca,
    limpar_tela, mensagem_info, mensagem_sucesso, mensagem_erro, mensagem_aviso
)


class Renderizador:
    """Renderiza o tabuleiro de xadrez no terminal."""
    
    def __init__(self, tabuleiro: Tabuleiro):
        """
        Inicializa o renderizador.
        
        Args:
            tabuleiro: instância do tabuleiro
        """
        self.tabuleiro = tabuleiro
        self.casas_destaque: Set[Tuple[int, int]] = set()
        self.casas_captura: Set[Tuple[int, int]] = set()
        self.casa_xeque: Optional[Tuple[int, int]] = None
        self.ultimo_movimento: Optional[Tuple[Tuple[int, int], Tuple[int, int]]] = None
        
        # Configurações de exibição
        self.mostrar_coordenadas = True
        self.inverter_tabuleiro = False  # True para visualizar do lado preto
        self.largura_casa = 3  # Caracteres por casa
    
    def renderizar(self) -> str:
        """
        Renderiza o tabuleiro completo.
        
        Returns:
            String com o tabuleiro renderizado
        """
        linhas = []
        
        # Cabeçalho
        linhas.append(self._linha_separadora())
        
        # Ordem das linhas (depende da orientação)
        ordem_linhas = range(7, -1, -1) if not self.inverter_tabuleiro else range(8)
        
        for linha in ordem_linhas:
            linha_tabuleiro = self._renderizar_linha(linha)
            linhas.append(linha_tabuleiro)
        
        # Rodapé com coordenadas
        linhas.append(self._linha_separadora())
        if self.mostrar_coordenadas:
            linhas.append(self._coordenadas_colunas())
        
        return '\n'.join(linhas)
    
    def _renderizar_linha(self, linha: int) -> str:
        """Renderiza uma linha do tabuleiro."""
        partes = []
        
        # Número da linha (coordenada)
        if self.mostrar_coordenadas:
            partes.append(f" {linha + 1} ")
        
        # Borda esquerda
        partes.append("│")
        
        # Ordem das colunas (depende da orientação)
        ordem_colunas = range(8) if not self.inverter_tabuleiro else range(7, -1, -1)
        
        for coluna in ordem_colunas:
            casa = self._renderizar_casa(linha, coluna)
            partes.append(casa)
        
        # Borda direita
        partes.append("│")
        
        # Número da linha novamente (lado direito)
        if self.mostrar_coordenadas:
            partes.append(f" {linha + 1}")
        
        return ''.join(partes)
    
    def _renderizar_casa(self, linha: int, coluna: int) -> str:
        """Renderiza uma casa individual."""
        peca = self.tabuleiro.obter_peca(linha, coluna)
        
        # Determina o conteúdo da casa
        if peca is None:
            conteudo = " "
        else:
            conteudo = colorir_peca(peca.simbolo, peca.cor)
        
        # Centraliza o conteúdo
        texto = f" {conteudo} "
        
        # Determina as marcações
        posicao = (linha, coluna)
        destaque = posicao in self.casas_destaque
        captura = posicao in self.casas_captura
        xeque = posicao == self.casa_xeque
        ultimo = (self.ultimo_movimento is not None and 
                  posicao in self.ultimo_movimento)
        
        # Aplica cor de fundo
        return colorir_casa(texto, linha, coluna, destaque, captura, xeque, ultimo)
    
    def _linha_separadora(self) -> str:
        """Gera linha separadora horizontal."""
        if self.mostrar_coordenadas:
            espacamento = "   "
        else:
            espacamento = ""
        
        return espacamento + "┼" + "───" * 8 + "┼"
    
    def _coordenadas_colunas(self) -> str:
        """Gera linha com coordenadas das colunas."""
        ordem = range(8) if not self.inverter_tabuleiro else range(7, -1, -1)
        
        colunas = "    "
        for i in ordem:
            colunas += f" {COLUNAS_LETRAS[i]} "
        
        return CoresXadrez.COORDENADAS + colunas + Cores.RESET
    
    def destacar_movimentos(self, posicoes: List[Tuple[int, int]], capturas: List[Tuple[int, int]] = None):
        """
        Destaca casas de destino possíveis.
        
        Args:
            posicoes: casas de movimento
            capturas: casas de captura
        """
        self.casas_destaque = set(posicoes)
        if capturas:
            self.casas_captura = set(capturas)
    
    def limpar_destaques(self):
        """Remove todos os destaques."""
        self.casas_destaque.clear()
        self.casas_captura.clear()
        self.casa_xeque = None
    
    def marcar_xeque(self, posicao: Tuple[int, int]):
        """Marca a casa do rei em xeque."""
        self.casa_xeque = posicao
    
    def marcar_ultimo_movimento(self, origem: Tuple[int, int], destino: Tuple[int, int]):
        """Marca o último movimento jogado."""
        self.ultimo_movimento = (origem, destino)
    
    def inverter(self):
        """Inverte a orientação do tabuleiro."""
        self.inverter_tabuleiro = not self.inverter_tabuleiro
    
    def imprimir(self):
        """Imprime o tabuleiro no terminal."""
        print(self.renderizar())
    
    def imprimir_com_info(self, turno: str, numero_movimento: int, 
                          ultimo_movimento: str = None,
                          avaliacao: str = None):
        """
        Imprime o tabuleiro com informações adicionais.
        
        Args:
            turno: cor do turno atual
            numero_movimento: número do movimento
            ultimo_movimento: notação do último movimento
            avaliacao: avaliação da posição
        """
        limpar_tela()
        
        # Título
        print()
        print(Cores.NEGRITO + "    ♔ XADREZ COM IA ♚" + Cores.RESET)
        print()
        
        # Tabuleiro
        self.imprimir()
        print()
        
        # Informações
        cor_nome = "Brancas" if turno == BRANCO else "Pretas"
        print(mensagem_info(f"Movimento: {numero_movimento}"))
        print(mensagem_info(f"Turno: {cor_nome}"))
        
        if ultimo_movimento:
            print(mensagem_info(f"Último: {ultimo_movimento}"))
        
        if avaliacao:
            print(mensagem_info(f"Avaliação: {avaliacao}"))
        
        print()


def demonstrar_tabuleiro():
    """Demonstra a renderização do tabuleiro."""
    tabuleiro = Tabuleiro()
    tabuleiro.posicao_inicial()
    
    renderizador = Renderizador(tabuleiro)
    renderizador.imprimir_com_info(BRANCO, 1)


if __name__ == "__main__":
    demonstrar_tabuleiro()
