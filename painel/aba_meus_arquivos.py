# SPDX-License-Identifier: Apache-2.0
"""Tela Meus arquivos: o usuário do FTP navega pela pasta dele, baixa os próprios arquivos e, conforme o perfil,
cria pasta, troca o nome e apaga. Com a permissão de envio pelo painel, também envia arquivo.

A mesma tela abre cada pasta que o administrador liberou à conta (/pastas/<identificador>): a raiz passa a ser a
pasta liberada e o que a tela oferece vem da permissão dada naquela pasta, e não do perfil da conta.

A raiz é a pasta do cadastro, guardada na sessão. O caminho pedido é sempre relativo a ela e passa pelas
mesmas conferências da aba Arquivos: parte por parte, sem `..` e sem seguir link simbólico. O perfil, também
guardado na sessão, diz o que a tela oferece; quem recusa o resto é a tabela de rotas do perfil (rotas.py), e as
ações são as mesmas funções da aba Arquivos, presas à pasta do usuário. O formulário de envio só aparece para quem
tem a permissão (limites.py), e quem a confere de novo, a cada arquivo, é a rota.

O perfil só envio não tem lista nem download, nem aqui nem no FTP: a tela dele (so_envio) mostra como enviar,
recebe o arquivo se a conta tem a permissão, e não abre a pasta."""
import os

import retencao
from aba_arquivos import (MENSAGENS, Recusado, Vista, abrir, aviso_de_corte, conteudo, entregar, formulario_envio,
                          formulario_nova_pasta, linhas_da_lista, parametro, pareados, partes, recusa, trilha, visivel)
from config import CFG
from estado import usuarios
from icones import icone
from idioma import N, t
from limites import envio_pelo_painel
from pagina import cabeca, como, e, pagina, vazio

# perfil ➜ (linha de cima da tela, o que a tela diz que esta conta faz)
PODE = {
    'leitura': (N('Os arquivos da sua pasta no FTP, para navegar e baixar.'),
                N('Aqui você navega e baixa. O perfil desta conta é de leitura: ela não cria, não envia, não renomeia e não '
                  'apaga nada, nem aqui nem por FTP. Todo download fica registrado.')),
    'envio': (N('Os arquivos da sua pasta no FTP, para navegar, baixar e criar pasta.'),
              N('Aqui você navega, baixa e cria pasta. O perfil desta conta é de envio: o que já foi enviado não é renomeado '
                'nem apagado por ela. Todo download e toda pasta criada ficam registrados.')),
    'completo': (N('Os arquivos da sua pasta no FTP, para navegar, baixar e organizar.'),
                 N('Aqui você navega, baixa, cria pasta, troca o nome e apaga. Trocar o nome e apagar pedem a sua senha do FTP, '
                   'e apagar não tem lixeira. Todo download e toda alteração ficam registrados.')),
}
# permissão na pasta liberada ➜ (linha de cima da tela, o que a tela diz que esta conta faz nela)
PODE_AREA = {
    'leitura': (N('Pasta que o administrador liberou a esta conta, para navegar e baixar.'),
                N('Aqui você navega e baixa. Nesta pasta a permissão desta conta é de leitura: ela não cria, não envia, não '
                  'renomeia e não apaga nada. Todo download fica registrado.')),
    'envio': (N('Pasta que o administrador liberou a esta conta, para navegar, baixar e criar pasta.'),
              N('Aqui você navega, baixa e cria pasta. Nesta pasta a permissão desta conta é de envio: o que já está nela não '
                'é renomeado nem apagado por ela. Todo download e toda pasta criada ficam registrados.')),
    'completo': (N('Pasta que o administrador liberou a esta conta, para navegar, baixar e organizar.'), PODE['completo'][1]),
}
# a conta tem a permissão de enviar pelo painel? ➜ o que a tela diz do envio
ENVIO = {True: N('Esta conta também envia arquivo por aqui: o envio fica registrado e nunca substitui um arquivo que já existe.'),
         False: N('Enviar arquivo, só por FTP: o envio por aqui depende de uma permissão que o administrador dá a cada conta.')}
# O mesmo, na pasta liberada: por FTP a conta não chega nela.
ENVIO_AREA = {True: ENVIO[True],
              False: N('Esta conta não envia arquivo para esta pasta: o envio por aqui depende de uma permissão que o '
                       'administrador dá a cada conta.')}


def inicio(pedido, sessao, consulta, formulario, token):
    pedido.redirecionar('/meus-arquivos')


def lista_arquivos(pedido, sessao, consulta, formulario, token):
    v, perfil = Vista(sessao), sessao['perfil']
    caminho = parametro(pedido, 'pasta')
    pastas, arquivos, cortado, existe = [], [], False, True
    try:
        lista = partes(caminho)
        descritor = abrir(v.raiz + lista, pasta=True)
    except Recusado as erro:
        # A pasta do usuário nasce no primeiro login por FTP: enquanto não existe, a tela mostra a lista vazia.
        if caminho or erro.codigo != 404:
            return recusa(pedido, sessao, erro, caminho)
        lista, existe = [], False
    else:
        try:
            pastas, arquivos, cortado = conteudo(descritor)
        except OSError:
            pass
        finally:
            os.close(descritor)
    busca = consulta.get('q', '').strip()[:64]   # a busca da barra de cima; sem script, o formulário recarrega a lista filtrada
    if busca:
        pastas = [item for item in pastas if busca.lower() in visivel(item[0]).lower()]
        arquivos = [item for item in arquivos if busca.lower() in visivel(item[0]).lower()]
    corpo = linhas_da_lista(v.rota, caminho, pastas, arquivos, gerir=perfil == 'completo')
    if busca and not (pastas or arquivos):
        corpo = vazio(4, 'lupa', t('Nada encontrado'), t('Nenhum item desta pasta combina com a busca.'))
    resumo, texto = (PODE_AREA if v.area else PODE)[perfil]
    feito = MENSAGENS.get(consulta.get('m', ''), '')
    nova_pasta = formulario_nova_pasta(sessao, caminho) if existe and perfil != 'leitura' else ''
    envia = perfil != 'leitura' and envio_pelo_painel(sessao['usuario'])[0]
    do_envio = '' if perfil == 'leitura' else ' ' + t((ENVIO_AREA if v.area else ENVIO)[envia])
    if v.area:   # a pasta do cadastro é só da conta; esta pode estar liberada a outras, e a tela não diz a quais
        da_pasta = t('Pasta <code>{pasta}</code>, liberada a esta conta pelo administrador: ela abre só aqui no painel, não '
                     'por FTP, e outras contas podem ter acesso a ela.', pasta=e(sessao['pasta']))
    else:
        da_pasta = t('Arquivos da pasta do usuário <strong>{usuario}</strong> no FTP.', usuario=e(sessao['usuario']))
    limpeza = ''.join('<p class="aviso">' + t('Limpeza automática, ligada pelo administrador: o servidor {regra}, sozinho. O '
                                              'que sai não volta: baixe o que precisa guardar.', regra=e(retencao.resumo(regra)))
                      + '</p>' for regra in retencao.que_alcancam(usuarios(), '/'.join(v.raiz)))
    pedido.enviar(200, pagina(t(v.tela), f'''{cabeca(v.tela, t(resumo))}
{f'<p class="ok" role="status">{e(t(feito))}</p>' if feito else ''}
<p class="trilha">{trilha(v, lista)}</p>
{limpeza}{aviso_de_corte(cortado)}<section class="cartao lista lista-f" data-resultados data-selecionavel><div class="rolagem"><table class="blocos itens">
<thead><tr><th>{t('Nome')}</th><th>{t('Tamanho')}</th><th>{t('Modificado')}</th><th>{t('Ações')}</th></tr></thead>
<tbody>{corpo}</tbody></table></div>
{como(t('O que esta conta pode fazer'), f'<p class="suave">{da_pasta} {t(texto)}{do_envio}</p>')}</section>
{pareados(formulario_envio(sessao, caminho) if existe and envia else '', nova_pasta)}''', sessao, v.rota, busca=busca, pasta=caminho))


def so_envio(pedido, sessao, consulta, formulario, token):
    """Tela do perfil só envio: o que a conta faz, os dados para o equipamento enviar e, com a permissão de envio
    pelo painel, o formulário que recebe o arquivo. Não lê a pasta do usuário."""
    protocolo = {'0': t('FTP sem TLS (texto puro), modo passivo'),
                 '1': t('FTPS explícito (FTP com TLS) ou, só para equipamento sem TLS, FTP em texto puro; modo passivo'),
                 '3': t('FTPS explícito (FTP com TLS), também no canal de dados; modo passivo')}
    usuario = e(sessao['usuario'])
    envia = envio_pelo_painel(sessao['usuario'])[0]
    feito = MENSAGENS.get(consulta.get('m', ''), '')
    faz = (t('Ela envia arquivo, por FTP ou por esta tela, e mais nada.') if envia else
           t('Ela envia arquivo por FTP e mais nada.'))
    pedido.enviar(200, pagina(t('Envio de arquivos'), f'''{cabeca('Envio de arquivos', t('Esta conta só envia: o que chega fica guardado no servidor.'))}
{f'<p class="ok" role="status">{e(t(feito))}</p>' if feito else ''}
{formulario_envio(sessao) if envia else ''}
<section class="cartao"><h2>{icone('envio')}{t('O caminho de cada arquivo')}</h2>
<ol class="passos">
<li>{icone('equipamento')}<strong>{t('O equipamento envia')}</strong><span class="suave">{t('por FTP, com o usuário e a senha desta conta')}</span></li>
<li>{icone('servidor')}<strong>{t('O servidor recebe')}</strong><span class="suave">{t('em uma área de entrada que é só desta conta')}</span></li>
<li>{icone('cadeado')}<strong>{t('O arquivo é guardado')}</strong><span class="suave">{t('na pasta do usuário, fora do alcance desta conta')}</span></li>
</ol></section>
<section class="cartao"><h2>{icone('equipamento')}{t('Dados para enviar por FTP')}</h2>
<dl class="dados">
<div><dt>{t('Servidor')}</dt><dd><code>{e(CFG['ftp_anunciado'])}</code></dd></div>
<div><dt>{t('Porta de controle')}</dt><dd><code>{e(CFG['ftp_porta'])}</code>/tcp</dd></div>
<div><dt>{t('Portas passivas')}</dt><dd><code>{e(CFG['ftp_passiva'])}</code>/tcp</dd></div>
<div><dt>{t('Protocolo')}</dt><dd>{e(protocolo.get(CFG['ftp_tls']) or t('FTPS explícito (FTP com TLS), modo passivo'))}</dd></div>
<div><dt>{t('Usuário e senha')}</dt><dd>{t('<strong>{usuario}</strong>, com a mesma senha desta entrada', usuario=usuario)}</dd></div>
</dl></section>
<section class="cartao"><h2>{icone('escudo')}{t('O que esta conta faz')}</h2>
<p>{faz} {t('Cada arquivo que termina de chegar é guardado na pasta do usuário '
            '<strong>{usuario}</strong> no servidor, fora do alcance desta conta: ela não lista, não baixa, não renomeia '
            'e não apaga o que já enviou, nem por FTP nem por aqui.', usuario=usuario)}</p>
<p class="suave">{t('Depois de enviar, a pasta da sessão volta a ficar vazia: é o esperado. Arquivo enviado com um nome que já '
                    'existe não substitui o anterior: o novo é guardado com a data e a hora no nome. Quem precisa conferir ou '
                    'baixar o que foi enviado pede a um administrador ou usa uma conta de outro perfil.')}</p></section>''', sessao, '/meus-arquivos'))


def baixar(pedido, sessao, consulta, formulario, token):
    v = Vista(sessao)
    caminho = parametro(pedido, 'arquivo')
    try:
        lista = partes(caminho)
        if not lista:
            raise Recusado(404)
        descritor = abrir(v.raiz + lista, pasta=False)
    except Recusado as erro:
        return recusa(pedido, sessao, erro, caminho)
    return entregar(pedido, sessao, descritor, lista[-1], v.real(caminho))
