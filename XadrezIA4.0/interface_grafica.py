# -*- coding: utf-8 -*-
"""
Interface Gráfica do Jogo de Xadrez com Pygame
Autor: Luiz Tiago Wilcke
"""

import pygame
import sys
import os
import time

# Configuração do path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from constantes import BRANCO, PRETO, REI, RAINHA, TORRE, BISPO, CAVALO, PEAO
from tabuleiro import Tabuleiro
from movimentos import GeradorMovimentos
from regras import GerenciadorRegras
from validador import ValidadorMovimentos
from estado_jogo import EstadoJogo
from notacao import movimento_para_notacao, formatar_avaliacao
from ia.motor_ia import MotorIA


# Configurações de tela
LARGURA_TELA = 800
ALTURA_TELA = 700
TAMANHO_CASA = 75
MARGEM_TABULEIRO = 50
ALTURA_INFO = 100

# Cores
CORES = {
    'fundo': (30, 30, 35),
    'casa_clara': (238, 216, 192),
    'casa_escura': (171, 122, 101),
    'casa_selecionada': (186, 202, 68),
    'casa_movimento': (214, 214, 189),
    'casa_captura': (214, 140, 140),
    'casa_xeque': (235, 97, 80),
    'casa_ultimo_mov': (205, 210, 106),
    'texto': (240, 240, 240),
    'texto_info': (180, 180, 180),
    'botao': (70, 70, 80),
    'botao_hover': (90, 90, 100),
    'branco': (255, 255, 255),
    'preto': (0, 0, 0),
}

# Símbolos Unicode das peças
SIMBOLOS_PECAS = {
    (REI, BRANCO): '♔', (RAINHA, BRANCO): '♕', (TORRE, BRANCO): '♖',
    (BISPO, BRANCO): '♗', (CAVALO, BRANCO): '♘', (PEAO, BRANCO): '♙',
    (REI, PRETO): '♚', (RAINHA, PRETO): '♛', (TORRE, PRETO): '♜',
    (BISPO, PRETO): '♝', (CAVALO, PRETO): '♞', (PEAO, PRETO): '♟',
}


class InterfaceGrafica:
    """Interface gráfica do jogo de xadrez usando Pygame."""
    
    def __init__(self):
        """Inicializa a interface gráfica."""
        pygame.init()
        pygame.display.set_caption("♔ Xadrez com IA 4.0 - Luiz Tiago Wilcke ♚")
        
        self.tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
        self.clock = pygame.time.Clock()
        
        # Fontes - tenta várias opções para suporte Unicode
        self.fonte_pecas = self._carregar_fonte_pecas()
        self.fonte_coordenadas = pygame.font.SysFont('DejaVu Sans', 16)
        self.fonte_info = pygame.font.SysFont('DejaVu Sans', 18)
        self.fonte_titulo = pygame.font.SysFont('DejaVu Sans', 24, bold=True)
        self.fonte_botao = pygame.font.SysFont('DejaVu Sans', 16)
        
        # Estado do jogo
        self.tabuleiro = Tabuleiro()
        self.tabuleiro.posicao_inicial()
        self.estado = EstadoJogo()
        self.regras = GerenciadorRegras(self.tabuleiro)
        self.validador = ValidadorMovimentos(self.tabuleiro, self.regras)
        
        # IA
        self.motor_ia = MotorIA(nivel=3)
        self.motor_ia.nova_partida()
        self.cor_jogador = BRANCO
        self.cor_ia = PRETO
        
        # Interface
        self.casa_selecionada = None
        self.movimentos_validos = []
        self.ultimo_movimento = None
        self.em_xeque = None
        self.mensagem = ""
        self.avaliacao = 0
        
        # Botões
        self.botoes = self._criar_botoes()
        
        self.rodando = True
        self.pensando_ia = False
    
    def _carregar_fonte_pecas(self):
        """Carrega fonte que suporta símbolos Unicode de xadrez."""
        # Tenta carregar fonte diretamente do arquivo
        caminhos_fonte = [
            '/usr/share/fonts/truetype/noto/NotoSansSymbols2-Regular.ttf',
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/truetype/freefont/FreeSans.ttf',
        ]
        
        for caminho in caminhos_fonte:
            if os.path.exists(caminho):
                try:
                    fonte = pygame.font.Font(caminho, 55)
                    # Testa se renderiza
                    teste = fonte.render('♔', True, (0, 0, 0))
                    if teste.get_width() > 10:
                        print(f"Fonte carregada: {caminho}")
                        return fonte
                except Exception as e:
                    print(f"Erro ao carregar {caminho}: {e}")
        
        # Lista de fontes do sistema como fallback
        fontes_candidatas = [
            'Noto Sans Symbols2',
            'DejaVu Sans',
            'FreeSans',
        ]
        
        for nome_fonte in fontes_candidatas:
            try:
                fonte = pygame.font.SysFont(nome_fonte, 55)
                return fonte
            except:
                pass
        
        # Fallback final
        return pygame.font.SysFont(None, 55)
    
    def _criar_botoes(self):
        """Cria os botões da interface."""
        botoes = []
        x_inicio = LARGURA_TELA - 180
        y = MARGEM_TABULEIRO + TAMANHO_CASA * 8 + 10
        
        largura = 80
        altura = 30
        
        botoes.append({
            'rect': pygame.Rect(x_inicio, y, largura, altura),
            'texto': 'Novo Jogo',
            'acao': 'novo_jogo'
        })
        
        botoes.append({
            'rect': pygame.Rect(x_inicio + 90, y, largura, altura),
            'texto': 'Inverter',
            'acao': 'inverter'
        })
        
        return botoes
    
    def executar(self):
        """Loop principal do jogo."""
        while self.rodando:
            self._processar_eventos()
            self._atualizar()
            self._desenhar()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
    
    def _processar_eventos(self):
        """Processa eventos de entrada."""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False
            
            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if evento.button == 1:  # Botão esquerdo
                    self._processar_clique(evento.pos)
            
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.rodando = False
                elif evento.key == pygame.K_n:
                    self._novo_jogo()
                elif evento.key == pygame.K_f:
                    self._inverter_tabuleiro()
    
    def _processar_clique(self, pos):
        """Processa clique do mouse."""
        # Verifica clique em botões
        for botao in self.botoes:
            if botao['rect'].collidepoint(pos):
                self._executar_acao_botao(botao['acao'])
                return
        
        # Verifica clique no tabuleiro
        casa = self._pos_para_casa(pos)
        if casa is None:
            self.casa_selecionada = None
            self.movimentos_validos = []
            return
        
        # Se é turno da IA ou jogo terminado, ignora
        if self.estado.turno != self.cor_jogador or self.estado.jogo_terminado:
            return
        
        linha, coluna = casa
        
        # Se já tem casa selecionada
        if self.casa_selecionada:
            # Tenta mover
            movimento = self._encontrar_movimento(self.casa_selecionada, casa)
            if movimento:
                self._executar_movimento(movimento)
            
            self.casa_selecionada = None
            self.movimentos_validos = []
        else:
            # Seleciona peça
            peca = self.tabuleiro.obter_peca(linha, coluna)
            if peca and peca.cor == self.estado.turno:
                self.casa_selecionada = casa
                self.movimentos_validos = self._obter_movimentos_validos(casa)
    
    def _pos_para_casa(self, pos):
        """Converte posição do mouse para casa do tabuleiro."""
        x, y = pos
        
        # Verifica se está dentro do tabuleiro
        x_tab = x - MARGEM_TABULEIRO
        y_tab = y - MARGEM_TABULEIRO
        
        if x_tab < 0 or x_tab >= TAMANHO_CASA * 8:
            return None
        if y_tab < 0 or y_tab >= TAMANHO_CASA * 8:
            return None
        
        coluna = x_tab // TAMANHO_CASA
        linha = 7 - (y_tab // TAMANHO_CASA)
        
        return (linha, coluna)
    
    def _casa_para_pos(self, linha, coluna):
        """Converte casa do tabuleiro para posição na tela."""
        x = MARGEM_TABULEIRO + coluna * TAMANHO_CASA
        y = MARGEM_TABULEIRO + (7 - linha) * TAMANHO_CASA
        return (x, y)
    
    def _obter_movimentos_validos(self, casa):
        """Obtém movimentos válidos para uma casa."""
        regras = GerenciadorRegras(self.tabuleiro)
        validador = ValidadorMovimentos(self.tabuleiro, regras)
        
        todos_movimentos = validador.movimentos_legais(self.estado.turno)
        
        movimentos = []
        for mov in todos_movimentos:
            if mov.origem == casa:
                movimentos.append(mov)
        
        return movimentos
    
    def _encontrar_movimento(self, origem, destino):
        """Encontra movimento entre origem e destino."""
        for mov in self.movimentos_validos:
            if mov.destino == destino:
                return mov
        return None
    
    def _executar_movimento(self, movimento):
        """Executa um movimento."""
        # Aplica no tabuleiro
        if movimento.roque:
            self.regras.executar_roque(movimento)
        elif movimento.en_passant:
            self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
            self.tabuleiro.remover_peca(movimento.origem[0], movimento.destino[1])
        elif movimento.promocao:
            from pecas import criar_peca
            self.tabuleiro.remover_peca(movimento.origem[0], movimento.origem[1])
            if movimento.captura:
                self.tabuleiro.remover_peca(movimento.destino[0], movimento.destino[1])
            nova_peca = criar_peca(movimento.promocao, movimento.peca.cor)
            self.tabuleiro.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
        
        # Atualiza estado
        self.estado.atualizar_apos_movimento(movimento, self.tabuleiro.hash_zobrist)
        self.ultimo_movimento = (movimento.origem, movimento.destino)
        
        # Registra para IA
        from notacao import movimento_para_uci
        self.motor_ia.registrar_movimento_oponente(movimento_para_uci(movimento))
        
        # Verifica xeque
        self._verificar_xeque()
        
        # Verifica fim de jogo
        self._verificar_fim_jogo()
        
        # Atualiza avaliação
        self.avaliacao = self.motor_ia.obter_avaliacao(self.tabuleiro, BRANCO)
    
    def _atualizar(self):
        """Atualiza o estado do jogo."""
        # Se é turno da IA
        if (self.estado.turno == self.cor_ia and 
            not self.estado.jogo_terminado and 
            not self.pensando_ia):
            
            self.pensando_ia = True
            self.mensagem = "IA pensando..."
            
            # Desenha antes de pensar
            self._desenhar()
            pygame.display.flip()
            
            # IA joga
            movimento, info = self.motor_ia.jogar(self.tabuleiro, self.cor_ia)
            
            if movimento:
                self._executar_movimento_ia(movimento)
                self.mensagem = f"IA jogou: {movimento_para_notacao(movimento)}"
            
            self.pensando_ia = False
    
    def _executar_movimento_ia(self, movimento):
        """Executa movimento da IA."""
        # Aplica no tabuleiro
        if movimento.roque:
            self.regras.executar_roque(movimento)
        elif movimento.en_passant:
            self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
            self.tabuleiro.remover_peca(movimento.origem[0], movimento.destino[1])
        elif movimento.promocao:
            from pecas import criar_peca
            self.tabuleiro.remover_peca(movimento.origem[0], movimento.origem[1])
            if movimento.captura:
                self.tabuleiro.remover_peca(movimento.destino[0], movimento.destino[1])
            nova_peca = criar_peca(movimento.promocao, movimento.peca.cor)
            self.tabuleiro.colocar_peca(nova_peca, movimento.destino[0], movimento.destino[1])
        else:
            self.tabuleiro.mover_peca(movimento.origem, movimento.destino)
        
        # Atualiza estado
        self.estado.atualizar_apos_movimento(movimento, self.tabuleiro.hash_zobrist)
        self.ultimo_movimento = (movimento.origem, movimento.destino)
        
        # Verifica xeque e fim
        self._verificar_xeque()
        self._verificar_fim_jogo()
        
        # Atualiza avaliação
        self.avaliacao = self.motor_ia.obter_avaliacao(self.tabuleiro, BRANCO)
    
    def _verificar_xeque(self):
        """Verifica se há xeque."""
        gerador = GeradorMovimentos(self.tabuleiro)
        if gerador.rei_em_xeque(self.estado.turno):
            self.em_xeque = self.tabuleiro.encontrar_rei(self.estado.turno)
        else:
            self.em_xeque = None
    
    def _verificar_fim_jogo(self):
        """Verifica condições de fim de jogo."""
        regras = GerenciadorRegras(self.tabuleiro)
        
        if regras.verificar_xeque_mate(self.estado.turno):
            vencedor = "Brancas" if self.estado.turno == PRETO else "Pretas"
            self.mensagem = f"XEQUE-MATE! {vencedor} vencem!"
            self.estado.jogo_terminado = True
        
        elif regras.verificar_afogamento(self.estado.turno):
            self.mensagem = "EMPATE - Afogamento!"
            self.estado.jogo_terminado = True
        
        elif regras.verificar_material_insuficiente():
            self.mensagem = "EMPATE - Material insuficiente!"
            self.estado.jogo_terminado = True
    
    def _desenhar(self):
        """Desenha toda a interface."""
        self.tela.fill(CORES['fundo'])
        
        self._desenhar_tabuleiro()
        self._desenhar_pecas()
        self._desenhar_coordenadas()
        self._desenhar_info()
        self._desenhar_botoes()
    
    def _desenhar_tabuleiro(self):
        """Desenha o tabuleiro."""
        for linha in range(8):
            for coluna in range(8):
                x, y = self._casa_para_pos(linha, coluna)
                
                # Determina cor da casa
                if (linha + coluna) % 2 == 0:
                    cor = CORES['casa_escura']
                else:
                    cor = CORES['casa_clara']
                
                # Destaques
                casa = (linha, coluna)
                
                if self.ultimo_movimento and casa in self.ultimo_movimento:
                    cor = CORES['casa_ultimo_mov']
                
                if casa == self.casa_selecionada:
                    cor = CORES['casa_selecionada']
                
                if self.em_xeque and casa == self.em_xeque:
                    cor = CORES['casa_xeque']
                
                # Desenha casa
                pygame.draw.rect(self.tela, cor, 
                                (x, y, TAMANHO_CASA, TAMANHO_CASA))
                
                # Destaca movimentos válidos
                for mov in self.movimentos_validos:
                    if mov.destino == casa:
                        if mov.captura:
                            cor_dest = CORES['casa_captura']
                        else:
                            cor_dest = CORES['casa_movimento']
                        
                        # Desenha círculo
                        centro = (x + TAMANHO_CASA // 2, y + TAMANHO_CASA // 2)
                        if mov.captura:
                            pygame.draw.circle(self.tela, cor_dest, centro, 
                                             TAMANHO_CASA // 2, 5)
                        else:
                            pygame.draw.circle(self.tela, cor_dest, centro, 12)
        
        # Borda do tabuleiro
        pygame.draw.rect(self.tela, CORES['texto'],
                        (MARGEM_TABULEIRO - 2, MARGEM_TABULEIRO - 2,
                         TAMANHO_CASA * 8 + 4, TAMANHO_CASA * 8 + 4), 2)
    
    def _desenhar_pecas(self):
        """Desenha as peças."""
        for linha in range(8):
            for coluna in range(8):
                peca = self.tabuleiro.obter_peca(linha, coluna)
                if peca:
                    simbolo = SIMBOLOS_PECAS.get((peca.tipo, peca.cor), '?')
                    
                    # Renderiza texto
                    if peca.cor == BRANCO:
                        cor = CORES['branco']
                    else:
                        cor = CORES['preto']
                    
                    texto = self.fonte_pecas.render(simbolo, True, cor)
                    
                    # Posição centralizada
                    x, y = self._casa_para_pos(linha, coluna)
                    x += (TAMANHO_CASA - texto.get_width()) // 2
                    y += (TAMANHO_CASA - texto.get_height()) // 2
                    
                    self.tela.blit(texto, (x, y))
    
    def _desenhar_coordenadas(self):
        """Desenha coordenadas do tabuleiro."""
        # Letras (a-h)
        for i in range(8):
            letra = chr(ord('a') + i)
            texto = self.fonte_coordenadas.render(letra, True, CORES['texto_info'])
            
            x = MARGEM_TABULEIRO + i * TAMANHO_CASA + (TAMANHO_CASA - texto.get_width()) // 2
            y = MARGEM_TABULEIRO + TAMANHO_CASA * 8 + 5
            self.tela.blit(texto, (x, y))
        
        # Números (1-8)
        for i in range(8):
            numero = str(i + 1)
            texto = self.fonte_coordenadas.render(numero, True, CORES['texto_info'])
            
            x = MARGEM_TABULEIRO - 20
            y = MARGEM_TABULEIRO + (7 - i) * TAMANHO_CASA + (TAMANHO_CASA - texto.get_height()) // 2
            self.tela.blit(texto, (x, y))
    
    def _desenhar_info(self):
        """Desenha painel de informações."""
        x_info = MARGEM_TABULEIRO + TAMANHO_CASA * 8 + 20
        y = MARGEM_TABULEIRO
        
        # Título
        titulo = self.fonte_titulo.render("♔ Xadrez IA", True, CORES['texto'])
        self.tela.blit(titulo, (x_info, y))
        y += 40
        
        # Turno
        turno_nome = "Brancas" if self.estado.turno == BRANCO else "Pretas"
        simbolo = "♔" if self.estado.turno == BRANCO else "♚"
        texto = self.fonte_info.render(f"Turno: {simbolo} {turno_nome}", True, CORES['texto'])
        self.tela.blit(texto, (x_info, y))
        y += 25
        
        # Movimento
        texto = self.fonte_info.render(f"Movimento: {self.estado.numero_movimento}", True, CORES['texto_info'])
        self.tela.blit(texto, (x_info, y))
        y += 25
        
        # Avaliação
        aval_str = formatar_avaliacao(self.avaliacao)
        texto = self.fonte_info.render(f"Avaliação: {aval_str}", True, CORES['texto_info'])
        self.tela.blit(texto, (x_info, y))
        y += 40
        
        # Mensagem
        if self.mensagem:
            texto = self.fonte_info.render(self.mensagem, True, CORES['texto'])
            self.tela.blit(texto, (x_info, y))
        
        # Instruções
        y = MARGEM_TABULEIRO + TAMANHO_CASA * 8 - 100
        instrucoes = [
            "Clique para mover",
            "ESC: Sair",
            "N: Novo jogo",
        ]
        for instr in instrucoes:
            texto = self.fonte_coordenadas.render(instr, True, CORES['texto_info'])
            self.tela.blit(texto, (x_info, y))
            y += 20
    
    def _desenhar_botoes(self):
        """Desenha os botões."""
        mouse_pos = pygame.mouse.get_pos()
        
        for botao in self.botoes:
            cor = CORES['botao']
            if botao['rect'].collidepoint(mouse_pos):
                cor = CORES['botao_hover']
            
            pygame.draw.rect(self.tela, cor, botao['rect'], border_radius=5)
            pygame.draw.rect(self.tela, CORES['texto'], botao['rect'], 1, border_radius=5)
            
            texto = self.fonte_botao.render(botao['texto'], True, CORES['texto'])
            x = botao['rect'].x + (botao['rect'].width - texto.get_width()) // 2
            y = botao['rect'].y + (botao['rect'].height - texto.get_height()) // 2
            self.tela.blit(texto, (x, y))
    
    def _executar_acao_botao(self, acao):
        """Executa ação de um botão."""
        if acao == 'novo_jogo':
            self._novo_jogo()
        elif acao == 'inverter':
            self._inverter_tabuleiro()
    
    def _novo_jogo(self):
        """Inicia novo jogo."""
        self.tabuleiro = Tabuleiro()
        self.tabuleiro.posicao_inicial()
        self.estado = EstadoJogo()
        self.regras = GerenciadorRegras(self.tabuleiro)
        self.validador = ValidadorMovimentos(self.tabuleiro, self.regras)
        
        self.motor_ia.nova_partida()
        
        self.casa_selecionada = None
        self.movimentos_validos = []
        self.ultimo_movimento = None
        self.em_xeque = None
        self.mensagem = "Novo jogo iniciado!"
        self.avaliacao = 0
    
    def _inverter_tabuleiro(self):
        """Inverte as cores do jogador e IA."""
        self.cor_jogador, self.cor_ia = self.cor_ia, self.cor_jogador
        self.mensagem = f"Você joga com {'Pretas' if self.cor_jogador == PRETO else 'Brancas'}"


def main():
    """Função principal."""
    jogo = InterfaceGrafica()
    jogo.executar()


if __name__ == "__main__":
    main()
