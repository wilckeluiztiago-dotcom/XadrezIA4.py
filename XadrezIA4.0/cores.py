# -*- coding: utf-8 -*-
"""
Sistema de Cores ANSI para Terminal
Autor: Luiz Tiago Wilcke
"""


class Cores:
    """Códigos ANSI para colorir o terminal."""
    
    # Reset
    RESET = '\033[0m'
    
    # Estilos
    NEGRITO = '\033[1m'
    SUBLINHADO = '\033[4m'
    INVERSO = '\033[7m'
    
    # Cores do texto
    PRETO = '\033[30m'
    VERMELHO = '\033[31m'
    VERDE = '\033[32m'
    AMARELO = '\033[33m'
    AZUL = '\033[34m'
    MAGENTA = '\033[35m'
    CIANO = '\033[36m'
    BRANCO = '\033[37m'
    
    # Cores do texto (brilhante)
    PRETO_BRILHANTE = '\033[90m'
    VERMELHO_BRILHANTE = '\033[91m'
    VERDE_BRILHANTE = '\033[92m'
    AMARELO_BRILHANTE = '\033[93m'
    AZUL_BRILHANTE = '\033[94m'
    MAGENTA_BRILHANTE = '\033[95m'
    CIANO_BRILHANTE = '\033[96m'
    BRANCO_BRILHANTE = '\033[97m'
    
    # Cores de fundo
    FUNDO_PRETO = '\033[40m'
    FUNDO_VERMELHO = '\033[41m'
    FUNDO_VERDE = '\033[42m'
    FUNDO_AMARELO = '\033[43m'
    FUNDO_AZUL = '\033[44m'
    FUNDO_MAGENTA = '\033[45m'
    FUNDO_CIANO = '\033[46m'
    FUNDO_BRANCO = '\033[47m'
    
    # Cores de fundo (brilhante)
    FUNDO_PRETO_BRILHANTE = '\033[100m'
    FUNDO_VERMELHO_BRILHANTE = '\033[101m'
    FUNDO_VERDE_BRILHANTE = '\033[102m'
    FUNDO_AMARELO_BRILHANTE = '\033[103m'
    FUNDO_AZUL_BRILHANTE = '\033[104m'
    FUNDO_MAGENTA_BRILHANTE = '\033[105m'
    FUNDO_CIANO_BRILHANTE = '\033[106m'
    FUNDO_BRANCO_BRILHANTE = '\033[107m'
    
    # Códigos RGB para cores customizadas (256 cores)
    @staticmethod
    def rgb_texto(r: int, g: int, b: int) -> str:
        """Retorna código ANSI para cor de texto RGB."""
        return f'\033[38;2;{r};{g};{b}m'
    
    @staticmethod
    def rgb_fundo(r: int, g: int, b: int) -> str:
        """Retorna código ANSI para cor de fundo RGB."""
        return f'\033[48;2;{r};{g};{b}m'


class CoresXadrez:
    """Cores específicas para o tabuleiro de xadrez."""
    
    # Casas do tabuleiro
    CASA_CLARA = Cores.rgb_fundo(240, 217, 181)  # Bege claro
    CASA_ESCURA = Cores.rgb_fundo(181, 136, 99)   # Marrom
    
    # Peças
    PECA_BRANCA = Cores.rgb_texto(255, 255, 255)  # Branco
    PECA_PRETA = Cores.rgb_texto(0, 0, 0)          # Preto
    
    # Destaques
    DESTAQUE_MOVIMENTO = Cores.rgb_fundo(186, 202, 68)   # Verde claro
    DESTAQUE_CAPTURA = Cores.rgb_fundo(235, 97, 80)      # Vermelho
    DESTAQUE_XEQUE = Cores.rgb_fundo(255, 100, 100)      # Vermelho forte
    DESTAQUE_ULTIMO = Cores.rgb_fundo(205, 210, 106)     # Amarelo
    
    # Coordenadas
    COORDENADAS = Cores.CIANO
    
    # Mensagens
    MSG_SUCESSO = Cores.VERDE
    MSG_ERRO = Cores.VERMELHO
    MSG_INFO = Cores.AZUL
    MSG_AVISO = Cores.AMARELO


def colorir(texto: str, *codigos: str) -> str:
    """
    Aplica códigos de cor a um texto.
    
    Args:
        texto: texto a ser colorido
        *codigos: códigos ANSI a aplicar
    
    Returns:
        Texto com códigos ANSI
    """
    return ''.join(codigos) + texto + Cores.RESET


def colorir_casa(texto: str, linha: int, coluna: int, 
                 destaque: bool = False, captura: bool = False,
                 xeque: bool = False, ultimo: bool = False) -> str:
    """
    Colore uma casa do tabuleiro.
    
    Args:
        texto: conteúdo da casa
        linha: linha da casa (0-7)
        coluna: coluna da casa (0-7)
        destaque: se deve destacar como movimento possível
        captura: se deve destacar como captura
        xeque: se a casa está em xeque
        ultimo: se foi o último movimento
    
    Returns:
        Texto colorido
    """
    # Define cor de fundo da casa
    if xeque:
        fundo = CoresXadrez.DESTAQUE_XEQUE
    elif captura:
        fundo = CoresXadrez.DESTAQUE_CAPTURA
    elif destaque:
        fundo = CoresXadrez.DESTAQUE_MOVIMENTO
    elif ultimo:
        fundo = CoresXadrez.DESTAQUE_ULTIMO
    elif (linha + coluna) % 2 == 0:
        fundo = CoresXadrez.CASA_CLARA
    else:
        fundo = CoresXadrez.CASA_ESCURA
    
    return fundo + texto + Cores.RESET


def colorir_peca(simbolo: str, cor_peca: str) -> str:
    """
    Colore uma peça.
    
    Args:
        simbolo: símbolo Unicode da peça
        cor_peca: 'branco' ou 'preto'
    
    Returns:
        Símbolo colorido
    """
    if cor_peca == 'branco':
        return CoresXadrez.PECA_BRANCA + Cores.NEGRITO + simbolo
    else:
        return CoresXadrez.PECA_PRETA + Cores.NEGRITO + simbolo


def mensagem_sucesso(texto: str) -> str:
    """Formata mensagem de sucesso."""
    return colorir(f"✓ {texto}", CoresXadrez.MSG_SUCESSO, Cores.NEGRITO)


def mensagem_erro(texto: str) -> str:
    """Formata mensagem de erro."""
    return colorir(f"✗ {texto}", CoresXadrez.MSG_ERRO, Cores.NEGRITO)


def mensagem_info(texto: str) -> str:
    """Formata mensagem informativa."""
    return colorir(f"ℹ {texto}", CoresXadrez.MSG_INFO)


def mensagem_aviso(texto: str) -> str:
    """Formata mensagem de aviso."""
    return colorir(f"⚠ {texto}", CoresXadrez.MSG_AVISO, Cores.NEGRITO)


def limpar_tela():
    """Limpa a tela do terminal."""
    print('\033[2J\033[H', end='')
