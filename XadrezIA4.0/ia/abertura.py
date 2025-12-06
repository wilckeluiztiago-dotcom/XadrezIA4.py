# -*- coding: utf-8 -*-
"""
Livro de Aberturas de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Optional, List, Tuple
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tabuleiro import Tabuleiro
from movimentos import Movimento


class LivroAberturas:
    """
    Livro de aberturas com variantes clássicas.
    
    Permite à IA jogar aberturas teóricas sem gastar tempo de cálculo.
    """
    
    def __init__(self):
        """Inicializa o livro de aberturas."""
        self.aberturas = self._carregar_aberturas()
        self.historico_posicoes = []
    
    def _carregar_aberturas(self) -> dict:
        """
        Carrega as aberturas.
        
        Returns:
            Dicionário com posições e respostas
        """
        # Formato: {hash_posicao: [(movimento_uci, peso, nome_abertura), ...]}
        # Usamos movimentos em formato simples: 'e2e4', 'e7e5', etc.
        
        aberturas_lista = {
            # Posição inicial - aberturas para brancas
            'inicial': [
                ('e2e4', 50, 'Pawn King'),      # 1.e4
                ('d2d4', 40, 'Pawn Queen'),     # 1.d4
                ('c2c4', 8, 'English'),          # 1.c4
                ('g1f3', 2, 'Reti'),             # 1.Nf3
            ],
            
            # Respostas para 1.e4
            '1.e4': [
                ('e7e5', 40, 'Open Game'),       # 1...e5
                ('c7c5', 35, 'Sicilian'),        # 1...c5
                ('e7e6', 15, 'French'),          # 1...e6
                ('c7c6', 8, 'Caro-Kann'),        # 1...c6
                ('d7d5', 2, 'Scandinavian'),     # 1...d5
            ],
            
            # Italiana - após 1.e4 e5 2.Nf3 Nc6
            '1.e4 e5 2.Nf3 Nc6': [
                ('f1c4', 50, 'Italian'),         # 3.Bc4
                ('f1b5', 40, 'Ruy Lopez'),       # 3.Bb5
                ('d2d4', 10, 'Scotch'),          # 3.d4
            ],
            
            # Italiana após 3.Bc4
            '1.e4 e5 2.Nf3 Nc6 3.Bc4': [
                ('f8c5', 50, 'Giuoco Piano'),
                ('g8f6', 45, 'Two Knights'),
                ('f8e7', 5, 'Hungarian'),
            ],
            
            # Siciliana - após 1.e4 c5
            '1.e4 c5': [
                ('g1f3', 60, 'Open Sicilian'),   # 2.Nf3
                ('b1c3', 20, 'Closed Sicilian'), # 2.Nc3
                ('c2c3', 15, 'Alapin'),          # 2.c3
                ('d2d4', 5, 'Morra Gambit'),     # 2.d4
            ],
            
            # Siciliana após 2.Nf3
            '1.e4 c5 2.Nf3': [
                ('d7d6', 40, 'Najdorf/Dragon'),
                ('b8c6', 35, 'Classical'),
                ('e7e6', 25, 'Scheveningen'),
            ],
            
            # Francesa - após 1.e4 e6
            '1.e4 e6': [
                ('d2d4', 90, 'Main Line'),
                ('d2d3', 10, 'King\'s Indian Attack'),
            ],
            
            '1.e4 e6 2.d4': [
                ('d7d5', 100, 'French Defense'),
            ],
            
            # Respostas para 1.d4
            '1.d4': [
                ('d7d5', 35, 'Closed Games'),
                ('g8f6', 40, 'Indian Defenses'),
                ('f7f5', 10, 'Dutch'),
                ('e7e6', 15, 'French-like'),
            ],
            
            # Gambito da Dama
            '1.d4 d5': [
                ('c2c4', 80, 'Queen\'s Gambit'),
                ('g1f3', 15, 'Torre/London'),
                ('c1f4', 5, 'London System'),
            ],
            
            '1.d4 d5 2.c4': [
                ('e7e6', 50, 'QGD'),
                ('c7c6', 30, 'Slav'),
                ('d5c4', 20, 'QGA'),
            ],
            
            # Índia do Rei
            '1.d4 Nf6': [
                ('c2c4', 70, 'Indian Systems'),
                ('g1f3', 20, 'Torre/London'),
                ('c1f4', 10, 'London'),
            ],
            
            '1.d4 Nf6 2.c4': [
                ('g7g6', 40, 'King\'s Indian'),
                ('e7e6', 35, 'Nimzo/QID'),
                ('c7c5', 15, 'Benoni'),
                ('e7e5', 10, 'Budapest'),
            ],
        }
        
        return aberturas_lista
    
    def consultar(self, tabuleiro: Tabuleiro, 
                  historico: List[str] = None) -> Optional[str]:
        """
        Consulta o livro para a posição atual.
        
        Args:
            tabuleiro: posição atual
            historico: histórico de movimentos em notação UCI
        
        Returns:
            Movimento em formato UCI ou None
        """
        # Cria chave baseada no histórico
        if historico:
            chave = self._criar_chave(historico)
        else:
            chave = 'inicial'
        
        # Busca no livro
        opcoes = self.aberturas.get(chave)
        
        if not opcoes:
            return None
        
        # Escolhe movimento baseado nos pesos
        return self._escolher_movimento(opcoes)
    
    def _criar_chave(self, historico: List[str]) -> str:
        """
        Cria chave de busca a partir do histórico.
        
        Args:
            historico: lista de movimentos UCI
        
        Returns:
            Chave para busca
        """
        if not historico:
            return 'inicial'
        
        # Converte para notação de abertura
        mapa_peca = {
            'e1g1': 'O-O', 'e1c1': 'O-O-O',
            'e8g8': 'O-O', 'e8c8': 'O-O-O'
        }
        
        # Simplifica para padrões conhecidos
        movimentos_str = []
        numero = 1
        
        for i, mov in enumerate(historico):
            if mov in mapa_peca:
                movimentos_str.append(mapa_peca[mov])
            else:
                # Simplifica notação
                origem = mov[0:2]
                destino = mov[2:4]
                movimentos_str.append(f"{origem}-{destino}")
        
        # Tenta encontrar padrão
        for chave in self.aberturas:
            if self._corresponde_padrao(historico, chave):
                return chave
        
        return 'desconhecido'
    
    def _corresponde_padrao(self, historico: List[str], chave: str) -> bool:
        """Verifica se histórico corresponde a uma chave."""
        if chave == 'inicial':
            return len(historico) == 0
        
        # Mapeamento de notação para UCI
        padroes = {
            '1.e4': ['e2e4'],
            '1.e4 e5': ['e2e4', 'e7e5'],
            '1.e4 e5 2.Nf3 Nc6': ['e2e4', 'e7e5', 'g1f3', 'b8c6'],
            '1.e4 e5 2.Nf3 Nc6 3.Bc4': ['e2e4', 'e7e5', 'g1f3', 'b8c6', 'f1c4'],
            '1.e4 c5': ['e2e4', 'c7c5'],
            '1.e4 c5 2.Nf3': ['e2e4', 'c7c5', 'g1f3'],
            '1.e4 e6': ['e2e4', 'e7e6'],
            '1.e4 e6 2.d4': ['e2e4', 'e7e6', 'd2d4'],
            '1.d4': ['d2d4'],
            '1.d4 d5': ['d2d4', 'd7d5'],
            '1.d4 d5 2.c4': ['d2d4', 'd7d5', 'c2c4'],
            '1.d4 Nf6': ['d2d4', 'g8f6'],
            '1.d4 Nf6 2.c4': ['d2d4', 'g8f6', 'c2c4'],
        }
        
        padrao = padroes.get(chave)
        if not padrao:
            return False
        
        if len(historico) != len(padrao):
            return False
        
        return historico == padrao
    
    def _escolher_movimento(self, opcoes: List[Tuple[str, int, str]]) -> str:
        """
        Escolhe movimento baseado nos pesos.
        
        Args:
            opcoes: lista de (movimento, peso, nome)
        
        Returns:
            Movimento escolhido
        """
        peso_total = sum(o[1] for o in opcoes)
        roleta = random.randint(1, peso_total)
        
        acumulado = 0
        for movimento, peso, nome in opcoes:
            acumulado += peso
            if roleta <= acumulado:
                return movimento
        
        return opcoes[0][0]
    
    def obter_nome_abertura(self, historico: List[str]) -> Optional[str]:
        """
        Obtém o nome da abertura atual.
        
        Args:
            historico: histórico de movimentos
        
        Returns:
            Nome da abertura ou None
        """
        chave = self._criar_chave(historico)
        opcoes = self.aberturas.get(chave)
        
        if opcoes:
            return opcoes[0][2]  # Retorna nome da primeira opção
        return None
    
    def esta_no_livro(self, historico: List[str]) -> bool:
        """Verifica se a posição está no livro."""
        chave = self._criar_chave(historico)
        return chave in self.aberturas
    
    def listar_aberturas(self) -> List[str]:
        """Lista todas as aberturas disponíveis."""
        nomes = set()
        for opcoes in self.aberturas.values():
            for _, _, nome in opcoes:
                nomes.add(nome)
        return sorted(nomes)
