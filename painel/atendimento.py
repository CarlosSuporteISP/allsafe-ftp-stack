# SPDX-License-Identifier: Apache-2.0
"""Atendimento HTTP atrás do nginx: o soquete Unix, as conferências de todo pedido e o roteamento."""
import hmac
import http.server
import ipaddress
import os
import re
import socket
import socketserver
import sys
import threading
import time
import urllib.parse

import administradores
import conta_ftp
import entrada
import envio
import idioma
import pastas
import tema
from auditoria import auditar, limpo
from config import (BLOCO_ARQUIVO, CFG, CONEXOES_MAX, CORPO_MAX, CORPO_REMOTO_MAX, ENVIO_FOLGA, ESCOAR_MAX, ESCOAR_PRAZO, GID_NGINX, TEMPO_CONEXAO,
                    VALIDADE_CONTATO, privado)
from enderecos import bloqueado as endereco_bloqueado, endereco_de
from estado import usuarios
from idioma import t
from pagina import e, pagina, tamanho
from rotas import ROTAS, ROTAS_DE_ENVIO, ROTAS_LONGAS, ROTAS_USUARIO
from sessao import buscar_sessao, encerrar_sessao, trocar_idioma

# Outra pasta liberada a um usuário do FTP: /pastas/<identificador>, com a mesma ação que viria depois de /meus-arquivos.
AREA = re.compile(r'/pastas/([0-9a-f]{16})(/[a-z]+)?')
CABECALHOS = (
    ('Content-Security-Policy', "default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; "
                                "script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"),
    ('X-Frame-Options', 'DENY'),
    ('X-Content-Type-Options', 'nosniff'),
    ('Referrer-Policy', 'same-origin'),
    ('Strict-Transport-Security', 'max-age=31536000'),
    ('Cross-Origin-Opener-Policy', 'same-origin'),
    ('Cross-Origin-Resource-Policy', 'same-origin'),
    ('Permissions-Policy', 'camera=(), geolocation=(), microphone=()'),
    ('Cache-Control', 'no-store'),
)


def security_txt():
    """Texto de /.well-known/security.txt (RFC 9116), ou None sem SEGURANCA_CONTATO_EMAIL. Sai da configuração em
    vigor a cada pedido, com a validade contada de agora: não fica vencido nem diferente do `.env`."""
    if not CFG['contato_seguranca']:
        return None
    expira = time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(time.time() + VALIDADE_CONTATO * 86400))
    return f'Contact: mailto:{CFG["contato_seguranca"]}\nExpires: {expira}\nPreferred-Languages: pt-BR\n'


class Servidor(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    """HTTP em soquete Unix: quem fecha o TLS e fala com a rede é o nginx."""
    daemon_threads = True
    request_queue_size = CONEXOES_MAX

    def __init__(self, caminho, tratador):
        try:
            os.unlink(caminho)
        except FileNotFoundError:
            pass
        # O soquete nasce fechado e só então é aberto para o grupo do nginx: ninguém mais conecta.
        antiga = os.umask(0o177)
        try:
            super().__init__(caminho, tratador)
        finally:
            os.umask(antiga)
        os.chown(caminho, 0, GID_NGINX)
        os.chmod(caminho, 0o660)
        self.vagas = threading.BoundedSemaphore(CONEXOES_MAX)

    def process_request(self, request, client_address):
        if not self.vagas.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.vagas.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.vagas.release()

    def handle_error(self, request, client_address):
        erro = sys.exc_info()[1]
        if not isinstance(erro, OSError):
            print(f'erro ao atender um pedido: {type(erro).__name__}', file=sys.stderr, flush=True)


class Painel(http.server.BaseHTTPRequestHandler):
    server_version = 'painel'
    sys_version = ''
    protocol_version = 'HTTP/1.1'
    timeout = TEMPO_CONEXAO
    error_content_type = 'text/plain; charset=utf-8'
    error_message_format = '%(code)d %(message)s\n'

    def version_string(self):
        return 'painel'

    def log_message(self, formato, *valores):
        pass

    def end_headers(self):
        for nome, valor in CABECALHOS:
            self.send_header(nome, valor)
        self.send_header('Connection', 'close')
        super().end_headers()

    def do_GET(self):
        self.tratar('GET')

    def do_POST(self):
        self.tratar('POST')
        self.escoar()

    def do_HEAD(self):
        # RFC 9110, seção 9.3.2: a resposta que o GET daria, com os mesmos cabeçalhos e sem o corpo.
        self.tratar('GET')

    # ------------------------------------------------------------ respostas

    def enviar(self, codigo, corpo, tipo='text/html; charset=utf-8', extras=()):
        dados = corpo.encode() if isinstance(corpo, str) else corpo
        self.send_response(codigo)
        self.send_header('Content-Type', tipo)
        self.send_header('Content-Length', str(len(dados)))
        for nome, valor in extras:
            self.send_header(nome, valor)
        self.end_headers()
        if self.command != 'HEAD':
            self.wfile.write(dados)
        if self.caminho != '/saude':
            print(f'{self.ip} {self.command} {limpo(self.caminho)} {codigo}', flush=True)

    def enviar_arquivo(self, arquivo, total, extras=(), taxa=0):
        """Entrega um arquivo já aberto, em blocos, sem carregá-lo na memória. Devolve quantos bytes saíram.
        No HEAD saem só os cabeçalhos, com o tamanho do arquivo. `taxa`, em KB por segundo, segura a entrega
        no ritmo do limite do usuário: o bloco encolhe para caber em um segundo; 0 = sem teto."""
        self.send_response(200)
        self.send_header('Content-Type', 'application/octet-stream')
        self.send_header('Content-Length', str(total))
        self.send_header('Accept-Ranges', 'none')
        for nome, valor in extras:
            self.send_header(nome, valor)
        self.end_headers()
        enviados = 0
        por_vez = min(BLOCO_ARQUIVO, taxa * 1024) if taxa else BLOCO_ARQUIVO
        inicio = time.monotonic()
        try:
            while self.command != 'HEAD' and enviados < total:
                bloco = arquivo.read(min(por_vez, total - enviados))
                if not bloco:
                    break
                self.wfile.write(bloco)
                enviados += len(bloco)
                if taxa and enviados < total:
                    time.sleep(max(0.0, enviados / (taxa * 1024) - (time.monotonic() - inicio)))
        except OSError:  # quem baixava fechou a conexão, ou o arquivo deixou de ser lido
            pass
        print(f'{self.ip} {self.command} {limpo(self.caminho)} 200 {enviados}/{total} bytes', flush=True)
        return enviados

    def redirecionar(self, destino, extras=()):
        self.enviar(303, '', extras=(('Location', destino),) + tuple(extras))

    def recusar(self, codigo, texto):
        self.enviar(codigo, pagina(t('Pedido recusado'), f'<section class="cartao"><h1>{t("Pedido recusado")}</h1><p>{e(texto)}</p>'
                                   f'<p><a href="/">{t("Voltar ao painel")}</a></p></section>'))

    # ------------------------------------------------------------ conferências antes de qualquer tela

    def rede_permitida(self):
        try:
            ip = ipaddress.ip_address(self.ip)
        except ValueError:
            return False
        return ip.is_loopback or any(ip in rede for rede in CFG['redes'])

    def host_valido(self):
        host = self.headers.get('Host', '').lower()
        if host.startswith('['):
            # IPv6 vem entre colchetes, com ou sem porta, e só é aceito com REDE_IPV6=sim.
            nome, separador, porta = host[1:].partition(']')
            if not separador or '%' in nome or (porta and not (porta[0] == ':' and porta[1:].isdigit())):
                return False
            try:
                ip = ipaddress.IPv6Address(nome)
            except ValueError:
                return False
            return CFG['ipv6'] and (CFG['ip_publico'] or privado(ip))
        nome, separador, porta = host.partition(':')
        if separador and not porta.isdigit():
            return False
        if nome and nome in ('localhost', CFG['cert_cn']):
            return True
        try:
            ip = ipaddress.ip_address(nome)
        except ValueError:
            return False
        # Endereço IP no lugar do nome não serve a ataque de troca de DNS: com IP público aceito, vale qualquer IPv4.
        return ip.version == 4 and (CFG['ip_publico'] or privado(ip))

    def origem_valida(self):
        esperado = 'https://' + self.headers.get('Host', '')
        origem = self.headers.get('Origin')
        if origem is not None:
            return origem == esperado
        referencia = self.headers.get('Referer', '')
        return referencia.startswith(esperado + '/')

    def token_do_cookie(self, cookie='__Host-sessao'):
        for parte in self.headers.get('Cookie', '').split(';'):
            nome, _, valor = parte.strip().partition('=')
            if nome == cookie and re.fullmatch(r'[A-Za-z0-9_-]{20,100}', valor):
                return valor
        return None

    def ler_formulario(self, maximo=CORPO_MAX, campos_max=16):
        """Devolve o formulário como dicionário, ou None depois de já ter respondido com o erro."""
        comprimento = self.headers.get('Content-Length', '')
        if not comprimento.isdigit():
            self.recusar(411, t('Envio sem tamanho declarado.'))
            return None
        if int(comprimento) > maximo:
            self.recusar(413, t('Envio grande demais.'))
            return None
        if self.headers.get('Content-Type', '').split(';')[0].strip().lower() != 'application/x-www-form-urlencoded':
            self.recusar(415, t('Formato de envio não aceito.'))
            return None
        try:
            campos = urllib.parse.parse_qs(self.rfile.read(int(comprimento)).decode('utf-8'),
                                           keep_blank_values=True, max_num_fields=campos_max, strict_parsing=False)
        except (ValueError, UnicodeDecodeError):
            self.recusar(400, t('Envio malformado.'))
            return None
        return {nome: valores[0] for nome, valores in campos.items()}

    def ler_envio(self):
        """Envio de arquivo: confere o tamanho e o formato, lê os campos de texto e deixa o corpo parado no começo
        do arquivo, em self.corpo, para a rota gravar. Devolve os campos, ou None depois de já ter respondido com
        o erro. A origem, a sessão e o token do formulário são conferidos antes de o arquivo ser lido."""
        comprimento = self.headers.get('Content-Length', '')
        declarado = comprimento.isascii() and comprimento.isdigit() and len(comprimento) <= 15
        # Sem sessão, a resposta é a de qualquer rota sem sessão, antes de olhar o tamanho e o formato do que veio:
        # quem não entrou não fica sabendo o que o envio aceita. O corpo fica só para ser escoado.
        token = self.token_do_cookie()
        if not (token and buscar_sessao(token, self.ip, renovar=False)):
            if declarado:
                self.corpo = envio.Corpo(self.rfile, int(comprimento), '-', self.connection)
            self.redirecionar('/entrar')
            return None
        if not declarado:
            self.recusar(411, t('Envio sem tamanho declarado.'))
            return None
        if int(comprimento) > CFG['envio_max'] + ENVIO_FOLGA:
            self.recusar(413, t('Arquivo grande demais: o painel recebe até {maximo} por arquivo.', maximo=tamanho(CFG['envio_max'])))
            return None
        limite = envio.limite_de(self.headers.get('Content-Type', ''))
        if limite is None:
            self.recusar(415, t('Formato de envio não aceito.'))
            return None
        self.corpo = envio.Corpo(self.rfile, int(comprimento), limite, self.connection)
        try:
            return self.corpo.campos()
        except envio.Malformado:
            self.recusar(400, t('Envio malformado.'))
            return None

    def escoar(self):
        """Envio de arquivo respondido antes de o corpo chegar inteiro (recusa, nome repetido, sem vaga): a resposta
        já saiu, e o painel fecha o lado dele de escrita e ainda lê um pouco do que o nginx está mandando. Fechar
        de uma vez faria o nginx trocar a resposta por um erro de proxy."""
        corpo = getattr(self, 'corpo', None)
        if corpo is None or corpo.resta <= 0:
            return
        try:
            self.wfile.flush()
            self.connection.shutdown(socket.SHUT_WR)
            self.connection.settimeout(ESCOAR_PRAZO)
        except OSError:
            return
        corpo.escoar(ESCOAR_PRAZO, ESCOAR_MAX)

    # ------------------------------------------------------------ papel e pasta de cada pedido

    def rota_do_pedido(self, sessao, metodo, caminho):
        """(função que responde, sessão que ela recebe); a função é None quando o caminho não existe para quem pede.
        Cada papel tem a tabela dele: para o usuário do FTP, as telas de administração não existem, nem as ações
        que o perfil dele não tem. Em /pastas/<identificador>, outra pasta que o administrador liberou a ele, a
        liberação é lida da lista neste pedido, pelo usuário da sessão, e as ações são as do perfil de mesmo nome da
        permissão, presas àquela pasta: a função recebe a sessão com a pasta e a permissão no lugar das do
        cadastro. O que chega no endereço só escolhe entre as pastas que ele já tem."""
        if not sessao['usuario']:
            return ROTAS.get((metodo, caminho)), sessao
        area = AREA.fullmatch(caminho)
        if not area:
            return ROTAS_USUARIO[sessao['perfil']].get((metodo, caminho)), sessao
        liberada = pastas.da_area(sessao['usuario'], area.group(1))
        if liberada is None:
            return None, sessao
        pasta, permissao = liberada
        return (ROTAS_USUARIO[permissao].get((metodo, '/meus-arquivos' + (area.group(2) or ''))),
                dict(sessao, pasta=pasta, perfil=permissao, area=area.group(1)))

    # ------------------------------------------------------------ idioma das telas

    def tela_de_origem(self, sessao):
        """Caminho da tela que enviou o formulário, se ela é uma tela do papel da sessão; senão, o começo do painel.
        O destino sai só do caminho e da consulta do Referer, e o caminho tem de estar na tabela de rotas: o pedido
        não leva o navegador para outro lugar."""
        try:
            url = urllib.parse.urlsplit(self.headers.get('Referer', ''))
            consulta = [(n, v) for n, v in urllib.parse.parse_qsl(url.query, max_num_fields=5) if n != 'm']
        except ValueError:
            return '/'
        if self.rota_do_pedido(sessao, 'GET', url.path)[0] is None:
            return '/'
        return url.path + ('?' + urllib.parse.urlencode(consulta) if consulta else '')

    def escolher_idioma(self, sessao, formulario):
        """A conta da sessão troca o idioma das telas: a escolha é gravada, vale para todas as sessões dela e o
        navegador volta para a tela em que estava."""
        novo = formulario.get('idioma', '')
        if novo not in idioma.IDIOMAS:
            return self.recusar(400, t('Idioma não aceito.'))
        conta = ('usuario', sessao['usuario']) if sessao['usuario'] else ('admin', sessao['admin'])
        contas = {('admin', nome) for nome in administradores.ler()} | {('usuario', nome) for nome in usuarios()} | {conta}
        if not idioma.escolher(*conta, novo, contas):
            return self.recusar(500, t('Não foi possível gravar o idioma.'))
        trocar_idioma(sessao, novo)
        return self.redirecionar(self.tela_de_origem(sessao), (('Set-Cookie', idioma.cookie(novo)),))

    def escolher_tema(self, sessao, formulario):
        """Troca o tema das telas: só o navegador guarda a escolha, e ele volta para a tela em que estava."""
        novo = formulario.get('tema', '')
        if novo not in tema.TEMAS:
            return self.recusar(400, t('Tema não aceito.'))
        return self.redirecionar(self.tela_de_origem(sessao), (('Set-Cookie', tema.cookie(novo)),))

    # ------------------------------------------------------------ roteamento

    def tratar(self, metodo):
        # Antes da entrada o idioma é o que o navegador guardou; com sessão, passa a ser o da conta.
        idioma.usar(idioma.do_cookie(self.headers.get('Cookie', '')))
        # O tema é sempre o que o navegador guardou, antes e depois da entrada.
        tema.usar(tema.do_cookie(self.headers.get('Cookie', '')))
        url = urllib.parse.urlsplit(self.path)
        self.caminho = url.path
        try:
            consulta = {n: v[0] for n, v in urllib.parse.parse_qs(url.query, max_num_fields=5).items()}
        except ValueError:
            consulta = {}

        # Quem abriu a conexão é o que o nginx viu: ele sempre sobrescreve X-Real-IP. Pedido sem o
        # cabeçalho, com mais de um ou com valor que não é IP não veio pelo nginx e é recusado.
        enderecos = self.headers.get_all('X-Real-IP') or []
        self.ip = enderecos[0].strip() if len(enderecos) == 1 else ''
        conexao = endereco_de(self.ip)
        if conexao is None:
            self.ip = '-'
            return self.enviar(400, t('pedido sem o endereço do cliente') + '\n', 'text/plain; charset=utf-8')
        # Daqui em diante o endereço tem uma escrita só: é ela que conta as falhas, prende a sessão e dá nome ao bloqueio.
        self.ip = str(conexao)

        if not self.rede_permitida():
            auditar(self.ip, 'recusa_rede')
            return self.enviar(403, t('cliente fora das redes permitidas') + '\n', 'text/plain; charset=utf-8')
        # Painel publicado por proxy ou túnel (PAINEL_PROXY_CONFIAVEL): só quando a conexão vem de um deles o
        # endereço do cliente é o que o proxy informou, já escolhido pelo nginx. Daqui em diante é esse endereço
        # que conta as falhas de entrada, prende a sessão e vai para a auditoria. Valor que não é IP não é usado.
        if conexao in CFG['proxies']:
            informados = self.headers.get_all('X-Cliente-IP') or []
            informado = endereco_de(informados[0].strip()) if len(informados) == 1 else None
            if informado is not None:
                self.ip = str(informado)
        # Endereço bloqueado por errar usuário e senha demais, no FTP ou aqui: nenhum pedido dele é atendido, nem
        # com sessão aberta. Quem libera é outro administrador, na aba Bloqueios, ou o manage-user.sh no servidor.
        if endereco_bloqueado(self.ip):
            auditar(self.ip, 'recusa_endereco')
            return self.enviar(403, t('endereço bloqueado por excesso de erros de usuário e senha') + '\n', 'text/plain; charset=utf-8')
        if not self.host_valido():
            auditar(self.ip, 'recusa_host', f'host={limpo(self.headers.get("Host", ""))}')
            return self.enviar(400, t('endereço não aceito') + '\n', 'text/plain; charset=utf-8')

        if metodo == 'GET' and self.caminho == '/saude':
            return self.enviar(200, 'ok\n', 'text/plain; charset=utf-8')
        if metodo == 'GET' and self.caminho == '/.well-known/security.txt':
            texto = security_txt()
            return self.enviar(200 if texto else 404, texto or t('contato de segurança não configurado') + '\n', 'text/plain; charset=utf-8')

        formulario = {}
        self.corpo = None
        if metodo == 'POST':
            area = AREA.fullmatch(self.caminho)
            de_envio = ('/meus-arquivos' + (area.group(2) or '') if area else self.caminho) in ROTAS_DE_ENVIO
            formulario = (self.ler_envio() if de_envio else
                          self.ler_formulario(CORPO_REMOTO_MAX, 24) if self.caminho in ROTAS_LONGAS else self.ler_formulario())
            if formulario is None:
                return None
            if not self.origem_valida():
                auditar(self.ip, 'recusa_origem', f'caminho={limpo(self.caminho)}')
                return self.recusar(403, t('O envio não partiu deste painel.'))

        if self.caminho == '/entrar':
            return entrada.entrar(self, metodo, formulario)
        if self.caminho == '/entrar/codigo':
            return entrada.codigo(self, metodo, formulario)
        if self.caminho == '/entrar/cadastro':
            return entrada.cadastro(self, metodo, formulario)

        token = self.token_do_cookie()
        # Atualização automática da aba Servidor: quem pede é o navegador, sozinho, e isso não conta como uso da sessão.
        sozinho = metodo == 'GET' and self.caminho == '/servidor' and consulta.get('auto') == '1'
        sessao = buscar_sessao(token, self.ip, renovar=not sozinho) if token else None
        if sessao is None:
            if metodo == 'POST' and self.caminho == '/idioma':
                return entrada.idioma_da_entrada(self, formulario)
            if metodo == 'POST' and self.caminho == '/tema':
                return entrada.tema_da_entrada(self, formulario)
            return self.redirecionar('/entrar')
        idioma.usar(sessao['idioma'])
        if sessao['usuario']:
            motivo = conta_ftp.motivo_do_fim(sessao)
            if motivo:
                encerrar_sessao(token)
                auditar(self.ip, 'sessao_encerrada', f'usuario={sessao["usuario"]} motivo={motivo}')
                return self.redirecionar('/entrar', (('Set-Cookie', entrada.COOKIE_VAZIO),))
        if metodo == 'POST' and not hmac.compare_digest(formulario.get('csrf', ''), sessao['csrf']):
            auditar(self.ip, 'recusa_csrf', f'caminho={limpo(self.caminho)}')
            return self.recusar(403, t('Formulário sem token válido. Abra a página de novo e repita.'))

        if metodo == 'POST' and self.caminho == '/idioma':
            return self.escolher_idioma(sessao, formulario)
        if metodo == 'POST' and self.caminho == '/tema':
            return self.escolher_tema(sessao, formulario)

        rota, vista = self.rota_do_pedido(sessao, metodo, self.caminho)
        if rota is None:
            if sessao['usuario'] and AREA.fullmatch(self.caminho):
                # Pasta que não está liberada a ele, ou ação que a permissão dele naquela pasta não tem.
                if vista is sessao:
                    auditar(self.ip, 'recusa_pasta', f'usuario={sessao["usuario"]} caminho={limpo(self.caminho)}')
                else:
                    auditar(self.ip, 'recusa_papel', f'usuario={sessao["usuario"]} caminho={limpo(self.caminho)} '
                                                     f'perfil={vista["perfil"]}')
            elif sessao['usuario'] and ((metodo, self.caminho) in ROTAS or (metodo, self.caminho) in ROTAS_USUARIO['completo']):
                auditar(self.ip, 'recusa_papel', f'usuario={sessao["usuario"]} caminho={limpo(self.caminho)} '
                                                 f'perfil={sessao["perfil"]}')
            return self.enviar(404, pagina(t('Não encontrado'), f'<section class="cartao"><h1>{t("Página não encontrada")}</h1>'
                                           f'<p><a href="/">{t("Voltar ao painel")}</a></p></section>', sessao))
        return rota(self, vista, consulta, formulario, token)
