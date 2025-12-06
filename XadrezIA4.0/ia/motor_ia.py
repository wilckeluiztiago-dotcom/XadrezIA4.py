# -*- coding: utf-8 -*-
"""
Motor de IA Principal - Integração de Todos os Componentes
Autor: Luiz Tiago Wilcke
"""

from typing import Tuple, Optional, List
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import BRANCO, PRETO, NIVEIS_DIFICULDADE
from tabuleiro import Tabuleiro
from movimentos import Movimento, GeradorMovimentos
from regras import GerenciadorRegras
from validador import ValidadorMovimentos
from notacao import movimento_para_notacao

from .avaliador import Avaliador
from .minimax import AlgoritmoMinimax
from .alpha_beta import AlgoritmoAlphaBeta
from .transposicao import TabelaTransposicao, TabelaKillerMoves, TabelaHistorico
from .ordenacao import OrdenadorMovimentos
from .abertura import LivroAberturas
from .finais import AvaliadorFinais
from .heuristica import HeuristicasAvancadas
from .monte_carlo import MCTS
from .rede_neural import RedeNeuralXadrez


class MotorIA:
    """
    Motor de IA principal que integra todos os componentes.
    
    Combina:
    - Livro de aberturas
    - Alpha-Beta com melhorias
    - Monte Carlo Tree Search
    - Avaliação neural
    - Tabela de transposição
    - Heurísticas avançadas
    - Avaliador de finais
    """
    
    def __init__(self, nivel: int = 3):
        """
        Inicializa o motor.
        
        Args:
            nivel: nível de dificuldade (1-6)
        """
        # Nível de dificuldade
        self.nivel = nivel
        self.profundidade = NIVEIS_DIFICULDADE.get(nivel, {}).get('profundidade', 4)
        
        # Componentes
        self.avaliador = Avaliador()
        self.tabela_tt = TabelaTransposicao(tamanho_mb=32)
        self.tabela_killer = TabelaKillerMoves()
        self.tabela_historico = TabelaHistorico()
        self.ordenador = OrdenadorMovimentos(
            self.tabela_killer, 
            self.tabela_historico, 
            self.tabela_tt
        )
        
        self.livro_aberturas = LivroAberturas()
        self.avaliador_finais = AvaliadorFinais()
        self.heuristicas = HeuristicasAvancadas(self.avaliador)
        
        # Algoritmos de busca
        self.alpha_beta = AlgoritmoAlphaBeta(
            self.avaliador,
            self.ordenador,
            self.tabela_tt
        )
        self.mcts = MCTS(self.avaliador)
        
        # Rede neural (opcional, usada em níveis mais altos)
        self.rede_neural = None
        if nivel >= 5:
            self.rede_neural = RedeNeuralXadrez()
            self.rede_neural.inicializar_com_heuristica()
        
        # Estado
        self.historico_movimentos: List[str] = []
        self.usando_livro = True
        
        # Estatísticas
        self.tempo_total = 0.0
        self.movimentos_jogados = 0
        self.nos_analisados = 0
    
    def jogar(self, tabuleiro: Tabuleiro, turno: str,
              tempo_limite: float = None) -> Tuple[Optional[Movimento], dict]:
        """
        Calcula o melhor movimento.
        
        Args:
            tabuleiro: posição atual
            turno: cor que joga
            tempo_limite: limite de tempo em segundos
        
        Returns:
            (movimento, info) onde info contém estatísticas
        """
        inicio = time.time()
        
        info = {
            'fonte': 'desconhecida',
            'avaliacao': 0,
            'profundidade': 0,
            'tempo': 0.0,
            'nos': 0,
            'nome_abertura': None
        }
        
        # 1. Tenta usar livro de aberturas
        if self.usando_livro:
            movimento_livro = self._tentar_livro(tabuleiro)
            if movimento_livro:
                # Converte para objeto Movimento
                movimento = self._uci_para_movimento(tabuleiro, movimento_livro, turno)
                if movimento:
                    info['fonte'] = 'livro'
                    info['nome_abertura'] = self.livro_aberturas.obter_nome_abertura(
                        self.historico_movimentos
                    )
                    info['tempo'] = time.time() - inicio
                    return movimento, info
            else:
                self.usando_livro = False
        
        # 2. Verifica se é posição de final conhecida
        avaliacao_final = self.avaliador_finais.avaliar_final(tabuleiro, turno)
        if avaliacao_final is not None:
            info['fonte'] = 'finais'
        
        # 3. Busca principal
        if self.nivel <= 2:
            # Níveis baixos: minimax simples
            minimax = AlgoritmoMinimax(self.avaliador)
            movimento, avaliacao = minimax.buscar_melhor_movimento(
                tabuleiro, turno, self.profundidade
            )
            info['fonte'] = 'minimax'
            info['nos'] = minimax.nos_visitados
        
        elif self.nivel <= 4:
            # Níveis médios: alpha-beta
            movimento, avaliacao = self.alpha_beta.buscar_iterativo(
                tabuleiro, turno,
                profundidade_max=self.profundidade,
                tempo_limite=tempo_limite or 10.0
            )
            info['fonte'] = 'alpha-beta'
            stats = self.alpha_beta.estatisticas()
            info['nos'] = stats['nos_visitados']
            info['profundidade'] = stats['profundidade']
        
        else:
            # Níveis altos: combinação de técnicas
            movimento, avaliacao = self._busca_avancada(
                tabuleiro, turno, tempo_limite
            )
            info['fonte'] = 'avançada'
        
        # Atualiza estatísticas
        tempo_gasto = time.time() - inicio
        self.tempo_total += tempo_gasto
        self.movimentos_jogados += 1
        
        info['avaliacao'] = avaliacao
        info['tempo'] = tempo_gasto
        
        # Registra movimento no histórico
        if movimento:
            from notacao import movimento_para_uci
            self.historico_movimentos.append(movimento_para_uci(movimento))
        
        return movimento, info
    
    def _tentar_livro(self, tabuleiro: Tabuleiro) -> Optional[str]:
        """Tenta encontrar movimento no livro de aberturas."""
        if len(self.historico_movimentos) > 20:
            return None
        
        return self.livro_aberturas.consultar(tabuleiro, self.historico_movimentos)
    
    def _uci_para_movimento(self, tabuleiro: Tabuleiro, 
                            uci: str, turno: str) -> Optional[Movimento]:
        """Converte notação UCI para objeto Movimento."""
        from notacao import uci_para_coordenadas
        
        resultado = uci_para_coordenadas(uci)
        if resultado is None:
            return None
        
        origem, destino, promocao = resultado
        
        regras = GerenciadorRegras(tabuleiro)
        validador = ValidadorMovimentos(tabuleiro, regras)
        movimentos = validador.movimentos_legais(turno)
        
        for mov in movimentos:
            if mov.origem == origem and mov.destino == destino:
                if promocao is None or mov.promocao == promocao:
                    return mov
                if mov.promocao == 'rainha' and promocao is None:
                    return mov
        
        return None
    
    def _busca_avancada(self, tabuleiro: Tabuleiro, turno: str,
                        tempo_limite: float = None) -> Tuple[Optional[Movimento], int]:
        """
        Busca avançada combinando múltiplas técnicas.
        
        Args:
            tabuleiro: posição
            turno: cor
            tempo_limite: limite de tempo
        
        Returns:
            (movimento, avaliacao)
        """
        tempo_limite = tempo_limite or 15.0
        tempo_alpha_beta = tempo_limite * 0.7
        tempo_mcts = tempo_limite * 0.3
        
        # Alpha-beta com todas as melhorias
        mov_ab, aval_ab = self.alpha_beta.buscar_iterativo(
            tabuleiro, turno,
            profundidade_max=self.profundidade + 1,
            tempo_limite=tempo_alpha_beta
        )
        
        # MCTS para validação
        if tempo_mcts > 1.0:
            mov_mcts, taxa = self.mcts.buscar_melhor_movimento(
                tabuleiro, turno,
                iteracoes=500,
                tempo_limite=tempo_mcts
            )
            
            # Se MCTS discorda fortemente, considera
            if mov_mcts and mov_ab:
                if mov_mcts != mov_ab and taxa > 0.7:
                    # MCTS tem alta confiança em movimento diferente
                    # Reavalia com alpha-beta
                    pass
        
        # Avaliação neural para refinamento (se disponível)
        if self.rede_neural and mov_ab:
            novo_tabuleiro = tabuleiro.copia()
            novo_tabuleiro.mover_peca(mov_ab.origem, mov_ab.destino)
            aval_neural = self.rede_neural.avaliar(novo_tabuleiro)
            
            # Combina avaliações
            aval_ab = int(aval_ab * 0.8 + aval_neural * 0.2)
        
        return mov_ab, aval_ab
    
    def registrar_movimento_oponente(self, movimento_uci: str):
        """
        Registra movimento do oponente.
        
        Args:
            movimento_uci: movimento em formato UCI
        """
        self.historico_movimentos.append(movimento_uci)
    
    def definir_nivel(self, nivel: int):
        """
        Altera o nível de dificuldade.
        
        Args:
            nivel: novo nível (1-6)
        """
        self.nivel = nivel
        self.profundidade = NIVEIS_DIFICULDADE.get(nivel, {}).get('profundidade', 4)
        
        if nivel >= 5 and self.rede_neural is None:
            self.rede_neural = RedeNeuralXadrez()
            self.rede_neural.inicializar_com_heuristica()
    
    def nova_partida(self):
        """Prepara para nova partida."""
        self.historico_movimentos.clear()
        self.usando_livro = True
        self.tabela_tt.limpar()
        self.tabela_killer.limpar()
        self.tabela_historico.limpar()
        self.avaliador.limpar_cache()
        
        self.tempo_total = 0.0
        self.movimentos_jogados = 0
        self.nos_analisados = 0
    
    def estatisticas(self) -> dict:
        """Retorna estatísticas do motor."""
        return {
            'nivel': self.nivel,
            'profundidade': self.profundidade,
            'movimentos_jogados': self.movimentos_jogados,
            'tempo_total': self.tempo_total,
            'tempo_medio': (
                self.tempo_total / max(1, self.movimentos_jogados)
            ),
            'tabela_tt': self.tabela_tt.estatisticas(),
            'usando_livro': self.usando_livro
        }
    
    def obter_avaliacao(self, tabuleiro: Tabuleiro, turno: str) -> int:
        """
        Obtém avaliação da posição atual.
        
        Args:
            tabuleiro: posição
            turno: ponto de vista
        
        Returns:
            Avaliação em centésimos de peão
        """
        return self.avaliador.avaliar(tabuleiro, turno)
