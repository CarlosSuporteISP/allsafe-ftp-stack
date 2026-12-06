# SPDX-License-Identifier: Apache-2.0
"""Moldura das telas e os textos que mais de uma aba usa."""
import html
import re
import time

import idioma
import pastas
import alertas
import tema
from config import CFG, SESSAO_ABSOLUTA
from estado import dias_restantes, ftp_no_ar, sem_tls
from icones import bandeira, desenhos, icone
from idioma import N, t, tn

ABAS = (('/', 'painel', N('Visão geral')), ('/usuarios', 'usuarios', N('Usuários')), ('/arquivos', 'pasta', N('Arquivos')),
        ('/destinos', 'nuvem', N('Destinos')), ('/servidor', 'pulso', N('Servidor')), ('/servico', 'medidor', N('Serviço')),
        ('/seguranca', 'cadeado', N('Segurança')), ('/bloqueios', 'bloqueio', N('Bloqueios')), ('/atividade', 'atividade', N('Log')))
ABAS_USUARIO = (('/meus-arquivos', 'pasta', N('Meus arquivos')),)
ABAS_SOENVIO = (('/meus-arquivos', 'envio', N('Envio de arquivos')),)   # perfil só envio: sem lista de arquivos
# Menu lateral do administrador: o dia a dia em cima, o que cuida do próprio painel embaixo.
# Destinos fica em Sistema, logo depois de Servidor: assim a ordem do HTML (as abas da barra do celular primeiro, o
# resto no "Mais") é a mesma do menu largo, e o Tab segue a ordem que se vê.
GRUPOS = ((N('Operação'), ABAS[:3]), (N('Sistema'), (ABAS[4], ABAS[3], *ABAS[5:])))
# Título da aba, em português ➜ ícone dela no menu: é o mesmo que abre a faixa de cabeçalho da tela.
DESENHO_DA_ABA = {rotulo: desenho for _, desenho, rotulo in ABAS + ABAS_USUARIO + ABAS_SOENVIO}
DESENHO_DA_ABA['Pasta liberada'] = 'pasta'   # cada pasta que o administrador liberou ao usuário do FTP (/pastas/<identificador>)
# Estado de um item conferido ➜ (ícone, o que o leitor de tela diz). A cor acompanha, mas nunca é o único sinal.
ESTADOS = {'bom': ('ok', N('em ordem')), 'atencao': ('alerta', N('atenção')), 'ruim': ('erro', N('problema')),
           'neutro': ('neutro', N('não se aplica')), 'manual': ('muro', N('conferir no servidor'))}
# Autoria: aparece no rodapé de todas as telas e fica também em quem troca a logo e o ícone (web/marca/).
AUTORIA = ('<a href="https://allsafe.inf.br" target="_blank" rel="noopener noreferrer">allsafe.inf.br</a> · '
           '<a href="https://github.com/allsafe-inf" target="_blank" rel="noopener noreferrer">github.com/allsafe-inf</a>')


def e(texto):
    return html.escape(str(texto), quote=True)


def tamanho(valor):
    """Tamanho com a unidade; o espaço entre os dois é o não separável, para o número não ficar numa linha e a unidade na outra."""
    for unidade in ('B', 'KiB', 'MiB', 'GiB', 'TiB'):
        if valor < 1024 or unidade == 'TiB':
            return f'{valor:.0f} {unidade}' if unidade == 'B' else idioma.decimal(f'{valor:.1f}') + f' {unidade}'
        valor /= 1024
    return ''


def marca(estado):
    """Ícone de um estado de ESTADOS, com a cor dele e o nome para o leitor de tela."""
    desenho, rotulo = ESTADOS[estado]
    return icone(desenho, t(rotulo), estado)


def quando(instante):
    return time.strftime(idioma.formato_da_data() + ' %H:%M', time.localtime(instante)) if instante else '—'


def prazo_da_sessao():
    """O tempo sem uso que encerra a sessão: em horas quando são horas inteiras, em minutos nos demais."""
    minutos = CFG['inatividade'] // 60
    return tn(minutos, '{n} minuto', '{n} minutos') if minutos % 60 else tn(minutos // 60, '{n} hora', '{n} horas')


def teto_da_sessao():
    """O prazo em que a sessão acaba, com ou sem uso."""
    return tn(SESSAO_ABSOLUTA // 3600, '{n} hora', '{n} horas')


def data_inteira(texto):
    """O texto, já escapado, com a data ano-mês-dia numa marca que não parte: o navegador dobraria a linha no hífen."""
    return re.sub(r'\d{4}-\d{2}-\d{2}', r'<span class="data">\g<0></span>', texto)


def alerta_tls():
    """Aviso das telas enquanto o FTP aceita sessão sem criptografia: FTP_TLS_MODE 0 ou 1, ou usuário dispensado do TLS."""
    resto = t('Use só para equipamento antigo sem suporte a TLS, em rede interna isolada, e volte para '
              '<code>FTP_TLS_MODE=2</code> assim que puder.') + '</p>'
    if CFG['ftp_tls'] == '0':
        return ('<p class="aviso" role="alert">'
                + t('O FTP está <strong>sem TLS</strong> (<code>FTP_TLS_MODE=0</code>): '
                    'senhas e arquivos trafegam em texto puro e podem ser lidos por quem estiver na mesma rede.') + ' ' + resto)
    if CFG['ftp_tls'] == '1':
        return ('<p class="aviso" role="alert">'
                + t('O TLS do FTP está <strong>opcional</strong> (<code>FTP_TLS_MODE=1</code>): '
                    'quem entra sem TLS manda senha e arquivos em texto puro.') + ' ' + resto)
    marcados = sem_tls() if CFG['tls_excecoes'] else []
    if marcados:
        return ('<p class="aviso" role="alert">'
                + t('<strong>{quantos} usuário(s) entram no FTP sem TLS</strong> ({nomes}): a senha e os arquivos deles '
                    'trafegam em texto puro e podem ser lidos por quem estiver na mesma rede. Use só para equipamento antigo '
                    'sem suporte a TLS, em rede interna isolada, e volte a exigir o TLS em <a href="/usuarios">Usuários</a> '
                    'assim que puder.', quantos=len(marcados), nomes=e(', '.join(marcados))) + '</p>')
    return ''


def validade(info):
    dias = dias_restantes(info)
    if dias is None:
        return 'atencao', t('não foi possível ler o certificado')
    data = info['vence'].astimezone().strftime(idioma.formato_da_data())
    if dias < 0:
        return 'ruim', t('vencido em {data}', data=data)
    return ('atencao' if dias < 30 else 'bom'), t('válido até {data} ({dias} dias)', data=data, dias=dias)


def aviso_oculto():
    """A instalação está publicada e quem instalou pediu que a tela não avise (PAINEL_AVISO_EXPOSICAO=nao)."""
    return not CFG.get('aviso_exposicao', True) and bool(CFG.get('ip_publico') or CFG.get('proxies'))


def publicado():
    """A instalação aceita endereço público ou está atrás de proxy, e o aviso disso não foi ocultado."""
    return bool(CFG.get('ip_publico') or CFG.get('proxies')) and not aviso_oculto()


def aviso_rede():
    """Como esta instalação está publicada, para o administrador: começo da aba Segurança.

    Expor à internet é opção de quem instala. A tela de entrada não diz nada disso: quem ainda não entrou não fica
    sabendo como o painel está publicado. Com PAINEL_AVISO_EXPOSICAO=nao o aviso some também daqui, do menu e do
    rodapé: o estado continua nas linhas da aba Segurança e na saída do deploy.sh.
    """
    if aviso_oculto():
        return ''
    avisos = ''
    if CFG.get('ip_publico'):
        avisos += ('<p class="aviso">'
                   + t('Endereço público aceito (<code>REDE_PERMITIR_IP_PUBLICO=sim</code>), por opção de quem '
                       'instalou. FTP e painel na internet são alvo de varredura e de tentativa de senha o tempo todo: mantenha o '
                       'firewall do servidor liberando só os endereços dos equipamentos e de quem administra.') + '</p>')
    if CFG.get('proxies'):
        avisos += ('<p class="aviso">'
                   + t('Painel publicado por proxy ou túnel (<code>PAINEL_PROXY_CONFIAVEL</code>), por opção de '
                       'quem instalou. Quem chega à tela de entrada é decidido lá: restrinja o acesso no proxy ou no túnel. O FTP '
                       'não passa por ele.') + '</p>')
    return avisos


def cabeca(titulo, resumo, acao='', quieta=False):
    """Começo de toda aba do menu: o título, uma linha que diz o que a tela mostra e, à direita, a ação principal da
    tela. `titulo` é o nome da aba em português, como está em ABAS: sai aqui no idioma do pedido. `quieta` é a tela
    que se recarrega sozinha (Servidor com Atualizar sozinha): nela a transição entre páginas não pisca."""
    return (f'<div class="titulo{" quieta" if quieta else ""}"><div><h1 class="titulo-aba">{t(titulo)}</h1>'
            f'<p class="sub">{resumo}</p></div>{acao}</div>')


def vazio(colunas, desenho, titulo, texto):
    """Linha de uma tabela sem nada para mostrar: o que falta e quando passa a aparecer."""
    return (f'<tr class="vazio"><td colspan="{colunas}"><div>{icone(desenho)}<strong>{titulo}</strong>'
            f'<span class="suave">{texto}</span></div></td></tr>')


def menu_acoes(chave, nome, principal, outras):
    """Ações de uma linha de tabela: a principal à vista e as demais num menu que abre por cima da tela.

    O menu é um `popover` do próprio navegador: abre e fecha sem script (a CSP do painel não aceita script), fecha
    com Esc e com clique fora, e fica na camada de cima, sem ser cortado pela rolagem da tabela. Navegador sem
    `popover` mostra as ações em lista, logo abaixo do botão. `chave` deixa o identificador único na página."""
    if not outras:
        return principal
    alvo = f'acoes-{chave}'
    return (f'{principal} <button type="button" class="botao mais" popovertarget="{alvo}" '
            f'aria-label="{t("Mais ações de {nome}", nome=e(nome))}" title="{t("Mais ações")}">{icone("reticencias")}</button>'
            f'<div class="menu-acoes" id="{alvo}" popover>{outras}</div>')


def como(titulo, miolo):
    """Explicação longa de uma tela, recolhida: abre com um clique, sem script."""
    return f'<details class="como"><summary>{titulo}</summary>{miolo}</details>'


def troca_de_idioma(campo, valor):
    """Os botões de idioma, cada um com a bandeira e a sigla: um formulário pequeno, enviado por POST, que volta
    para a tela de onde saiu. `campo` é o
    token que vai junto: o `csrf` da sessão ou, na tela de entrada, o `token` do formulário dela."""
    botoes = ''.join(f'<button type="submit" name="idioma" value="{codigo}" lang="{da_lingua}" title="{nome}" '
                     f'aria-pressed="{"true" if codigo == idioma.atual() else "false"}">{bandeira(codigo)}{sigla}'
                     f'<span class="so-leitor"> {nome}</span></button>'
                     for codigo, (sigla, nome, da_lingua) in idioma.NOMES.items())
    return (f'<form class="idioma" method="post" action="/idioma"><input type="hidden" name="{campo}" value="{e(valor)}">'
            f'<div role="group" aria-label="{t("Idioma das telas")}">{botoes}</div></form>')


# Tema ➜ (desenho do botão, nome). A ordem é a dos botões.
TEMAS = (('claro', 'sol', N('Tema claro')), ('escuro', 'lua', N('Tema escuro')), ('auto', 'sistema', N('Tema do sistema')))
# Abas que ficam na barra do celular; as outras entram no "Mais". Em tela larga todas ficam no menu lateral.
PRINCIPAIS = ('/', '/usuarios', '/arquivos', '/servidor')
CURTO = {'/': N('Visão')}   # o nome curto da aba na barra do celular, quando o inteiro não cabe


def troca_de_tema(campo, valor):
    """Os botões de tema (sol, lua e o do sistema): um formulário pequeno, como o do idioma, que volta para a tela
    de onde saiu. Sem script, é ele que troca; com o vidro.js o tema muda na hora do clique e o mesmo POST segue."""
    botoes = ''.join(f'<button type="submit" name="tema" value="{codigo}" title="{t(nome)}" '
                     f'aria-pressed="{"true" if codigo == tema.atual() else "false"}">{icone(desenho)}'
                     f'<span class="so-leitor">{t(nome)}</span></button>'
                     for codigo, desenho, nome in TEMAS)
    return (f'<form class="tema" method="post" action="/tema"><input type="hidden" name="{campo}" value="{e(valor)}">'
            f'<div role="group" aria-label="{t("Tema das telas")}">{botoes}</div></form>')


def preferencias(campo, valor):
    """Idioma e tema, lado a lado: na tela de entrada. Dentro do painel cada um abre num menu da barra de cima."""
    return f'<div class="preferencias">{troca_de_idioma(campo, valor)}{troca_de_tema(campo, valor)}</div>'


def item_do_menu(caminho, desenho, rotulo, ativa, ordem, principal, sinal='', titulo='', rotulo_html='', curto=''):
    """Uma aba do menu lateral: o ícone, o nome e, quando o menu encolhe, a dica ao lado. `ordem` é o lugar dela no
    menu largo (o HTML põe as da barra do celular primeiro) e `principal`, se ela fica na barra do celular."""
    dica = rotulo
    nome = rotulo_html or e(rotulo)
    corto = f'<span class="curto" aria-hidden="true">{e(curto)}</span>' if curto else ''
    return (f'<a href="{caminho}"{f" title={chr(34)}{e(titulo)}{chr(34)}" if titulo else ""} '
            f'class="nav-item o{ordem}{" t" if principal else ""}"' + (' aria-current="page"' if caminho == ativa else '')
            + f'>{icone(desenho)}<span class="rotulo"><span class="cheio">{nome}</span>{corto}</span>{sinal}'
            f'<span class="dica" aria-hidden="true">{e(dica)}</span></a>')


def menu_lateral(sessao, ativa):
    """O menu lateral: a marca, as abas em grupos e o botão que recolhe. Em tela estreita é uma tab bar flutuante
    com as abas principais e o "Mais". Na lista do HTML vêm primeiro as da barra, depois as outras dentro do menu
    "Mais"; a classe `oN` devolve a ordem do menu largo."""
    admin = not sessao['usuario']
    grupos = GRUPOS if admin else (('', ABAS_SOENVIO if sessao['perfil'] == 'soenvio' else ABAS_USUARIO),)
    entradas = []     # (ordem, é grupo, html, principal)
    ordem = 0
    for grupo, abas in grupos:
        if grupo:
            entradas.append((ordem, True, f'<span class="nav-grupo o{ordem}">{t(grupo)}</span>', True))
            ordem += 1
        for caminho, desenho, rotulo in abas:
            if caminho == '/destinos' and not CFG.get('destinos'):
                continue   # PAINEL_DESTINOS=nao: a aba não existe
            # Instalação publicada: o administrador vê a marca na aba que explica, em qualquer tela em que estiver.
            # É um desenho, e não uma etiqueta escrita: cabe no menu estreito sem cortar.
            sinal = (f'<span class="sinal" title="{t("Esta instalação está publicada fora da rede privada: veja como nesta aba")}">'
                     f'{icone("alerta")}<span class="so-leitor"> {t("(instalação publicada)")}</span></span>'
                     ) if caminho == '/seguranca' and publicado() else ''
            principal = caminho in PRINCIPAIS if admin else True
            entradas.append((ordem, False, item_do_menu(caminho, desenho, t(rotulo), ativa, ordem, principal, sinal,
                                                        curto=t(CURTO[caminho]) if caminho in CURTO else ''), principal))
            ordem += 1
    # As pastas que o administrador liberou ao usuário do FTP, lidas da lista a cada tela: a retirada some daqui na hora.
    liberadas = {} if admin else pastas.do_usuario(sessao['usuario'])
    if liberadas:
        entradas.append((ordem, True, f'<span class="nav-grupo o{ordem}">{t("Pastas liberadas")}</span>', False))
        ordem += 1
    for pasta in sorted(liberadas):
        caminho = '/pastas/' + pastas.identificador(pasta)
        folha = pasta.rsplit('/', 1)[-1]
        entradas.append((ordem, False, item_do_menu(caminho, 'pasta', folha, ativa, ordem, False, titulo=pasta,
                                                    rotulo_html=f'<span class="nome-pasta">{e(folha)}</span>'), False))
        ordem += 1
    # Na lista do HTML vêm primeiro as da barra do celular (com o grupo "Sistema" entre Arquivos e Servidor, como no
    # menu largo) e, por último, o "Mais" com o resto.
    na_barra = [html for _, grupo, html, principal in entradas if principal]
    no_mais = [html for _, grupo, html, principal in entradas if not principal and not grupo]
    marcas = [html for _, grupo, html, principal in entradas if not principal and grupo]
    mais = (f'<div class="nav-extra" id="m-mais" popover aria-label="{t("Mais telas")}">{"".join(no_mais)}</div>'
            f'<button class="nav-item nav-mais" id="t-mais" type="button" popovertarget="m-mais" aria-label="{t("Mais telas")}">'
            f'{icone("reticencias")}<span class="rotulo"><span class="curto">{t("Mais")}</span></span></button>') if no_mais else ''
    return (f'<nav class="nav vidro" aria-label="{t("Abas do painel")}"><div class="nav-topo"><span class="marca-lado">'
            f'<img src="/marca/simbolo-64.png" alt="" width="36" height="36"><span class="rotulo"><span class="marca-nome">ALL SAFE<b>FTP</b></span></span></span></div>'
            f'<div class="nav-lista">{"".join(na_barra)}{"".join(marcas)}{mais}</div>'
            f'<div class="nav-rodape"><label class="recolher" for="recolher" title="{t("Recolher ou expandir a barra lateral")}">'
            f'{icone("recolher")}<span class="so-leitor">{t("Recolher ou expandir a barra lateral")}</span></label></div></nav>')


def alertas_do_sino():
    """O sino da barra de cima e o menu dele: só o que o painel leu agora. (botão, menu)"""
    itens = alertas.pedem_acao()
    pedem = sum(1 for item in itens if item['tom'] != 'bom')
    rotulo = tn(pedem, 'Alertas, {n} pede atenção', 'Alertas, {n} pedem atenção') if pedem else t('Alertas, nenhum')
    corpo = ''
    sinal = False
    for item in itens:
        if item['tom'] == 'bom' and not sinal and pedem:
            corpo += '<div class="menu-sep"></div>'
        sinal = sinal or item['tom'] == 'bom'
        corpo += (f'<a class="alerta-i" href="{item["link"]}">{icone(item["desenho"], classe="b" if item["tom"] == "bom" else "a")}'
                  f'<div><b>{e(item["titulo"])}</b><span class="d">{e(item["detalhe"])}</span></div></a>')
    if not itens:
        corpo = f'<p class="menu-t">{t("Nenhum alerta agora.")}</p>'
    botao = (f'<button class="btn-c" id="b-sino" type="button" popovertarget="m-sino" aria-label="{rotulo}">{icone("sino")}'
             + (f'<span class="sino-n" aria-hidden="true">{pedem}</span>' if pedem else '') + '</button>')
    menu = f'<div class="menu largo vidro" id="m-sino" popover aria-label="{t("Alertas")}"><p class="menu-t">{t("Alertas")}</p>{corpo}</div>'
    return botao, menu


def barra_de_cima(sessao, busca, pasta=''):
    """A barra de vidro no alto da tela: a busca (que filtra o que a tela lista), o estado do FTP, o sino, o tema, o
    idioma e o perfil com a saída. `busca` é o texto buscado, ou None na tela que não lista nada; `pasta`, a pasta
    aberta, para a busca continuar nela."""
    admin = not sessao['usuario']
    campo = ''
    if busca is not None:
        campo = ('<div class="busca-pop" id="m-busca" popover><form class="busca capsula vidro" role="search" '
                 f'action="" method="get">{icone("lupa")}'
                 + (f'<input type="hidden" name="pasta" value="{e(pasta)}">' if pasta else '')
                 + f'<input type="search" name="q" value="{e(busca)}" '
                 f'placeholder="{t("Buscar nesta tela")}" aria-label="{t("Buscar nesta tela")}" autocomplete="off" '
                 'spellcheck="false" maxlength="64"></form></div>')
    estado = sino = menu_sino = ''
    if admin:
        no_ar = ftp_no_ar()
        estado = (f'<a class="estado capsula vidro" href="/servidor" title="{t("Ver o servidor")}">'
                  f'<span class="ponto{"" if no_ar else " ruim"}" aria-hidden="true"></span>'
                  f'{t("FTP no ar") if no_ar else t("FTP fora do ar")}</a>')
        sino, menu_sino = alertas_do_sino()
    desenho_tema = {'claro': 'sol', 'escuro': 'lua'}.get(tema.atual(), 'sistema')
    nome, papel = (sessao['admin'], t('Administrador')) if admin else (sessao['usuario'], t('Usuário do FTP'))
    idiomas = idioma.NOMES[idioma.atual()][1]
    administradores = (f'<a class="menu-i" href="/administradores">{icone("usuarios")}{t("Administradores")}</a>'
                       '<div class="menu-sep"></div>') if admin else ''
    botoes = (f'<div class="capsula vidro">{sino}<button class="btn-c" id="b-tema" type="button" popovertarget="m-tema" '
              f'aria-label="{t("Tema das telas")}">{icone(desenho_tema)}</button>'
              f'<button class="btn-c" id="b-idioma" type="button" popovertarget="m-idioma" '
              f'aria-label="{t("Idioma das telas")}: {idiomas}">{icone("globo")}</button>'
              f'<button class="btn-c avatar" id="b-perfil" type="button" popovertarget="m-perfil" '
              f'aria-label="{e(nome)}, {papel}">{e(nome[:1].upper())}</button></div>')
    menus = (menu_sino
             + f'<div class="menu vidro" id="m-tema" popover aria-label="{t("Tema das telas")}">{troca_de_tema("csrf", sessao["csrf"])}</div>'
             + f'<div class="menu vidro" id="m-idioma" popover aria-label="{t("Idioma das telas")}">{troca_de_idioma("csrf", sessao["csrf"])}</div>'
             + f'<div class="menu vidro" id="m-perfil" popover aria-label="{e(nome)}"><p class="menu-quem"><span class="quem">{e(nome)}<span>{papel}</span></span></p>'
               f'{administradores}<form class="sair" method="post" action="/sair">'
               f'<input type="hidden" name="csrf" value="{e(sessao["csrf"])}">'
               f'<button class="menu-i" type="submit">{icone("sair")}{t("Sair")}</button></form></div>')
    abrir = (f'<button class="busca-abrir vidro" id="b-busca" type="button" popovertarget="m-busca" '
             f'aria-label="{t("Buscar nesta tela")}">{icone("lupa")}</button>') if busca is not None else ''
    return (f'<div class="borda" aria-hidden="true"></div><div class="borda-baixo" aria-hidden="true"></div>'
            f'<header class="barra">{campo}{estado}{botoes}</header>{menus}{abrir}\n')


def pagina(titulo, miolo, sessao=None, ativa='', porta=False, busca=None, pasta=''):
    """Moldura de toda tela. `porta` é a tela de entrada: sem o menu, com a marca dentro dela. `titulo` já vem no
    idioma do pedido. `busca` é o texto da busca da barra de cima, para a tela que lista algo (None: sem busca).

    Com sessão, o corpo leva `com-menu`: o menu lateral flutuante (tab bar no celular) e a barra de vidro no alto.
    Tela de recusa sem sessão fica só com a marca em cima.
    """
    topo = ''
    if sessao and not porta:
        topo = menu_lateral(sessao, ativa) + '\n' + barra_de_cima(sessao, busca, pasta)
    elif not porta:
        topo = ('<header class="solta"><span class="marca-topo"><img src="/marca/simbolo-64.png" alt="" width="28" '
                'height="28">ALL SAFE FTP</span></header>\n')
    # Como a instalação está publicada só vai ao rodapé do administrador: quem não entrou e o usuário do FTP não leem.
    rede = ''
    if not (CFG.get('ip_publico') or CFG.get('proxies')):
        rede = ' · ' + t('só para rede privada, atrás de firewall')
    elif sessao and not sessao['usuario'] and not aviso_oculto():
        rede = ' · ' + ' · '.join(filter(None, (t('endereço público aceito: confira o firewall') if CFG.get('ip_publico') else '',
                                                 t('painel publicado por proxy ou túnel') if CFG.get('proxies') else '')))
    corpo = f"""<a class="pular" href="#conteudo">{t('Pular para o conteúdo')}</a>
{topo}<main id="conteudo">
{miolo}
<footer>
<p>allsafe-ftp-stack v{e(CFG.get('versao', '?'))}{rede}</p>
<p class="autoria">{t('Desenvolvido pela')} {AUTORIA}</p>
</footer>
</main>
"""
    # Tema escolhido no navegador: o claro e o escuro valem por cima do sistema; o automático segue o sistema.
    escolhido = tema.atual()
    marca_tema = f' data-tema="{escolhido}"' if escolhido != 'auto' else ''
    cores = {'claro': '<meta name="color-scheme" content="light">\n<meta name="theme-color" content="#cdccca">',
             'escuro': '<meta name="color-scheme" content="dark">\n<meta name="theme-color" content="#222224">'}.get(
        escolhido, '<meta name="color-scheme" content="light dark">\n'
                   '<meta name="theme-color" content="#cdccca" media="(prefers-color-scheme: light)">\n'
                   '<meta name="theme-color" content="#222224" media="(prefers-color-scheme: dark)">')
    versao_do_script = '?v=' + CFG['vidro'] if CFG.get('vidro') else ''
    seletor = '<input class="recolher-estado" type="checkbox" id="recolher" aria-label="' + t('Recolher a barra lateral') + '">\n' \
        if sessao and not porta else ''
    return f"""<!doctype html>
<html lang="{idioma.da_pagina()}"{marca_tema}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow">
{cores}
<title>{e(titulo)} · ALL SAFE FTP</title>
<link rel="icon" href="/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="icon" href="/marca/icone-32.png" type="image/png" sizes="32x32">
<link rel="icon" href="/marca/icone-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/marca/apple-touch-icon.png">
<link rel="stylesheet" href="/estilo.css{'?v=' + CFG['estilo'] if CFG.get('estilo') else ''}">
<script src="/vidro.js{versao_do_script}" defer></script>
</head>
<body{' class="app porta"' if porta else ' class="app com-menu"' if sessao else ' class="app"'}>
{seletor}<div class="papel" aria-hidden="true"><div class="circuito"><i></i></div></div>
{corpo}{desenhos(corpo)}
</body>
</html>
"""
