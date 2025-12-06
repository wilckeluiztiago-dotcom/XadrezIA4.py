# -*- coding: utf-8 -*-
"""
Interface com o Usuário
Autor: Luiz Tiago Wilcke
"""

from typing import Optional, Tuple
from constantes import BRANCO, PRETO, NIVEIS_DIFICULDADE
from cores import (
    Cores, limpar_tela, mensagem_info, mensagem_sucesso, 
    mensagem_erro, mensagem_aviso
)


class InterfaceUsuario:
    """Gerencia a interação com o usuário."""
    
    def __init__(self):
        """Inicializa a interface."""
        self.nivel_ia = 3  # Médio por padrão
    
    def exibir_titulo(self):
        """Exibe o título do jogo."""
        limpar_tela()
        print()
        print(Cores.AMARELO + Cores.NEGRITO + """
    ╔═══════════════════════════════════════════╗
    ║                                           ║
    ║     ♔ ♕ ♖   XADREZ COM IA 4.0   ♜ ♛ ♚    ║
    ║                                           ║
    ║         Autor: Luiz Tiago Wilcke          ║
    ║                                           ║
    ╚═══════════════════════════════════════════╝
        """ + Cores.RESET)
    
    def menu_principal(self) -> str:
        """
        Exibe o menu principal.
        
        Returns:
            Opção escolhida
        """
        self.exibir_titulo()
        
        print(Cores.CIANO + "    MENU PRINCIPAL" + Cores.RESET)
        print()
        print("    1. 🎮 Jogar contra IA")
        print("    2. 👥 Jogar 2 jogadores")
        print("    3. 🤖 IA vs IA")
        print("    4. ⚙️  Configurações")
        print("    5. 📖 Instruções")
        print("    6. 🚪 Sair")
        print("    7. 🖥️  Modo Gráfico (Pygame)")
        print()
        
        return input(Cores.VERDE + "    Escolha uma opção: " + Cores.RESET).strip()
    
    def menu_dificuldade(self) -> int:
        """
        Exibe menu de seleção de dificuldade.
        
        Returns:
            Nível de dificuldade (1-6)
        """
        print()
        print(Cores.CIANO + "    NÍVEL DE DIFICULDADE" + Cores.RESET)
        print()
        
        for nivel, info in NIVEIS_DIFICULDADE.items():
            estrelas = "⭐" * nivel
            print(f"    {nivel}. {info['nome']:<15} {estrelas}")
        
        print()
        
        while True:
            try:
                escolha = int(input(Cores.VERDE + "    Escolha (1-6): " + Cores.RESET))
                if 1 <= escolha <= 6:
                    self.nivel_ia = escolha
                    return escolha
            except ValueError:
                pass
            print(mensagem_erro("Opção inválida!"))
    
    def escolher_cor(self) -> str:
        """
        Pergunta qual cor o jogador quer.
        
        Returns:
            BRANCO ou PRETO
        """
        print()
        print("    Escolha sua cor:")
        print("    1. ♔ Brancas (joga primeiro)")
        print("    2. ♚ Pretas")
        print()
        
        while True:
            escolha = input(Cores.VERDE + "    Escolha (1 ou 2): " + Cores.RESET).strip()
            if escolha == '1':
                return BRANCO
            elif escolha == '2':
                return PRETO
            print(mensagem_erro("Escolha 1 ou 2!"))
    
    def obter_movimento(self, turno: str) -> str:
        """
        Obtém movimento do usuário.
        
        Args:
            turno: cor do jogador
        
        Returns:
            String com o movimento
        """
        cor_nome = "Brancas" if turno == BRANCO else "Pretas"
        simbolo = "♔" if turno == BRANCO else "♚"
        
        prompt = f"{Cores.VERDE}{simbolo} {cor_nome}: {Cores.RESET}"
        return input(prompt).strip()
    
    def exibir_instrucoes(self):
        """Exibe instruções do jogo."""
        limpar_tela()
        print()
        print(Cores.AMARELO + Cores.NEGRITO + "    ═══ INSTRUÇÕES ═══" + Cores.RESET)
        print()
        print("    " + Cores.CIANO + "Como Jogar:" + Cores.RESET)
        print("    ─────────────────────────────────────")
        print("    Digite movimentos no formato: e2 e4")
        print("    (origem seguido de destino)")
        print()
        print("    " + Cores.CIANO + "Movimentos Especiais:" + Cores.RESET)
        print("    ─────────────────────────────────────")
        print("    O-O   → Roque pequeno")
        print("    O-O-O → Roque grande")
        print("    e7e8q → Promoção a Rainha")
        print()
        print("    " + Cores.CIANO + "Comandos:" + Cores.RESET)
        print("    ─────────────────────────────────────")
        print("    ajuda    → Mostra esta ajuda")
        print("    desistir → Encerra a partida")
        print("    inverter → Inverte o tabuleiro")
        print("    historico → Mostra movimentos")
        print("    avaliar  → Mostra avaliação da IA")
        print("    salvar   → Salva partida (PGN)")
        print()
        print("    " + Cores.CIANO + "Peças (Unicode):" + Cores.RESET)
        print("    ─────────────────────────────────────")
        print("    Brancas: ♔ ♕ ♖ ♗ ♘ ♙")
        print("    Pretas:  ♚ ♛ ♜ ♝ ♞ ♟")
        print()
        
        input("    Pressione ENTER para voltar...")
    
    def exibir_configuracoes(self):
        """Menu de configurações."""
        while True:
            limpar_tela()
            print()
            print(Cores.AMARELO + "    ═══ CONFIGURAÇÕES ═══" + Cores.RESET)
            print()
            print(f"    1. Nível da IA: {NIVEIS_DIFICULDADE[self.nivel_ia]['nome']}")
            print("    2. Tempo por jogada")
            print("    3. Mostrar avaliação")
            print("    4. Voltar")
            print()
            
            escolha = input(Cores.VERDE + "    Opção: " + Cores.RESET).strip()
            
            if escolha == '1':
                self.menu_dificuldade()
            elif escolha == '4' or escolha == '':
                break
    
    def confirmar_acao(self, mensagem: str) -> bool:
        """
        Pede confirmação ao usuário.
        
        Args:
            mensagem: mensagem de confirmação
        
        Returns:
            True se confirmado
        """
        resposta = input(f"{mensagem} (s/n): ").strip().lower()
        return resposta in ['s', 'sim', 'y', 'yes']
    
    def exibir_resultado(self, resultado: str, motivo: str):
        """
        Exibe o resultado da partida.
        
        Args:
            resultado: "1-0", "0-1", ou "1/2-1/2"
            motivo: motivo do resultado
        """
        print()
        print("    " + "═" * 40)
        
        if resultado == "1-0":
            print(Cores.VERDE + Cores.NEGRITO + 
                  "    ♔ VITÓRIA DAS BRANCAS! ♔" + Cores.RESET)
        elif resultado == "0-1":
            print(Cores.VERMELHO + Cores.NEGRITO + 
                  "    ♚ VITÓRIA DAS PRETAS! ♚" + Cores.RESET)
        else:
            print(Cores.AMARELO + Cores.NEGRITO + 
                  "    ½ EMPATE ½" + Cores.RESET)
        
        print(f"    Motivo: {motivo}")
        print("    " + "═" * 40)
        print()
    
    def exibir_xeque(self):
        """Exibe mensagem de xeque."""
        print(mensagem_aviso("XEQUE!"))
    
    def exibir_pensando(self):
        """Exibe mensagem de que a IA está pensando."""
        print(Cores.CIANO + "    🤔 IA pensando..." + Cores.RESET, end="", flush=True)
    
    def exibir_movimento_ia(self, movimento: str, tempo: float, avaliacao: str = None):
        """
        Exibe o movimento da IA.
        
        Args:
            movimento: notação do movimento
            tempo: tempo gasto
            avaliacao: avaliação da posição
        """
        print(f"\r    ♚ IA jogou: {Cores.AMARELO}{movimento}{Cores.RESET} ({tempo:.1f}s)")
        if avaliacao:
            print(f"    📊 Avaliação: {avaliacao}")
    
    def exibir_erro_movimento(self, erro: str):
        """Exibe erro de movimento."""
        print(mensagem_erro(erro))
    
    def pausar(self, mensagem: str = "Pressione ENTER para continuar..."):
        """Pausa e aguarda entrada do usuário."""
        input(f"    {mensagem}")


def demonstrar_interface():
    """Demonstra a interface."""
    interface = InterfaceUsuario()
    
    while True:
        opcao = interface.menu_principal()
        
        if opcao == '1':
            interface.escolher_cor()
            interface.menu_dificuldade()
            print(mensagem_sucesso("Jogo iniciado!"))
            interface.pausar()
        elif opcao == '5':
            interface.exibir_instrucoes()
        elif opcao == '4':
            interface.exibir_configuracoes()
        elif opcao == '6':
            print(mensagem_info("Até logo!"))
            break


if __name__ == "__main__":
    demonstrar_interface()
