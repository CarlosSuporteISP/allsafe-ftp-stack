# SPDX-License-Identifier: Apache-2.0
"""Ícones do painel: desenhos de linha próprios, em grade de 24, que saem dentro do HTML.

Nenhum arquivo de imagem, fonte ou script é pedido: cada tela leva, uma vez, o desenho dos ícones que ela usa
(um <symbol> por ícone), e cada uso é só uma referência a ele. A cor é a do texto em volta (currentColor) e o
traço vem do estilo.css; a política de conteúdo do painel não muda.
"""
import re

TRACOS = {
    'painel': 'M4 4h7v9H4zM13 4h7v5h-7zM13 11h7v9h-7zM4 15h7v5H4z',
    'usuarios': 'M9 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20c0-3.3 2.9-6 6.5-6s6.5 2.7 6.5 6M16 4.3a3.5 3.5 0 0 1 0 6.4M18 14.3c2 .8 3.5 2.9 3.5 5.7',
    'usuario': 'M12 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM5 20c0-3.3 3.1-6 7-6s7 2.7 7 6',
    'pasta': 'M3 7a2 2 0 0 1 2-2h4l2 2.5h8a2 2 0 0 1 2 2V17a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
    'arquivo': 'M7 3h7l5 5v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM14 3v5h5',
    'atalho': 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
    'escudo': 'M12 3l7 3v5c0 4.5-3 8.3-7 10-4-1.7-7-5.5-7-10V6zM9 11.5l2.2 2.2 3.8-4',
    'cadeado': 'M6 11h12a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1zM8 11V8a4 4 0 0 1 8 0v3',
    'cadeado-aberto': 'M6 11h12a1 1 0 0 1 1 1v7a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-7a1 1 0 0 1 1-1zM8 11V8a4 4 0 0 1 7.6-1.7',
    'atividade': 'M3.5 12a8.5 8.5 0 1 0 2.7-6.2M3.5 4.5v4h4M12 7.5V12l3 2',
    'sair': 'M10 4H6a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h4M15 8l4 4-4 4M19 12H9',
    'servidor': 'M4 5h16v6H4zM4 13h16v6H4zM7.5 8h.01M7.5 16h.01',
    'pulso': 'M3 12h4l2.5-7 5 14 2.5-7h4',
    'medidor': 'M4 18a8 8 0 1 1 16 0M12 18l4-6',
    'processador': 'M7 7h10v10H7zM10 3v4M14 3v4M10 17v4M14 17v4M3 10h4M3 14h4M17 10h4M17 14h4',
    'memoria': 'M3 7h18v9H3zM6 16v3M10 16v3M14 16v3M18 16v3M7.5 10v3M12 10v3M16.5 10v3',
    'rede': 'M8 20V5M4 9l4-4 4 4M16 4v15M12 15l4 4 4-4',
    'disco': 'M4 6c0-1.7 3.6-3 8-3s8 1.3 8 3-3.6 3-8 3-8-1.3-8-3zM4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3',
    'envio': 'M12 15V4M8 8l4-4 4 4M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3',
    'baixar': 'M12 4v11M8 11l4 4 4-4M4 15v3a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-3',
    'certificado': 'M12 14a5 5 0 1 0 0-10 5 5 0 0 0 0 10zM9 13.5V21l3-2 3 2v-7.5',
    'equipamento': 'M3 14h18v5H3zM7 16.5h.01M11 16.5h.01M17 14V9.5M13.6 6.4a4.8 4.8 0 0 1 6.8 0',
    'mais': 'M12 5v14M5 12h14',
    'sol': 'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2.5v2M12 19.5v2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M2.5 12h2M19.5 12h2M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4',
    'lua': 'M20 14.2A8.2 8.2 0 1 1 9.8 4a6.6 6.6 0 0 0 10.2 10.2z',
    'sistema': 'M4 5h16v11H4zM9 20h6M12 16v4',
    'reticencias': 'M5 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0zM11 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0zM17 12a1 1 0 1 0 2 0 1 1 0 1 0-2 0z',
    'ok': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM8.5 12.5l2.5 2.5 4.5-5',
    'alerta': 'M12 4l9 16H3zM12 10v4M12 17h.01',
    'erro': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9 9l6 6M15 9l-6 6',
    'bloqueio': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM5.6 5.6l12.8 12.8',
    'neutro': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM8 12h8',
    'muro': 'M3 5h18v14H3zM3 9.7h18M3 14.3h18M9 5v4.7M15 9.7v4.6M9 14.3V19',
    'lupa': 'M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-4-4',
    'chave': 'M8 19a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM10.8 12.2L20 3M16.5 6.5l3 3M14 9l2 2',
    'lapis': 'M4 20l1-4L16 5l3 3L8 19zM13.5 7.5l3 3',
    'lixeira': 'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13M10 11v5M14 11v5',
    'inicio': 'M12 3v9M6.3 6.3a8 8 0 1 0 11.4 0',
    'terminal': 'M4 5h16v14H4zM7.5 9.5l3 2.5-3 2.5M13 15h3.5',
    'relogio': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2',
    'pausa': 'M9 5v14M15 5v14',
    'tocar': 'M7 5l12 7-12 7z',
    'nuvem': 'M7 19a4 4 0 0 1-.7-7.94A5.5 5.5 0 0 1 17 9.6 4.7 4.7 0 0 1 17.3 19z',
    'aviao': 'M21 3L3 10.5l7 3.2 3.7 6.8zM10 13.7L21 3',
    'sino': 'M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0',
    'globo': 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3.5 12h17M12 3c2.4 2.5 3.6 5.5 3.6 9S14.4 18.5 12 21c-2.4-2.5-3.6-5.5-3.6-9S9.6 5.5 12 3z',
    'recolher': 'M4 6a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2zM9.5 4v16M16 9.5L13.5 12l2.5 2.5',
    'chev-r': 'M9 6l6 6-6 6',
    'chev-d': 'M6 9l6 6 6-6',
    'ordem': 'M7 5v14M4 16l3 3 3-3M17 19V5M14 8l3-3 3 3',
    'ordem-a': 'M12 19V5M6 11l6-6 6 6',
    'remoto': 'M3 4h8v6H3zM13 14h8v6h-8zM11 7h4a2 2 0 0 1 2 2v5M14.5 11.5L17 14l2.5-2.5',
}
USO = re.compile(r'<use href="#i-([a-z-]+)"/>')


# Bandeira do botão de cada idioma, em grade de 20 por 14: só as formas que se leem nesse tamanho. As cores são
# classes do estilo.css; a bandeira é enfeite da sigla ao lado, e o leitor de tela ouve o nome do idioma.
BANDEIRAS = {
    'pt': '<rect class="b-verde" width="20" height="14"/><path class="b-amarelo" d="M10 1.7 17.8 7 10 12.3 2.2 7z"/>'
          '<circle class="b-anil" cx="10" cy="7" r="3"/>',
    'en': '<rect class="b-branco" width="20" height="14"/><path class="b-rubro" d="M0 0h20v2H0zM0 4h20v2H0zM0 8h20v2H0zM0 12h20v2H0z"/>'
          '<rect class="b-marinho" width="9" height="8"/>'
          '<path class="b-branco" d="M1.5 1.5h1v1h-1zM4 1.5h1v1H4zM6.5 1.5h1v1h-1zM1.5 3.5h1v1h-1zM4 3.5h1v1H4zM6.5 3.5h1v1h-1z'
          'M1.5 5.5h1v1h-1zM4 5.5h1v1H4zM6.5 5.5h1v1h-1z"/>',
    'es': '<rect class="b-rubro" width="20" height="14"/><rect class="b-amarelo" y="3.5" width="20" height="7"/>',
}


def bandeira(codigo):
    return f'<svg class="bandeira" viewBox="0 0 20 14" aria-hidden="true" focusable="false">{BANDEIRAS[codigo]}</svg>'


def icone(nome, rotulo='', classe=''):
    """Referência ao ícone. Sem rótulo ele é enfeite do texto ao lado; com rótulo, é ele que diz o estado ao leitor de tela."""
    if nome not in TRACOS:
        raise KeyError(nome)
    acesso = f'role="img" aria-label="{rotulo}"' if rotulo else 'aria-hidden="true"'
    return f'<svg class="i{" " + classe if classe else ""}" {acesso}><use href="#i-{nome}"/></svg>'


def desenhos(pagina):
    """Os <symbol> dos ícones que a página usa, em um <svg> que não ocupa lugar."""
    usados = sorted(set(USO.findall(pagina)) & TRACOS.keys())
    if not usados:
        return ''
    return ('<svg class="desenhos" aria-hidden="true">'
            + ''.join(f'<symbol id="i-{nome}" viewBox="0 0 24 24"><path d="{TRACOS[nome]}"/></symbol>' for nome in usados) + '</svg>')
