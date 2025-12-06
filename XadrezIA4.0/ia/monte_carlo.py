# -*- coding: utf-8 -*-
"""
Monte Carlo Tree Search (MCTS) para Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Optional, List, Tuple
import math
import random
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import BRANCO, PRETO, MCTS_ITERACOES, MCTS_EXPLORACAO
from tabuleiro import Tabuleiro
from movimentos import Movimento, GeradorMovimentos
from regras import GerenciadorRegras
from validador import ValidadorMovimentos


class NoMCTS:
    """Nó da árvore MCTS."""
    
    def __init__(self, tabuleiro: Tabuleiro, turno: str, 
                 movimento: Movimento = None, pai=None):
        """
        Inicializa um nó.
        
        Args:
            tabuleiro: estado do tabuleiro
            turno: cor que vai jogar
            movimento: movimento que levou a este estado
            pai: nó pai
        """
        self.tabuleiro = tabuleiro
        self.turno = turno
        self.movimento = movimento
        self.pai = pai
        
        self.filhos: List['NoMCTS'] = []
        self.movimentos_nao_explorados: List[Movimento] = []
        
        self.visitas = 0
        self.vitorias = 0.0
        
        self.terminal = False
        self.resultado = None  # 1 (branco vence), -1 (preto vence), 0 (empate)
    
    def ucb1(self, constante_exploracao: float = MCTS_EXPLORACAO) -> float:
        """
        Calcula o valor UCB1.
        
        Args:
            constante_exploracao: constante C
        
        Returns:
            Valor UCB1
        """
        if self.visitas == 0:
            return float('inf')
        
        exploracao = constante_exploracao * math.sqrt(
            math.log(self.pai.visitas) / self.visitas
        )
        
        return (self.vitorias / self.visitas) + exploracao
    
    def melhor_filho(self, exploracao: float = MCTS_EXPLORACAO) -> 'NoMCTS':
        """Retorna o filho com maior UCB1."""
        return max(self.filhos, key=lambda f: f.ucb1(exploracao))
    
    def filho_mais_visitado(self) -> Optional['NoMCTS']:
        """Retorna o filho mais visitado."""
        if not self.filhos:
            return None
        return max(self.filhos, key=lambda f: f.visitas)
    
    def expandir(self):
        """Expande o nó gerando movimentos não explorados."""
        regras = GerenciadorRegras(self.tabuleiro)
        validador = ValidadorMovimentos(self.tabuleiro, regras)
        
        self.movimentos_nao_explorados = validador.movimentos_legais(self.turno)
        
        if not self.movimentos_nao_explorados:
            self.terminal = True
            gerador = GeradorMovimentos(self.tabuleiro)
            if gerador.rei_em_xeque(self.turno):
                # Xeque-mate
                self.resultado = -1 if self.turno == BRANCO else 1
            else:
                # Afogamento
                self.resultado = 0
    
    def adicionar_filho(self, movimento: Movimento) -> 'NoMCTS':
        """
        Adiciona um filho para um movimento.
        
        Args:
            movimento: movimento a aplicar
        
        Returns:
            Novo nó filho
        """
        novo_tabuleiro = self._aplicar_movimento(movimento)
        cor_proxima = PRETO if self.turno == BRANCO else BRANCO
        
        filho = NoMCTS(novo_tabuleiro, cor_proxima, movimento, self)
        self.filhos.append(filho)
        
        if movimento in self.movimentos_nao_explorados:
            self.movimentos_nao_explorados.remove(movimento)
        
        return filho
    
    def _aplicar_movimento(self, movimento: Movimento) -> Tabuleiro:
        """Aplica movimento e retorna novo tabuleiro."""
        novo = self.tabuleiro.copia()
        
        if movimento.roque:
            regras = GerenciadorRegras(novo)
            regras.executar_roque(movimento)
        elif movimento.en_passant:
            novo.mover_peca(movimento.origem, movimento.destino)
            novo.remover_peca(movimento.origem[0], movimento.destino[1])
        elif movimento.promocao:
            from pecas import criar_peca
            novo.remover_peca(movimento.origem[0], movimento.origem[1])
            if movimento.captura:
                novo.remover_peca(movimento.destino[0], movimento.destino[1])
            nova_peca = criar_peca(movimento.promocao, movimento.peca.cor)
            novo.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            novo.mover_peca(movimento.origem, movimento.destino)
        
        return novo


class MCTS:
    """
    Monte Carlo Tree Search para xadrez.
    
    Usa simulações aleatórias para avaliar movimentos.
    """
    
    def __init__(self, avaliador=None, iteracoes: int = MCTS_ITERACOES):
        """
        Inicializa MCTS.
        
        Args:
            avaliador: avaliador de posições (opcional)
            iteracoes: número de iterações por busca
        """
        self.avaliador = avaliador
        self.iteracoes = iteracoes
        self.exploracao = MCTS_EXPLORACAO
        
        self.nos_criados = 0
        self.simulacoes = 0
    
    def buscar_melhor_movimento(self, tabuleiro: Tabuleiro, 
                                 turno: str,
                                 iteracoes: int = None,
                                 tempo_limite: float = None) -> Tuple[Optional[Movimento], float]:
        """
        Busca o melhor movimento usando MCTS.
        
        Args:
            tabuleiro: posição atual
            turno: cor que joga
            iteracoes: número de iterações
            tempo_limite: limite de tempo em segundos
        
        Returns:
            (melhor_movimento, taxa_vitoria)
        """
        if iteracoes is not None:
            self.iteracoes = iteracoes
        
        self.nos_criados = 0
        self.simulacoes = 0
        
        raiz = NoMCTS(tabuleiro, turno)
        raiz.expandir()
        
        if raiz.terminal:
            return None, 0.0
        
        inicio = time.time()
        
        for i in range(self.iteracoes):
            # Verifica tempo
            if tempo_limite and (time.time() - inicio) > tempo_limite:
                break
            
            # 1. Seleção
            no = self._selecionar(raiz)
            
            # 2. Expansão
            if not no.terminal and no.movimentos_nao_explorados:
                movimento = random.choice(no.movimentos_nao_explorados)
                no = no.adicionar_filho(movimento)
                no.expandir()
                self.nos_criados += 1
            
            # 3. Simulação
            resultado = self._simular(no)
            self.simulacoes += 1
            
            # 4. Retropropagação
            self._retropropagar(no, resultado)
        
        # Escolhe o filho mais visitado
        melhor = raiz.filho_mais_visitado()
        
        if melhor:
            taxa_vitoria = melhor.vitorias / max(1, melhor.visitas)
            return melhor.movimento, taxa_vitoria
        
        return None, 0.0
    
    def _selecionar(self, no: NoMCTS) -> NoMCTS:
        """
        Fase de seleção - desce pela árvore.
        
        Args:
            no: nó atual
        
        Returns:
            Nó folha para expandir
        """
        while not no.terminal:
            # Se há movimentos não explorados, retorna este nó
            if no.movimentos_nao_explorados:
                return no
            
            # Se não há filhos (terminal), retorna
            if not no.filhos:
                return no
            
            # Seleciona melhor filho por UCB1
            no = no.melhor_filho(self.exploracao)
        
        return no
    
    def _simular(self, no: NoMCTS) -> float:
        """
        Fase de simulação - joga aleatoriamente até fim.
        
        Args:
            no: nó inicial da simulação
        
        Returns:
            Resultado: 1 (branco vence), -1 (preto vence), 0 (empate)
        """
        # Se terminal, retorna resultado
        if no.terminal:
            return no.resultado
        
        tabuleiro = no.tabuleiro.copia()
        turno = no.turno
        
        # Limite de movimentos para simulação
        for _ in range(100):
            regras = GerenciadorRegras(tabuleiro)
            validador = ValidadorMovimentos(tabuleiro, regras)
            movimentos = validador.movimentos_legais(turno)
            
            if not movimentos:
                gerador = GeradorMovimentos(tabuleiro)
                if gerador.rei_em_xeque(turno):
                    return -1.0 if turno == BRANCO else 1.0
                return 0.0  # Afogamento
            
            # Escolhe movimento aleatório (com viés para capturas)
            capturas = [m for m in movimentos if m.captura]
            if capturas and random.random() < 0.7:
                movimento = random.choice(capturas)
            else:
                movimento = random.choice(movimentos)
            
            # Aplica movimento
            tabuleiro = self._aplicar_movimento_simples(tabuleiro, movimento)
            turno = PRETO if turno == BRANCO else BRANCO
        
        # Se chegou ao limite, usa avaliação
        if self.avaliador:
            avaliacao = self.avaliador.avaliar(tabuleiro, BRANCO)
            if avaliacao > 100:
                return 0.5  # Vantagem branca
            elif avaliacao < -100:
                return -0.5  # Vantagem preta
        
        return 0.0  # Empate por limite
    
    def _retropropagar(self, no: NoMCTS, resultado: float):
        """
        Fase de retropropagação - atualiza estatísticas.
        
        Args:
            no: nó inicial
            resultado: resultado da simulação
        """
        while no is not None:
            no.visitas += 1
            
            # Ajusta resultado do ponto de vista do turno do nó
            if no.turno == BRANCO:
                no.vitorias += (resultado + 1) / 2  # Converte [-1,1] para [0,1]
            else:
                no.vitorias += (-resultado + 1) / 2
            
            no = no.pai
    
    def _aplicar_movimento_simples(self, tabuleiro: Tabuleiro, 
                                    movimento: Movimento) -> Tabuleiro:
        """Aplica movimento de forma simples."""
        novo = tabuleiro.copia()
        
        if movimento.promocao:
            from pecas import criar_peca
            novo.remover_peca(movimento.origem[0], movimento.origem[1])
            nova_peca = criar_peca(movimento.promocao, movimento.peca.cor)
            novo.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            novo.mover_peca(movimento.origem, movimento.destino)
            
            if movimento.en_passant:
                novo.remover_peca(movimento.origem[0], movimento.destino[1])
        
        return novo
    
    def estatisticas(self) -> dict:
        """Retorna estatísticas da última busca."""
        return {
            'nos_criados': self.nos_criados,
            'simulacoes': self.simulacoes,
            'iteracoes': self.iteracoes
        }
