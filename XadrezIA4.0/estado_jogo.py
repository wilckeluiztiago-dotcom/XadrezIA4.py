# -*- coding: utf-8 -*-
"""
Gerenciamento de Estado do Jogo
Autor: Luiz Tiago Wilcke
"""

from typing import List, Optional, Tuple
from dataclasses import dataclass, field
from constantes import BRANCO, PRETO, PEAO
from tabuleiro import Tabuleiro
from pecas import Peca
from movimentos import Movimento


@dataclass
class EstadoJogo:
    """Representa o estado atual de uma partida de xadrez."""
    
    # Turno atual
    turno: str = BRANCO
    
    # Direitos de roque
    roque_branco_rei: bool = True
    roque_branco_rainha: bool = True
    roque_preto_rei: bool = True
    roque_preto_rainha: bool = True
    
    # En passant
    en_passant_coluna: int = -1  # -1 se não disponível
    
    # Contadores
    contador_50_movimentos: int = 0
    numero_movimento: int = 1
    
    # Histórico
    historico_movimentos: List[Movimento] = field(default_factory=list)
    historico_posicoes: List[int] = field(default_factory=list)  # Hashes Zobrist
    
    # Estado do jogo
    jogo_terminado: bool = False
    resultado: Optional[str] = None  # "1-0", "0-1", "1/2-1/2"
    motivo_fim: Optional[str] = None
    
    # Último movimento
    ultimo_movimento: Optional[Movimento] = None
    
    def __post_init__(self):
        """Inicialização pós-criação."""
        if self.historico_movimentos is None:
            self.historico_movimentos = []
        if self.historico_posicoes is None:
            self.historico_posicoes = []
    
    def cor_oposta(self) -> str:
        """Retorna a cor do oponente."""
        return PRETO if self.turno == BRANCO else BRANCO
    
    def alternar_turno(self):
        """Alterna o turno para o próximo jogador."""
        if self.turno == BRANCO:
            self.turno = PRETO
        else:
            self.turno = BRANCO
            self.numero_movimento += 1
    
    def atualizar_apos_movimento(self, movimento: Movimento, hash_posicao: int):
        """
        Atualiza o estado após um movimento.
        
        Args:
            movimento: movimento executado
            hash_posicao: hash Zobrist da nova posição
        """
        # Registra o movimento
        self.historico_movimentos.append(movimento)
        self.historico_posicoes.append(hash_posicao)
        self.ultimo_movimento = movimento
        
        # Atualiza contador de 50 movimentos
        if movimento.peca.tipo == PEAO or movimento.captura is not None:
            self.contador_50_movimentos = 0
        else:
            self.contador_50_movimentos += 1
        
        # Atualiza direitos de roque
        self._atualizar_direitos_roque(movimento)
        
        # Atualiza en passant
        self._atualizar_en_passant(movimento)
        
        # Alterna turno
        self.alternar_turno()
    
    def _atualizar_direitos_roque(self, movimento: Movimento):
        """Atualiza direitos de roque após movimento."""
        peca = movimento.peca
        origem = movimento.origem
        destino = movimento.destino
        
        # Se moveu o rei, perde todos os direitos de roque
        if peca.tipo == 'rei':
            if peca.cor == BRANCO:
                self.roque_branco_rei = False
                self.roque_branco_rainha = False
            else:
                self.roque_preto_rei = False
                self.roque_preto_rainha = False
        
        # Se moveu uma torre, perde o roque daquele lado
        if peca.tipo == 'torre':
            if peca.cor == BRANCO:
                if origem == (0, 0):
                    self.roque_branco_rainha = False
                elif origem == (0, 7):
                    self.roque_branco_rei = False
            else:
                if origem == (7, 0):
                    self.roque_preto_rainha = False
                elif origem == (7, 7):
                    self.roque_preto_rei = False
        
        # Se capturou uma torre, o oponente perde roque
        if movimento.captura and movimento.captura.tipo == 'torre':
            if destino == (0, 0):
                self.roque_branco_rainha = False
            elif destino == (0, 7):
                self.roque_branco_rei = False
            elif destino == (7, 0):
                self.roque_preto_rainha = False
            elif destino == (7, 7):
                self.roque_preto_rei = False
    
    def _atualizar_en_passant(self, movimento: Movimento):
        """Atualiza disponibilidade de en passant."""
        # En passant só está disponível se um peão fez movimento duplo
        if movimento.peca.tipo == PEAO:
            linha_orig, _ = movimento.origem
            linha_dest, coluna_dest = movimento.destino
            
            # Verifica se foi movimento duplo de peão
            if abs(linha_dest - linha_orig) == 2:
                self.en_passant_coluna = coluna_dest
                return
        
        # Caso contrário, não há en passant disponível
        self.en_passant_coluna = -1
    
    def registrar_vitoria(self, vencedor: str, motivo: str):
        """
        Registra vitória de um jogador.
        
        Args:
            vencedor: cor do vencedor
            motivo: motivo da vitória (ex: "xeque-mate")
        """
        self.jogo_terminado = True
        self.resultado = "1-0" if vencedor == BRANCO else "0-1"
        self.motivo_fim = motivo
    
    def registrar_empate(self, motivo: str):
        """
        Registra empate.
        
        Args:
            motivo: motivo do empate
        """
        self.jogo_terminado = True
        self.resultado = "1/2-1/2"
        self.motivo_fim = motivo
    
    def pode_rocar(self, cor: str, lado: str) -> bool:
        """
        Verifica se o roque é permitido pelo estado.
        
        Args:
            cor: cor do jogador
            lado: 'rei' ou 'rainha'
        
        Returns:
            True se o roque é permitido
        """
        if cor == BRANCO:
            if lado == 'rei':
                return self.roque_branco_rei
            else:
                return self.roque_branco_rainha
        else:
            if lado == 'rei':
                return self.roque_preto_rei
            else:
                return self.roque_preto_rainha
    
    def obter_fen_parcial(self) -> str:
        """Retorna parte do FEN relacionada ao estado (sem posição)."""
        partes = []
        
        # Turno
        partes.append('w' if self.turno == BRANCO else 'b')
        
        # Direitos de roque
        roque = ''
        if self.roque_branco_rei:
            roque += 'K'
        if self.roque_branco_rainha:
            roque += 'Q'
        if self.roque_preto_rei:
            roque += 'k'
        if self.roque_preto_rainha:
            roque += 'q'
        partes.append(roque if roque else '-')
        
        # En passant
        if self.en_passant_coluna >= 0:
            coluna = chr(ord('a') + self.en_passant_coluna)
            linha = '3' if self.turno == PRETO else '6'
            partes.append(coluna + linha)
        else:
            partes.append('-')
        
        # Contadores
        partes.append(str(self.contador_50_movimentos))
        partes.append(str(self.numero_movimento))
        
        return ' '.join(partes)
    
    def copia(self) -> 'EstadoJogo':
        """Cria uma cópia do estado."""
        return EstadoJogo(
            turno=self.turno,
            roque_branco_rei=self.roque_branco_rei,
            roque_branco_rainha=self.roque_branco_rainha,
            roque_preto_rei=self.roque_preto_rei,
            roque_preto_rainha=self.roque_preto_rainha,
            en_passant_coluna=self.en_passant_coluna,
            contador_50_movimentos=self.contador_50_movimentos,
            numero_movimento=self.numero_movimento,
            historico_movimentos=self.historico_movimentos.copy(),
            historico_posicoes=self.historico_posicoes.copy(),
            jogo_terminado=self.jogo_terminado,
            resultado=self.resultado,
            motivo_fim=self.motivo_fim,
            ultimo_movimento=self.ultimo_movimento
        )
    
    def carregar_fen_estado(self, fen: str):
        """
        Carrega estado a partir de FEN.
        
        Args:
            fen: string FEN completa
        """
        partes = fen.split(' ')
        if len(partes) < 4:
            return
        
        # Turno
        self.turno = BRANCO if partes[1] == 'w' else PRETO
        
        # Roque
        roque = partes[2]
        self.roque_branco_rei = 'K' in roque
        self.roque_branco_rainha = 'Q' in roque
        self.roque_preto_rei = 'k' in roque
        self.roque_preto_rainha = 'q' in roque
        
        # En passant
        if partes[3] != '-':
            self.en_passant_coluna = ord(partes[3][0]) - ord('a')
        else:
            self.en_passant_coluna = -1
        
        # Contadores
        if len(partes) >= 5:
            self.contador_50_movimentos = int(partes[4])
        if len(partes) >= 6:
            self.numero_movimento = int(partes[5])
    
    def notacao_ultimo_movimento(self) -> str:
        """Retorna a notação do último movimento."""
        if self.ultimo_movimento is None:
            return ""
        from notacao import movimento_para_notacao
        return movimento_para_notacao(self.ultimo_movimento)
