# -*- coding: utf-8 -*-
"""
Histórico de Partidas de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from constantes import BRANCO, PRETO


@dataclass
class EntradaHistorico:
    """Representa uma jogada no histórico."""
    numero_movimento: int
    turno: str
    notacao: str
    hash_posicao: int
    tempo_gasto: float = 0.0
    avaliacao: Optional[int] = None
    profundidade: Optional[int] = None


class HistoricoPartida:
    """Gerencia o histórico de uma partida."""
    
    def __init__(self):
        """Inicializa o histórico."""
        self.jogadas: List[EntradaHistorico] = []
        self.data_inicio: datetime = datetime.now()
        self.data_fim: Optional[datetime] = None
        self.resultado: Optional[str] = None
        self.jogador_branco: str = "Humano"
        self.jogador_preto: str = "IA"
        self.evento: str = "Partida Casual"
        self.local: str = "XadrezIA"
    
    def adicionar_jogada(self, numero: int, turno: str, notacao: str, 
                         hash_pos: int, tempo: float = 0.0,
                         avaliacao: int = None, profundidade: int = None):
        """
        Adiciona uma jogada ao histórico.
        
        Args:
            numero: número do movimento
            turno: cor que jogou
            notacao: notação do movimento
            hash_pos: hash da posição resultante
            tempo: tempo gasto na jogada
            avaliacao: avaliação da posição
            profundidade: profundidade da busca (para IA)
        """
        entrada = EntradaHistorico(
            numero_movimento=numero,
            turno=turno,
            notacao=notacao,
            hash_posicao=hash_pos,
            tempo_gasto=tempo,
            avaliacao=avaliacao,
            profundidade=profundidade
        )
        self.jogadas.append(entrada)
    
    def ultima_jogada(self) -> Optional[EntradaHistorico]:
        """Retorna a última jogada."""
        if self.jogadas:
            return self.jogadas[-1]
        return None
    
    def obter_jogada(self, indice: int) -> Optional[EntradaHistorico]:
        """Obtém uma jogada pelo índice."""
        if 0 <= indice < len(self.jogadas):
            return self.jogadas[indice]
        return None
    
    def total_jogadas(self) -> int:
        """Retorna o total de jogadas."""
        return len(self.jogadas)
    
    def tempo_total(self, cor: str = None) -> float:
        """
        Calcula o tempo total gasto.
        
        Args:
            cor: cor específica ou None para total
        
        Returns:
            Tempo em segundos
        """
        if cor:
            return sum(j.tempo_gasto for j in self.jogadas if j.turno == cor)
        return sum(j.tempo_gasto for j in self.jogadas)
    
    def finalizar(self, resultado: str):
        """
        Finaliza a partida.
        
        Args:
            resultado: "1-0", "0-1", ou "1/2-1/2"
        """
        self.resultado = resultado
        self.data_fim = datetime.now()
    
    def para_pgn(self) -> str:
        """
        Exporta a partida em formato PGN.
        
        Returns:
            String PGN
        """
        linhas = []
        
        # Cabeçalhos PGN
        linhas.append(f'[Event "{self.evento}"]')
        linhas.append(f'[Site "{self.local}"]')
        linhas.append(f'[Date "{self.data_inicio.strftime("%Y.%m.%d")}"]')
        linhas.append(f'[Round "-"]')
        linhas.append(f'[White "{self.jogador_branco}"]')
        linhas.append(f'[Black "{self.jogador_preto}"]')
        
        if self.resultado:
            linhas.append(f'[Result "{self.resultado}"]')
        else:
            linhas.append('[Result "*"]')
        
        linhas.append('')
        
        # Movimentos
        movimentos_texto = []
        numero_atual = 0
        
        for jogada in self.jogadas:
            if jogada.turno == BRANCO:
                numero_atual = jogada.numero_movimento
                movimentos_texto.append(f"{numero_atual}. {jogada.notacao}")
            else:
                movimentos_texto.append(jogada.notacao)
        
        # Formata em linhas de até 80 caracteres
        linha_atual = ""
        for mov in movimentos_texto:
            if len(linha_atual) + len(mov) + 1 > 80:
                linhas.append(linha_atual.strip())
                linha_atual = mov + " "
            else:
                linha_atual += mov + " "
        
        if linha_atual.strip():
            linhas.append(linha_atual.strip())
        
        # Resultado final
        if self.resultado:
            linhas.append(self.resultado)
        else:
            linhas.append('*')
        
        return '\n'.join(linhas)
    
    def lista_movimentos(self) -> str:
        """
        Retorna lista formatada de movimentos.
        
        Returns:
            String com movimentos numerados
        """
        linhas = []
        i = 0
        
        while i < len(self.jogadas):
            jogada = self.jogadas[i]
            
            if jogada.turno == BRANCO:
                texto = f"{jogada.numero_movimento}. {jogada.notacao}"
                
                # Verifica se há jogada das pretas
                if i + 1 < len(self.jogadas):
                    proxima = self.jogadas[i + 1]
                    if proxima.turno == PRETO:
                        texto += f"  {proxima.notacao}"
                        i += 1
                
                linhas.append(texto)
            else:
                # Jogada preta sem branca antes (não deveria acontecer)
                linhas.append(f"{jogada.numero_movimento}... {jogada.notacao}")
            
            i += 1
        
        return '\n'.join(linhas)
    
    def posicao_repetida(self, hash_atual: int) -> int:
        """
        Conta quantas vezes uma posição apareceu.
        
        Args:
            hash_atual: hash da posição
        
        Returns:
            Número de ocorrências
        """
        return sum(1 for j in self.jogadas if j.hash_posicao == hash_atual)
    
    def ultimos_movimentos(self, n: int = 5) -> List[str]:
        """
        Retorna os últimos n movimentos.
        
        Args:
            n: número de movimentos
        
        Returns:
            Lista de notações
        """
        return [j.notacao for j in self.jogadas[-n:]]
    
    def salvar(self, caminho: str):
        """
        Salva o PGN em arquivo.
        
        Args:
            caminho: caminho do arquivo
        """
        with open(caminho, 'w', encoding='utf-8') as f:
            f.write(self.para_pgn())
    
    def estatisticas(self) -> dict:
        """
        Calcula estatísticas da partida.
        
        Returns:
            Dicionário com estatísticas
        """
        duracao = (self.data_fim or datetime.now()) - self.data_inicio
        
        return {
            'total_movimentos': len(self.jogadas),
            'movimentos_brancos': sum(1 for j in self.jogadas if j.turno == BRANCO),
            'movimentos_pretos': sum(1 for j in self.jogadas if j.turno == PRETO),
            'tempo_total': duracao.total_seconds(),
            'tempo_brancas': self.tempo_total(BRANCO),
            'tempo_pretas': self.tempo_total(PRETO),
            'resultado': self.resultado
        }
