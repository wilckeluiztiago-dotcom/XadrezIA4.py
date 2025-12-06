# -*- coding: utf-8 -*-
"""
Rede Neural para Avaliação de Posições de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import List, Tuple, Optional
import math
import random
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from constantes import (
    BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO,
    TAMANHO_TABULEIRO
)
from tabuleiro import Tabuleiro


def sigmoide(x: float) -> float:
    """Função de ativação sigmóide."""
    x = max(-500, min(500, x))  # Evita overflow
    return 1.0 / (1.0 + math.exp(-x))


def derivada_sigmoide(x: float) -> float:
    """Derivada da sigmóide."""
    s = sigmoide(x)
    return s * (1 - s)


def relu(x: float) -> float:
    """Função ReLU."""
    return max(0, x)


def tanh(x: float) -> float:
    """Tangente hiperbólica."""
    return math.tanh(x)


class CamadaDensa:
    """Camada totalmente conectada."""
    
    def __init__(self, entrada: int, saida: int, ativacao: str = 'relu'):
        """
        Inicializa a camada.
        
        Args:
            entrada: número de entradas
            saida: número de saídas
            ativacao: função de ativação ('relu', 'sigmoid', 'tanh')
        """
        self.entrada = entrada
        self.saida = saida
        self.ativacao = ativacao
        
        # Inicialização Xavier
        limite = math.sqrt(6.0 / (entrada + saida))
        self.pesos = [
            [random.uniform(-limite, limite) for _ in range(entrada)]
            for _ in range(saida)
        ]
        self.vieses = [0.0] * saida
        
        # Cache para backprop
        self.ultima_entrada = None
        self.ultima_saida_pre = None
        self.ultima_saida = None
    
    def forward(self, entrada: List[float]) -> List[float]:
        """
        Propagação forward.
        
        Args:
            entrada: vetor de entrada
        
        Returns:
            Vetor de saída
        """
        self.ultima_entrada = entrada
        
        saida_pre = []
        for i in range(self.saida):
            soma = self.vieses[i]
            for j in range(self.entrada):
                soma += self.pesos[i][j] * entrada[j]
            saida_pre.append(soma)
        
        self.ultima_saida_pre = saida_pre
        
        # Aplica ativação
        if self.ativacao == 'relu':
            self.ultima_saida = [relu(x) for x in saida_pre]
        elif self.ativacao == 'sigmoid':
            self.ultima_saida = [sigmoide(x) for x in saida_pre]
        elif self.ativacao == 'tanh':
            self.ultima_saida = [tanh(x) for x in saida_pre]
        else:
            self.ultima_saida = saida_pre
        
        return self.ultima_saida


class RedeNeuralXadrez:
    """
    Rede neural para avaliação de posições de xadrez.
    
    Arquitetura:
    - Entrada: 768 (12 tipos de peça × 64 casas)
    - Camada oculta 1: 256 neurônios
    - Camada oculta 2: 128 neurônios
    - Camada oculta 3: 64 neurônios
    - Saída: 1 (avaliação)
    """
    
    # Mapeamento de peças para índices
    MAPA_PECAS = {
        (PEAO, BRANCO): 0,
        (CAVALO, BRANCO): 1,
        (BISPO, BRANCO): 2,
        (TORRE, BRANCO): 3,
        (RAINHA, BRANCO): 4,
        (REI, BRANCO): 5,
        (PEAO, PRETO): 6,
        (CAVALO, PRETO): 7,
        (BISPO, PRETO): 8,
        (TORRE, PRETO): 9,
        (RAINHA, PRETO): 10,
        (REI, PRETO): 11,
    }
    
    def __init__(self):
        """Inicializa a rede neural."""
        # Arquitetura: 768 -> 256 -> 128 -> 64 -> 1
        self.camada1 = CamadaDensa(768, 256, 'relu')
        self.camada2 = CamadaDensa(256, 128, 'relu')
        self.camada3 = CamadaDensa(128, 64, 'relu')
        self.camada_saida = CamadaDensa(64, 1, 'tanh')
        
        self.camadas = [self.camada1, self.camada2, self.camada3, self.camada_saida]
        
        # Estatísticas
        self.avaliacoes = 0
    
    def codificar_posicao(self, tabuleiro: Tabuleiro) -> List[float]:
        """
        Codifica posição do tabuleiro como vetor de entrada.
        
        Usa representação one-hot: para cada casa, 12 bits
        indicando qual peça (se alguma) está lá.
        
        Args:
            tabuleiro: posição a codificar
        
        Returns:
            Vetor de 768 floats
        """
        vetor = [0.0] * 768
        
        for linha in range(TAMANHO_TABULEIRO):
            for coluna in range(TAMANHO_TABULEIRO):
                peca = tabuleiro.obter_peca(linha, coluna)
                
                if peca is not None:
                    # Índice da casa (0-63)
                    indice_casa = linha * 8 + coluna
                    
                    # Índice do tipo de peça (0-11)
                    chave = (peca.tipo, peca.cor)
                    indice_peca = self.MAPA_PECAS.get(chave, 0)
                    
                    # Posição final no vetor
                    posicao = indice_peca * 64 + indice_casa
                    vetor[posicao] = 1.0
        
        return vetor
    
    def forward(self, entrada: List[float]) -> float:
        """
        Propagação forward.
        
        Args:
            entrada: vetor de entrada (768 elementos)
        
        Returns:
            Avaliação entre -1 e 1
        """
        x = entrada
        for camada in self.camadas:
            x = camada.forward(x)
        return x[0]
    
    def avaliar(self, tabuleiro: Tabuleiro) -> int:
        """
        Avalia uma posição.
        
        Args:
            tabuleiro: posição a avaliar
        
        Returns:
            Avaliação em centésimos de peão
        """
        self.avaliacoes += 1
        
        entrada = self.codificar_posicao(tabuleiro)
        saida = self.forward(entrada)
        
        # Converte de [-1, 1] para centésimos de peão
        # Multiplicamos por 500 para dar escala razoável
        return int(saida * 500)
    
    def salvar_pesos(self, caminho: str):
        """
        Salva os pesos da rede em arquivo.
        
        Args:
            caminho: caminho do arquivo
        """
        import json
        
        dados = {
            'camadas': []
        }
        
        for camada in self.camadas:
            dados['camadas'].append({
                'pesos': camada.pesos,
                'vieses': camada.vieses,
                'entrada': camada.entrada,
                'saida': camada.saida,
                'ativacao': camada.ativacao
            })
        
        with open(caminho, 'w') as f:
            json.dump(dados, f)
    
    def carregar_pesos(self, caminho: str):
        """
        Carrega pesos de arquivo.
        
        Args:
            caminho: caminho do arquivo
        """
        import json
        
        with open(caminho, 'r') as f:
            dados = json.load(f)
        
        for i, dados_camada in enumerate(dados['camadas']):
            self.camadas[i].pesos = dados_camada['pesos']
            self.camadas[i].vieses = dados_camada['vieses']
    
    def inicializar_com_heuristica(self):
        """
        Inicializa pesos com conhecimento de xadrez.
        
        Dá viés para features conhecidamente importantes.
        """
        # Primeira camada: dá peso maior para peças centrais
        for i in range(256):
            for j in range(768):
                # Extrai casa do índice
                indice_peca = j // 64
                indice_casa = j % 64
                linha = indice_casa // 8
                coluna = indice_casa % 8
                
                # Bônus para centro
                dist_centro = abs(linha - 3.5) + abs(coluna - 3.5)
                bonus = (7 - dist_centro) / 10
                
                # Bônus para peças valiosas
                if indice_peca in [4, 10]:  # Rainhas
                    bonus += 0.2
                elif indice_peca in [3, 9]:  # Torres
                    bonus += 0.1
                
                self.camada1.pesos[i][j] *= (1 + bonus)
    
    def estatisticas(self) -> dict:
        """Retorna estatísticas de uso."""
        return {
            'avaliacoes': self.avaliacoes,
            'parametros': sum(
                len(c.pesos) * len(c.pesos[0]) + len(c.vieses)
                for c in self.camadas
            )
        }


class TreinadorRedeNeural:
    """Treinador para a rede neural."""
    
    def __init__(self, rede: RedeNeuralXadrez, taxa_aprendizado: float = 0.01):
        """
        Inicializa o treinador.
        
        Args:
            rede: rede neural a treinar
            taxa_aprendizado: taxa de aprendizado
        """
        self.rede = rede
        self.taxa = taxa_aprendizado
    
    def treinar_exemplo(self, tabuleiro: Tabuleiro, alvo: float):
        """
        Treina com um único exemplo.
        
        Args:
            tabuleiro: posição
            alvo: avaliação alvo (entre -1 e 1)
        """
        entrada = self.rede.codificar_posicao(tabuleiro)
        
        # Forward
        saida = self.rede.forward(entrada)
        
        # Erro
        erro = saida - alvo
        
        # Backpropagation simplificado (apenas última camada)
        camada = self.rede.camada_saida
        
        for j in range(camada.entrada):
            gradiente = erro * camada.ultima_entrada[j]
            camada.pesos[0][j] -= self.taxa * gradiente
        
        camada.vieses[0] -= self.taxa * erro
    
    def treinar_lote(self, exemplos: List[Tuple[Tabuleiro, float]]):
        """
        Treina com um lote de exemplos.
        
        Args:
            exemplos: lista de (tabuleiro, alvo)
        """
        for tabuleiro, alvo in exemplos:
            self.treinar_exemplo(tabuleiro, alvo)
