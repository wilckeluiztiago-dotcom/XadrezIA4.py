#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Jogo de Xadrez com IA Avançada
Autor: Luiz Tiago Wilcke

Ponto de entrada principal do jogo.
"""

import sys
import os

# Adiciona diretório ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from constantes import BRANCO, PRETO, NIVEIS_DIFICULDADE
from motor import MotorXadrez
from interface import InterfaceUsuario
from cores import mensagem_info, mensagem_sucesso, limpar_tela


def iniciar_modo_grafico():
    """Inicia a interface gráfica com Pygame."""
    try:
        from interface_grafica import InterfaceGrafica
        jogo = InterfaceGrafica()
        jogo.executar()
    except ImportError as e:
        print(mensagem_erro(f"Erro ao carregar Pygame: {e}"))
        print(mensagem_info("Instale com: pip install pygame"))


def main():
    """Função principal do jogo."""
    interface = InterfaceUsuario()
    motor = MotorXadrez()
    
    while True:
        opcao = interface.menu_principal()
        
        if opcao == '1':
            # Jogar contra IA
            cor = interface.escolher_cor()
            nivel = interface.menu_dificuldade()
            
            motor.nova_partida(
                modo='ia',
                cor_jogador=cor,
                nivel_ia=nivel
            )
            motor.loop_jogo()
            
            input("\n    Pressione ENTER para continuar...")
        
        elif opcao == '2':
            # 2 jogadores
            motor.nova_partida(
                modo='2jogadores',
                cor_jogador=BRANCO,
                nivel_ia=1
            )
            motor.loop_jogo()
            
            input("\n    Pressione ENTER para continuar...")
        
        elif opcao == '3':
            # IA vs IA
            nivel = interface.menu_dificuldade()
            
            motor.nova_partida(
                modo='ia_vs_ia',
                cor_jogador=BRANCO,
                nivel_ia=nivel
            )
            
            print(mensagem_info("Pressione Ctrl+C para interromper..."))
            try:
                motor.loop_jogo()
            except KeyboardInterrupt:
                print(mensagem_info("\nPartida interrompida."))
            
            input("\n    Pressione ENTER para continuar...")
        
        elif opcao == '4':
            # Configurações
            interface.exibir_configuracoes()
        
        elif opcao == '5':
            # Instruções
            interface.exibir_instrucoes()
        
        elif opcao == '6' or opcao.lower() in ['sair', 'quit', 'exit', 'q']:
            limpar_tela()
            print()
            print(mensagem_sucesso("Obrigado por jogar!"))
            print()
            print("    ♔ ♕ ♖ ♗ ♘ ♙  Até a próxima!  ♟ ♞ ♝ ♜ ♛ ♚")
            print()
            break
        
        elif opcao == '7':
            # Modo gráfico
            iniciar_modo_grafico()


def demonstrar_tabuleiro():
    """Demonstração rápida do tabuleiro."""
    from tabuleiro import Tabuleiro
    from renderizador import Renderizador
    
    tabuleiro = Tabuleiro()
    tabuleiro.posicao_inicial()
    
    renderizador = Renderizador(tabuleiro)
    renderizador.imprimir_com_info(BRANCO, 1)


def testar_ia():
    """Testa a IA com alguns movimentos."""
    from tabuleiro import Tabuleiro
    from ia.motor_ia import MotorIA
    from notacao import movimento_para_notacao
    
    print(mensagem_info("Testando IA..."))
    
    tabuleiro = Tabuleiro()
    tabuleiro.posicao_inicial()
    
    motor_ia = MotorIA(nivel=3)
    
    # Testa alguns movimentos
    for i in range(5):
        print(f"\n--- Movimento {i+1} da IA ---")
        movimento, info = motor_ia.jogar(tabuleiro, BRANCO if i % 2 == 0 else PRETO)
        
        if movimento:
            print(f"  Movimento: {movimento_para_notacao(movimento)}")
            print(f"  Fonte: {info['fonte']}")
            print(f"  Tempo: {info['tempo']:.2f}s")
            
            # Aplica movimento
            tabuleiro.mover_peca(movimento.origem, movimento.destino)
        else:
            print("  Nenhum movimento encontrado")
            break
    
    print(mensagem_sucesso("\nTeste concluído!"))


if __name__ == "__main__":
    # Argumentos de linha de comando
    if len(sys.argv) > 1:
        if sys.argv[1] == '--demo':
            demonstrar_tabuleiro()
        elif sys.argv[1] == '--test-ia':
            testar_ia()
        elif sys.argv[1] == '--help':
            print("""
Jogo de Xadrez com IA Avançada
Autor: Luiz Tiago Wilcke

Uso: python main.py [opção]

Opções:
    --demo      Demonstra o tabuleiro
    --test-ia   Testa a IA
    --help      Mostra esta ajuda

Sem argumentos, inicia o jogo normalmente.
            """)
        else:
            print(f"Opção desconhecida: {sys.argv[1]}")
            print("Use --help para ver as opções disponíveis.")
    else:
        main()
