# SPDX-License-Identifier: Apache-2.0
"""Aba Visão geral: o mapa do escudo (o servidor e os equipamentos, cada traço com o frescor do último envio), o que
pede ação, o que chegou nos últimos dias, o servidor e os containers em quatro medidas, o envio aos destinos, os
dados do equipamento e a atividade recente."""
import datetime

import alertas
import idioma
from aba_atividade import recentes
from aba_servico import resumo as resumo_do_servico
from aba_servidor import resumo
from config import CFG
from estado import DIAS_DO_GRAFICO, pastas_distintas, uso_da_pasta, usuarios
from graficos import colunas, numero
from icones import icone
from idioma import t
from mapa import mapa
from pagina import alerta_tls, cabeca, e, pagina


def dia_curto(data):
    """Dia e mês de uma data, na ordem do idioma do pedido."""
    return idioma.dia_e_mes(f'{data.year}', f'{data.month:02d}', f'{data.day:02d}')[1]


def dia_da_coluna(data):
    """Rótulo de uma coluna do gráfico: só o dia fica escrito; o mês vai para o leitor de tela."""
    if idioma.atual() == 'en':
        return f'<span class="so-leitor">{data.month:02d}-</span>{data.day:02d}'
    return f'{data.day:02d}<span class="so-leitor">/{data.month:02d}</span>'


def recebidos(usos):
    """Cartão dos arquivos por dia: soma, de todas as pastas, os arquivos que têm a data de cada um dos últimos dias."""
    por_dia = [sum(uso['dias'][atras] for uso in usos) for atras in reversed(range(DIAS_DO_GRAFICO))]
    hoje = datetime.date.today()
    datas = [hoje - datetime.timedelta(days=atras) for atras in reversed(range(DIAS_DO_GRAFICO))]
    rotulos = [dia_da_coluna(data) for data in datas[:-1]] + [t('hoje')]
    parcial = (' ' + t('A contagem está incompleta: há pasta grande demais para ser lida inteira.')
               if any(uso['parcial'] for uso in usos) else '')
    return f"""<section class="modulo s7" aria-labelledby="h-dia"><div class="m-cab">{icone('envio')}<h2 id="h-dia" class="m-cab-t">{t('Arquivos recebidos por dia')}</h2></div>
<p class="leg">{t('<strong class="numero">{quantos}</strong> com data de {desde} até hoje, em todas as pastas',
                  quantos=numero(sum(por_dia)), desde=dia_curto(datas[0]))}</p>
{colunas(por_dia, rotulos, t('arquivos'))}
<p class="leg">{t('Conta o que está nas pastas agora, pela data de cada arquivo: o que foi apagado ou substituído não entra.')}{parcial}</p></section>"""


def pede_acao(itens):
    """A faixa "o que pede ação": cada item com o link da aba que resolve, e o certificado em ordem por último."""
    linhas = ''
    for item in itens:
        if item.get('chave') == 'tls':
            continue   # o aviso de TLS já vem inteiro, logo acima
        classe = ' class="ok"' if item['tom'] == 'bom' else ''
        linhas += (f'<li{classe}>{icone(item["desenho"])}<span><b>{e(item["titulo"])}</b>: {e(item["detalhe"])}. '
                   f'<a href="{item["link"]}">{t("Ver")}</a></span></li>')
    return f'<ul class="pede" role="list" aria-label="{t("O que pede ação")}">{linhas}</ul>' if linhas else ''


def visao_geral(pedido, sessao, consulta, formulario, token):
    nomes = usuarios()
    pastas = pastas_distintas(nomes)
    usos = [uso_da_pasta(pasta) for pasta in pastas]
    envios = alertas.envios()
    tls = {'0': t('Sem TLS: texto puro'), '1': t('TLS opcional: aceita texto puro'),
           '2': t('TLS obrigatório no login'), '3': t('TLS obrigatório no login e nos dados')}
    protocolo = {'0': t('FTP sem TLS (texto puro), modo passivo'),
                 '1': t('FTPS explícito (FTP com TLS) ou, só para equipamento sem TLS, FTP em texto puro; modo passivo'),
                 '3': t('FTPS explícito (FTP com TLS), também no canal de dados; modo passivo')}
    resumo_da_tela = t('Como o servidor está agora e o que colocar no equipamento para ele enviar o backup.')
    atividade = recentes()
    pedido.enviar(200, pagina(t('Visão geral'), f"""{cabeca('Visão geral', resumo_da_tela)}
{alerta_tls()}
{pede_acao(alertas.pedem_acao(medir=True))}
{mapa(envios, tls.get(CFG['ftp_tls']) or t('modo TLS {modo}', modo=CFG['ftp_tls']))}
<div class="g12">
{recebidos(usos)}
<div class="s5">{resumo()}</div>
</div>
{resumo_do_servico()}
<section class="modulo duas-c" aria-label="{t('Equipamento e atividade')}"><section aria-labelledby="h-dad"><div class="m-cab">{icone('equipamento')}<h2 id="h-dad" class="m-cab-t">{t('Dados para configurar o equipamento')}</h2></div>
<dl class="pares">
<div><dt>{t('Servidor')}</dt><dd><code>{e(CFG['ftp_anunciado'])}</code></dd></div>
<div><dt>{t('Porta de controle')}</dt><dd><code>{e(CFG['ftp_porta'])}</code>/tcp</dd></div>
<div><dt>{t('Portas passivas')}</dt><dd><code>{e(CFG['ftp_passiva'])}</code>/tcp</dd></div>
<div><dt>{t('Protocolo')}</dt><dd>{e(protocolo.get(CFG['ftp_tls']) or t('FTPS explícito (FTP com TLS), modo passivo'))}</dd></div>
<div><dt>{t('Usuário e senha')}</dt><dd>{t('um usuário por equipamento ou por grupo, criado em <a href="/usuarios">Usuários</a>')}</dd></div>
</dl></section>
<section aria-labelledby="h-atv"><div class="m-cab">{icone('atividade')}<h2 id="h-atv" class="m-cab-t">{t('Atividade recente')}</h2><a class="fim" href="/atividade"><span class="fim-t">{t('Ver o log')}</span>{icone('chev-r', classe='p')}</a></div>
<ul class="recentes">{atividade}</ul></section></section>""", sessao, '/'))
