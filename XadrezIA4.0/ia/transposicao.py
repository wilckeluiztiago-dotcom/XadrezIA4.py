# -*- coding: utf-8 -*-
"""
Tabela de Transposição (Hash Zobrist)
Autor: Luiz Tiago Wilcke
"""

from typing import Optional, Dict, Any
from dataclasses import dataclass


@dataclass
class EntradaTT:
    """Entrada na tabela de transposição."""
    hash_zobrist: int
    profundidade: int
    valor: int
    tipo: str  # 'EXACT', 'LOWER', 'UPPER'
    melhor_movimento: Any  # Pode ser None


class TabelaTransposicao:
    """
    Tabela de transposição usando hash Zobrist.
    
    Armazena avaliações de posições para evitar recálculos.
    Usa substituição por profundidade (sempre replace).
    """
    
    def __init__(self, tamanho_mb: int = 64):
        """
        Inicializa a tabela.
        
        Args:
            tamanho_mb: tamanho em megabytes
        """
        # Calcula número de entradas (aproximado)
        bytes_por_entrada = 48  # Estimativa
        self.tamanho = (tamanho_mb * 1024 * 1024) // bytes_por_entrada
        
        self.tabela: Dict[int, EntradaTT] = {}
        self.hits = 0
        self.misses = 0
        self.colisoes = 0
        self.escritas = 0
    
    def consultar(self, hash_zobrist: int) -> Optional[Dict[str, Any]]:
        """
        Consulta uma posição na tabela.
        
        Args:
            hash_zobrist: hash da posição
        
        Returns:
            Dicionário com dados ou None se não encontrado
        """
        indice = hash_zobrist % self.tamanho
        
        if indice in self.tabela:
            entrada = self.tabela[indice]
            
            # Verifica se é a posição correta (não colisão)
            if entrada.hash_zobrist == hash_zobrist:
                self.hits += 1
                return {
                    'profundidade': entrada.profundidade,
                    'valor': entrada.valor,
                    'tipo': entrada.tipo,
                    'movimento': entrada.melhor_movimento
                }
            else:
                self.colisoes += 1
        
        self.misses += 1
        return None
    
    def guardar(self, hash_zobrist: int, profundidade: int, 
                valor: int, tipo: str, movimento: Any = None):
        """
        Guarda uma posição na tabela.
        
        Args:
            hash_zobrist: hash da posição
            profundidade: profundidade da busca
            valor: avaliação
            tipo: 'EXACT', 'LOWER' ou 'UPPER'
            movimento: melhor movimento encontrado
        """
        indice = hash_zobrist % self.tamanho
        
        # Política de substituição: sempre substitui se profundidade maior
        if indice in self.tabela:
            entrada_existente = self.tabela[indice]
            # Mantém entrada com maior profundidade
            if entrada_existente.profundidade > profundidade:
                return
        
        self.tabela[indice] = EntradaTT(
            hash_zobrist=hash_zobrist,
            profundidade=profundidade,
            valor=valor,
            tipo=tipo,
            melhor_movimento=movimento
        )
        self.escritas += 1
    
    def obter_melhor_movimento(self, hash_zobrist: int) -> Optional[Any]:
        """
        Obtém o melhor movimento armazenado para uma posição.
        
        Args:
            hash_zobrist: hash da posição
        
        Returns:
            Melhor movimento ou None
        """
        resultado = self.consultar(hash_zobrist)
        if resultado:
            return resultado.get('movimento')
        return None
    
    def limpar(self):
        """Limpa toda a tabela."""
        self.tabela.clear()
        self.hits = 0
        self.misses = 0
        self.colisoes = 0
        self.escritas = 0
    
    def tamanho_atual(self) -> int:
        """Retorna número de entradas armazenadas."""
        return len(self.tabela)
    
    def percentual_uso(self) -> float:
        """Retorna percentual de uso da tabela."""
        return (len(self.tabela) / self.tamanho) * 100
    
    def taxa_hits(self) -> float:
        """Retorna taxa de hits da tabela."""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100
    
    def estatisticas(self) -> Dict[str, Any]:
        """Retorna estatísticas da tabela."""
        return {
            'tamanho_maximo': self.tamanho,
            'entradas': len(self.tabela),
            'percentual_uso': self.percentual_uso(),
            'hits': self.hits,
            'misses': self.misses,
            'colisoes': self.colisoes,
            'escritas': self.escritas,
            'taxa_hits': self.taxa_hits()
        }
    
    def redimensionar(self, tamanho_mb: int):
        """
        Redimensiona a tabela (limpa dados existentes).
        
        Args:
            tamanho_mb: novo tamanho em megabytes
        """
        bytes_por_entrada = 48
        self.tamanho = (tamanho_mb * 1024 * 1024) // bytes_por_entrada
        self.limpar()


class TabelaKillerMoves:
    """
    Tabela de movimentos killer.
    
    Armazena movimentos que causaram cortes beta em cada profundidade.
    """
    
    def __init__(self, profundidade_max: int = 20, slots: int = 2):
        """
        Inicializa a tabela.
        
        Args:
            profundidade_max: profundidade máxima suportada
            slots: número de killer moves por profundidade
        """
        self.slots = slots
        self.tabela = [[None] * slots for _ in range(profundidade_max)]
    
    def adicionar(self, profundidade: int, movimento: Any):
        """
        Adiciona um killer move.
        
        Args:
            profundidade: profundidade onde ocorreu o corte
            movimento: movimento que causou o corte
        """
        if profundidade >= len(self.tabela):
            return
        
        # Não adiciona capturas (já são priorizadas)
        if movimento.captura is not None:
            return
        
        slot = self.tabela[profundidade]
        
        # Verifica se já existe
        for i in range(self.slots):
            if slot[i] == movimento:
                return
        
        # Desloca e adiciona no primeiro slot
        for i in range(self.slots - 1, 0, -1):
            slot[i] = slot[i-1]
        slot[0] = movimento
    
    def obter(self, profundidade: int) -> list:
        """
        Obtém killer moves de uma profundidade.
        
        Args:
            profundidade: profundidade
        
        Returns:
            Lista de killer moves
        """
        if profundidade >= len(self.tabela):
            return []
        
        return [m for m in self.tabela[profundidade] if m is not None]
    
    def eh_killer(self, profundidade: int, movimento: Any) -> bool:
        """Verifica se um movimento é killer."""
        return movimento in self.obter(profundidade)
    
    def limpar(self):
        """Limpa a tabela."""
        for i in range(len(self.tabela)):
            self.tabela[i] = [None] * self.slots


class TabelaHistorico:
    """
    Tabela de histórico para ordenação de movimentos.
    
    Armazena estatísticas de sucesso de movimentos.
    """
    
    def __init__(self):
        """Inicializa a tabela."""
        # Indexado por (tipo_peca, cor, destino_linha, destino_coluna)
        self.tabela = {}
    
    def atualizar(self, movimento: Any, profundidade: int):
        """
        Atualiza estatísticas de um movimento.
        
        Args:
            movimento: movimento que causou corte
            profundidade: profundidade onde ocorreu
        """
        chave = (
            movimento.peca.tipo,
            movimento.peca.cor,
            movimento.destino[0],
            movimento.destino[1]
        )
        
        bonus = profundidade * profundidade
        
        if chave in self.tabela:
            self.tabela[chave] += bonus
        else:
            self.tabela[chave] = bonus
    
    def obter(self, movimento: Any) -> int:
        """
        Obtém pontuação de histórico de um movimento.
        
        Args:
            movimento: movimento
        
        Returns:
            Pontuação (0 se não encontrado)
        """
        chave = (
            movimento.peca.tipo,
            movimento.peca.cor,
            movimento.destino[0],
            movimento.destino[1]
        )
        
        return self.tabela.get(chave, 0)
    
    def limpar(self):
        """Limpa a tabela."""
        self.tabela.clear()
    
    def envelhecer(self, fator: float = 0.5):
        """
        Reduz valores para evitar overflow.
        
        Args:
            fator: fator de redução
        """
        for chave in self.tabela:
            self.tabela[chave] = int(self.tabela[chave] * fator)
