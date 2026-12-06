# SPDX-License-Identifier: Apache-2.0
"""O que pede ação do administrador, lido do estado real do painel: o sino da barra de cima e a lista "o que pede
ação" da Visão geral saem daqui. Nada é inventado: cada item vem de uma leitura que o painel já faz (FTP, TLS,
disco, certificado e a data do arquivo mais novo de cada pasta)."""
import shutil
import threading
import time

import idioma
from config import ARQ_CERT_FTP, CFG, PASTA_DADOS
from estado import certificado, dias_restantes, ftp_no_ar, pastas_distintas, sem_tls, uso_da_pasta, usuarios
from idioma import t, tn

SEM_ENVIO = 7 * 86400       # depois disso o usuário entra na lista de quem está sem enviar
DISCO_ATENCAO, DISCO_RUIM = 85, 95   # % do disco em uso
VALE_VELHA = 3600           # segundos em que a última medida das pastas ainda serve ao sino, que não mede
CLASSES = ('dia', 'semana', 'antigo', 'nenhum')   # últimas 24 h, de 1 a 7 dias, mais de 7 dias, sem arquivo
TRAVA = threading.Lock()
ENVIOS = {'quando': 0.0, 'valor': None}


def classe_do_envio(ultimo, agora):
    """A classe de frescor do último envio, a mesma do cartão "Último envio por usuário"."""
    if not ultimo:
        return 'nenhum'
    idade = agora - ultimo
    return 'dia' if idade < 86400 else 'semana' if idade < SEM_ENVIO else 'antigo'


def envios(medir=True):
    """Cada usuário do FTP com a pasta, a data do arquivo mais novo, a classe de frescor e se entra sem TLS:
    [(nome, pasta, ultimo, classe, sem_tls)]. O cadastro e o TLS são lidos a cada pedido; só a data do arquivo mais
    novo vem da medida das pastas, que anda por todas elas (cada uma com o teto de tempo e de itens e a validade do
    `uso_da_pasta`). Quem não pode esperar (o sino, em qualquer tela) pede `medir=False` e recebe a última medida
    feita, ou None se ninguém mediu ainda."""
    agora = time.time()
    cadastro = usuarios()
    marcados = set(sem_tls(cadastro)) if CFG['tls_excecoes'] else set()
    with TRAVA:
        valor, quando = ENVIOS['valor'], ENVIOS['quando']
    if medir:
        ultimos = {pasta: uso_da_pasta(pasta)['ultimo'] for pasta in set(cadastro.values()) if pasta}
        with TRAVA:
            ENVIOS['valor'], ENVIOS['quando'] = ultimos, agora
    elif valor is not None and agora - quando < VALE_VELHA:
        ultimos = valor
    else:
        return None
    lista = []
    for nome, pasta in cadastro.items():
        ultimo = ultimos.get(pasta, 0) if pasta else 0
        lista.append((nome, pasta, ultimo, classe_do_envio(ultimo, agora), nome in marcados))
    return lista


def lista_de_nomes(nomes, limite=3):
    """Os primeiros nomes de uma lista, com o resto contado: "a, b, c e mais 2"."""
    ficam = ', '.join(nomes[:limite])
    return ficam + (' ' + t('e mais {n}', n=len(nomes) - limite) if len(nomes) > limite else '')


def disco():
    """(% em uso, livre, total) da pasta dos dados, ou None."""
    try:
        uso = shutil.disk_usage(PASTA_DADOS)
    except OSError:
        return None
    total = uso.used + uso.free
    return (100 * uso.used / total if total else 0), uso.free, total


def pedem_acao(medir=False):
    """Os itens que pedem ação e o do certificado em ordem, do mais grave ao menos: lista de dicionários com `tom`
    (ruim, atencao ou bom), `titulo`, `detalhe` (os dois já no idioma do pedido, sem HTML), o `link` da aba que
    resolve e o `desenho` do ícone. Com `medir`, mede as pastas dos usuários; sem ele, usa o que já foi medido."""
    from pagina import tamanho   # aqui, e não no alto: pagina.py importa este módulo
    itens = []
    if not ftp_no_ar():
        itens.append({'tom': 'ruim', 'desenho': 'erro', 'link': '/servidor', 'chave': 'ftp', 'titulo': t('Servidor FTP fora do ar'),
                      'detalhe': t('O painel não consegue falar com o FTP.')})
    if CFG['ftp_tls'] == '0':
        itens.append({'tom': 'atencao', 'desenho': 'alerta', 'link': '/seguranca', 'chave': 'tls', 'titulo': t('FTP sem TLS'),
                      'detalhe': t('Senhas e arquivos trafegam em texto puro.')})
    elif CFG['ftp_tls'] == '1':
        itens.append({'tom': 'atencao', 'desenho': 'alerta', 'link': '/seguranca', 'chave': 'tls', 'titulo': t('TLS do FTP opcional'),
                      'detalhe': t('Quem entra sem TLS manda senha e arquivos em texto puro.')})
    else:
        marcados = sem_tls() if CFG['tls_excecoes'] else []
        if marcados:
            itens.append({'tom': 'atencao', 'desenho': 'alerta', 'link': '/usuarios', 'chave': 'tls',
                          'titulo': tn(len(marcados), '{n} usuário sem TLS', '{n} usuários sem TLS'),
                          'detalhe': t('{nomes} entram em texto puro', nomes=lista_de_nomes(marcados))})
    lido = disco()
    if lido and lido[0] >= DISCO_ATENCAO:
        itens.append({'tom': 'ruim' if lido[0] >= DISCO_RUIM else 'atencao', 'desenho': 'alerta', 'link': '/servidor',
                      'chave': 'disco', 'titulo': t('Disco a {parte}%', parte=f'{lido[0]:.0f}'),
                      'detalhe': t('{livre} livres de {total}', livre=tamanho(lido[1]), total=tamanho(lido[2]))})
    info = certificado(ARQ_CERT_FTP)
    dias = dias_restantes(info)
    if dias is None:
        itens.append({'tom': 'atencao', 'desenho': 'alerta', 'link': '/seguranca', 'titulo': t('Certificado não lido'),
                      'detalhe': t('não foi possível ler o certificado')})
    elif dias < 0:
        itens.append({'tom': 'ruim', 'desenho': 'erro', 'link': '/seguranca', 'titulo': t('Certificado vencido'),
                      'detalhe': t('vencido há {dias} dias', dias=-dias)})
    elif dias < 30:
        itens.append({'tom': 'atencao', 'desenho': 'alerta', 'link': '/seguranca',
                      'titulo': t('Certificado perto de vencer'), 'detalhe': t('válido, faltam {dias} dias', dias=dias)})
    parados = [nome for nome, _, _, classe, _ in (envios(medir) or []) if classe in ('antigo', 'nenhum')]
    if parados:
        itens.append({'tom': 'atencao', 'desenho': 'alerta', 'link': '/usuarios',
                      'chave': 'parados', 'titulo': tn(len(parados), '{n} usuário sem enviar há mais de 7 dias',
                                   '{n} usuários sem enviar há mais de 7 dias'),
                      'detalhe': lista_de_nomes(parados)})
    if dias is not None and dias >= 30:
        data = info['vence'].astimezone().strftime(idioma.formato_da_data())
        itens.append({'tom': 'bom', 'desenho': 'ok', 'link': '/seguranca', 'chave': 'certificado', 'titulo': t('Certificado em ordem'),
                      'detalhe': t('Válido até {data}, faltam {dias} dias', data=data, dias=dias)})
    return itens
