# 🚨 Solução de problemas — allsafe-ftp-stack

[![English](https://img.shields.io/badge/English-6e7781?style=for-the-badge)](../en/troubleshooting.md)
[![Português (Brasil)](https://img.shields.io/badge/Portugu%C3%AAs_(Brasil)-0969da?style=for-the-badge)](solucao-de-problemas.md)
[![Español](https://img.shields.io/badge/Espa%C3%B1ol-6e7781?style=for-the-badge)](../es/solucion-de-problemas.md)

↩ [README do projeto](../../README.pt-BR.md) · [Índice da documentação](README.md)

## 💡 Em poucas palavras

Quando algo falha, quase sempre o próprio servidor já disse o motivo. O caminho é sempre o mesmo: ver se o container está de pé, ler a mensagem do log, achar a linha correspondente nas tabelas deste guia, aplicar a correção e conferir de novo.

<!-- diagrama: diagramas/diagnostico-diagrama.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    usuario@{ shape: person, label: "Usuário<br>viu o problema" }
    estado@{ shape: console, label: "docker compose ps<br>estado e saúde" }
    logs@{ shape: docs, label: "docker compose logs<br>mensagem FALHA" }
    tabela@{ shape: doc, label: "tabelas deste guia<br>causa e correção" }
    valida@{ shape: console, label: "validate.sh --runtime<br>confere de novo" }
    fim@{ shape: stadium, label: "serviço saudável" }

    usuario --> estado --> logs --> tabela --> valida --> fim
```

<sub>Nível 1 · Diagrama · [fonte](diagramas/)</sub>

**Sequência:** Usuário ➜ `docker compose ps` ➜ `docker compose logs` ➜ tabelas deste guia ➜ `validate.sh --runtime` ➜ serviço saudável

---

<details>
<summary>Sumário — clique para expandir</summary>

[Diagnóstico em 30 segundos](#diagnostico-em-30-segundos) · [O container não sobe](#o-container-nao-sobe) · [Conecta mas falha no login ou na listagem](#conecta-mas-falha-no-login-ou-na-listagem) · [Equipamento sem TLS](#ftp-sem-tls) · [Arquivo e permissão](#problemas-de-arquivo-permissao) · [Certificado e TLS](#certificado-tls) · [Painel web](#painel) · [Destinos: S3, rclone e bot do Telegram](#destinos) · [Ferramentas de validação](#ferramentas-de-validacao)

</details>

---

<a name="diagnostico-em-30-segundos"></a>

## 🧭 Diagnóstico em 30 segundos

```bash
docker compose ps                                               # os três containers estão 'running' e 'healthy'?
docker compose logs --tail 50 ftp                               # o que o entrypoint e o pure-ftpd disseram?
docker compose logs --tail 50 painel                            # e o painel?
docker compose logs --tail 50 nginx                             # e o nginx, que fica na frente do painel?
```

**Resultado esperado:** os três containers (`allsafe-ftp`, `allsafe-ftp-painel` e `allsafe-ftp-nginx`) `running` e `healthy` e, no log, as linhas `FTP pronto em 2121/tcp; ...`, `Painel pronto no soquete /nginx/painel.sock, atrás do nginx; ...` e `nginx pronto em 8443/tcp (HTTPS), à frente do painel; ...`. Qualquer coisa diferente aponta para uma das tabelas abaixo.

Os três entrypoints abortam com `FALHA: <motivo>` e o container reinicia em laço: o motivo está sempre na primeira tentativa do log.

---

<a name="o-container-nao-sobe"></a>

## ❌ O container não sobe

| Mensagem no log | Causa | Como verificar | Correção |
|---|---|---|---|
| `ERRO: porta já em uso por outro programa: <IP>:<porta>` (no `deploy.sh`) | Outro programa do host já escuta na porta do FTP, do painel ou da faixa passiva | `ss -ltnp` | Troque `FTP_PORT`, `PAINEL_PORT` ou a faixa passiva no `.env`, ou pare o outro programa, e rode `./deploy.sh` de novo |
| `ERRO: não foi possível criar as pastas em <DATA_DIR>` (no `deploy.sh`) | Quem roda o `deploy.sh` não pode gravar na pasta de cima de `DATA_DIR` (no padrão, `/srv`, onde só o root grava). Nada foi construído nem subiu | `ls -ld /srv /srv/allsafe-ftp-stack` | Crie a pasta uma vez para o seu usuário, com o comando que a mensagem mostra (`sudo install -d -o <usuário> /srv/allsafe-ftp-stack`), ou aponte `DATA_DIR`, `BACKUP_DIR` e `TEMP_DIR` para outro lugar no `.env`: [Configuração](configuracao.md#pastas-e-nomes). Depois, `./deploy.sh` de novo |
| `ERRO: os containers não ficaram healthy` (no `deploy.sh`) | Um dos containers parou ou não respondeu no prazo (180 s mais um quarto de segundo por porta passiva) | `docker compose logs --tail 50 ftp painel nginx` | Corrija a causa mostrada no log (as linhas abaixo cobrem as mais comuns) e rode `./deploy.sh` de novo |
| `ERRO: o perfil '…' pede … CPUs (FTP_CPU_LIMIT) e este servidor tem …` (ou `de memória (FTP_MEMORY_LIMIT)`), no `deploy.sh` | O perfil escolhido é maior que o servidor. Nada foi alterado | `nproc` e `free -m` | Use um perfil menor com `--size`: [Perfis](perfis.md#o-servidor-aguenta) |
| `ERRO: FTP_TLS_MODE deve ser 0 (sem TLS), 1 (opcional), 2 (obrigatório no login) ou 3 (…)` (no `deploy.sh`) | Valor fora de `0` a `3` no `.env`. Nada foi alterado | `grep '^FTP_TLS_MODE=' .env` | Use `2`, o padrão: [Configuração](configuracao.md#tls) |
| `ERRO: Docker não encontrado`, `ERRO: plugin Docker Compose não encontrado` ou `ERRO: sem acesso ao Docker` (no `deploy.sh`) | Docker parado, sem permissão para o usuário, ou sem o plugin Compose | `docker info` e `docker compose version` | Inicie o Docker, entre no grupo `docker` ou instale o plugin Compose v2 |
| `ERRO: ... não é uma chave age válida` (no `deploy.sh`) | `.secrets/backup-chave-privada.txt` foi alterado ou trocado por outro arquivo. Nada foi alterado nele | `ls -l .secrets/backup-chave-*.txt` | Grave de volta a chave guardada no cofre. Sem ela, as cópias feitas antes não abrem: para começar um par novo, apague os dois arquivos e rode `./deploy.sh`. Veja [Backup e restauração](backup.md#chave) |
| `FALHA: segredo /run/secrets/ftp_usuario_inicial_senha ausente` | `.secrets/ftp-usuario-inicial-senha.txt` não existe | `ls -l .secrets/` | Rode `./deploy.sh`, que cria o arquivo com uma senha forte. Veja [Segredos](segredos.md) |
| `FALHA: FTP_BIND_IP=… não é IP privado` (ou `FTP_PASSIVE_IP`) | Endereço fora de `127/8`, `10/8`, `172.16/12` e `192.168/16`; o container reinicia em laço | `grep -E "FTP_(BIND\|PASSIVE)_IP" .env` | Use o IP **interno** do servidor. A stack não aceita `0.0.0.0` e, por padrão, nem IP público: veja [Segurança](seguranca.md#rede-privada) |
| `FALHA: REDE_PERMITIR_IP_PUBLICO deve ser 'nao' ou 'sim'; está '…'` (no `deploy.sh` e nos três containers) | A opção de IP público tem outro valor, como `true` ou `1` | `grep '^REDE_PERMITIR_IP_PUBLICO=' .env` | Use `nao`, o padrão. `sim` só depois de ler o alerta: [Segurança](seguranca.md#ip-publico) |
| `FALHA: REDE_IPV6 deve ser 'nao' ou 'sim'; está '…'` (no `deploy.sh` e nos três containers) | A opção de IPv6 tem outro valor, como `true` ou `1` | `grep '^REDE_IPV6=' .env` | Use `nao`, o padrão, ou `sim`: [Configuração](configuracao.md#ipv6) |
| `FALHA: FTP_BIND_IPV6=… não é IPv6 privado` (ou `PAINEL_BIND_IPV6`) | Endereço fora de `::1` e da faixa local única (`fc00::/7`), ou escrito com colchetes ou com zona (`%eth0`) | `grep -E '^(FTP\|PAINEL)_BIND_IPV6=' .env` | Use `::1` ou um endereço da faixa local única, sem colchetes. `::` nunca é aceito; IPv6 público, só com a opção de IP público: [Segurança](seguranca.md#ip-publico) |
| `FALHA: FTP_SUBNET_IPV6=… não serve` | A sub-rede IPv6 dos containers não é uma faixa local única com prefixo `/64`, ou tem bits de máquina | `grep '^FTP_SUBNET_IPV6=' .env` | Use uma rede como `fd29:1::/64`: [Configuração](configuracao.md#ipv6) |
| `ERRO: REDE_IPV6=sim, mas PAINEL_REDES_PERMITIDAS não tem nenhuma rede IPv6` (no `deploy.sh`) | Com o IPv6 ligado e só redes IPv4 na lista, o nginx recusaria todo cliente do painel em IPv6 | `grep '^PAINEL_REDES_PERMITIDAS=' .env` | Acrescente a rede IPv6 **privada** de quem administra. Para abrir pelo próprio servidor, em `https://[::1]:8443`, a rede é a de `FTP_SUBNET_IPV6` |
| `ERRO: REDE_IPV6=sim, mas o IPv6 está desligado no kernel deste servidor` (no `deploy.sh`) | O sistema do servidor está com o IPv6 desligado | `cat /proc/sys/net/ipv6/conf/all/disable_ipv6` responde `1`, ou o arquivo não existe | Ligue o IPv6 no servidor, ou volte para `REDE_IPV6=nao` |
| `ERRO: REDE_IPV6=sim pede Docker 27 ou mais novo` (no `deploy.sh`) | Docker antigo, que não dá IPv6 à rede dos containers sem mudança na configuração do serviço | `docker version --format '{{.Server.Version}}'` | Atualize o Docker, ou volte para `REDE_IPV6=nao` |
| `ERRO: a rede … não ficou com o IPv6 pedido em REDE_IPV6` (no `deploy.sh`) | A rede dos containers já existia e não foi refeita com a mudança | `docker network inspect -f '{{.EnableIPv6}}' allsafe-ftp-network` | `./deploy.sh --remover` e depois `./deploy.sh`; os dados ficam |
| `FALHA: …=… não é um endereço IPv4 de servidor` ou `não é uma rede IPv4 aceita` | Com `REDE_PERMITIR_IP_PUBLICO=sim`, o valor é `0.0.0.0`, multicast, reservado ou uma rede mais larga que `/8` | `grep -E '^(FTP_BIND_IP\|FTP_PASSIVE_IP\|PAINEL_BIND_IP\|PAINEL_REDES_PERMITIDAS\|PAINEL_CERT_CN)=' .env` | Informe o endereço e as redes um a um; "todos" não é aceito nem com a opção ligada |
| `REDE_PERMITIR_IP_PUBLICO=sim exige FTP_TLS_MODE=2 ou 3` (no `deploy.sh` e no container do FTP) | A opção de IP público está ligada com o FTP sem TLS ou com TLS opcional | `grep -E '^(REDE_PERMITIR_IP_PUBLICO\|FTP_TLS_MODE)=' .env` | Volte `FTP_TLS_MODE` para `2` ou desligue a opção. Equipamento sem TLS só em rede interna: [Segurança](seguranca.md#ftp-sem-tls) |
| `FTP_TLS_EXCECOES deve ser …` (no `deploy.sh` e nos containers do FTP e do painel) | A exceção de TLS por usuário tem valor diferente de `nao` e de `sim`. Nada foi alterado | `grep '^FTP_TLS_EXCECOES=' .env` | Use `sim`, o padrão, ou `nao`: [Configuração](configuracao.md#tls) |
| `TLS por usuário sem efeito: só vale com FTP_TLS_MODE=2` (no `deploy.sh` e no log do FTP), e o painel sem a coluna **TLS** | O TLS do FTP está em `0`, `1` ou `3`: a dispensa por usuário só existe sobre o modo `2`. É um aviso, e a instalação sobe | `grep -E '^FTP_TLS_(EXCECOES\|MODE)=' .env` | Para dispensar só um equipamento, volte `FTP_TLS_MODE` para `2` e rode `./deploy.sh`: [Segurança](seguranca.md#tls-por-usuario) |
| `TLS por usuário sem efeito: não vale com REDE_PERMITIR_IP_PUBLICO=sim` (no `deploy.sh` e no log do FTP), e o painel sem a coluna **TLS** | O servidor aceita endereço público: ninguém é dispensado do TLS, mesmo que esteja na lista. É um aviso, e a instalação sobe | `grep -E '^(FTP_TLS_EXCECOES\|REDE_PERMITIR_IP_PUBLICO)=' .env` | Equipamento sem TLS só em rede interna: [Segurança](seguranca.md#tls-por-usuario) |
| `FALHA: o pure-authd saiu: o container encerra para ninguém entrar sem a conferência do porteiro` (ou `o vigia saiu`, `o pure-ftpd saiu`, ou `o observador da lista do TLS saiu`), e o `allsafe-ftp` reinicia | Um dos processos do FTP parou. O container encerra de propósito e o Docker o sobe de novo | `docker compose logs --tail 50 ftp`; `docker inspect -f '{{.RestartCount}}' allsafe-ftp` | Uma vez só, nada a fazer: o FTP volta sozinho em segundos. Se repetir, colete os registros: [Ferramentas de validação](#ferramentas-de-validacao) |
| `FALHA: o pure-authd não abriu o soquete /run/pure-authd.sock: o FTP não sobe sem o porteiro` ou `FALHA: o vigia não abriu o soquete /dev/log: o FTP não sobe sem a contagem das senhas erradas` | O processo que confere os bloqueios e o TLS por usuário, ou o que conta as senhas erradas, não iniciou | `docker compose logs --tail 50 ftp` | Rode `./deploy.sh` de novo. Se continuar, colete os registros: [Ferramentas de validação](#ferramentas-de-validacao) |
| `FALHA: FTP_BLOQUEIO_TENTATIVAS deve ficar entre 0 e 100 (0 desliga o bloqueio por tentativa)` ou `FALHA: FTP_BLOQUEIO_MINUTOS deve ficar entre 1 e 1440` (nos containers do FTP e do painel) | O padrão do bloqueio por tentativa está fora da faixa ou não é número | `grep '^FTP_BLOQUEIO_' .env` | Corrija no `.env` e rode `./deploy.sh`. O padrão é `5` e `15`: [Configuração](configuracao.md#limites-de-sessao) |
| `FALHA: /auth/bloqueios é link simbólico: remova-o` | A pasta dos bloqueios em `DATA_DIR/auth` foi trocada por um link | `ls -ld "$DATA_DIR/auth/bloqueios"` | Apague o link e rode `./deploy.sh`: a pasta é recriada vazia |
| `FALHA: BLOQUEIO_ENDERECO_ERROS deve ficar entre 0 e 100 (0 desliga o bloqueio por endereço)`, `FALHA: BLOQUEIO_ENDERECO_HORAS deve ficar entre 1 e 720` ou `FALHA: BLOQUEIO_ENDERECO_DIAS deve ficar entre 1 e 3650` (no `deploy.sh` e nos containers do FTP e do painel) | A regra do bloqueio por endereço está fora da faixa ou não é número. Nada foi alterado | `grep '^BLOQUEIO_ENDERECO_' .env` | Corrija no `.env` e rode `./deploy.sh`. O padrão é `5`, `24` e `120`: [Configuração](configuracao.md) |
| `FALHA: /auth/enderecos é link simbólico: remova-o` | A pasta dos bloqueios por endereço em `DATA_DIR/auth` foi trocada por um link | `ls -ld "$DATA_DIR/auth/enderecos"` | Apague o link e rode `./deploy.sh`: a pasta é recriada vazia |
| `defina FTP_PASSIVE_IP no .env` (em qualquer comando que chama o Compose) | `.env` de instalação anterior à `0.17.0`, ainda com `FTP_PUBLIC_IP` | `grep -E "^FTP_(PUBLIC\|PASSIVE)_IP=" .env` | Rode `./deploy.sh`: ele troca o nome sozinho, mantém o valor e guarda o `.env` de antes em `BACKUP_DIR`. Veja [Configuração](configuracao.md#ftp-passive-ip) |
| `ERRO: .env ainda traz FTP_PASSWORD` (no `deploy.sh`) | `.env` de uma versão anterior, com senha | `grep -c "^FTP_PASSWORD" .env` | Grave a senha em `.secrets/ftp-usuario-inicial-senha.txt` (`chmod 600`) e apague `FTP_PASSWORD` e `FTP_PASSWORD_FILE` do `.env` |
| `bind source path does not exist` ao subir | Pasta de `DATA_DIR` ausente (o Compose não cria) | `ls "$DATA_DIR"` | Rode `./deploy.sh`, que cria `dados/`, `auth/`, `certs/`, `painel/` e `nginx/` |
| `allsafe-ftp` em `unhealthy`, com o container rodando e sem `FALHA` no log | O `pure-ftpd` está vivo, mas não responde na porta de controle. O Docker só sinaliza: não reinicia o container sozinho | `docker compose exec ftp /usr/local/sbin/allsafe-ftp-saude; echo $?` (`0` = atendendo) | `docker compose restart ftp`. Se voltar a acontecer, colete os registros: [Ferramentas de validação](#ferramentas-de-validacao) |
| `FALHA: a senha FTP deve ter pelo menos 12 caracteres` | Senha curta, ou arquivo vazio ou só com linha em branco | `wc -c .secrets/ftp-usuario-inicial-senha.txt` | Regrave: `printf '%s' 'senha-com-12+' > .secrets/ftp-usuario-inicial-senha.txt` |
| `FALHA: FTP_USER invalido` | Nome fora de `^[a-z_][a-z0-9_-]{0,31}$` | `grep '^FTP_USER=' .env` | Use minúsculas, sem espaço nem acento; comece com letra ou `_` |
| `FALHA: faixa passiva invalida` ou `fora dos limites` | `FTP_PASSIVE_PORT_START` ou `FTP_PASSIVE_PORT_END` não numéricos, abaixo de `1024`, acima de `65535` ou invertidos | `grep PASSIVE .env profiles/*.env` | Corrija no `.env`; mantenha o início menor ou igual ao fim |
| `FALHA: FTP_TLS_MODE deve ser 0, 1, 2 ou 3` | Valor inválido | `grep '^FTP_TLS_MODE=' .env` | Use `2`, o padrão. `0` e `1` são só para equipamento sem TLS: [Configuração](configuracao.md#tls) |
| `bind: address already in use` | `FTP_PORT` ou a faixa passiva já estão ocupadas no host | `ss -ltnp` | Troque a porta ou a faixa, ou libere quem está usando |
| `bind: cannot assign requested address` | `FTP_BIND_IP` não existe no host | `ip -br addr` | Ajuste para um IP configurado na máquina |

---

<a name="conecta-mas-falha-no-login-ou-na-listagem"></a>

## 🔌 Conecta mas falha no login ou na listagem

| Sintoma | Causa provável | Como verificar | Correção |
|---|---|---|---|
| Cliente conecta e cai ao ser exigido o `AUTH TLS` | Cliente usando FTP **puro** ou FTPS **implícito** (porta 990) | Configuração do cliente; log do container | Configure o cliente para **FTP explícito sobre TLS** na porta de controle. Se o equipamento não tem TLS: [Equipamento antigo](#ftp-sem-tls) |
| O cliente pede TLS e o servidor recusa o `AUTH TLS` | O servidor está em `FTP_TLS_MODE=0`, sem TLS | `grep '^FTP_TLS_MODE=' .env`; o `AVISO` no fim do `./deploy.sh` | Volte para `FTP_TLS_MODE=2` e rode `./deploy.sh`, ou use o modo `1` se houver equipamento antigo no mesmo servidor |
| `530 Login authentication failed` | Senha errada, usuário não existe no PureDB ou UID abaixo de 10000 | `./manage-user.sh list` | Recrie a senha com `./manage-user.sh passwd <usuario>` |
| `530 Login authentication failed` com a senha certa, só em certas horas, depois de uns 5 segundos de espera | O usuário tem horário próprio e a entrada foi tentada fora dele. O servidor responde como responde à senha errada | `./manage-user.sh limites <usuario>` mostra `horario=`; `docker compose exec ftp date` mostra a hora que o servidor usa | Ajuste ou tire o horário em **Editar**, na aba Usuários, ou com `./manage-user.sh limites <usuario> horario=`: [Painel web](painel.md#limites) |
| `530 Login authentication failed` com a senha certa, a qualquer hora, só a partir de um endereço | Aquele endereço errou a senha do usuário vezes demais e está bloqueado para ele. Até o fim do prazo, nem a senha certa entra dali | `./manage-user.sh bloqueios <usuario>`; no painel, a marca **bloqueado** ao lado do nome | Corrija a senha no equipamento e tire o bloqueio: **Editar** ➜ **Desbloquear**, na aba Usuários, ou `./manage-user.sh desbloquear <usuario>`. Sem isso, ele sai sozinho no fim do prazo: [Segurança](seguranca.md#bloqueio-por-tentativa) |
| `530 Login authentication failed` com a senha certa, para todos os usuários que chegam de um endereço | O endereço passou do limite de erros de usuário e senha, ou foi bloqueado pelo administrador, sozinho ou dentro de um prefixo, e está com o bloqueio por endereço: não entra no FTP nem no painel, com conta nenhuma | `./manage-user.sh enderecos`; no painel, a aba Bloqueios; `docker compose logs ftp \| grep 'bloqueio do endereço'` | Corrija a senha no equipamento que errava e libere o endereço: **Desbloquear**, na aba Bloqueios, ou `./manage-user.sh endereco-liberar <endereco ou prefixo>`, com o que aparece em `origem=` na lista. Com vários equipamentos atrás do mesmo endereço, reveja o limite: [Segurança](seguranca.md#bloqueio-por-endereco) |
| O usuário é bloqueado de novo logo depois de desbloqueado | O equipamento continua com a senha errada gravada e tenta sozinho, ou outro equipamento usa o mesmo usuário a partir do mesmo endereço com a senha antiga | `docker compose logs ftp \| grep 'vigia: entrada recusada'` mostra o usuário e o endereço de cada senha errada | Corrija a senha em todo equipamento que usa aquele usuário, depois desbloqueie. Dê a cada equipamento o próprio usuário |
| `530 Login authentication failed` sem TLS, com a senha certa | O usuário não está dispensado do TLS, e outro está. A senha passou em texto puro | `./manage-user.sh tls-lista`; `docker compose logs ftp \| grep porteiro` | Configure o equipamento para TLS e troque a senha. Se ele não fala TLS, dispense o usuário na aba Usuários do painel ou com `./manage-user.sh tls-dispensar <usuario>`: [Segurança](seguranca.md#tls-por-usuario) |
| Usuário dispensado do TLS continua sem entrar sem TLS (`421` ou tempo esgotado) | O TLS por usuário está sem efeito: `FTP_TLS_EXCECOES=nao`, `FTP_TLS_MODE` diferente de `2` ou `REDE_PERMITIR_IP_PUBLICO=sim`. A lista dos dispensados fica guardada e não vale | Aba Segurança do painel, linha **TLS do FTP**; `./deploy.sh --check-only` | Deixe `FTP_TLS_EXCECOES=sim` e `FTP_TLS_MODE=2` e rode `./deploy.sh`. Instalação anterior à `0.45.0` traz `FTP_TLS_EXCECOES=nao` gravado no `.env` |
| Login OK, `LIST` ou `STOR` trava e dá timeout | Modo **ativo**, ou faixa passiva ou `FTP_PASSIVE_IP` bloqueados ou errados | `docker compose ps` mostra a faixa publicada; teste a porta `30000/tcp` a partir do cliente | Use modo **passivo**; libere no firewall a faixa passiva do perfil (`30000-30099/tcp` no `small`); `FTP_PASSIVE_IP` com o IP que o cliente alcança |
| `425 Could not open data connection` | `FTP_PASSIVE_IP` aponta para um IP que o cliente não alcança | `grep '^FTP_PASSIVE_IP=' .env` | Defina `FTP_PASSIVE_IP` com o IP que o cliente alcança e libere a faixa passiva até ele. Por padrão a stack só aceita IP privado |
| Erro de certificado no cliente | O certificado ainda é o autoassinado | `openssl s_client -connect SEU_IP:21 -starttls ftp` mostra o emissor | Instale um certificado real ([Operação](operacao.md#certificado-real-de-producao)) ou, só em teste, desative a verificação no cliente |
| `421 I can't accept more than <n> connections as the same user` | O usuário chegou ao limite próprio de sessões no FTP | `./manage-user.sh limites <usuario>` mostra `sessoes=` | Feche as conexões que sobraram no equipamento, ou aumente o limite em **Editar**, na aba Usuários: [Painel web](painel.md#limites) |
| O envio de um arquivo pequeno demora segundos | O usuário tem taxa de envio: cada arquivo enviado leva pelo menos 256 ÷ taxa segundos, seja qual for o tamanho | `./manage-user.sh limites <usuario>` mostra `envio=` | Aumente ou tire a taxa de envio em **Editar**, na aba Usuários |
| `421 Too many connections` | `FTP_MAX_CLIENTS` ou `FTP_MAX_CLIENTS_PER_IP` atingido | `docker compose logs --tail 50 ftp` | Suba de perfil com `./deploy.sh --size medium` e libere a faixa passiva nova: [Perfis](perfis.md) |
| Equipamento recebe `421` de limite de usuários antes de `FTP_MAX_CLIENTS` | Faixa passiva com menos do dobro de `FTP_MAX_CLIENTS`: o FTP aceita em sessões só metade das portas | O `./deploy.sh --check-only` mostra o `AVISO` com o número de sessões aceitas; `grep '^FTP_' .env` | Amplie `FTP_PASSIVE_PORT_END` (e o firewall) ou rode `./deploy.sh --size <perfil>`; o `deploy.sh` avisa: [Perfis](perfis.md#faixa-passiva-e-firewall) |

---

<a name="ftp-sem-tls"></a>

### Equipamento antigo que não fala TLS

O sintoma é sempre o mesmo: o equipamento conecta na porta de controle e a sessão cai antes do login. No padrão (`FTP_TLS_MODE=2`), o servidor recusa quem não pede TLS. Confirme simulando o equipamento, sem TLS:

```bash
curl -v --max-time 10 --user backup-olt ftp://SEU_IP:21/
```

**Resultado esperado**, com o servidor no padrão: `421-Sorry, cleartext sessions and weak ciphers are not accepted on this server.` e o `curl` desistindo em seguida. É o servidor funcionando como deve.

Se o equipamento não tiver mesmo como falar TLS (confira o manual e a versão do firmware antes), há dois caminhos. O primeiro é dispensar do TLS só o usuário dele, na aba Usuários do painel, com a caixa **Equipamento sem suporte a TLS** ao criar ou com o botão **Dispensar TLS**, no menu **⋯** (Mais ações) da linha, depois: os demais continuam obrigados. O segundo são os modos `FTP_TLS_MODE=1` (opcional) e `FTP_TLS_MODE=0` (sem TLS), que valem para todos. Em qualquer um, quem entra sem TLS manda senha e arquivo em **texto puro**: leia as condições em [Segurança](seguranca.md#ftp-sem-tls) antes de ligar.

Enquanto houver algum usuário dispensado, o mesmo teste muda de resposta: o servidor pede a senha e responde `530 Login authentication failed` para o usuário que não está dispensado, mesmo com a senha certa.

---

<a name="problemas-de-arquivo-permissao"></a>

## 📁 Arquivo e permissão

| Sintoma | Causa | Como verificar | Correção |
|---|---|---|---|
| `553 Could not create file` | Diretório do usuário sem dono `ftpdata` (uid 10000) | `docker compose exec ftp ls -ld /data/<usuario>` | `docker compose exec ftp chown -R 10000:10000 /data/<usuario>` |
| Arquivos entram com permissão inesperada | O `umask` do `pure-ftpd` é `133:022` (arquivos sem execução e sem escrita para grupo e outros) | `docker compose exec ftp ls -l /data/<usuario>` | Comportamento esperado; ajuste `-U` no [`ftp/entrypoint.sh`](../../ftp/entrypoint.sh) se precisar |
| Cliente não consegue `chmod` | `-R` desabilita o `SITE CHMOD` | Mensagem de recusa no cliente | Intencional, por segurança. Remova `-R` do entrypoint só se for realmente necessário |
| `ls` não mostra todos os arquivos | Limite `-L 10000:8` (10000 arquivos, profundidade 8) | Conte os arquivos da pasta | Reduza o número de arquivos por diretório ou ajuste `-L` |
| O envio termina sem erro, mas a lista do cliente vem vazia e ele não acha o arquivo que acabou de enviar | O usuário tem o [perfil](painel.md#perfis) Só envio: ele envia e não vê a pasta dos backups. O arquivo está na pasta do usuário | `./manage-user.sh perfil <usuario>`; o arquivo aparece na aba Arquivos do painel e a linha `vigia: envio:` do registro traz o caminho final | Comportamento esperado. Cliente que confere o envio pela lista precisa do perfil Envio |
| O cliente envia com um nome temporário e falha ao trocar o nome no fim, ou falha ao continuar um envio interrompido | Perfil Só envio: o arquivo sai da área de entrada assim que termina de chegar, e o cliente já não o alcança | `./manage-user.sh perfil <usuario>` | Desligue no cliente o nome temporário e a continuação do envio, ou use o perfil Envio |
| O arquivo chega com a data e a hora no nome, como `backup-20261009-153000.rsc` | Perfil Só envio: já havia na pasta um arquivo com o mesmo nome, e o que chega não substitui o anterior | `docker compose exec ftp ls -l /data/<pasta>` | Comportamento esperado. Para ter um nome só, envie com a data no nome ou use o perfil Completo, que grava por cima |
| Na pasta há um arquivo menor que o esperado e, ao lado, o mesmo nome com a data e a hora | Perfil Só envio: o primeiro envio foi interrompido e entregue como chegou; a nova tentativa ganhou a data e a hora | O tamanho dos dois, na aba Arquivos, e as linhas `vigia: envio:` do registro, com os bytes de cada um | Apague o incompleto pela aba Arquivos. Se a conexão cai sempre, confira a rede do equipamento |
| `AVISO: ficou arquivo sem entrega em /data/.entrada/<usuario>` no registro do `ftp`, ou `vigia: entrega nao feita` | Na área de entrada de um Só envio há item que não é arquivo comum do `ftpsoenvio` (link simbólico, arquivo de outro dono), ou a pasta do usuário sumiu | `docker compose exec ftp ls -la /data/.entrada/<usuario>` e `./manage-user.sh list` | Recrie a pasta com `./manage-user.sh pasta <usuario> <pasta>`; o que é arquivo comum é entregue na partida seguinte do `ftp`. O que não é fica na área até ser removido por quem administra o servidor |

---

<a name="certificado-tls"></a>

## 🔐 Certificado e TLS

| Sintoma | Causa | Como verificar | Correção |
|---|---|---|---|
| Novo certificado não é usado depois de copiar | Serviço não reiniciado, ou PEM sem a chave | `docker compose exec ftp ls -l /etc/ssl/private/` | `docker compose restart ftp`; o PEM deve ter **chave e certificado** juntos, `0600` |
| O entrypoint gera autoassinado a cada subida | O arquivo `/etc/ssl/private/pure-ftpd.pem` não está persistindo | `ls -ld "$DATA_DIR/certs"` no host | Confirme o `DATA_DIR` do `.env` e a pasta `certs/` dentro dele |
| Handshake TLS falha com "certificate expired" | Relógio do host errado, ou certificado vencido (o autoassinado dura 825 dias) | `date` no host; `openssl s_client -connect SEU_IP:21 -starttls ftp` mostra a validade | Sincronize a hora (stack `allsafe-ntp-nts-stack`); gere ou renove o certificado |

---

<a name="painel"></a>

## 🖥️ Painel web

| Sintoma | Causa | Como verificar | Correção |
|---|---|---|---|
| O navegador não abre o endereço (conexão recusada ou tempo esgotado) | nginx parado, endereço diferente do `PAINEL_BIND_IP` ou firewall | `docker compose ps nginx painel`; `grep '^PAINEL_' .env` | Abra pelo IP e pela porta do `.env`. Com `PAINEL_BIND_IP=127.0.0.1` o painel só abre no próprio servidor |
| `pedido não aceito` (`400`) ao abrir com `http://` | A porta do painel só fala HTTPS | O endereço digitado | Use `https://` |
| `pedido não aceito` (`413` ou outro `4xx`), ou a página não carrega ao abrir uma pasta de caminho muito longo | Pedido maior que 16 KiB, endereço ou cabeçalho maior que 5 KiB, ou pedido malformado, recusado pelo nginx. Em HTTP/2, o endereço grande demais encerra a conexão, e o navegador mostra erro de protocolo no lugar da mensagem | `docker compose logs --tail 20 nginx` | Repita pelo navegador, direto no endereço do painel |
| `painel indisponível; tente de novo em instantes` (`502`) | O nginx está no ar e o painel está parado ou reiniciando | `docker compose ps painel`; `docker compose logs --tail 20 painel` | Aguarde alguns segundos; se não voltar, `./deploy.sh` |
| `pedidos demais deste endereço; aguarde alguns segundos` (`429`) | Mais de 20 pedidos por segundo do mesmo endereço (rajada de 40) ou mais de 16 conexões, que em HTTP/2 são 16 pedidos abertos ao mesmo tempo: script consultando o painel, ou várias pessoas saindo pelo mesmo endereço | `docker compose logs --tail 20 nginx` | Aguarde alguns segundos. O limite é fixo em [`nginx/nginx.conf.modelo`](../../nginx/nginx.conf.modelo) |
| Aviso de certificado no navegador | O certificado inicial é autoassinado | A impressão digital mostrada na aba Segurança | Confira a impressão digital e aceite, ou instale um certificado próprio: [Painel web](painel.md#certificado) |
| `cliente fora das redes permitidas` (`403`) | O endereço do cliente não está em `PAINEL_REDES_PERMITIDAS`. A recusa é do nginx e fica no log dele, com o endereço visto | `grep '^PAINEL_REDES_PERMITIDAS=' .env`; `docker compose logs --tail 20 nginx` | Inclua a rede **privada** de quem administra e rode o `deploy.sh`. Para abrir pelo próprio servidor, mantenha a sub-rede da stack (`FTP_SUBNET`) na lista |
| `endereço não aceito` (`400`) | O painel foi aberto por um nome que ele não conhece, ou por IP público sem `REDE_PERMITIR_IP_PUBLICO=sim` | O endereço digitado | Abra pelo IP privado, ou cadastre o nome interno em `PAINEL_CERT_CN` e rode o `deploy.sh` |
| O navegador não abre `https://[::1]:8443` nem o endereço IPv6 do servidor (conexão recusada) | O IPv6 da stack está desligado, que é o padrão, ou o endereço é diferente do `PAINEL_BIND_IPV6` | `grep -E '^(REDE_IPV6\|PAINEL_BIND_IPV6)=' .env` | Abra pelo IPv4, ou ligue o IPv6: [Configuração](configuracao.md#ipv6) |
| `cliente fora das redes permitidas` (`403`) só ao abrir por IPv6 | `PAINEL_REDES_PERMITIDAS` não tem a rede IPv6 de quem acessa. Quem abre pelo próprio servidor, em `https://[::1]:8443`, chega com o endereço da rede Docker em IPv6 | `grep '^PAINEL_REDES_PERMITIDAS=' .env`; `docker compose logs --tail 20 nginx` mostra o endereço visto | Acrescente a rede IPv6 privada de quem administra; para o próprio servidor, a de `FTP_SUBNET_IPV6`. Depois, `./deploy.sh` |
| `endereço não aceito` (`400`) ao abrir por endereço IPv6 | Endereço com zona (`%eth0`), IPv4 escrito em IPv6, ou IPv6 público sem `REDE_PERMITIR_IP_PUBLICO=sim` | O endereço digitado | Abra por `https://[endereço]:porta`, com o endereço IPv6 privado do servidor entre colchetes e sem zona |
| Atrás de um proxy ou túnel, todo acesso aparece com o endereço do proxy na aba Log, e uma senha errada de alguém bloqueia a entrada de todos | O proxy não está em `PAINEL_PROXY_CONFIAVEL`, ou não manda `X-Forwarded-For` | `grep '^PAINEL_PROXY_CONFIAVEL=' .env`; `docker compose logs --tail 5 nginx` mostra o endereço visto no primeiro campo | Ponha o endereço com que o proxy chega em `PAINEL_PROXY_CONFIAVEL` e rode o `deploy.sh`: [Segurança](seguranca.md#painel-por-proxy) |
| `O envio não partiu deste painel.` (`403`) ao entrar por um proxy | O proxy troca o `Host`, ou repassa o nome sem a porta que o navegador usou | No proxy, o cabeçalho `Host` repassado | Repasse o `Host` como o navegador mandou (no nginx, `proxy_set_header Host $http_host`) e ponha o nome público em `PAINEL_CERT_CN` |
| `FALHA: PAINEL_PROXY_CONFIAVEL: …` (no `deploy.sh` e nos containers do painel e do nginx) | A lista tem rede inteira, valor que não é IPv4 nem IPv6, endereço público sem `REDE_PERMITIR_IP_PUBLICO=sim`, endereço fora de `PAINEL_REDES_PERMITIDAS` ou mais de 8 endereços | `grep -E '^PAINEL_(PROXY_CONFIAVEL\|REDES_PERMITIDAS)=' .env` | Informe o endereço do proxy, um a um e sem máscara, dentro das redes permitidas |
| `Muitas tentativas. Aguarde alguns minutos e tente de novo.` (`429`) | Cinco erros em 15 minutos, vindos do mesmo endereço, somando entrada recusada, código do segundo fator recusado e senha atual recusada na alteração de um administrador; ou dez códigos do segundo fator recusados para a mesma conta em 15 minutos, de qualquer endereço | Aba Log ou `auditoria.log` | Espere 15 minutos, ou `docker compose restart painel`, que zera o bloqueio (o nginx reinicia junto) |
| Página em branco com o texto `endereço bloqueado por excesso de erros de usuário e senha` (`403`), em qualquer tela do painel | O endereço de quem acessa está com o bloqueio por endereço, por erros no FTP ou no painel ou por bloqueio do administrador, de endereço ou de prefixo. Vale também para quem já estava com a sessão aberta | No servidor, `./manage-user.sh enderecos`; de outro endereço, a aba Bloqueios | Outro administrador clica em **Desbloquear**, ou, no servidor, `./manage-user.sh endereco-liberar <endereco ou prefixo>`: [Segurança](seguranca.md#bloqueio-por-endereco) |
| `Não foi possível entrar.` (`401`) | Usuário ou senha errados; a tela não diz qual dos dois. Na conta com segundo fator, também depois de cinco códigos errados seguidos: a entrada recomeça pela senha | O usuário é o de `PAINEL_ADMIN_USER` só até ser trocado no painel: `sudo cut -d: -f1 "$DATA_DIR/painel/administradores"` lista os nomes | Entre com o nome certo; se a senha se perdeu, veja a linha seguinte |
| `Não foi possível entrar.` (`401`) com o usuário e a senha do FTP | Senha do FTP errada; entrada dos usuários desligada; nome igual ao de um administrador, que só entra com a senha de administrador; usuário fora do horário dele ou com todas as sessões dele ocupadas; ou servidor FTP parado ou lotado | `grep '^PAINEL_ACESSO_USUARIOS_FTP=' .env`; `docker compose ps ftp`; na aba Log, a linha `entrada_falha` com `conferencia=ftp_indisponivel` diz que o servidor FTP não pôde conferir; `./manage-user.sh limites <usuario>` mostra o horário e as sessões do usuário | Confira a senha entrando por FTP; ligue a entrada com `PAINEL_ACESSO_USUARIOS_FTP=sim` e `./deploy.sh`; com o FTP parado, veja [O container não sobe](#o-container-nao-sobe) |
| A entrada recusada demora de 3 a 7 segundos | Quem confere a senha do usuário do FTP é o servidor FTP: menos de 1 segundo para aceitar e de 3 a 6 a mais, sorteados, para recusar. Senha gravada antes da `0.29.0` leva cerca de 3 segundos para ser conferida, até ser trocada. A senha errada de administrador espera o mesmo, porque o nome também é conferido no FTP | — | É o esperado. A entrada do administrador com a senha certa não passa pelo FTP e é imediata |
| O usuário do FTP volta sozinho para a tela de entrada | A senha, a pasta ou um limite do FTP dele foi trocado, ele foi removido, um administrador foi criado com o mesmo nome, ou a entrada dos usuários foi desligada | Aba Log, linha `Sessão de usuário do FTP encerrada`, com o motivo | Entre de novo com a senha atual. Com nome igual ao de um administrador, só a conta de administrador entra |
| Tela não encontrada (`404`) para quem entrou com a conta do FTP | As abas de administração não existem para o usuário do FTP | O nome e o papel no menu do painel | Use a tela Meus arquivos; para administrar, saia e entre com uma conta de administrador |
| Pasta liberada sumiu do menu do usuário, ou o endereço dela responde `404` | O administrador retirou a pasta, o usuário passou ao perfil Só envio, ou ela virou a pasta do cadastro dele | Usuários ➜ **Editar**, cartão **Outras pastas**, ou `./manage-user.sh outras <usuario>` | Libere a pasta de novo: vale no pedido seguinte do usuário. Veja [Outras pastas](painel.md#outras-pastas) |
| Senha do painel perdida | A senha não fica gravada, só o hash | — | Outro administrador troca na aba Usuários; sem nenhum, `./scripts/painel-senha.sh --gerar` (outro administrador: `--usuario NOME`): veja [Painel web](painel.md#senha) |
| Aparelho do segundo fator perdido ou trocado | A chave fica só no aplicativo autenticador daquele aparelho, e não há código de recuperação | — | Um administrador desliga em Usuários ➜ **Segundo fator**, no menu **⋯** (Mais ações) da linha da conta, de administrador ou de usuário do FTP; sem nenhum, `docker compose exec painel python3 /opt/painel/servidor.py --segundo-fator desligar NOME` (usuário do FTP: `ftp.NOME`). Na entrada seguinte, a conta cadastra o aplicativo de novo, no aparelho novo. Aparelho perdido ou roubado: troque também a senha. Veja [Painel web](painel.md#segundo-fator) |
| `O código não confere.` na entrada (`401`) ou ao cadastrar o segundo fator (`400`), com o código que o aplicativo mostra | Relógio do celular ou do servidor fora de hora: o código vale 30 segundos, com um passo de folga para cada lado. Ou o código já foi usado: o mesmo não entra duas vezes | `date -u` no servidor, contra a hora certa; a hora automática do celular | Acerte a hora dos dois, espere o aplicativo mostrar o próximo código e tente de novo |
| `O segundo fator desta conta está ligado, mas o segredo dele não está no servidor.` (`503`) | A pasta `.secrets/segundo-fator/` não voltou junto em uma restauração, ou o arquivo da conta foi apagado | `docker compose exec painel python3 /opt/painel/servidor.py --segundo-fator`: a conta aparece como `ligado, sem o segredo no servidor` | Um administrador desliga em Usuários ➜ **Segundo fator**, ou `docker compose exec painel python3 /opt/painel/servidor.py --segundo-fator desligar NOME` (usuário do FTP: `ftp.NOME`); na entrada seguinte, a conta cadastra de novo, com uma chave nova |
| `contato de segurança não configurado` (`404`) em `/.well-known/security.txt` | `SEGURANCA_CONTATO_EMAIL` está vazia, ou foi preenchida e o `deploy.sh` ainda não rodou | `grep '^SEGURANCA_CONTATO_EMAIL=' .env`; aba Segurança, item `Contato de segurança` | Preencha com um e-mail e rode o `./deploy.sh`: [Configuração](configuracao.md#contato-de-seguranca) |
| `SEGURANCA_CONTATO_EMAIL inválido` no `deploy.sh` ou no registro do painel | O valor não é um endereço de e-mail só: tem `mailto:`, espaço, dois endereços ou domínio sem ponto | `grep '^SEGURANCA_CONTATO_EMAIL=' .env` | Deixe um endereço só, como `seguranca@suaempresa.com.br`, ou vazio, e rode o `./deploy.sh` |
| `A sua senha atual não confere. Nada foi alterado.` ou `Nada foi apagado.` (`403`) | Toda alteração de administrador, toda troca de nome e todo apagamento de arquivo ou pasta pedem a senha de quem está na sessão, não a do administrador alterado nem a de outro usuário do FTP | O nome no topo do painel | Digite a sua senha no campo **Sua senha atual**. Cinco erros bloqueiam o endereço por 15 minutos |
| `Esta é a sua conta` (`409`) | Ninguém remove a própria conta de administrador | — | Entre com outro administrador para remover esta |
| `Muitos downloads ao mesmo tempo` (`503`) | O painel entrega até 8 arquivos por vez, somando administradores e usuários do FTP, e até 2 por usuário do FTP | Aba Log: os downloads em curso ainda não aparecem; os terminados, sim | Espere um terminar e repita. A resposta traz `Retry-After: 30` |
| O cartão **Enviar arquivo** não aparece para o usuário do FTP, ou o envio responde `Envio não permitido` (`403`) | A conta não tem a permissão de enviar pelo painel, ou o perfil dela é Leitura, que não envia. Sem a permissão, o usuário só envia por FTP | Aba Usuários ➜ **Editar**: a caixa **Permitir que este usuário envie arquivo pelo painel**; na aba Log, `Envio pelo painel sem a permissão` | Marque a caixa e salve, ou `./manage-user.sh limites <usuario> enviar=1`. Vale na hora, sem encerrar a sessão dele: [Enviar arquivo pelo painel](painel.md#enviar-arquivo) |
| `arquivo grande demais para o envio pelo painel`, em texto puro, ou `Arquivo grande demais` (`413`) | O arquivo passa de `PAINEL_ENVIO_MAX_MB`. O nginx corta o envio antes de ele chegar ao painel e responde o texto puro; o painel responde a tela quando só o arquivo, sem o resto do formulário, passa do limite | `grep PAINEL_ENVIO_MAX_MB .env` | Envie por FTP, que não tem esse limite, ou aumente `PAINEL_ENVIO_MAX_MB` no `.env` e rode `./deploy.sh`: [Configuração](configuracao.md#painel) |
| `Nome já usado` (`409`) no envio | Já existe um arquivo ou uma pasta com esse nome na pasta de destino, e o painel nunca substitui o que existe | A lista da pasta | Preencha o campo do nome com outro nome, ou troque o nome do arquivo antigo antes |
| `Muitos envios ao mesmo tempo` (`503`) | O painel recebe até 4 arquivos por vez, somando todos, e um por vez de cada usuário do FTP | Aba Log: os envios em curso ainda não aparecem; os terminados, sim | Espere terminar e repita. A resposta traz `Retry-After: 30` |
| `Sem espaço` (`507`) | O disco de `DATA_DIR` não tem espaço para o arquivo. Nada do envio fica gravado | `df -h` no caminho de `DATA_DIR`; aba Servidor | Libere espaço e envie de novo: [Limpeza automática](painel.md#limpeza) apaga o que é antigo por regra |
| `Envio sem tamanho declarado.` (`411`) | O programa que enviou não informou o tamanho do pedido, como em envio em pedaços. O navegador sempre informa | — | Envie pelo formulário do painel, no navegador, ou por FTP |
| O envio pelo painel para no meio e o arquivo não aparece na pasta | A conexão caiu, ou o envio passou de 300 segundos sem trafegar. O arquivo só ganha nome na pasta depois de chegar inteiro: envio interrompido não deixa pedaço | Aba Log: `Envio interrompido` | Envie de novo. Arquivo grande em link lento vai melhor por FTP |
| `Link simbólico não é seguido pelo painel.` (`403`) | O caminho pedido passa por um link simbólico; o painel não segue nenhum, nem para dentro da própria pasta | Na lista, o item aparece com a marca `link simbólico` | Baixe o arquivo pelo caminho real dele, ou por FTP |
| `Caminho não aceito.` (`400`) na aba Arquivos | Endereço montado à mão, com `..`, barra no início, barra dobrada ou caractere nulo | O endereço digitado | Navegue pelos links da aba Arquivos, a partir da primeira tela |
| `Nome não aceito` (`400`) ao criar uma pasta | O nome tem `/`, espaço, acento, começa com ponto ou passa de 64 caracteres | O nome digitado | Use letras, números, `_`, `-` e ponto. Para uma pasta dentro de outra, crie a de cima, entre nela e crie a de dentro |
| `Pasta de usuário do FTP` (`409`) ao renomear ou apagar na aba Arquivos | A pasta é a de um usuário do FTP, ou tem a de um usuário dentro: o cadastro ficaria apontando para uma pasta que não existe | A tela diz quais usuários; aba Usuários, coluna **Pasta** | Para apagar, remova o usuário com a caixa de apagar a pasta. Para mudar o nome, crie a pasta nova e troque a do usuário em **Editar**. O que está dentro da pasta é renomeado e apagado item por item |
| `Já existe uma pasta ou um arquivo com este nome.` ou `O item já tem este nome.` (`409`) ao renomear | Renomear nunca substitui outro item | A lista da aba Arquivos | Escolha outro nome, ou apague antes o item que está com o nome |
| `Marque a caixa de confirmação. Nada foi apagado.` (`400`) | O pedido de apagar chegou sem a caixa marcada | A tela Apagar | Confira o nome do item, marque a caixa e repita |
| `Apagado em parte` ao apagar uma pasta | A pasta tem mais de 50.000 itens ou levou mais de 20 segundos: o painel apaga até o limite e para; ou um item não pôde ser removido | A tela diz quantos itens saíram e o motivo; aba Log, linha `Arquivo ou pasta apagado` | Clique em **Repetir**, marque a caixa e digite a senha de novo, até a pasta sumir da lista |
| `Nada foi apagado` (`503`) com o aviso de que o painel já está apagando outra pasta | O painel faz um apagamento por vez | — | Espere o outro terminar e repita. A resposta traz `Retry-After: 30` |
| `Nada foi apagado` (`500`) | O sistema recusou remover o item: permissão alterada à mão em `DATA_DIR/dados` ou erro de disco | `docker compose logs painel`; aba Log, evento `falha_comando` | Confira dono e permissão da pasta no host e o disco; depois repita |
| A caixa **Apagar também a pasta** não aparece ao remover um usuário, ou o pedido recebe `409` | Outro usuário usa a mesma pasta, uma de dentro ou uma de fora dela, ou o cadastro aponta para fora de `DATA_DIR/dados` | A tela Remover diz quem mais alcança a pasta | Remova antes os outros usuários ou troque a pasta deles em **Editar**; ou remova só o usuário e apague o que quiser na aba Arquivos |
| `Nome já usado` (`409`) ao criar uma pasta | Já existe pasta, arquivo ou link simbólico com esse nome naquela pasta | A lista da aba Arquivos | Escolha outro nome, ou use a pasta que já existe |
| `Pasta inválida. Veja a regra abaixo do campo.` (`400`) ao criar um usuário | A pasta tem mais de 4 níveis, `..`, barra no início, nível começando por ponto ou caractere fora da regra | O campo **Pasta** | Corrija a pasta, ou deixe em branco para usar o nome do usuário |
| `A pasta passa por um link simbólico, que não é aceito.` ou `Já existe um arquivo com este nome no caminho da pasta.` (`400`) | Um dos níveis da pasta escolhida é link simbólico ou arquivo; o painel e o `manage-user.sh` (`Pasta recusada: ...`) não seguem nem substituem | Aba Arquivos: o item aparece com a marca `link simbólico` ou como arquivo | Escolha outra pasta, ou apague o link ou o arquivo na aba Arquivos |
| `Já existe um usuário com este nome.` (`409`) ou `Usuario ja existe` | O nome já está no cadastro | Aba Usuários ou `./manage-user.sh list` | Use outro nome. Para trocar a pasta de quem já existe, use Usuários ➜ **Editar** ou `./manage-user.sh pasta`: os arquivos ficam onde estavam |
| Um equipamento enxerga arquivos de outro | Os dois usuários têm a mesma pasta, ou a de um fica dentro da do outro | Aba Usuários: a pasta aparece com a marca **dividida** e o nome de quem mais a alcança | Recrie um dos usuários com a própria pasta: [Usuários pelo painel](painel.md#usuarios) |
| O download para no meio | Conexão caiu, ou recebeu menos de cerca de 4 KiB por segundo; o painel não retoma download | Aba Log, linha `Download interrompido`, com os bytes entregues | Baixe de novo, por uma conexão mais rápida; arquivo muito grande em enlace lento sai melhor por FTP |
| Um arquivo aparece na lista sem o botão **Baixar** | É link simbólico ou arquivo especial (FIFO, soquete, dispositivo): o painel só entrega arquivo comum | A marca ao lado do nome | Por FTP ou no host, na pasta do usuário, dentro de `DATA_DIR/dados` |
| A aba do navegador continua com o ícone antigo depois de trocar a logo | O navegador guarda o ícone da aba por conta própria, mesmo com o painel mandando conferir a cada pedido | `curl -k -s https://<IP>:<porta>/favicon.ico \| sha256sum` e `sha256sum web/marca/favicon.ico` dão o mesmo resultado | Feche e abra a aba, ou limpe os dados do site no navegador. Se os resultados forem diferentes, falta rodar o `./deploy.sh` |
| `ERRO: web/marca/<arquivo> falta ou não é uma imagem válida.` no `validate.sh`, ou a construção da imagem do nginx para em `web/marca` | Um dos seis arquivos da marca foi apagado ou trocado por algo que não é PNG nem ICO | `ls -l web/marca/` | `./scripts/gerar-marca.sh` e depois `./deploy.sh`: [Painel web](painel.md#marca) |
| `ERRO: LICENSE falta ou não é o texto oficial da Apache-2.0.`, `ERRO: NOTICE falta ...` ou `ERRO: <arquivo> sem a linha SPDX-License-Identifier: Apache-2.0 no começo.` no `validate.sh`, ou a construção das imagens para em `LICENSE NOTICE` | O `LICENSE` ou o `NOTICE` foi apagado ou alterado, ou um arquivo de código novo ficou sem a linha da licença | `git status --short LICENSE NOTICE` e a mensagem, que diz o arquivo | `git checkout -- LICENSE NOTICE` devolve os dois; no arquivo novo, ponha `# SPDX-License-Identifier: Apache-2.0` na primeira linha, ou na segunda quando ele começa com `#!` |
| `ERRO: o ImageMagick 7 (comando magick) não está instalado neste computador.` | O `gerar-marca.sh` precisa do ImageMagick 7; o servidor não precisa dele para rodar a stack | `magick -version` | Rode o script em um computador que tenha o ImageMagick 7 e leve a pasta `web/marca/` para o servidor |
| O cartão **Rede do FTP** da aba Servidor diz **sem leitura** | O serviço do FTP acabou de subir, ou o vigia dele não está publicando a rede | `docker exec allsafe-ftp ls -l /auth/rede.estado` | Espere alguns segundos e abra a aba de novo. Se o arquivo não existir, `docker logs allsafe-ftp --tail 30` mostra se o vigia subiu; `./deploy.sh` refaz o container |
| Um cartão de container da aba Servidor diz **sem leitura** | O container acabou de subir, ou parou de publicar os recursos dele: leitura com mais de 90 s não vale | `docker exec allsafe-ftp ls -l /auth/recursos.estado` e `docker exec allsafe-ftp-nginx ls -l /estado/recursos.estado` | Espere alguns segundos e abra a aba de novo. Se o arquivo do nginx não existir, `docker logs allsafe-ftp-nginx --tail 30` mostra o aviso da pasta `/estado`; `./deploy.sh` refaz os containers e a pasta |
| A sessão cai com a aba Servidor aberta em **Atualizar sozinha** | A atualização automática não conta como uso do painel | `grep '^PAINEL_SESSAO_MINUTOS=' .env` | Entre de novo. Para acompanhar por mais tempo, aumente o tempo sem uso, de `1` a `720` minutos |
| A aba Serviço diz **sem medida agora** ou **pelo menos** na fila de um destino | A pasta do destino é grande: a medida da fila tem prazo e teto e parou antes do fim, ou o tempo da tela acabou antes daquela pasta | O tamanho da pasta, em **Tamanho das pastas**, na mesma aba | Nada a corrigir: a passada do destino não usa essa medida. Recarregue a aba depois de 20 s para medir de novo |
| Um arquivo aparece em **Últimos não enviados**, na aba Serviço | O destino recusou o arquivo em três passadas seguidas, ou ele está fora do que o destino aceita: acima do limite, vazio, no bot, ou com nome longo demais | O motivo ao lado do arquivo | Corrija a causa e mande o arquivo pelo botão do destino na aba Arquivos: a passada não volta a ele |
| A sessão cai sozinha | 4 horas sem uso, teto de 12 horas, troca do endereço do cliente ou reinício do painel | `grep '^PAINEL_SESSAO_MINUTOS=' .env` | Entre de novo. O tempo sem uso vai de `1` a `720` minutos |
| `O envio não partiu deste painel.` ou `Formulário sem token válido.` (`403`) | Aba antiga, depois de sair ou de a sessão vencer, ou painel aberto por um intermediário que troca o endereço. Em versão anterior à `0.14.0`, o navegador era recusado em todo envio, inclusive na entrada | `cat VERSION` | Abra a página de novo, direto pelo endereço do painel, e repita. Em versão anterior à `0.14.0`, atualize a stack |
| Removi o usuário inicial e quero ele de volta | O `FTP_USER` é criado uma vez, na instalação; removido, o serviço `ftp` não o recria, e o log diz `removido pelo administrador; não é recriado` | `docker compose logs ftp \| grep 'Usuário inicial'` | Usuários ➜ **Novo usuário**, com o mesmo nome e a senha que quiser, ou `./manage-user.sh add <usuario>` |
| Troquei a senha do usuário inicial pelo painel e, depois de um reinício, voltou a valer a do arquivo | O arquivo `.secrets/ftp-usuario-inicial-senha.txt` foi alterado depois da troca: o serviço `ftp` aplica o arquivo sempre que o conteúdo dele muda | `docker compose logs ftp \| grep 'Usuário inicial'` | Troque de novo pelo painel, ou grave a senha desejada no arquivo: [Segredos](segredos.md#trocar-a-senha) |
| `Pasta inválida`, `A pasta passa por um link simbólico` ou `Já existe um arquivo com este nome` ao trocar a pasta (`400`) | A pasta sai das regras, ou passa por um link simbólico ou por um nome que já é de um arquivo | — | Use até 4 níveis separados por `/`, com letras, números, `_`, `-` e ponto: [Painel](painel.md#usuarios) |
| `Esta já é a pasta do usuário.` (`409`) | A pasta pedida é a que o usuário já tem | — | Nada a fazer |
| Troquei `.secrets/ftp-usuario-inicial-senha.txt`, reiniciei o `ftp` e a senha antiga continua valendo | Versão anterior à `0.29.0`: a senha do arquivo só era gravada na criação do usuário inicial | `cat VERSION` | Atualize a stack: a senha do arquivo passa a ser aplicada na subida seguinte a cada alteração dele |
| Aba Segurança com `Custo das senhas do FTP` em alerta | Há usuário com a senha gravada antes da `0.29.0`, ou em um porte menor: cada tentativa de entrada com esse nome ocupa mais o processador do FTP | — | Troque a senha de cada usuário listado, na aba Usuários ou com `./manage-user.sh passwd`: [Segurança](seguranca.md#custo-das-senhas) |
| `FALHA: FTP_MAX_CLIENTS deve ser um inteiro maior que zero` (ou `FTP_MAX_CLIENTS_PER_IP`) no log do `ftp` ou do `painel` | O valor no `.env` não é um número inteiro de 1 a 99999 | `grep '^FTP_MAX_CLIENTS' .env` | Corrija o valor ou aplique um perfil com `./deploy.sh --size <perfil>` |
| `allsafe-ftp-painel` reiniciando em laço | O entrypoint do painel recusou a configuração | `docker compose logs --tail 20 painel` | Corrija conforme a mensagem `FALHA:`: [Scripts](scripts.md#painel-entrypoint) |
| `allsafe-ftp-nginx` reiniciando em laço | O entrypoint do nginx recusou a configuração ou não achou o soquete nem o certificado do painel | `docker compose logs --tail 20 nginx` | Corrija conforme a mensagem `FALHA:`: [Scripts](scripts.md#nginx-entrypoint). Na dúvida, `./deploy.sh` recria a pasta `nginx/` e sobe na ordem certa |
| `dependency failed to start: container allsafe-ftp is unhealthy` | O painel só sobe depois do FTP, e o nginx depois do painel | `docker compose logs --tail 50 ftp` | Resolva primeiro o FTP, pela tabela [O container não sobe](#o-container-nao-sobe) |
| `bind: address already in use` na porta do painel (container `allsafe-ftp-nginx`) | `PAINEL_PORT` ocupada por outro serviço no mesmo IP | `ss -ltnp` | Troque `PAINEL_PORT` no `.env` |

---

<a name="destinos"></a>

## ☁️ Destinos: S3, rclone e bot do Telegram

Quando um teste, um envio pelo botão ou uma passada não dá certo, o painel diz o motivo em uma frase: no aviso da tela, no cartão do destino (**A última passada parou antes do fim**) e na aba Log. A situação de cada destino e a última passada saem também pelo terminal, sem nenhum segredo:

```bash
docker compose exec painel python3 /opt/painel/servidor.py --destinos
```

**Resultado esperado:** uma linha por destino: `não configurado`, ou `ligado` ou `desligado` com a pasta, o intervalo e a última passada. Com `--copia` no lugar de `--destinos`, sai a situação da [cópia do sistema para o S3](painel.md#copia-do-sistema) e a última cópia.

| O painel diz | Causa | Como verificar | Correção |
|---|---|---|---|
| `o nome do endereço não foi encontrado` | O nome do serviço não resolve de dentro do container do painel | `docker compose exec painel getent hosts <nome>` | Corrija o **Endereço do serviço**, ou o DNS do servidor |
| `o endereço não é aceito pelo painel, ou o serviço mandou o pedido para outro endereço` | O nome leva a um endereço que o painel não alcança (o próprio container, endereço de enlace, de grupo ou reservado), ou o S3 respondeu com um redirecionamento: bucket de outra região ou endereço que não é o do serviço | A **Região** e o **Endereço do serviço** no cadastro do bucket, no serviço | Em **Alterar**, grave a região e o endereço do bucket |
| `não foi possível conectar ao serviço` | Serviço fora do ar, porta fechada ou servidor sem saída para a internet | No servidor: `curl -sS -o /dev/null -w '%{http_code}\n' https://<nome>:<porta>` | Libere a saída HTTPS do servidor para o serviço; a passada seguinte recomeça do mesmo arquivo |
| `o certificado do serviço não foi aceito` | Certificado vencido, de outro nome ou emitido por uma autoridade que o painel não conhece | `openssl s_client -connect <nome>:<porta> -servername <nome> </dev/null 2>/dev/null \| openssl x509 -noout -subject -issuer -dates` | S3, WebDAV ou FTP da rede interna com autoridade própria: entregue o certificado dela ao painel, como em [Destinos](painel.md#destinos). Remoto FTP: o servidor precisa aceitar TLS, no tipo escolhido no formulário, explícito ou implícito |
| `o serviço não respondeu a tempo` | Enlace ou serviço lento: cada operação de rede tem 30 s | A hora das linhas `Envio para o destino não concluído` na aba Log | Nada a fazer se foi uma vez: a passada seguinte recomeça do mesmo arquivo. Se repete, confira o enlace |
| `a resposta do serviço não foi entendida` | O endereço não é de um serviço S3, ou há um intermediário respondendo no lugar dele | O **Endereço do serviço** | Grave o endereço do serviço, sem o bucket e sem caminho |
| `o serviço recusou a credencial ou a permissão` | S3: chave errada, chave sem permissão de gravar no bucket ou relógio do servidor fora de hora. Remoto do rclone: senha, chave privada ou token que o servidor não aceita, token de nuvem que não vale mais, ou usuário sem permissão de gravar na pasta no remoto. Bot: token que não vale mais, bot fora do grupo ou do canal, ou bloqueado pela pessoa | `date` no servidor; **Testar** no cartão | Em **Alterar**, grave as chaves, o acesso do remoto ou o token de novo; ponha o bot de volta na conversa |
| `o bucket ou a conversa não existe para esta credencial` | S3: nome do bucket errado, bucket de outra conta ou **Endereço do bucket** na forma que o serviço não usa. Bot: número da conversa errado, ou a pessoa ainda não iniciou a conversa com o bot | O nome do bucket no serviço; o número da conversa | Corrija em **Alterar** e clique em **Testar** |
| `o arquivo é maior do que o serviço aceita` | Pelo botão **Telegram**: o arquivo passa de [`PAINEL_TELEGRAM_MAX_MB`](configuracao.md#painel). No S3: mais de 5 TiB, ou o serviço recusou pelo tamanho | O tamanho na aba Arquivos | Pelo bot, o arquivo grande não sai; mande pelo botão **S3** ou baixe pelo painel |
| `o arquivo está vazio, e o bot não envia arquivo vazio` | Arquivo de 0 bytes enviado pelo botão **Telegram** | O tamanho na aba Arquivos | Nada a fazer: a API de bot não aceita. O S3 grava arquivo vazio |
| `o nome do arquivo não cabe no destino` | O prefixo mais o caminho do arquivo passam de 1024 bytes, o máximo do nome de um objeto. No rclone, a pasta no remoto mais o caminho, com o mesmo limite | O caminho do arquivo | Encurte o prefixo, a pasta no remoto ou o caminho |
| `o arquivo mudou durante o envio: repita quando ele terminar de chegar` | O arquivo ainda estava chegando quando o botão foi clicado | A data do arquivo na aba Arquivos | Espere o envio do equipamento terminar e clique de novo |
| `outro envio pedido pela tela está em andamento: tente de novo em instantes` | O envio anterior pedido pelo botão ainda não terminou | Aba Log: a linha `Arquivo enviado para o destino a pedido` aparece quando ele acaba | Espere e clique de novo |
| `outro teste está em andamento: tente de novo em instantes` | Dois cliques em **Testar** ao mesmo tempo | — | Espere alguns segundos |
| `um arquivo não pôde ser lido` | Permissão alterada à mão em `DATA_DIR/dados` ou erro de disco | `docker compose logs --tail 30 painel` | Confira dono e permissão da pasta no host e o disco |
| `a pasta escolhida não existe mais dentro dos dados` | A pasta do destino foi renomeada ou apagada | Aba Arquivos | Em **Alterar**, escolha a pasta que existe, ou crie a pasta de novo |
| `faltam os segredos do destino: grave-os de novo`, ou o cartão com a marca **faltam os segredos** | Uma cópia de segurança foi restaurada, os arquivos de `SECRETS_DIR/destinos` foram apagados, ou o arquivo de um remoto do rclone foi alterado fora do painel | A marca no cartão | Em **Alterar**, digite de novo as chaves, o acesso do remoto ou o token e a conversa |
| `o destino está desligado ou sem os segredos` ao clicar em **Enviar agora** | A passada só acontece com o destino ligado e com os segredos | A marca no cartão | Em **Alterar**, marque o destino como ligado. Para um arquivo só, use o botão da aba Arquivos, que funciona com o destino desligado |
| `o S3 espera os outros destinos da mesma pasta entregarem o que falta antes de apagar mais arquivos` | Com **Guardar no S3** e outro destino da mesma pasta parado, bot, remoto do rclone ou S3, a fila do que espera por ele encheu | O motivo no cartão do destino parado | Resolva o destino parado pelo motivo dele, ou remova-o: o S3 volta a enviar |
| `o serviço respondeu com o código <número>` | Resposta que o painel não esperava: `5xx` é problema do lado do serviço, `429` é pedido demais | A situação do serviço | Espere: a passada seguinte recomeça do mesmo arquivo. Se o mesmo arquivo é recusado três passadas seguidas, ele fica para trás e a aba Log ganha `Arquivo recusado pelo destino deixado para trás` |
| `o painel ainda não guardou a chave deste servidor: use Testar`, ou o cartão com a marca **falta testar** | Remoto SFTP gravado sem a **Chave pública do servidor**, ou com o acesso gravado de novo: o painel só envia para o servidor cuja chave ele guardou | A marca no cartão | Clique em **Testar** e confira a impressão digital da linha **Chave do servidor** com a do servidor |
| `a chave do servidor não é a que o painel guardou: confira o servidor e, se a troca for dele, grave o acesso de novo e teste` | O servidor SFTP foi reinstalado ou trocou de chave, ou outro equipamento responde no endereço dele | No servidor SFTP, a impressão digital da chave dele, comparada com a linha **Chave do servidor** do cartão | Se a troca é do servidor, em **Alterar** grave o acesso inteiro de novo e clique em **Testar**. Se não é, não grave: confira a rede antes |
| `a chave privada não abriu: confira a chave e a frase dela` | Frase errada, ou chave privada que o rclone não lê | — | Em **Alterar**, cole o arquivo inteiro da chave, da linha BEGIN à linha END, com a frase dela, e grave o acesso inteiro de novo |
| `o remoto está sem espaço ou acima da cota` | Disco cheio no servidor, ou cota da conta ou da pasta atingida | O espaço livre no servidor ou na conta | Libere espaço no remoto: o painel não apaga nada lá. A passada seguinte recomeça do mesmo arquivo |
| `o rclone parou com um erro que o painel não reconhece` | Resposta do servidor ou da nuvem fora das que o painel distingue. O texto do rclone não vai para a tela nem para o registro, porque pode trazer servidor, usuário e caminho | **Testar** no cartão; a pasta no remoto e a permissão de gravar nela, no serviço | Corrija a pasta no remoto ou a permissão e clique em **Testar** de novo |
| `o rclone está ocupado com outro envio: tente de novo em instantes` | O **Testar** foi clicado com uma passada ou outro envio do rclone em andamento: roda um rclone por vez | A linha **Última passada** do cartão | Espere e clique de novo |
| `a cópia do sistema não tem um S3 escolhido com os segredos gravados` | O S3 que recebia a cópia foi removido, ou nenhum S3 está gravado com as chaves | O cartão **Cópia do sistema**, com a marca **não configurada** | Grave o S3, com as chaves, e escolha-o em **Configurar**, no cartão da cópia |
| `falta a chave pública da cópia nesta instalação` | O arquivo `backup-chave-publica.txt` não está em `SECRETS_DIR`, não traz uma chave, ou o container do painel é de antes de ela existir | `docker compose exec painel test -s /run/secrets/backup_chave_publica; echo $?` (`0` é presente) | `./deploy.sh`, que tira a chave pública da privada, ou cria o par, e recria o painel |
| `a cifra da cópia falhou` | O `age` parou antes do fim, em geral por falta de memória no container do painel | `docker compose logs --tail 30 painel` e a memória do painel, na aba Servidor | Peça a cópia de novo, em hora de menos uso |
| `os usuários estavam sendo alterados e a lista deles não pôde ser lida a tempo` | Um usuário estava sendo criado, alterado ou removido, e a trava da lista não foi solta em 30 segundos | — | Peça a cópia de novo |
| `falta espaço em disco no servidor para montar uma parte da cópia` | Cada parte, já cifrada, é montada em `DATA_DIR/painel` antes de sair, e o disco não tem livres o tamanho de uma parte mais 64 MiB | `df -h` na pasta de `DATA_DIR` | Libere espaço. A parte tem 16 MiB ou mais e cresce com o disco em uso: perto de 1 GiB para cada 9 TiB |
| `há pastas demais, uma dentro da outra, para o painel abrir` | Uma árvore de pastas mais funda do que o limite de arquivos abertos do container | — | Reduza a profundidade das pastas, ou faça a cópia com o `scripts/backup.sh` |
| `outra cópia do sistema está em andamento` | O botão foi clicado, ou o terminal chamado, com uma cópia rodando | A marca **em andamento** no cartão | Espere ela terminar |
| `a cópia foi gravada no destino, mas o arquivo com a soma dela não: faça outra cópia` | O serviço falhou depois de gravar a cópia e antes de gravar o `.sha256` | Os objetos na pasta da cópia, no bucket | Peça outra cópia. A que ficou sem o `.sha256` ainda restaura, com o aviso `soma não conferida` |
| **A cópia anterior foi interrompida pelo reinício do painel** | O container do painel reiniciou, ou a stack foi atualizada, no meio da cópia | `docker compose ps painel`, com o tempo no ar | Clique em **Copiar e enviar agora**. O envio em partes que ficou sem terminar ocupa espaço no bucket até ser desfeito: ponha no bucket a regra que expira envio em partes incompleto |
| A rotina da cópia do sistema não rodou | `0` dias gravados (marca **só pelo botão**), a última cópia tem menos dias do que a rotina, o destino está sem os segredos, ou a rotina foi gravada depois da hora de hoje: ela vale da hora marcada seguinte em diante | A marca e as linhas **Rotina** e **Última cópia** do cartão; `docker compose exec painel python3 /opt/painel/servidor.py --copia` | Em **Alterar**, no cartão da cópia, grave os dias e a hora |
| O bot não mandou na hora um arquivo que chegou | O arquivo chegou com um nome e foi renomeado ou movido por FTP, foi copiado direto no servidor, ou o aviso de chegada não foi gravado: sem o aviso, vale a espera de dois minutos sem mudar | A linha **Ainda chegando** no cartão do bot | Nada a fazer: ele sai sozinho depois da espera. Para mandar já, use o botão **Telegram**, no menu **⋯** (Mais ações) da linha do arquivo |
| O bot não mandou os arquivos que já estavam na pasta | O bot só envia o que chega depois de ser ligado | A linha **Última passada** do cartão | Mande cada um pelo botão **Telegram** da aba Arquivos |
| A conversa recebeu um aviso no lugar do arquivo | O arquivo passa do limite do bot | O tamanho no aviso | O arquivo continua no servidor: baixe pelo painel |
| Os botões **Telegram**, **rclone** e **S3** não aparecem na aba Arquivos | O destino não foi gravado, está sem os segredos, ou `PAINEL_DESTINOS=nao`. A tela Meus arquivos, do usuário do FTP, nunca tem esses botões | A aba Destinos; `grep '^PAINEL_DESTINOS=' .env` | Grave o destino na aba Destinos |
| A aba Destinos não está no menu | `PAINEL_DESTINOS=nao`, ou a sessão é de um usuário do FTP | `grep '^PAINEL_DESTINOS=' .env` | `PAINEL_DESTINOS=sim` e `./deploy.sh` |

---

<a name="ferramentas-de-validacao"></a>

## 🧪 Ferramentas de validação

```bash
./scripts/validate.sh                     # bash -n dos scripts e compose config
./scripts/validate.sh --runtime           # também exige os três serviços running e healthy
docker compose exec ftp /usr/local/sbin/allsafe-ftp-saude && echo atendendo   # o que o healthcheck testa
./tests/testar.sh                       # bateria completa em instância de teste separada
```

**Resultado esperado:** `Validacao FTP concluida.`, `atendendo` e `Bateria aprovada: nenhum desvio.` A bateria não toca na instalação em uso; se ela passa e a sua instalação falha, a diferença está no `.env`, nos dados ou na rede do host. Veja [Scripts](scripts.md#testar).

Ainda travado? Colete e analise:

```bash
TEMP_DIR="$(sed -n 's/^TEMP_DIR=//p' .env | tail -n 1)"   # o TEMP_DIR do seu .env
mkdir -p "$TEMP_DIR"
docker compose logs --no-color ftp painel nginx > "$TEMP_DIR/allsafe-ftp.log"
docker inspect allsafe-ftp allsafe-ftp-painel allsafe-ftp-nginx > "$TEMP_DIR/allsafe-ftp.inspect.json"
```

**Resultado esperado:** dois arquivos em `TEMP_DIR` com o log completo e a configuração efetiva dos containers. Apague-os ao terminar.

> ⚠️ O `inspect` traz as variáveis de ambiente do container. Nenhuma delas é senha (a senha só existe no segredo), mas o arquivo mostra IPs e caminhos do host: revise antes de compartilhar.

---

⬅️ [Fotos da aplicação](aplicacao/README.md) · 🏠 [Documentação](README.md)
