# -*- coding: utf-8 -*-
"""
Validador de Movimentos de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional
from constantes import BRANCO, PRETO, TAMANHO_TABULEIRO
from tabuleiro import Tabuleiro
from pecas import Peca
from movimentos import Movimento, GeradorMovimentos


class ValidadorMovimentos:
    """Valida movimentos garantindo que são legais."""
    
    def __init__(self, tabuleiro: Tabuleiro, regras=None):
        """
        Inicializa o validador.
        
        Args:
            tabuleiro: instância do tabuleiro
            regras: gerenciador de regras (opcional)
        """
        self.tabuleiro = tabuleiro
        self.regras = regras
        self.gerador = GeradorMovimentos(tabuleiro)
    
    def movimento_legal(self, movimento: Movimento) -> bool:
        """
        Verifica se um movimento é legal.
        
        Args:
            movimento: movimento a verificar
        
        Returns:
            True se o movimento é legal
        """
        cor = movimento.peca.cor
        
        # Faz o movimento temporariamente
        tabuleiro_copia = self.tabuleiro.copia()
        
        # Aplica o movimento na cópia
        if movimento.en_passant:
            # En passant
            tabuleiro_copia.mover_peca(movimento.origem, movimento.destino)
            tabuleiro_copia.remover_peca(movimento.origem[0], movimento.destino[1])
        elif movimento.roque:
            # Roque
            linha = movimento.origem[0]
            tabuleiro_copia.mover_peca(movimento.origem, movimento.destino)
            if movimento.roque == 'K':
                tabuleiro_copia.mover_peca((linha, 7), (linha, 5))
            else:
                tabuleiro_copia.mover_peca((linha, 0), (linha, 3))
        elif movimento.promocao:
            # Promoção
            from pecas import criar_peca
            tabuleiro_copia.remover_peca(movimento.origem[0], movimento.origem[1])
            if movimento.captura:
                tabuleiro_copia.remover_peca(movimento.destino[0], movimento.destino[1])
            nova_peca = criar_peca(movimento.promocao, cor)
            tabuleiro_copia.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            # Movimento normal
            tabuleiro_copia.mover_peca(movimento.origem, movimento.destino)
        
        # Verifica se o rei está em xeque após o movimento
        gerador_temp = GeradorMovimentos(tabuleiro_copia)
        em_xeque = gerador_temp.rei_em_xeque(cor)
        
        return not em_xeque
    
    def movimentos_legais(self, cor: str, 
                          en_passant_coluna: int = -1) -> List[Movimento]:
        """
        Gera todos os movimentos legais para uma cor.
        
        Args:
            cor: cor das peças
            en_passant_coluna: coluna disponível para en passant (-1 se nenhuma)
        
        Returns:
            Lista de movimentos legais
        """
        movimentos_pseudolegais = self.gerador.gerar_todos_movimentos(cor)
        
        # Adiciona movimentos de roque
        if self.regras:
            movimentos_pseudolegais.extend(
                self.regras.gerar_movimentos_roque(cor)
            )
        
        # Adiciona movimentos de en passant se disponível
        if en_passant_coluna >= 0:
            linha_en_passant = 4 if cor == BRANCO else 3
            for coluna in range(TAMANHO_TABULEIRO):
                peca = self.tabuleiro.obter_peca(linha_en_passant, coluna)
                if peca and peca.tipo == 'peao' and peca.cor == cor:
                    # Verifica se pode capturar en passant
                    distancia = abs(coluna - en_passant_coluna)
                    if distancia == 1:
                        direcao = 1 if cor == BRANCO else -1
                        destino = (linha_en_passant + direcao, en_passant_coluna)
                        peao_capturado = self.tabuleiro.obter_peca(
                            linha_en_passant, en_passant_coluna
                        )
                        movimento = Movimento(
                            (linha_en_passant, coluna),
                            destino,
                            peca,
                            peao_capturado,
                            en_passant=True
                        )
                        if movimento not in movimentos_pseudolegais:
                            movimentos_pseudolegais.append(movimento)
        
        # Filtra movimentos legais
        movimentos_legais = []
        for movimento in movimentos_pseudolegais:
            if self.movimento_legal(movimento):
                movimentos_legais.append(movimento)
        
        return movimentos_legais
    
    def capturas_legais(self, cor: str) -> List[Movimento]:
        """
        Gera apenas capturas legais.
        
        Args:
            cor: cor das peças
        
        Returns:
            Lista de capturas legais
        """
        todas_capturas = self.gerador.gerar_todos_movimentos(cor, apenas_capturas=True)
        return [m for m in todas_capturas if self.movimento_legal(m)]
    
    def tem_movimentos_legais(self, cor: str) -> bool:
        """
        Verifica se há pelo menos um movimento legal.
        
        Args:
            cor: cor a verificar
        
        Returns:
            True se há movimentos legais
        """
        movimentos = self.gerador.gerar_todos_movimentos(cor)
        
        for movimento in movimentos:
            if self.movimento_legal(movimento):
                return True
        
        # Verifica roque
        if self.regras:
            roques = self.regras.gerar_movimentos_roque(cor)
            for roque in roques:
                if self.movimento_legal(roque):
                    return True
        
        return False
    
    def validar_entrada_movimento(self, entrada: str, cor: str) -> Optional[Movimento]:
        """
        Valida e converte entrada do usuário em movimento.
        
        Formatos aceitos:
        - "e2 e4" ou "e2e4" (coordenadas)
        - "O-O" ou "0-0" (roque pequeno)
        - "O-O-O" ou "0-0-0" (roque grande)
        
        Args:
            entrada: string com o movimento
            cor: cor do jogador
        
        Returns:
            Movimento válido ou None se inválido
        """
        entrada = entrada.strip().lower().replace(' ', '')
        
        # Roque
        if entrada in ['o-o', '0-0']:
            if self.regras and self.regras.pode_rocar_pequeno(cor):
                roques = self.regras.gerar_movimentos_roque(cor)
                for r in roques:
                    if r.roque == 'K':
                        return r
            return None
        
        if entrada in ['o-o-o', '0-0-0']:
            if self.regras and self.regras.pode_rocar_grande(cor):
                roques = self.regras.gerar_movimentos_roque(cor)
                for r in roques:
                    if r.roque == 'Q':
                        return r
            return None
        
        # Movimento normal (ex: e2e4)
        if len(entrada) < 4:
            return None
        
        try:
            coluna_orig = ord(entrada[0]) - ord('a')
            linha_orig = int(entrada[1]) - 1
            coluna_dest = ord(entrada[2]) - ord('a')
            linha_dest = int(entrada[3]) - 1
        except (ValueError, IndexError):
            return None
        
        # Promoção (ex: e7e8q)
        promocao = None
        if len(entrada) == 5:
            mapa_promocao = {
                'q': 'rainha', 'r': 'torre', 'b': 'bispo', 'n': 'cavalo'
            }
            promocao = mapa_promocao.get(entrada[4])
        
        # Verifica se há uma peça na origem
        peca = self.tabuleiro.obter_peca(linha_orig, coluna_orig)
        if peca is None or peca.cor != cor:
            return None
        
        # Procura o movimento nos movimentos legais
        movimentos = self.movimentos_legais(cor)
        
        for movimento in movimentos:
            if (movimento.origem == (linha_orig, coluna_orig) and 
                movimento.destino == (linha_dest, coluna_dest)):
                # Se é promoção, verifica o tipo
                if movimento.promocao:
                    if promocao and movimento.promocao == promocao:
                        return movimento
                    elif promocao is None:
                        # Assume rainha se não especificado
                        if movimento.promocao == 'rainha':
                            return movimento
                else:
                    return movimento
        
        return None
    
    def casas_destino_peca(self, linha: int, coluna: int) -> List[Tuple[int, int]]:
        """
        Retorna as casas de destino possíveis para uma peça.
        
        Args:
            linha: linha da peça
            coluna: coluna da peça
        
        Returns:
            Lista de posições de destino
        """
        peca = self.tabuleiro.obter_peca(linha, coluna)
        if peca is None:
            return []
        
        movimentos = self.movimentos_legais(peca.cor)
        destinos = []
        
        for movimento in movimentos:
            if movimento.origem == (linha, coluna):
                destinos.append(movimento.destino)
        
        return destinos
