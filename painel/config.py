# SPDX-License-Identifier: Apache-2.0
"""Configuração do painel: caminhos, limites e o que vem do ambiente do container."""
import ipaddress
import os
import re
import sys

from idioma import N
from saude import ARQ_SOQUETE

# O soquete Unix (ARQ_SOQUETE, no saude.py) fica na pasta que o painel divide com o nginx; o grupo é o do nginx (alvo `nginx` do Dockerfile).
GID_NGINX = 10001
RAIZ = os.path.dirname(os.path.abspath(__file__))
ARQ_HASH = '/run/secrets/painel_admin_inicial_senha_hash'
ARQ_ADMINS = '/painel/administradores'
ARQ_CERT = '/painel/tls/painel-cert.pem'
ARQ_AUDITORIA = '/painel/auditoria.log'
ARQ_USUARIOS = '/auth/pureftpd.passwd'
ARQ_CERT_FTP = '/auth/ftp-cert.pem'
ARQ_SEM_TLS = '/auth/sem-tls.lista'   # quem entra sem TLS com o TLS por usuário valendo; quem grava é o allsafe-ftp-user
ARQ_LIMITES = '/auth/limites.lista'   # limites por usuário que o painel aplica; quem grava é o allsafe-ftp-user
ARQ_PASTAS = '/auth/pastas.lista'     # outras pastas de cada usuário no painel; quem grava é o allsafe-ftp-user
ARQ_REDE = '/auth/rede.estado'        # contadores de rede do container do ftp, para a aba Servidor; quem grava é o vigia do ftp
# Recursos (processador, memória e processos) que cada container lê do próprio cgroup e publica para a aba Servidor.
ARQ_RECURSOS_FTP = '/auth/recursos.estado'              # quem grava é o vigia do ftp
ARQ_RECURSOS_NGINX = '/nginx/estado/recursos.estado'    # quem grava é o nginx, na única pasta em que ele escreve
PASTA_BLOQUEIOS = '/auth/bloqueios'   # bloqueios por tentativa no FTP, um arquivo por usuário e endereço; quem grava é o vigia do ftp
# Bloqueios por endereço, um arquivo por endereço: valem no FTP e no painel; gravam o vigia do ftp e o allsafe-ftp-user
PASTA_ENDERECOS = '/auth/enderecos'
PASTA_PREFIXOS = '/auth/prefixos'
PASTA_CHEGADAS = '/auth/chegadas'     # anúncios de arquivo que acabou de chegar pelo FTP; quem grava é o vigia do ftp
CMD_USUARIO = '/usr/local/sbin/allsafe-ftp-user'
# Destinos de fora (S3 e bot do Telegram): a configuração e o andamento ficam com o painel; os segredos, um por
# arquivo, na pasta que vem de SECRETS_DIR/destinos, no host.
PASTA_DESTINOS = '/painel/destinos'
PASTA_SEGREDOS = '/segredos'
# Segundo fator da entrada (fator.py): quem está com ele ligado fica com os dados do painel e entra na cópia de
# segurança; o segredo de cada um, um por arquivo, na pasta que vem de SECRETS_DIR/segundo-fator, no host.
ARQ_FATOR = '/painel/segundo-fator'
PASTA_FATOR = '/segundo-fator'
PASTA_DADOS = '/data'

# Mesma regra de nome do allsafe-ftp-user; aqui ela só antecipa a mensagem de erro. Vale também para administrador.
NOME = re.compile(r'[a-z_][a-z0-9_-]{0,31}')
# Pasta de um usuário, dentro da pasta dos dados: até 4 níveis. Nenhum nível começa com ponto, então `.` e `..`
# não passam. É a mesma regra do allsafe-ftp-user, que é quem decide; aqui ela antecipa a mensagem de erro.
NIVEL = re.compile(r'[A-Za-z0-9_][A-Za-z0-9._-]{0,63}')
PASTA = re.compile(r'[A-Za-z0-9_][A-Za-z0-9._-]{0,63}(?:/[A-Za-z0-9_][A-Za-z0-9._-]{0,63}){0,3}')
# Contato de segurança (SEGURANCA_CONTATO_EMAIL): um endereço de e-mail só, que cabe em um `mailto:` sem codificação.
EMAIL = re.compile(r'[A-Za-z0-9._+-]{1,64}@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,24}')
# Endereço de um serviço de fora: só HTTPS, nome ou IPv4 em minúsculas, porta opcional, sem caminho.
ENDERECO_HTTPS = re.compile(r'https://([a-z0-9](?:[a-z0-9.-]{0,251}[a-z0-9])?)(?::([0-9]{1,5}))?')
DONO_DADOS = 'ftpdata'      # usuário do sistema dono das pastas e dos arquivos do FTP
PRIVADAS = [ipaddress.ip_network(r) for r in ('127.0.0.0/8', '10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')]
# No IPv6, privado é o ::1 e a faixa local única; o global (2000::/3) é o "público" de REDE_PERMITIR_IP_PUBLICO.
PRIVADAS6 = [ipaddress.ip_network(r) for r in ('::1/128', 'fc00::/7')]
GLOBAL6 = ipaddress.ip_network('2000::/3')

CORPO_MAX = 8192            # bytes de um envio de formulário
CORPO_REMOTO_MAX = 32768    # bytes do formulário do remoto do rclone, que leva chave privada e token
TEMPO_CONEXAO = 15          # segundos por conexão
CONEXOES_MAX = 32
DOWNLOADS_MAX = 8           # arquivos entregues ao mesmo tempo; o resto das conexões fica para as telas
BLOCO_ARQUIVO = 64 * 1024   # bytes lidos e enviados por vez em um download, e recebidos por vez em um envio
ENVIOS_MAX = 4              # arquivos recebidos ao mesmo tempo pelo painel; cada usuário do FTP envia um por vez
ENVIO_FOLGA = 1024 * 1024   # bytes além de PAINEL_ENVIO_MAX_MB aceitos no corpo: os campos e as marcas do formulário
ESCOAR_MAX = 16 * 1024 * 1024  # bytes de um envio recusado que o painel ainda lê depois de responder...
ESCOAR_PRAZO = 5            # ...e por quantos segundos
LISTA_MAX = 2000            # itens mostrados por pasta na aba Arquivos
APAGAR_MAX = 50000          # itens apagados por pedido na aba Arquivos; pasta maior é apagada em mais de um pedido
APAGAR_PRAZO = 20           # segundos por pedido de apagar: abaixo do tempo que o nginx espera pelo painel
APAGAR_NIVEIS = 64          # pastas uma dentro da outra que o painel desce para apagar
FALHAS_MAX = 5              # falhas de entrada por IP...
JANELA_FALHAS = 15 * 60     # ...nesta janela, em segundos
FATOR_ERROS_MAX = 10        # códigos do segundo fator recusados por conta, de qualquer endereço, na mesma janela
VALIDADE_ETAPA = 5 * 60     # segundos entre a senha aceita e o código do segundo fator
VALIDADE_CADASTRO = 10 * 60 # segundos entre a senha aceita e o primeiro código de quem cadastra o fator na entrada
ETAPAS_MAX = 200            # entradas à espera do código ao mesmo tempo
SESSAO_ABSOLUTA = 12 * 3600 # a sessão acaba neste prazo, com ou sem uso; é também o teto de PAINEL_SESSAO_MINUTOS
SESSOES_MAX = 50
SESSOES_POR_USUARIO = 3     # sessões de um mesmo usuário do FTP; a mais antiga sai quando entra a quarta
DOWNLOADS_POR_USUARIO = 2   # arquivos que um usuário do FTP baixa ao mesmo tempo, quando ele não tem limite próprio
CONFERENCIAS_FTP = 2        # senhas conferidas no servidor FTP ao mesmo tempo (ele limita as conexões por IP)
ESPERA_FTP = 5              # segundos de espera pela vez de conferir
TEMPO_FTP = 15              # segundos por etapa da conferência: o servidor FTP leva de 3 a 6 s a mais para recusar uma senha
ADMINS_MAX = 20
VALIDADE_FORMULARIO = 15 * 60
VALIDADE_CONTATO = 90       # dias de validade (Expires) do security.txt, contados do pedido
AUDITORIA_MAX = 1024 * 1024
SENHA_MIN, SENHA_MAX = 12, 128

SCRYPT_LOG_N, SCRYPT_R, SCRYPT_P = 15, 8, 1
SCRYPT_MAXMEM = 128 * 1024 * 1024


def falha(texto):
    print(f'FALHA: {texto}', file=sys.stderr, flush=True)
    sys.exit(1)


def privado(ip):
    return any(ip in rede for rede in (PRIVADAS if ip.version == 4 else PRIVADAS6))


def rede_privada(rede):
    return any(rede.subnet_of(p) for p in (PRIVADAS if rede.version == 4 else PRIVADAS6))


def utilizavel(ip):
    """Endereço que um servidor pode ter quando o endereço público é aceito: a mesma regra do scripts/rede-privada.sh."""
    return 1 <= int(ip) >> 24 <= 223 if ip.version == 4 else privado(ip) or ip in GLOBAL6


def endereco_privado(texto):
    try:
        return privado(ipaddress.ip_address(texto))
    except ValueError:
        return False


def configuracao():
    amb = os.environ.get
    if amb('REDE_PERMITIR_IP_PUBLICO', 'nao') not in ('nao', 'sim'):
        falha("REDE_PERMITIR_IP_PUBLICO deve ser 'nao' ou 'sim'")
    publico = amb('REDE_PERMITIR_IP_PUBLICO', 'nao') == 'sim'
    if amb('REDE_IPV6', 'nao') not in ('nao', 'sim'):
        falha("REDE_IPV6 deve ser 'nao' ou 'sim'")
    redes = []
    for texto in amb('PAINEL_REDES_PERMITIDAS', '127.0.0.0/8,10.0.0.0/8,172.16.0.0/12,192.168.0.0/16').split(','):
        try:
            rede = ipaddress.ip_network(texto.strip())
        except ValueError:
            falha(f'PAINEL_REDES_PERMITIDAS: "{texto.strip()}" não é uma rede válida')
        if not rede_privada(rede):
            if not publico:
                falha(f'PAINEL_REDES_PERMITIDAS: {rede} não é rede privada. Rede pública só com REDE_PERMITIR_IP_PUBLICO=sim.')
            if rede.version == 6:
                if rede.prefixlen < 16 or not rede.subnet_of(GLOBAL6):
                    falha(f'PAINEL_REDES_PERMITIDAS: {rede} não é uma rede IPv6 aceita (prefixo de /16 a /128; "todo mundo" é recusado)')
            elif rede.prefixlen < 8 or not 1 <= int(rede.network_address) >> 24 <= 223:
                falha(f'PAINEL_REDES_PERMITIDAS: {rede} não é uma rede aceita (prefixo de /8 a /32; "todo mundo" é recusado)')
        redes.append(rede)
    # Painel publicado por proxy ou túnel: os endereços de onde o nginx aceita o endereço do cliente.
    proxies = []
    for texto in filter(None, (t.strip() for t in amb('PAINEL_PROXY_CONFIAVEL', '').split(','))):
        try:
            proxy = ipaddress.ip_address(texto)
        except ValueError:
            falha(f'PAINEL_PROXY_CONFIAVEL: "{texto}" não é um endereço IPv4 nem IPv6 (um a um, sem máscara e sem colchetes)')
        if not (privado(proxy) or (publico and utilizavel(proxy))):
            falha(f'PAINEL_PROXY_CONFIAVEL: {proxy} não é IP privado. Endereço público só com REDE_PERMITIR_IP_PUBLICO=sim.')
        if not any(proxy in rede for rede in redes):
            falha(f'PAINEL_PROXY_CONFIAVEL: {proxy} está fora de PAINEL_REDES_PERMITIDAS: o nginx recusaria o proxy antes do painel')
        proxies.append(proxy)
    if len(proxies) > 8:
        falha('PAINEL_PROXY_CONFIAVEL aceita até 8 endereços')
    admin = amb('PAINEL_ADMIN_USER', 'admin')
    if not NOME.fullmatch(admin):
        falha('PAINEL_ADMIN_USER inválido: letras minúsculas, números, _ e -; começa com letra ou _; até 32 caracteres')
    if amb('PAINEL_ACESSO_USUARIOS_FTP', 'sim') not in ('nao', 'sim'):
        falha("PAINEL_ACESSO_USUARIOS_FTP deve ser 'sim' ou 'nao'")
    if amb('PAINEL_SEGUNDO_FATOR_OBRIGATORIO', 'sim') not in ('nao', 'sim'):
        falha("PAINEL_SEGUNDO_FATOR_OBRIGATORIO deve ser 'sim' ou 'nao'")
    if amb('FTP_TLS_EXCECOES', 'sim') not in ('nao', 'sim'):
        falha("FTP_TLS_EXCECOES deve ser 'nao' ou 'sim'")
    if amb('PAINEL_AVISO_EXPOSICAO', 'sim') not in ('nao', 'sim'):
        falha("PAINEL_AVISO_EXPOSICAO deve ser 'sim' ou 'nao'")
    # O TLS por usuário só vale sobre o modo 2 e sem IP público aceito; fora disso a opção fica sem efeito,
    # como no serviço ftp, e o painel diz o motivo no lugar dos botões.
    if amb('FTP_TLS_EXCECOES', 'sim') == 'nao':
        sem_excecao = N('a opção está desligada (<code>FTP_TLS_EXCECOES=nao</code>)')
    elif amb('FTP_TLS_MODE', '2') != '2':
        sem_excecao = N('ela só vale com <code>FTP_TLS_MODE=2</code>, e o FTP está em outro modo')
    elif publico:
        sem_excecao = N('ela não vale com <code>REDE_PERMITIR_IP_PUBLICO=sim</code>: FTP sem TLS na internet entrega a senha a quem escuta')
    else:
        sem_excecao = ''
    contato = amb('SEGURANCA_CONTATO_EMAIL', '')
    if contato and not (len(contato) <= 254 and EMAIL.fullmatch(contato)):
        falha('SEGURANCA_CONTATO_EMAIL inválido: um endereço de e-mail só, como seguranca@exemplo.com.br, ou vazio')
    clientes = amb('FTP_MAX_CLIENTS', '50')
    if not re.fullmatch(r'[1-9][0-9]{0,4}', clientes):
        falha('FTP_MAX_CLIENTS deve ser um inteiro maior que zero')
    tentativas = amb('FTP_BLOQUEIO_TENTATIVAS', '5')
    if not (re.fullmatch(r'0|[1-9][0-9]{0,2}', tentativas) and int(tentativas) <= 100):
        falha('FTP_BLOQUEIO_TENTATIVAS deve ficar entre 0 e 100 (0 desliga o bloqueio por tentativa)')
    bloqueio = amb('FTP_BLOQUEIO_MINUTOS', '15')
    if not (re.fullmatch(r'[1-9][0-9]{0,3}', bloqueio) and int(bloqueio) <= 1440):
        falha('FTP_BLOQUEIO_MINUTOS deve ficar entre 1 e 1440')
    erros = amb('BLOQUEIO_ENDERECO_ERROS', '5')
    if not (re.fullmatch(r'0|[1-9][0-9]{0,2}', erros) and int(erros) <= 100):
        falha('BLOQUEIO_ENDERECO_ERROS deve ficar entre 0 e 100 (0 desliga o bloqueio por endereço)')
    horas = amb('BLOQUEIO_ENDERECO_HORAS', '24')
    if not (re.fullmatch(r'[1-9][0-9]{0,2}', horas) and int(horas) <= 720):
        falha('BLOQUEIO_ENDERECO_HORAS deve ficar entre 1 e 720')
    dias = amb('BLOQUEIO_ENDERECO_DIAS', '120')
    if not (re.fullmatch(r'[1-9][0-9]{0,3}', dias) and int(dias) <= 3650):
        falha('BLOQUEIO_ENDERECO_DIAS deve ficar entre 1 e 3650')
    minutos = amb('PAINEL_SESSAO_MINUTOS', '240')
    if not (re.fullmatch(r'[1-9][0-9]{0,2}', minutos) and int(minutos) * 60 <= SESSAO_ABSOLUTA):
        falha('PAINEL_SESSAO_MINUTOS deve ficar entre 1 e 720')
    envio = amb('PAINEL_ENVIO_MAX_MB', '1024')
    if not (re.fullmatch(r'[1-9][0-9]{0,5}', envio) and int(envio) <= 102400):
        falha('PAINEL_ENVIO_MAX_MB deve ficar entre 1 e 102400')
    retencao = amb('PAINEL_RETENCAO_MINUTOS', '60')
    if not (re.fullmatch(r'0|[1-9][0-9]{0,3}', retencao) and int(retencao) <= 1440):
        falha('PAINEL_RETENCAO_MINUTOS deve ficar entre 0 e 1440')
    if amb('PAINEL_DESTINOS', 'sim') not in ('nao', 'sim'):
        falha("PAINEL_DESTINOS deve ser 'sim' ou 'nao'")
    telegram_api = amb('PAINEL_TELEGRAM_API', 'https://api.telegram.org')
    if not ENDERECO_HTTPS.fullmatch(telegram_api):
        falha('PAINEL_TELEGRAM_API deve ser um endereço https://nome[:porta], em minúsculas e sem caminho')
    telegram_max = amb('PAINEL_TELEGRAM_MAX_MB', '50')
    if not (re.fullmatch(r'[1-9][0-9]{0,3}', telegram_max) and int(telegram_max) <= 2000):
        falha('PAINEL_TELEGRAM_MAX_MB deve ficar entre 1 e 2000')
    stack = amb('STACK_NAME', 'allsafe-ftp-stack')
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,62}', stack):
        falha('STACK_NAME deve ter letras minúsculas, números, _ e -, começar por letra ou número e ter até 63 caracteres')
    try:
        with open(os.path.join(RAIZ, 'VERSION'), encoding='utf-8') as arq:
            versao = arq.read().strip()
    except OSError:
        versao = '?'
    marcas = {}
    for arquivo in ('ESTILO', 'VIDRO'):   # a marca de versão do estilo e a do script de realce
        try:
            with open(os.path.join(RAIZ, arquivo), encoding='ascii') as arq:
                marcas[arquivo] = arq.read(64).strip()
        except (OSError, ValueError):
            marcas[arquivo] = ''
        if not re.fullmatch(r'[0-9a-f]{12}', marcas[arquivo]):
            marcas[arquivo] = ''
    estilo, vidro = marcas['ESTILO'], marcas['VIDRO']
    return {
        'ip_publico': publico,
        'redes': redes,
        'proxies': proxies,
        'aviso_exposicao': amb('PAINEL_AVISO_EXPOSICAO', 'sim') == 'sim',
        'admin_inicial': admin,
        'acesso_usuarios': amb('PAINEL_ACESSO_USUARIOS_FTP', 'sim') == 'sim',
        'fator_obrigatorio': amb('PAINEL_SEGUNDO_FATOR_OBRIGATORIO', 'sim') == 'sim',
        'inatividade': int(minutos) * 60,
        'envio_max': int(envio) * 1024 * 1024,
        'retencao_minutos': int(retencao),
        'destinos': amb('PAINEL_DESTINOS', 'sim') == 'sim',
        'telegram_api': telegram_api,
        'telegram_max': int(telegram_max) * 1024 * 1024,
        'stack': stack,
        'cert_cn': amb('PAINEL_CERT_CN', '').strip().lower(),
        'contato_seguranca': contato,
        'ipv6': amb('REDE_IPV6', 'nao') == 'sim',
        'painel_bind': amb('PAINEL_BIND_IP', '127.0.0.1'),
        'painel_bind6': amb('PAINEL_BIND_IPV6', '::1'),
        'painel_porta': amb('PAINEL_PORT', '8443'),
        'ftp_host': amb('PAINEL_FTP_HOST', 'ftp'),
        'ftp_usuario': amb('FTP_USER', 'transfer'),
        'ftp_bind': amb('FTP_BIND_IP', '127.0.0.1'),
        'ftp_bind6': amb('FTP_BIND_IPV6', '::1'),
        'ftp_porta': amb('FTP_PORT', '21'),
        'ftp_anunciado': amb('FTP_PASSIVE_IP', '127.0.0.1'),
        'ftp_tls': amb('FTP_TLS_MODE', '2'),
        'ftp_clientes': clientes,
        'tls_excecoes': not sem_excecao,
        'tls_sem_excecao': sem_excecao,
        'bloqueio_tentativas': int(tentativas),
        'bloqueio_minutos': int(bloqueio),
        'endereco_erros': int(erros),
        'endereco_janela': int(horas) * 3600,
        'endereco_dias': int(dias),
        'ftp_passiva': f"{amb('FTP_PASSIVE_PORT_START', '30000')}–{amb('FTP_PASSIVE_PORT_END', '30099')}",
        'pasta_host': amb('PAINEL_PASTA_DADOS', 'DATA_DIR/dados').rstrip('/'),
        'versao': versao,
        'estilo': estilo,
        'vidro': vidro,
    }


# Preenchido uma vez, na subida do servidor; os outros módulos só leem.
CFG = {}
