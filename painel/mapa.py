# SPDX-License-Identifier: Apache-2.0
"""Mapa do escudo da Visão geral: o servidor no meio e, de cada lado, os equipamentos ligados a ele por traços de
circuito. O traço mostra a idade do último envio (verde cheio nas últimas 24 horas, cinza de 1 a 7 dias, âmbar com
mais de 7 dias, pontilhado quem nunca enviou) e o pequeno corte no traço marca quem entra sem TLS.

É SVG montado no servidor, sem script e sem `style=""`: toda medida vai em atributo e a cor vem do estilo.css. Com
centenas de usuários o mapa mostra no máximo LIMITE equipamentos, os que pedem ação primeiro e os envios mais
recentes; o resto vira uma linha de resumo com o link para a aba Usuários, e a legenda conta todos, por classe.
Em tela estreita o SVG sai e entra a lista equivalente; na larga a lista sai e o SVG leva os mesmos links, cada um
com o rótulo para o leitor de tela.
"""
import urllib.parse

import idioma
from alertas import CLASSES
from config import ARQ_CERT_FTP, CFG
from estado import certificado, dias_restantes, ftp_no_ar
from icones import icone
from idioma import N, t, tn
from pagina import e, quando

LIMITE = 10         # equipamentos no mapa, somando os dois lados
POR_LADO = 6        # e no máximo tantos em cada lado
# Geometria das duas larguras do desenho: a larga (980) e a média (800, com 182 de texto de cada lado). O resto da
# tela estreita é a lista.
LARGO = {'largura': 980, 'cx': 490, 'no': (205, 775), 'fim': (213, 767), 'diagonal': (231, 749), 'texto': (187, 793),
         'passo': 95, 'ancora': 28.5, 'altura': 470, 'topo': 45, 'nome': 20, 'junto': True}
MEDIO = {'largura': 800, 'cx': 400, 'no': (200, 600), 'fim': (208, 592), 'diagonal': (214, 586), 'texto': (182, 618),
         'passo': 84, 'ancora': 36, 'altura': 430, 'topo': 55, 'nome': 20, 'junto': False}
# Classe de frescor ➜ (classe do traço, tom do texto, o texto do estado, o texto da legenda)
FRESCOR = {'dia': ('f-24h', 'bom', N('nas últimas 24 horas'), N('nas últimas 24 horas')),
           'semana': ('f-7d', '', N('entre 1 e 7 dias'), N('entre 1 e 7 dias')),
           'antigo': ('f-atraso', 'atraso', N('há mais de 7 dias'), N('há mais de 7 dias')),
           'nenhum': ('f-nunca', '', N('nunca enviou'), N('sem arquivo na pasta'))}


def borda_do_escudo(y, centro, lado):
    """A abscissa da borda do escudo na altura `y` (`lado` -1 esquerda, 1 direita): reta até o começo da curva e,
    daí até a ponta, a curva de Bézier do contorno (achada por busca, que basta para um traço de 3 px)."""
    ombro, base = centro[1] + 20, centro[1] + 139
    if y <= ombro:
        return centro[0] + lado * 95
    y = min(y, base)
    pontos = ((95, 20), (95, 80), (55, 117), (0, 139))
    baixo, alto = 0.0, 1.0
    for _ in range(30):
        meio = (baixo + alto) / 2
        um = 1 - meio
        valor = (um ** 3 * pontos[0][1] + 3 * um * um * meio * pontos[1][1] + 3 * um * meio * meio * pontos[2][1]
                 + meio ** 3 * pontos[3][1])
        if valor < y - centro[1]:
            baixo = meio
        else:
            alto = meio
    meio = (baixo + alto) / 2
    um = 1 - meio
    x = um ** 3 * pontos[0][0] + 3 * um * um * meio * pontos[1][0] + 3 * um * meio * meio * pontos[2][0] + meio ** 3 * pontos[3][0]
    return centro[0] + lado * x


def escolher(envios):
    """Os equipamentos do mapa, por lado: (esquerda, direita, resto). Esquerda: enviaram nos últimos 7 dias; direita:
    sem enviar há mais de 7 dias ou nunca. Em cada lado os que pedem ação (sem TLS, o mais atrasado) vêm antes dos
    mais recentes. Passou do limite, sai primeiro quem está do lado maior, e o que sobra conta no resumo."""
    esquerda = sorted((x for x in envios if x[3] in ('dia', 'semana')), key=lambda x: (not x[4], -x[2], x[0]))
    direita = sorted((x for x in envios if x[3] in ('antigo', 'nenhum')), key=lambda x: (not x[4], x[3] == 'nenhum', x[2], x[0]))
    quantos_e, quantos_d = min(len(esquerda), POR_LADO), min(len(direita), POR_LADO)
    while quantos_e + quantos_d > LIMITE:
        if quantos_e >= quantos_d:
            quantos_e -= 1
        else:
            quantos_d -= 1
    return esquerda[:quantos_e], direita[:quantos_d], len(envios) - quantos_e - quantos_d


def curto(nome, tamanho):
    return nome if len(nome) <= tamanho else nome[:tamanho - 1] + '…'


def numero(valor):
    return f'{valor:.1f}'.rstrip('0').rstrip('.')


def estado_do_no(classe, sem):
    """As partes do texto de estado de um equipamento: [(classe do tspan, texto)]."""
    _, tom, texto, _ = FRESCOR[classe]
    partes = [(tom, t(texto))]
    if sem:
        partes.append(('sem', t('sem TLS')))
    return partes


def no_do_mapa(envio, lado, indice, quantos, geo, altura, passo, ancora):
    """Um equipamento: o traço do escudo até ele, o nó e o texto. `lado` 0 é a esquerda e 1, a direita."""
    nome, _, ultimo, classe, sem = envio
    sinal = 1 if lado else -1
    meio = altura / 2
    y = meio + (indice - (quantos - 1) / 2) * passo
    ay = meio + (indice - (quantos - 1) / 2) * ancora
    escudo = (geo['cx'], meio)
    ax = borda_do_escudo(ay, escudo, sinal)
    dy = abs(ay - y)
    fim, diagonal, x_no, x_texto = geo['fim'][lado], geo['diagonal'][lado], geo['no'][lado], geo['texto'][lado]
    traco = f'M{numero(ax)} {numero(ay)}H{numero(diagonal - sinal * dy)}L{diagonal} {numero(y)}H{fim}'
    classes, ancora_do_texto = FRESCOR[classe][0], 'start' if lado else 'end'
    corte = ''
    if sem:
        # O corte no traço: duas barras inclinadas, no meio do trecho reto que sai do escudo.
        corrida = abs(diagonal - sinal * dy - ax)
        centro = ax + sinal * min(28, corrida / 2)
        corte = (f'<path class="tr-sem" d="M{numero(centro - 5)} {numero(ay + 9)}L{numero(centro + 1)} {numero(ay - 9)}'
                 f'M{numero(centro + 5)} {numero(ay + 9)}L{numero(centro + 11)} {numero(ay - 9)}"/>')
    estado = estado_do_no(classe, sem)
    # Na largura média o "sem TLS" desce para a linha de baixo: o texto não cabe ao lado do traço.
    linhas_do_estado = [estado] if geo['junto'] or not sem else [estado[:1], estado[1:]]
    estados = ''
    for ordem, linha in enumerate(linhas_do_estado):
        trechos = ''
        for k, (tom, texto) in enumerate(linha):
            trechos += (f'<tspan{f" class={chr(34)}{tom}{chr(34)}" if tom else ""}>{" · " if k else ""}{e(texto)}</tspan>')
        estados += f'<text class="m-st" x="{x_texto}" y="{numero(y + 31 + 18 * ordem)}" text-anchor="{ancora_do_texto}">{trechos}</text>'
    data = e(quando(ultimo)) if ultimo else t('nenhum arquivo na pasta')
    aria = f'{nome}, {data}, ' + ', '.join(txt for _, txt in estado)
    return (f'<a class="no {classes}" href="/usuarios?q={e(urllib.parse.quote(nome))}" aria-label="{e(aria)}"><title>{e(nome)}</title>'
            f'<path class="tr-fio" d="{traco}"/><circle class="tr-no" cx="{x_no}" cy="{numero(y)}" r="7"/>{corte}'
            f'<text class="m-nome" x="{x_texto}" y="{numero(y - 6)}" text-anchor="{ancora_do_texto}">{e(curto(nome, geo["nome"]))}</text>'
            f'<text class="m-data" x="{x_texto}" y="{numero(y + 13)}" text-anchor="{ancora_do_texto}">{data}</text>{estados}</a>')


def em_duas(texto, cabe):
    """O texto numa linha, se cabe, ou em duas, quebrado na palavra que deixa as duas mais parecidas no tamanho."""
    palavras = texto.split(' ')
    if len(texto) <= cabe or len(palavras) < 2:
        return [texto]
    corte = min(range(1, len(palavras)), key=lambda i: max(len(' '.join(palavras[:i])), len(' '.join(palavras[i:]))))
    return [' '.join(palavras[:corte]), ' '.join(palavras[corte:])]


def dentro_do_escudo(linhas):
    """As linhas do escudo ajustadas à largura dele (uns 165 de 190 pontos), pela conta de caracteres: o estado
    diminui a letra quando é longo e o modo de TLS, quando passa de 26 caracteres, vai para duas linhas, com o estado
    um pouco acima e a letra um ponto menor. A conta é aproximada, pela largura média da Inter, e deixa folga."""
    tls = next((conteudo for classe, _, conteudo in linhas if classe == 'c-txt'), '')
    duas = len(em_duas(tls, 26)) > 1
    saida = []
    for classe, dy, conteudo in linhas:
        if classe == 'c-estado':
            tamanho = len(conteudo)
            classe += '' if tamanho <= 8 else ' c-m' if tamanho <= 10 else ' c-p' if tamanho <= 12 else ' c-pp'
            saida.append((classe, dy - 8 if duas else dy, conteudo))
        elif classe == 'c-txt':
            saida += [(classe + ' c-dois', dy - 10 + 16 * n, parte) if duas else (classe, dy, parte)
                      for n, parte in enumerate(em_duas(conteudo, 26))]
        else:   # a linha da exceção, logo abaixo do modo de TLS, desce junto com a segunda linha dele
            saida.append((classe, dy + 6 if duas and dy < 40 else dy, conteudo))
    return saida


def escudo(geo, altura, no_ar, linhas):
    """O escudo central: o contorno, o sinal de certo, o estado e o que `linhas` pede para escrever."""
    cx, cy = geo['cx'], altura / 2
    contorno = (f'M{cx} {numero(cy - 135)}L{cx + 95} {numero(cy - 97)}V{numero(cy + 20)}C{cx + 95} {numero(cy + 80)} {cx + 55} '
                f'{numero(cy + 117)} {cx} {numero(cy + 139)}C{cx - 55} {numero(cy + 117)} {cx - 95} {numero(cy + 80)} '
                f'{cx - 95} {numero(cy + 20)}V{numero(cy - 97)}Z')
    sinal = (f'<path class="escudo-v" d="M{cx - 17} {numero(cy - 89)}l12 12 23-25"/>' if no_ar else
             f'<path class="escudo-v" d="M{cx - 14} {numero(cy - 112)}l28 28M{cx + 14} {numero(cy - 112)}l-28 28"/>')
    texto = ''.join(f'<text class="{classe}" x="{cx}" y="{numero(cy + dy)}" text-anchor="middle">{e(conteudo)}</text>'
                    for classe, dy, conteudo in dentro_do_escudo(linhas))
    texto += f'<path class="c-fio" d="M{cx - 52} {numero(cy + 40)}H{cx + 52}"/>' if len(linhas) > 3 else ''
    return f'<path class="escudo-c{"" if no_ar else " ruim"}" d="{contorno}"/>{sinal}{texto}'


def desenho(escolhidos, geo, classe, no_ar, linhas):
    """O SVG numa das larguras. Cada lado leva o título (quando há equipamento nele) e os nós."""
    esquerda, direita = escolhidos
    quantos = {lado: len(lista) for lado, lista in enumerate(escolhidos)}
    passos = {}
    folga = (geo['cx'] - 95) - geo['diagonal'][0]    # o trecho reto que cabe entre o escudo e o começo da diagonal
    for lado in (0, 1):
        n = quantos[lado]
        ancora = min(geo['ancora'], 120 / (n - 1)) if n > 1 else geo['ancora']
        passos[lado] = (min(geo['passo'], ancora + 2 * (folga - 3) / (n - 1)) if n > 1 else geo['passo'], ancora)
    maior_vao = max([(quantos[lado] - 1) * passos[lado][0] for lado in (0, 1) if quantos[lado]] or [0])
    altura = max(geo['altura'], 2 * geo['topo'] + maior_vao)
    nos = ''
    for lado, lista in enumerate(escolhidos):
        nos += ''.join(no_do_mapa(envio, lado, indice, len(lista), geo, altura, *passos[lado]) for indice, envio in enumerate(lista))
    legendas = ''
    if esquerda:
        legendas += f'<text class="m-cap" x="0" y="14">{t("Enviaram nos últimos 7 dias")}</text>'
    if direita:
        legendas += f'<text class="m-cap" x="{geo["largura"]}" y="14" text-anchor="end">{t("Sem enviar há mais de 7 dias")}</text>'
    return (f'<svg class="mapa-svg {classe}" viewBox="0 0 {geo["largura"]} {numero(altura)}" role="group" '
            f'aria-label="{t("Mapa do servidor e dos equipamentos")}" focusable="false">{legendas}{nos}'
            f'{escudo(geo, altura, no_ar, linhas)}</svg>')


def trilha(classe, sem):
    """O traço pequeno da lista: o mesmo código do mapa, na mesma cor."""
    corte = '<path class="tr-sem" d="M5 27L11 15M10 27L16 15"/>' if sem else ''
    return (f'<svg class="trilha {FRESCOR[classe][0]}" viewBox="0 0 72 30" aria-hidden="true" focusable="false">'
            f'<path class="tr-fio" d="M0 22H18L30 10H56"/><circle class="tr-no" cx="63" cy="10" r="6"/>{corte}</svg>')


def lista(titulo, itens):
    if not itens:
        return ''
    linhas = ''
    for nome, _, ultimo, classe, sem in itens:
        _, tom, texto, _ = FRESCOR[classe]
        extra = f' · <strong class="tx-sem">{t("sem TLS")}</strong>' if sem else ''
        data = e(quando(ultimo)) if ultimo else t('nenhum arquivo na pasta')
        linhas += (f'<li class="{FRESCOR[classe][0]}"><a href="/usuarios?q={e(urllib.parse.quote(nome))}">{trilha(classe, sem)}<span><b>{e(nome)}</b>'
                   f'<span class="d">{data}</span><span class="st tx-{tom or "n"}">{t(texto)}{extra}</span></span></a></li>')
    return f'<h3>{titulo}</h3><ul>{linhas}</ul>'


def legenda(totais, sem_tls_n):
    """A legenda do mapa: quantos equipamentos há em cada classe de frescor e quantos entram sem TLS, de todos."""
    itens = ''
    for classe in CLASSES:
        itens += (f'<li><svg viewBox="0 0 44 16" aria-hidden="true" class="{FRESCOR[classe][0]}"><path class="tr-fio" d="M0 8H30"/>'
                  f'<circle class="tr-no" cx="37" cy="8" r="5"/></svg><span><b>{totais[classe]}</b> {t(FRESCOR[classe][3])}</span></li>')
    if sem_tls_n:
        itens += ('<li><svg viewBox="0 0 44 16" aria-hidden="true"><path class="tr-sem" d="M15 14L21 2M22 14L28 2"/></svg>'
                  f'<span><b>{sem_tls_n}</b> {t("sem TLS")}</span></li>')
    return f'<ul class="mapa-leg" aria-label="{t("Legenda do mapa")}">{itens}</ul>'


def mapa(envios, tls):
    """A seção do mapa. `envios` é o resultado de alertas.envios(); `tls` é o texto do modo TLS do FTP."""
    no_ar = ftp_no_ar()
    info = certificado(ARQ_CERT_FTP)
    dias = dias_restantes(info)
    esquerda, direita, resto = escolher(envios)
    totais = {classe: sum(1 for x in envios if x[3] == classe) for classe in CLASSES}
    sem_tls_n = sum(1 for x in envios if x[4])
    excecao = bool(CFG['tls_excecoes'] and sem_tls_n)
    if dias is None:
        cert = [('c-ca', 61, t('Certificado não lido'))]
        frase = ''
    else:
        data = info['vence'].astimezone().strftime(idioma.formato_da_data())
        vencido = dias < 0
        cert = [('c-ca', 61, t('Certificado vencido em') if vencido else t('Certificado válido até')), ('c-dt', 83, data),
                ('c-ca', 103, t('vencido há {dias} dias', dias=-dias) if vencido else t('faltam {dias} dias', dias=dias))]
        frase = (t('Certificado vencido em <strong>{data}</strong>, há {dias} dias.', data=data, dias=-dias) if vencido else
                 t('Certificado válido até <strong>{data}</strong>, faltam {dias} dias.', data=data, dias=dias))
    linhas = [('c-estado', -21, t('No ar') if no_ar else t('Fora do ar')), ('c-txt', 5, tls)]
    if excecao:
        linhas.append(('c-ca', 23, t('com exceção por usuário')))
    linhas += cert[:1] if dias is None else cert
    escolhidos = (esquerda, direita)
    svgs = (desenho(escolhidos, LARGO, 'v-g', no_ar, linhas) + desenho(escolhidos, MEDIO, 'v-m', no_ar, linhas)
            ) if envios else desenho(escolhidos, MEDIO, 'unico', no_ar, linhas)
    texto_do_servidor = e(tls) + (', ' + t('com exceção por usuário') if excecao else '') + '.' + (' ' + frase if frase else '')
    selo = icone('escudo')
    cabeca = (f'<div class="m-cab">{selo}<h2 id="h-map" class="m-cab-t">{t("Servidor e equipamentos")}</h2>'
              f'<a class="fim" href="/usuarios"><span class="fim-t">{t("Ver os usuários")}</span>{icone("chev-r", classe="p")}</a></div>')
    centro = (f'<div class="no-m"><div class="no-m-t">{selo}<b>{t("No ar") if no_ar else t("Fora do ar")}</b></div>'
              f'<p class="leg">{texto_do_servidor}</p></div>')
    if not envios:
        vazio = (f'<div class="mapa-vazio"><b>{t("Nenhum equipamento ainda.")}</b><p class="leg">'
                 f'{t("Crie o primeiro usuário do FTP: cada equipamento envia com o próprio usuário e a própria pasta.")}</p>'
                 f'<a class="botao principal" href="/usuarios/novo">{icone("mais")}{t("Criar o primeiro usuário")}</a></div>')
        return (f'<section class="modulo mapa" aria-labelledby="h-map" data-usuarios="0">{cabeca}'
                f'<div class="mapa-corpo vazio-mapa">{svgs}{centro}{vazio}</div></section>')
    listas = lista(t('Enviaram nos últimos 7 dias'), esquerda) + lista(t('Sem enviar há mais de 7 dias'), direita)
    sobra = ''
    if resto:
        sobra = (f'<p class="mapa-resto">{tn(resto, "e mais {n} equipamento fora do mapa", "e mais {n} equipamentos fora do mapa")}'
                 f' <a href="/usuarios">{t("Ver todos em Usuários")}</a></p>')
    return (f'<section class="modulo mapa" aria-labelledby="h-map" data-usuarios="{len(envios)}">{cabeca}'
            f'<div class="mapa-corpo">{svgs}{centro}<div class="mapa-lista">{listas}</div></div>{sobra}{legenda(totais, sem_tls_n)}</section>')
