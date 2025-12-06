# -*- coding: utf-8 -*-
"""
Motor Principal do Jogo de Xadrez
Autor: Luiz Tiago Wilcke
"""

from typing import Optional, Tuple
import time
import sys
import os

# Configuração do path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from constantes import BRANCO, PRETO, NIVEIS_DIFICULDADE
from tabuleiro import Tabuleiro
from pecas import Peca
from movimentos import Movimento, GeradorMovimentos
from regras import GerenciadorRegras
from validador import ValidadorMovimentos
from estado_jogo import EstadoJogo
from renderizador import Renderizador
from interface import InterfaceUsuario
from historico import HistoricoPartida
from notacao import movimento_para_notacao, movimento_para_uci, formatar_avaliacao
from cores import mensagem_sucesso, mensagem_erro, mensagem_info, limpar_tela

from ia.motor_ia import MotorIA


class MotorXadrez:
    """
    Motor principal que gerencia toda a lógica do jogo.
    """
    
    def __init__(self):
        """Inicializa o motor."""
        self.tabuleiro = Tabuleiro()
        self.estado = EstadoJogo()
        self.regras = GerenciadorRegras(self.tabuleiro)
        self.validador = ValidadorMovimentos(self.tabuleiro, self.regras)
        self.renderizador = Renderizador(self.tabuleiro)
        self.interface = InterfaceUsuario()
        self.historico = HistoricoPartida()
        
        self.motor_ia: Optional[MotorIA] = None
        self.cor_jogador = BRANCO
        self.cor_ia = PRETO
        self.modo_jogo = 'ia'  # 'ia', '2jogadores', 'ia_vs_ia'
        
        self.jogando = False
    
    def nova_partida(self, modo: str = 'ia', cor_jogador: str = BRANCO, 
                     nivel_ia: int = 3):
        """
        Inicia uma nova partida.
        
        Args:
            modo: 'ia', '2jogadores', 'ia_vs_ia'
            cor_jogador: cor do jogador humano
            nivel_ia: nível da IA (1-6)
        """
        # Reinicializa componentes
        self.tabuleiro = Tabuleiro()
        self.tabuleiro.posicao_inicial()
        
        self.estado = EstadoJogo()
        self.regras = GerenciadorRegras(self.tabuleiro)
        self.validador = ValidadorMovimentos(self.tabuleiro, self.regras)
        self.renderizador = Renderizador(self.tabuleiro)
        self.historico = HistoricoPartida()
        
        self.modo_jogo = modo
        self.cor_jogador = cor_jogador
        self.cor_ia = PRETO if cor_jogador == BRANCO else BRANCO
        
        # Configura IA
        if modo in ['ia', 'ia_vs_ia']:
            self.motor_ia = MotorIA(nivel_ia)
            self.motor_ia.nova_partida()
            self.historico.jogador_preto = f"IA (Nível {nivel_ia})"
        else:
            self.motor_ia = None
            self.historico.jogador_preto = "Jogador 2"
        
        self.historico.jogador_branco = "Jogador 1" if cor_jogador == BRANCO else "IA"
        self.jogando = True
    
    def executar_movimento(self, movimento: Movimento) -> bool:
        """
        Executa um movimento no tabuleiro.
        
        Args:
            movimento: movimento a executar
        
        Returns:
            True se executado com sucesso
        """
        if not self.validador.movimento_legal(movimento):
            return False
        
        # Executa movimento especial ou normal
        if movimento.roque:
            self.regras.executar_roque(movimento)
        elif movimento.en_passant:
            self.regras.executar_en_passant(movimento)
        elif movimento.promocao:
            self.regras.executar_promocao(movimento)
        else:
            self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
        
        # Atualiza estado
        self.estado.atualizar_apos_movimento(
            movimento, 
            self.tabuleiro.hash_zobrist
        )
        
        # Registra no histórico
        notacao = movimento_para_notacao(movimento)
        gerador = GeradorMovimentos(self.tabuleiro)
        em_xeque = gerador.rei_em_xeque(self.estado.turno)
        
        if em_xeque:
            notacao += '+'
        
        self.historico.adicionar_jogada(
            self.estado.numero_movimento,
            BRANCO if self.estado.turno == PRETO else PRETO,  # Quem jogou
            notacao,
            self.tabuleiro.hash_zobrist
        )
        
        # Atualiza renderizador
        self.renderizador.marcar_ultimo_movimento(movimento.origem, movimento.destino)
        
        if em_xeque:
            pos_rei = self.tabuleiro.encontrar_rei(self.estado.turno)
            if pos_rei:
                self.renderizador.marcar_xeque(pos_rei)
        else:
            self.renderizador.casa_xeque = None
        
        return True
    
    def verificar_fim_jogo(self) -> Optional[str]:
        """
        Verifica condições de fim de jogo.
        
        Returns:
            Motivo do fim ou None se continua
        """
        turno = self.estado.turno
        
        # Xeque-mate
        if self.regras.verificar_xeque_mate(turno):
            vencedor = BRANCO if turno == PRETO else PRETO
            self.estado.registrar_vitoria(vencedor, "Xeque-mate")
            return "xeque-mate"
        
        # Afogamento
        if self.regras.verificar_afogamento(turno):
            self.estado.registrar_empate("Afogamento")
            return "afogamento"
        
        # Material insuficiente
        if self.regras.verificar_material_insuficiente():
            self.estado.registrar_empate("Material insuficiente")
            return "material-insuficiente"
        
        # Repetição
        if self.regras.verificar_repeticao(self.estado.historico_posicoes):
            self.estado.registrar_empate("Repetição de posição")
            return "repeticao"
        
        # Regra dos 50 movimentos
        if self.regras.verificar_regra_50_movimentos(self.estado.contador_50_movimentos):
            self.estado.registrar_empate("Regra dos 50 movimentos")
            return "50-movimentos"
        
        return None
    
    def obter_movimento_ia(self) -> Tuple[Optional[Movimento], dict]:
        """
        Obtém movimento da IA.
        
        Returns:
            (movimento, info)
        """
        if self.motor_ia is None:
            return None, {}
        
        return self.motor_ia.jogar(self.tabuleiro, self.estado.turno)
    
    def loop_jogo(self):
        """Loop principal do jogo."""
        while self.jogando and not self.estado.jogo_terminado:
            # Renderiza
            self._renderizar()
            
            # Verifica de quem é o turno
            turno = self.estado.turno
            
            if self.modo_jogo == '2jogadores':
                # Ambos são humanos
                self._turno_humano()
            elif self.modo_jogo == 'ia_vs_ia':
                # Ambos são IA
                self._turno_ia()
                import time
                time.sleep(0.5)  # Pausa para visualização
            else:
                # Humano vs IA
                if turno == self.cor_jogador:
                    self._turno_humano()
                else:
                    self._turno_ia()
            
            # Verifica fim
            motivo = self.verificar_fim_jogo()
            if motivo:
                self._renderizar()
                self.interface.exibir_resultado(
                    self.estado.resultado,
                    self.estado.motivo_fim
                )
                self.historico.finalizar(self.estado.resultado)
                self.jogando = False
    
    def _turno_humano(self):
        """Processa turno do jogador humano."""
        while True:
            entrada = self.interface.obter_movimento(self.estado.turno)
            
            # Comandos especiais
            if entrada.lower() in ['sair', 'quit', 'exit']:
                self.jogando = False
                return
            
            if entrada.lower() == 'desistir':
                vencedor = PRETO if self.estado.turno == BRANCO else BRANCO
                self.estado.registrar_vitoria(vencedor, "Desistência")
                self.jogando = False
                return
            
            if entrada.lower() == 'inverter':
                self.renderizador.inverter()
                self._renderizar()
                continue
            
            if entrada.lower() in ['ajuda', 'help']:
                self.interface.exibir_instrucoes()
                self._renderizar()
                continue
            
            if entrada.lower() == 'historico':
                print(self.historico.lista_movimentos())
                self.interface.pausar()
                self._renderizar()
                continue
            
            if entrada.lower() == 'avaliar':
                if self.motor_ia:
                    aval = self.motor_ia.obter_avaliacao(self.tabuleiro, self.estado.turno)
                    print(mensagem_info(f"Avaliação: {formatar_avaliacao(aval)}"))
                    self.interface.pausar()
                self._renderizar()
                continue
            
            if entrada.lower() == 'salvar':
                self.historico.salvar('partida.pgn')
                print(mensagem_sucesso("Partida salva em 'partida.pgn'"))
                self.interface.pausar()
                self._renderizar()
                continue
            
            # Valida movimento
            movimento = self.validador.validar_entrada_movimento(
                entrada, self.estado.turno
            )
            
            if movimento is None:
                print(mensagem_erro("Movimento inválido!"))
                continue
            
            # Executa
            if self.executar_movimento(movimento):
                # Registra para a IA
                if self.motor_ia:
                    self.motor_ia.registrar_movimento_oponente(
                        movimento_para_uci(movimento)
                    )
                break
            else:
                print(mensagem_erro("Movimento ilegal!"))
    
    def _turno_ia(self):
        """Processa turno da IA."""
        self.interface.exibir_pensando()
        
        inicio = time.time()
        movimento, info = self.obter_movimento_ia()
        tempo = time.time() - inicio
        
        if movimento:
            self.executar_movimento(movimento)
            
            avaliacao = formatar_avaliacao(info.get('avaliacao', 0))
            self.interface.exibir_movimento_ia(
                movimento_para_notacao(movimento),
                tempo,
                avaliacao
            )
        else:
            print(mensagem_erro("IA não encontrou movimento"))
    
    def _renderizar(self):
        """Renderiza o estado atual."""
        ultimo_mov = self.estado.notacao_ultimo_movimento()
        
        avaliacao = None
        if self.motor_ia:
            aval = self.motor_ia.obter_avaliacao(self.tabuleiro, BRANCO)
            avaliacao = formatar_avaliacao(aval)
        
        self.renderizador.imprimir_com_info(
            self.estado.turno,
            self.estado.numero_movimento,
            ultimo_mov,
            avaliacao
        )
        
        # Mostra xeque se aplicável
        gerador = GeradorMovimentos(self.tabuleiro)
        if gerador.rei_em_xeque(self.estado.turno):
            self.interface.exibir_xeque()


def main():
    """Ponto de entrada para o motor."""
    motor = MotorXadrez()
    
    # Configuração de exemplo
    motor.nova_partida(
        modo='ia',
        cor_jogador=BRANCO,
        nivel_ia=3
    )
    
    motor.loop_jogo()


if __name__ == "__main__":
    main()
