# -*- coding: utf-8 -*-
"""
Regras Especiais de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional
from constantes import BRANCO, PRETO, REI, TORRE, PEAO, RAINHA, TAMANHO_TABULEIRO
from tabuleiro import Tabuleiro
from pecas import Peca, criar_peca
from movimentos import Movimento, GeradorMovimentos


class GerenciadorRegras:
    """Gerencia as regras especiais do xadrez."""
    
    def __init__(self, tabuleiro: Tabuleiro):
        """
        Inicializa o gerenciador de regras.
        
        Args:
            tabuleiro: instância do tabuleiro
        """
        self.tabuleiro = tabuleiro
        self.gerador = GeradorMovimentos(tabuleiro)
    
    def pode_rocar_pequeno(self, cor: str) -> bool:
        """
        Verifica se pode fazer roque pequeno (lado do rei).
        
        Args:
            cor: cor do jogador
        
        Returns:
            True se o roque pequeno é permitido
        """
        linha = 0 if cor == BRANCO else 7
        
        # Verifica se o rei está na posição inicial e não moveu
        rei = self.tabuleiro.obter_peca(linha, 4)
        if rei is None or rei.tipo != REI or rei.moveu:
            return False
        
        # Verifica se a torre do lado do rei está na posição e não moveu
        torre = self.tabuleiro.obter_peca(linha, 7)
        if torre is None or torre.tipo != TORRE or torre.moveu:
            return False
        
        # Verifica se as casas entre estão vazias
        if not self.tabuleiro.casa_vazia(linha, 5):
            return False
        if not self.tabuleiro.casa_vazia(linha, 6):
            return False
        
        # Verifica se o rei não está em xeque
        if self.gerador.rei_em_xeque(cor):
            return False
        
        # Verifica se o rei não passa por casas atacadas
        cor_inimiga = PRETO if cor == BRANCO else BRANCO
        casas_atacadas = self.gerador.casas_atacadas(cor_inimiga)
        
        if (linha, 5) in casas_atacadas or (linha, 6) in casas_atacadas:
            return False
        
        return True
    
    def pode_rocar_grande(self, cor: str) -> bool:
        """
        Verifica se pode fazer roque grande (lado da rainha).
        
        Args:
            cor: cor do jogador
        
        Returns:
            True se o roque grande é permitido
        """
        linha = 0 if cor == BRANCO else 7
        
        # Verifica se o rei está na posição inicial e não moveu
        rei = self.tabuleiro.obter_peca(linha, 4)
        if rei is None or rei.tipo != REI or rei.moveu:
            return False
        
        # Verifica se a torre do lado da rainha está na posição e não moveu
        torre = self.tabuleiro.obter_peca(linha, 0)
        if torre is None or torre.tipo != TORRE or torre.moveu:
            return False
        
        # Verifica se as casas entre estão vazias
        for coluna in [1, 2, 3]:
            if not self.tabuleiro.casa_vazia(linha, coluna):
                return False
        
        # Verifica se o rei não está em xeque
        if self.gerador.rei_em_xeque(cor):
            return False
        
        # Verifica se o rei não passa por casas atacadas
        cor_inimiga = PRETO if cor == BRANCO else BRANCO
        casas_atacadas = self.gerador.casas_atacadas(cor_inimiga)
        
        if (linha, 2) in casas_atacadas or (linha, 3) in casas_atacadas:
            return False
        
        return True
    
    def gerar_movimentos_roque(self, cor: str) -> List[Movimento]:
        """
        Gera movimentos de roque disponíveis.
        
        Args:
            cor: cor do jogador
        
        Returns:
            Lista de movimentos de roque
        """
        movimentos = []
        linha = 0 if cor == BRANCO else 7
        rei = self.tabuleiro.obter_peca(linha, 4)
        
        if rei is None:
            return movimentos
        
        # Roque pequeno (O-O)
        if self.pode_rocar_pequeno(cor):
            movimentos.append(Movimento(
                (linha, 4), (linha, 6), rei, roque='K'
            ))
        
        # Roque grande (O-O-O)
        if self.pode_rocar_grande(cor):
            movimentos.append(Movimento(
                (linha, 4), (linha, 2), rei, roque='Q'
            ))
        
        return movimentos
    
    def executar_roque(self, movimento: Movimento) -> None:
        """
        Executa um movimento de roque.
        
        Args:
            movimento: movimento de roque
        """
        linha = movimento.origem[0]
        
        # Move o rei
        self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
        
        # Move a torre
        if movimento.roque == 'K':  # Roque pequeno
            self.tabuleiro.mover_peca((linha, 7), (linha, 5))
        else:  # Roque grande
            self.tabuleiro.mover_peca((linha, 0), (linha, 3))
    
    def desfazer_roque(self, movimento: Movimento) -> None:
        """
        Desfaz um movimento de roque.
        
        Args:
            movimento: movimento de roque a desfazer
        """
        linha = movimento.origem[0]
        
        # Volta o rei
        rei = self.tabuleiro.remover_peca(movimento.destino[0], movimento.destino[1])
        rei.moveu = False
        self.tabuleiro.colocar_peca(rei, movimento.origem[0], movimento.origem[1])
        
        # Volta a torre
        if movimento.roque == 'K':  # Roque pequeno
            torre = self.tabuleiro.remover_peca(linha, 5)
            torre.moveu = False
            self.tabuleiro.colocar_peca(torre, linha, 7)
        else:  # Roque grande
            torre = self.tabuleiro.remover_peca(linha, 3)
            torre.moveu = False
            self.tabuleiro.colocar_peca(torre, linha, 0)
    
    def executar_en_passant(self, movimento: Movimento) -> Peca:
        """
        Executa uma captura en passant.
        
        Args:
            movimento: movimento en passant
        
        Returns:
            Peão capturado
        """
        # Move o peão atacante
        self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
        
        # Remove o peão capturado (está na mesma linha da origem)
        linha_captura = movimento.origem[0]
        coluna_captura = movimento.destino[1]
        peao_capturado = self.tabuleiro.remover_peca(linha_captura, coluna_captura)
        
        return peao_capturado
    
    def executar_promocao(self, movimento: Movimento) -> None:
        """
        Executa uma promoção de peão.
        
        Args:
            movimento: movimento com promoção
        """
        # Move o peão para a casa de promoção
        peca = self.tabuleiro.remover_peca(movimento.origem[0], movimento.origem[1])
        
        # Remove peça capturada se houver
        if movimento.captura:
            self.tabuleiro.remover_peca(movimento.destino[0], movimento.destino[1])
        
        # Cria a nova peça promovida
        nova_peca = criar_peca(movimento.promocao, peca.cor)
        nova_peca.moveu = True
        self.tabuleiro.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
    
    def verificar_xeque_mate(self, cor: str) -> bool:
        """
        Verifica se uma cor está em xeque-mate.
        
        Args:
            cor: cor a verificar
        
        Returns:
            True se está em xeque-mate
        """
        # Precisa estar em xeque
        if not self.gerador.rei_em_xeque(cor):
            return False
        
        # Gera todos os movimentos legais
        from validador import ValidadorMovimentos
        validador = ValidadorMovimentos(self.tabuleiro, self)
        movimentos_legais = validador.movimentos_legais(cor)
        
        # Se não há movimentos legais, é xeque-mate
        return len(movimentos_legais) == 0
    
    def verificar_afogamento(self, cor: str) -> bool:
        """
        Verifica se uma cor está afogada (stalemate).
        
        Args:
            cor: cor a verificar
        
        Returns:
            True se está afogada
        """
        # Não pode estar em xeque
        if self.gerador.rei_em_xeque(cor):
            return False
        
        # Gera todos os movimentos legais
        from validador import ValidadorMovimentos
        validador = ValidadorMovimentos(self.tabuleiro, self)
        movimentos_legais = validador.movimentos_legais(cor)
        
        # Se não há movimentos legais sem xeque, é afogamento
        return len(movimentos_legais) == 0
    
    def verificar_material_insuficiente(self) -> bool:
        """
        Verifica se há material insuficiente para dar mate.
        
        Returns:
            True se há empate por material insuficiente
        """
        pecas = self.tabuleiro.encontrar_pecas(BRANCO) + self.tabuleiro.encontrar_pecas(PRETO)
        
        # Apenas reis
        if len(pecas) == 2:
            return True
        
        # Rei + bispo vs rei
        if len(pecas) == 3:
            for peca, _, _ in pecas:
                if peca.tipo in ['bispo', 'cavalo']:
                    return True
        
        # Rei + bispo vs rei + bispo (mesma cor de casa)
        if len(pecas) == 4:
            bispos = [(p, l, c) for p, l, c in pecas if p.tipo == 'bispo']
            if len(bispos) == 2:
                # Verifica se estão em casas da mesma cor
                cor1 = (bispos[0][1] + bispos[0][2]) % 2
                cor2 = (bispos[1][1] + bispos[1][2]) % 2
                if cor1 == cor2:
                    return True
        
        return False
    
    def verificar_repeticao(self, historico_posicoes: List[int]) -> bool:
        """
        Verifica empate por repetição de posição.
        
        Args:
            historico_posicoes: lista de hashes de posições anteriores
        
        Returns:
            True se a posição atual foi repetida 3 vezes
        """
        hash_atual = self.tabuleiro.hash_zobrist
        contagem = historico_posicoes.count(hash_atual)
        return contagem >= 3
    
    def verificar_regra_50_movimentos(self, contador: int) -> bool:
        """
        Verifica empate pela regra dos 50 movimentos.
        
        Args:
            contador: número de meios-movimentos sem captura ou movimento de peão
        
        Returns:
            True se a regra foi atingida
        """
        return contador >= 100  # 50 movimentos = 100 meios-movimentos
