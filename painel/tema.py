# SPDX-License-Identifier: Apache-2.0
"""Tema das telas: claro, escuro ou o do sistema, que é o padrão.

A escolha fica só no navegador, num cookie: vale na tela de entrada e depois dela, para qualquer conta aberta naquele
navegador. O painel não grava nada. O tema do sistema segue o que o navegador informa (prefers-color-scheme), pelo
próprio estilo, sem script.
"""
import re
import threading

TEMAS = ('claro', 'escuro', 'auto')
PADRAO = 'auto'
COOKIE = re.compile(r'__Host-tema=(claro|escuro|auto)')
DO_PEDIDO = threading.local()


def usar(tema):
    """Define o tema do pedido em atendimento; valor desconhecido é o padrão."""
    DO_PEDIDO.tema = tema if tema in TEMAS else PADRAO


def atual():
    return getattr(DO_PEDIDO, 'tema', PADRAO)


def do_cookie(cabecalho):
    """Tema guardado pelo navegador, ou None."""
    for parte in cabecalho.split(';'):
        achado = COOKIE.fullmatch(parte.strip())
        if achado:
            return achado.group(1)
    return None


def cookie(tema):
    return f'__Host-tema={tema}; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=31536000'
