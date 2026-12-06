# 🏗️ Arquitetura — allsafe-ftp-stack

[![English](https://img.shields.io/badge/English-6e7781?style=for-the-badge)](../en/architecture.md)
[![Português (Brasil)](https://img.shields.io/badge/Portugu%C3%AAs_(Brasil)-0969da?style=for-the-badge)](arquitetura.md)
[![Español](https://img.shields.io/badge/Espa%C3%B1ol-6e7781?style=for-the-badge)](../es/arquitectura.md)

↩ [README do projeto](../../README.pt-BR.md) · [Índice da documentação](README.md)

## 💡 Em poucas palavras

A stack tem três containers: o servidor FTP, o painel web que administra os usuários dele e o nginx, a porta de entrada do painel. Quatro "gavetas" sobrevivem a reinícios: uma para os arquivos enviados, uma para a lista de usuários, uma para o certificado do FTP e uma para o certificado e o histórico do painel. Uma quinta pasta, refeita a cada subida, liga o nginx ao painel. O usuário opera pelo painel ou pelo host, com scripts; os equipamentos de rede conectam pela porta do FTP e enviam o backup.

<!-- diagrama: diagramas/visao-geral-diagrama.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    equip@{ shape: hex, label: "Equipamento de rede<br>envia o backup" }
    ftp@{ shape: rect, label: "Pure-FTPd<br>allsafe-ftp, FTPS" }
    puredb@{ shape: cyl, label: "PureDB<br>usuários virtuais" }
    dados@{ shape: lin-cyl, label: "/data<br>uma pasta por usuário" }
    fim@{ shape: stadium, label: "backup guardado" }

    equip --> ftp --> puredb --> dados --> fim
```

<sub>Nível 1 · Diagrama · [fonte](diagramas/)</sub>

**Sequência:** Equipamento de rede ➜ Pure-FTPd (`allsafe-ftp`) ➜ PureDB ➜ `/data` ➜ backup guardado

---

<details>
<summary>Sumário — clique para expandir</summary>

[Mapa da arquitetura](#mapa) · [Componentes](#componentes) · [Volumes](#volumes) · [Rede](#rede) · [Modelo da subida](#subida) · [Opções do `pure-ftpd`](#flags-do-pure-ftpd) · [Healthcheck](#healthcheck) · [Endurecimento](#endurecimento-resumo)

</details>

---

<a name="mapa"></a>

## 🗺️ Mapa da arquitetura

Os três containers, as pastas do host e quem fala com quem, na ordem em que as coisas acontecem.

<details>
<summary>Mapa da arquitetura, com a sequência escrita — clique para expandir</summary>

<!-- diagrama: diagramas/arquitetura-mapa.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    subgraph USO["Quem usa"]
        operador@{ shape: person, label: "Usuário<br>opera a stack" }
        equip@{ shape: hex, label: "Equipamento de rede<br>cliente FTP" }
    end
    subgraph HOST["Host"]
        scripts@{ shape: console, label: "deploy.sh<br>manage-user.sh" }
    end
    subgraph CONTAINERS["Containers · rede allsafe-ftp-network"]
        nginx@{ shape: rect, label: "nginx<br>allsafe-ftp-nginx, 8443/tcp" }
        painel@{ shape: rect, label: "Painel web<br>allsafe-ftp-painel, soquete Unix" }
        ftp@{ shape: rect, label: "Pure-FTPd<br>allsafe-ftp, 2121/tcp" }
    end
    subgraph VOLUMES["Volumes"]
        vnginx@{ shape: lin-cyl, label: "DATA_DIR/nginx<br>soquete e cópia do certificado" }
        vpainel@{ shape: lin-cyl, label: "DATA_DIR/painel<br>administradores e auditoria" }
        vauth@{ shape: cyl, label: "DATA_DIR/auth<br>PureDB" }
        vdata@{ shape: lin-cyl, label: "DATA_DIR/dados<br>arquivos enviados" }
        vcerts@{ shape: lin-cyl, label: "DATA_DIR/certs<br>certificado do FTP" }
    end
    subgraph RESULTADO["Resultado"]
        fim@{ shape: stadium, label: "backup guardado" }
    end

    operador -- "1 · ./deploy.sh" --> scripts
    scripts -- "2 · docker compose build e up -d --wait" --> nginx
    operador -- "3 · HTTPS, TCP 8443" --> nginx
    nginx -- "4 · repassa pelo soquete Unix" --> painel
    painel -- "5 · cria, edita ou remove o usuário" --> vauth
    equip -- "6 · FTPS, TCP 21 para 2121" --> ftp
    ftp -- "7 · grava o arquivo" --> vdata
    vdata -- "8 · arquivo no volume" --> fim
    nginx -. "lê, só leitura" .-> vnginx
    painel -. "cria o soquete" .-> vnginx
    painel -. "grava" .-> vpainel
    painel -. "gerencia e lê" .-> vdata
    painel -. "confere a senha do FTP" ..-> ftp
    ftp -. "consulta" .-> vauth
    ftp -. "lê o certificado" .-> vcerts
    painel -. "lê para a cópia do sistema" .-> vcerts
```

<sub>Nível 2 · Mapa · [fonte](diagramas/)</sub>

| Nº | De ➜ Para | O que acontece |
|---|---|---|
| 1 | Usuário ➜ `deploy.sh` | O usuário executa `./deploy.sh` no host |
| 2 | `deploy.sh` ➜ nginx | O script valida a configuração, constrói as imagens (`docker compose build`) e sobe os três containers (`up -d --wait`), na ordem `ftp`, `painel` e `nginx`: cada um espera o anterior ficar `healthy`, e o nginx, a porta de entrada do painel, é o último |
| 3 | Usuário ➜ nginx | O usuário abre o painel por HTTPS em `8443/tcp`: quem atende é o nginx, que confere a rede de origem e a taxa de pedidos |
| 4 | nginx ➜ Painel web | O pedido aceito é repassado ao painel pelo soquete Unix, com o endereço do cliente |
| 5 | Painel web ➜ `DATA_DIR/auth` | O painel cria, edita ou remove o usuário no PureDB |
| 6 | Equipamento de rede ➜ Pure-FTPd | O cliente conecta por FTPS em `21/tcp`, mapeada para `2121/tcp` |
| 7 | Pure-FTPd ➜ `DATA_DIR/dados` | O arquivo é gravado pelo canal passivo, na faixa do perfil (`30000-30099/tcp` no `small`) |
| 8 | `DATA_DIR/dados` ➜ backup guardado | O arquivo fica na pasta do usuário, no host |

**Apoio**

| Quem | Usa | Como |
|---|---|---|
| nginx | `DATA_DIR/nginx` | lê o soquete e o certificado, somente leitura |
| nginx | `DATA_DIR/nginx/estado` | grava os recursos do container dele, a única pasta em que escreve |
| Painel web | `DATA_DIR/nginx` | cria o soquete, copia o certificado e prepara a pasta `estado` do nginx, a cada subida |
| Painel web | `DATA_DIR/painel` | grava o certificado, os administradores e a auditoria |
| Painel web | `DATA_DIR/dados` | cria pasta, renomeia, apaga e lê os arquivos para o download |
| Painel web | Pure-FTPd | confere a senha do usuário do FTP que entra no painel, pela rede interna da stack |
| Pure-FTPd | `DATA_DIR/auth` (PureDB) | consulta os usuários |
| Pure-FTPd | `DATA_DIR/certs` | lê o certificado |
| Painel web | `DATA_DIR/certs` | lê, somente leitura, para a [cópia do sistema](painel.md#copia-do-sistema) enviada ao S3 |

**Configuração, segredos e registro**

O mapa mostra as peças e os volumes. A configuração, os segredos e o registro ficam nesta tabela:

| Quem | Usa | Como |
|---|---|---|
| `deploy.sh` e `manage-user.sh` | `.env` | cria, lê e grava o perfil |
| Pure-FTPd | `.secrets` (`ftp-usuario-inicial-senha.txt`) | lê a senha na subida, somente leitura |
| Painel web | `.secrets` (`painel-admin-inicial-senha-hash.txt`) | lê o hash inicial na subida, somente leitura |
| Pure-FTPd | registro do container | registra cada entrada e cada transferência, com o usuário e o endereço |

</details>

---

<a name="componentes"></a>

## 🧩 Componentes

| Peça | Onde | Papel |
|---|---|---|
| Serviço `ftp` | [`compose.yaml`](../../compose.yaml) | Container do servidor FTP (`allsafe-ftp`) |
| Serviço `painel` | [`compose.yaml`](../../compose.yaml) | Container do painel web (`allsafe-ftp-painel`); só inicia depois de o `ftp` ficar `healthy` e não publica porta |
| Serviço `nginx` | [`compose.yaml`](../../compose.yaml) | Container da frente web (`allsafe-ftp-nginx`), a única porta publicada do painel; só inicia depois de o `painel` ficar `healthy` e reinicia junto com ele |
| Imagens | [`Dockerfile`](../../Dockerfile) | Três alvos sobre o mesmo `debian:trixie-slim` (Debian 13), fixado por digest. Alvo `ftp`: `pure-ftpd`, `pure-ftpd-common`, `openssl` e o entrypoint do FTP. Alvo `painel`: os mesmos pacotes, `python3`, o painel e o binário do `rclone`, na versão fixada no arquivo e com a soma conferida na construção. Alvo `nginx`: só `nginx` e `openssl`, sem nada do FTP. Os três levam o [`LICENSE`](../../LICENSE) e o [`NOTICE`](../../NOTICE) do projeto em `/usr/share/doc/allsafe-ftp-stack/` |
| Usuários do processo de dados | [`Dockerfile`](../../Dockerfile) | Um por [perfil de usuário](painel.md#perfis), todos com shell `nologin` e sem home: `ftpdata`, uid e gid **10000** (Completo, e dono de tudo o que fica guardado); `ftpenvio`, uid **10002**, no grupo do `ftpdata` (Envio); `ftpleitura`, uid e gid **10003** (Leitura); `ftpsoenvio`, uid e gid **10004** (Só envio), preso em `/data/.entrada/<usuário>`, fora da pasta dos backups. `/data` é `0700` do `root`: a conta só alcança a pasta em que o `chroot` a prendeu |
| Entrypoint | [`ftp/entrypoint.sh`](../../ftp/entrypoint.sh), instalado como `/usr/local/sbin/allsafe-ftp-entrypoint` | Provisiona usuário e certificado, sobe o vigia, o `pure-authd` e o `pure-ftpd` e encerra o container se um deles sair |
| Gestão de usuários | [`ftp/usuario.sh`](../../ftp/usuario.sh), instalado nas imagens do FTP e do painel como `/usr/local/sbin/allsafe-ftp-user` | `add`, `passwd`, `pasta`, `perfil`, `limites`, `del` e `list` no PureDB, os bloqueios por tentativa (`bloqueios`, `desbloquear`), os bloqueios por endereço (`enderecos`, `endereco-bloquear`, `endereco-liberar`) e a lista de quem entra sem TLS (`tls-dispensar`, `tls-exigir`, `tls-lista`), chamado de fora por [`manage-user.sh`](../../manage-user.sh) e, dentro do painel, pelo servidor web |
| Porteiro | [`ftp/porteiro.pl`](../../ftp/porteiro.pl), instalado na imagem do FTP como `/usr/local/sbin/allsafe-ftp-porteiro` | É chamado pelo `pure-authd` a cada entrada, antes da conferência da senha: recusa o endereço, IPv4 ou IPv6, com [bloqueio por endereço](seguranca.md#bloqueio-por-endereco) ou dentro de um prefixo bloqueado, o usuário bloqueado por senhas erradas e, com o [TLS por usuário](seguranca.md#tls-por-usuario) valendo, a sessão sem TLS de quem não foi dispensado pelo administrador |
| Vigia | [`ftp/vigia.pl`](../../ftp/vigia.pl), instalado na imagem do FTP como `/usr/local/sbin/allsafe-ftp-vigia` | Lê em `/dev/log` o que o `pure-ftpd` registra, conta as senhas erradas de cada endereço para cada usuário, grava o [bloqueio por tentativa](seguranca.md#bloqueio-por-tentativa) em `/auth/bloqueios`, soma os erros de cada endereço, IPv4 ou IPv6, com qualquer nome e grava o [bloqueio por endereço](seguranca.md#bloqueio-por-endereco) em `/auth/enderecos`, zera as duas contagens quando a entrada dá certo, escreve no registro do container cada entrada e cada transferência, avisa o painel, em `/auth/chegadas`, de cada arquivo que acabou de chegar inteiro, para o [bot do Telegram](painel.md#destinos) enviar sem esperar, passa ao `ftpdata` o arquivo recebido em pasta com perfil Envio ou Leitura, leva da área de entrada para a pasta do usuário o arquivo recebido de um perfil Só envio, com o [`ftp/entrada.pl`](../../ftp/entrada.pl), e publica em `/auth/rede.estado` os contadores de rede do container e em `/auth/recursos.estado` o processador, a memória e os processos que ele usa e os limites que recebeu, que a aba Servidor do painel mostra. Em Perl, só com o `perl-base` da imagem base |
| Endereço de origem | [`ftp/endereco.pl`](../../ftp/endereco.pl), instalado na imagem do FTP como `/usr/local/lib/allsafe/endereco.pl` | Lê o endereço de origem, IPv4 ou IPv6, e o prefixo, e devolve a escrita única de cada um, que é o nome do arquivo do bloqueio. É carregado pelo porteiro e pelo vigia e chamado pelo `allsafe-ftp-user`; o painel faz a mesma conta no [`painel/enderecos.py`](../../painel/enderecos.py) |
| Painel web | Módulos Python de [`painel/`](../../painel/), em `/opt/painel`; o ponto de entrada é o [`painel/servidor.py`](../../painel/servidor.py) | Servidor em Python, só com a biblioteca padrão; o único script do painel é o `web/vidro.js`, opcional, que o nginx entrega: telas do administrador, tela do usuário do FTP, sessão, auditoria, download e envio de arquivo, um assunto por módulo ([lista](painel.md#modulos)). Atende só o nginx, por soquete Unix |
| Entrypoint do painel | [`painel/entrypoint.sh`](../../painel/entrypoint.sh), instalado como `/usr/local/sbin/allsafe-painel-entrypoint` | Confere a rede privada, gera o certificado, entrega a cópia dele ao nginx e faz `exec` do servidor |
| Frente web | [`nginx/nginx.conf.modelo`](../../nginx/nginx.conf.modelo), [`nginx/cabecalhos.conf`](../../nginx/cabecalhos.conf) e as páginas de erro de [`nginx/erro/`](../../nginx/erro/) | nginx sem root: fecha o HTTPS, fala HTTP/2 com o navegador, recusa quem está fora das redes permitidas, limita taxa de pedidos, conexões e tamanho do pedido, entrega os arquivos estáticos e repassa o resto ao painel. O download de arquivo passa por ele no ritmo do navegador, sem arquivo temporário, e o envio de arquivo pelo painel é repassado enquanto chega, também sem arquivo temporário, só nas duas rotas de envio |
| Arquivos estáticos | [`web/estilo.css`](../../web/estilo.css), [`web/vidro.js`](../../web/vidro.js), [`web/fundo/`](../../web/fundo/) (dois papéis e um traço de circuito), [`web/fontes/`](../../web/fontes/) (Inter e Inter Display, em seis arquivos `woff2`), [`web/robots.txt`](../../web/robots.txt) e os seis arquivos de [`web/marca/`](../../web/marca/), na imagem do nginx em `/usr/share/allsafe-nginx/web` | Aparência, realce opcional em script, fundo, fontes, aviso aos robôs de busca, logo e ícone do painel. O nginx entrega direto, por uma lista fechada de nomes, com os cabeçalhos de segurança de `cabecalhos.conf`, sem ocupar o painel; o estilo tem também uma cópia comprimida, feita na construção da imagem, para o navegador que aceita gzip, e o endereço dele em cada página leva a marca do conteúdo (`?v=` e o começo do SHA-256 do arquivo), que a imagem do painel recebe na construção sem levar o arquivo; o `vidro.js` leva a dele do mesmo jeito. A licença das fontes (SIL Open Font License 1.1) vai na imagem, em `/usr/share/doc/allsafe-ftp-stack/fontes-inter-OFL.txt`, fora do que o nginx entrega. O `/.well-known/security.txt` não é arquivo: o painel monta a cada pedido, com o e-mail de `SEGURANCA_CONTATO_EMAIL` |
| Entrypoint do nginx | [`nginx/entrypoint.sh`](../../nginx/entrypoint.sh), instalado como `/usr/local/sbin/allsafe-nginx-entrypoint` | Confere a rede privada, gera a configuração a partir do modelo e faz `exec` do `nginx` |

O que cada script faz, com parâmetros e saída: [Scripts](scripts.md). Uso e proteções do painel: [Painel web](painel.md).

---

<a name="volumes"></a>

## 💽 Volumes

| Pasta no host | Monta em | Quem monta | Guarda |
|---|---|---|---|
| `DATA_DIR/dados` | `/data` | `ftp` e `painel` | Arquivos dos usuários: cada usuário preso (`chroot`) na pasta do cadastro, `/data/<usuario>` ou a pasta escolhida na criação. O usuário de perfil Só envio fica preso em `/data/.entrada/<usuario>`, de onde o vigia leva cada arquivo para a pasta dele. O `ftp` grava; o `painel` cria a pasta de cada usuário e, na aba Arquivos, lê, cria pasta vazia, renomeia e apaga |
| `DATA_DIR/auth` | `/auth` | `ftp` e `painel` | Base **PureDB**: `pureftpd.passwd` (texto, com o hash das senhas) e `pureftpd.pdb` (compilada), ambos `0600`; `ftp-cert.pem`, cópia do certificado do FTP **sem a chave**; `sem-tls.lista` (`0600`), os usuários dispensados do TLS, quando houver; `limites.lista` (`0600`), os limites próprios de cada usuário que não ficam no cadastro, quando houver; `pastas.lista` (`0600`), as outras pastas liberadas a cada usuário no painel, quando houver; `bloqueios/` (`0700`), um arquivo por bloqueio por tentativa em vigor; `enderecos/` (`0700`), um arquivo por endereço bloqueado no FTP e no painel; `prefixos/` (`0700`), um arquivo por prefixo bloqueado pelo administrador; `chegadas/` (`0700`), os avisos de arquivo recém-chegado pelo FTP, que o painel lê e apaga em segundos; `rede.estado` e `recursos.estado` (`0600`), os contadores de rede e os recursos do container do serviço ftp, para a aba Servidor do painel; `.lock`, a trava das alterações |
| `DATA_DIR/certs` | `/etc/ssl/private` no `ftp`; `/certs` no `painel`, somente leitura | `ftp` e `painel` | `pure-ftpd.pem`: chave e certificado concatenados, `0600`. O `painel` só lê a pasta, para levá-la na cópia do sistema |
| `DATA_DIR/painel` | `/painel` | só `painel` | `tls/painel-cert.pem`, `tls/painel-key.pem` (`0600`), `administradores` (`0600`, o nome e o hash `scrypt` da senha de cada administrador), `auditoria.log` (`0600`), `idiomas` (`0600`, o idioma das telas que cada conta escolheu) e `destinos/` (`0700`), com a configuração e o andamento do S3, do remoto do rclone e do bot do Telegram, sem os segredos deles; pasta `0700` |
| `DATA_DIR/nginx` | `/nginx` | `painel` (grava) e `nginx` (somente leitura) | `painel.sock`, o soquete Unix do painel, e `tls/`, a cópia do certificado e da chave (`0640`) para o nginx; pasta `0750`, do grupo `10001`. Refeita a cada subida. Dentro dela, `estado/` (`0700`, do usuário do nginx), montada à parte no nginx como `/estado`, com gravação: é onde ele publica `recursos.estado`, os recursos do container dele |
| segredo `ftp_usuario_inicial_senha` (`SECRETS_DIR/ftp-usuario-inicial-senha.txt`) | `/run/secrets/ftp_usuario_inicial_senha` (somente leitura) | só `ftp` | Senha do usuário inicial |
| segredo `painel_admin_inicial_senha_hash` (`SECRETS_DIR/painel-admin-inicial-senha-hash.txt`) | `/run/secrets/painel_admin_inicial_senha_hash` (somente leitura) | só `painel` | Hash `scrypt` da senha inicial do primeiro administrador do painel, usado só enquanto não existe nenhum |
| segredo `backup_chave_publica` (`SECRETS_DIR/backup-chave-publica.txt`) | `/run/secrets/backup_chave_publica` (somente leitura) | só `painel` | Chave pública que cifra a cópia do sistema enviada ao S3. Ela não abre nada: a chave privada não é montada em nenhum container |
| `SECRETS_DIR/destinos` | `/segredos` | só `painel` | Chaves de cada S3, acesso de cada remoto do rclone, token de cada bot do Telegram e conversa que recebe, um arquivo `0600` por segredo, com o nome do destino na frente, gravados pelo painel na aba [Destinos](painel.md#destinos); pasta `0700`, vazia até o administrador gravar um destino. É a única pasta de segredos em que um container grava |

Dos arquivos de `.secrets/`, o `ftp` vê um, o `painel` vê dois, o hash da senha inicial e a chave pública da cópia, e o `nginx` não vê nenhum; o `painel` vê ainda a pasta `destinos`, com os segredos que ele mesmo grava. Além disso, o `ftp` e o `painel` têm dois `tmpfs`, `/run` (8 MiB) e `/tmp` (16 MiB), e o `nginx` tem `/run/nginx` (1 MiB) e `/tmp/nginx` (16 MiB), do usuário `10001`. Todos `noexec,nosuid,nodev`.

---

<a name="rede"></a>

## 🌐 Rede

- Rede bridge dedicada `allsafe-ftp-network`, sub-rede `172.29.1.0/29` (variável `FTP_SUBNET`), com os três containers.
- Publicações no host (veja [Configuração](configuracao.md#rede-e-portas) e [Painel web](configuracao.md#painel)):

| Publicação | Para quê |
|---|---|
| `FTP_BIND_IP:FTP_PORT` ➜ `2121/tcp` | canal de controle |
| `FTP_BIND_IP:<faixa passiva>` ➜ a mesma faixa no container | canal de dados, modo passivo, 1:1 (`30000-30099/tcp` no `small`, até `30000-32399/tcp` no `extended`) |
| `PAINEL_BIND_IP:PAINEL_PORT` ➜ `8443/tcp` do `nginx` | painel web, HTTPS |

- O painel não publica nem escuta porta: o nginx o alcança pelo soquete Unix da pasta `DATA_DIR/nginx`, sem passar pela rede.
- O painel fala com o FTP pela rede em dois casos, sempre em `ftp:2121`, dentro desta rede: para ver se ele está no ar, pela saudação da porta, e para conferir a senha do usuário do FTP que entra no painel, com um login em TLS. O cadastro e os arquivos, os dois dividem pelas pastas `auth` e `dados`.
- Quem abre o painel pelo próprio servidor, em `127.0.0.1`, chega ao nginx com o endereço do gateway desta rede (`172.29.1.1`), que já está dentro das redes permitidas por padrão.
- IPv6 é opcional e vem desligado. Com `REDE_IPV6=sim`, o `deploy.sh` acrescenta o arquivo [`compose.ipv6.yaml`](../../compose.ipv6.yaml): a rede ganha a sub-rede `FTP_SUBNET_IPV6` (`fd29:1::/64`) e as três publicações acima se repetem em `FTP_BIND_IPV6` e `PAINEL_BIND_IPV6`, nas mesmas portas. O `pure-ftpd` e o nginx passam a escutar nas duas famílias, e o cliente IPv6 chega aos dois com o endereço real dele. Quem abre o painel pelo próprio servidor, em `::1`, chega ao nginx com o gateway IPv6 da rede (`fd29:1::1`). Veja [IPv6](configuracao.md#ipv6).
- Sem DNS reverso (`-H`): o `pure-ftpd` nunca resolve o IP do cliente.

---

<a name="subida"></a>

## 🔄 Modelo da subida

O que acontece entre o `./deploy.sh` e o container `healthy`.

<details>
<summary>Modelo da subida, com a sequência escrita — clique para expandir</summary>

<!-- diagrama: diagramas/subida-modelo.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    subgraph OPERACAO["Operação"]
        operador@{ shape: person, label: "Usuário" }
        deploy@{ shape: console, label: "deploy.sh<br>instala em um comando" }
    end
    subgraph HOST["Host"]
        env@{ shape: doc, label: ".env<br>configuração e limites" }
        segredo@{ shape: doc, label: ".secrets<br>ftp-usuario-inicial-senha.txt" }
        compose@{ shape: rect, label: "Docker Compose<br>compose.yaml" }
    end
    subgraph CONTAINER["Container allsafe-ftp · raiz somente leitura"]
        entry@{ shape: rect, label: "entrypoint<br>allsafe-ftp-entrypoint" }
        valida@{ shape: diam, label: "variáveis<br>válidas?" }
        pw@{ shape: rect, label: "pure-pw<br>cria ou atualiza o usuário" }
        puredb@{ shape: cyl, label: "PureDB<br>/auth/pureftpd.pdb" }
        dados@{ shape: lin-cyl, label: "/data<br>pasta do usuário" }
        certq@{ shape: diam, label: "certificado<br>existe?" }
        gera@{ shape: rect, label: "openssl<br>autoassinado, 825 dias" }
        cert@{ shape: doc, label: "pure-ftpd.pem<br>/etc/ssl/private" }
        pure@{ shape: rect, label: "pure-ftpd<br>0.0.0.0, 2121" }
        authd@{ shape: rect, label: "vigia e pure-authd<br>bloqueio e porteiro, listas em /auth" }
        saude@{ shape: rect, label: "healthcheck<br>saudação na porta 2121" }
    end
    subgraph RESULTADO["Resultado"]
        pronto@{ shape: stadium, label: "FTP pronto<br>healthy" }
        falha@{ shape: stadium, label: "FALHA no log<br>container não sobe" }
    end

    operador -- "1 · executa" --> deploy
    deploy -- "2 · docker compose build e up -d --wait" --> compose
    compose -- "3 · inicia o container" --> entry
    entry -- "4 · confere usuário, senha, faixa e TLS" --> valida
    valida -- "5a · sim" --> pw
    valida -- "5b · não" --> falha
    pw -- "6 · banco compilado" --> certq
    certq -- "7a · sim: reutiliza" --> cert
    certq -- "7b · não: gera" --> gera
    gera -- "8 · grava o certificado" --> cert
    cert -- "9 · lido na partida" --> pure
    pure -- "10 · conferido a cada 20 s" --> saude
    saude -- "11 · servidor atende" ---> pronto
    deploy -. "gera a senha se vazio, 0600" .-> segredo
    compose -. "lê" .-> env
    entry -. "lê, só leitura" .-> segredo
    entry -. "cria a pasta" .-> dados
    pw -. "grava" .-> puredb
    pure -. "consulta" .-> puredb
    pure -. "pergunta a cada entrada e avisa a senha errada" .-> authd
```

<sub>Nível 3 · Modelo · [fonte](diagramas/)</sub>

| Nº | De ➜ Para | O que acontece | Protocolo e porta | Regra |
|---|---|---|---|---|
| 1 | Usuário ➜ `deploy.sh` | Executa `./deploy.sh` | — | Sem `.env`, o script cria um a partir do exemplo e segue; antes de agir confere Docker, Compose e portas livres |
| 2 | `deploy.sh` ➜ Docker Compose | Roda `docker compose build` e `up -d --wait` com o `.env` | — | Antes roda `config --quiet`; configuração inválida não sobe |
| 3 | Docker Compose ➜ entrypoint | Inicia o container `allsafe-ftp` | — | Raiz somente leitura, `tini` como processo 1 |
| 4 | entrypoint ➜ variáveis válidas? | Confere usuário, senha, faixa passiva e modo TLS | — | Nome `^[a-z_][a-z0-9_-]{0,31}$`, senha de 12 ou mais, faixa entre `1024` e `65535`, TLS de `0` a `3` |
| 5a | variáveis válidas? ➜ `pure-pw` | Sim: na primeira subida cria o usuário inicial (`useradd`); nas seguintes regrava a senha dele (`passwd`), salvo se foi trocada pelo painel e o segredo não mudou, e não o recria se foi removido | — | Usuário virtual com uid e gid `ftpdata`, home `/data/<usuario>` |
| 5b | variáveis válidas? ➜ FALHA no log | Não: o entrypoint sai com `FALHA: <motivo>` | — | O container reinicia em laço até a correção |
| 6 | `pure-pw` ➜ certificado existe? | Compila o banco com `pure-pw mkdb` e segue | — | `pureftpd.passwd` e `pureftpd.pdb` ficam `0600` |
| 7a | certificado existe? ➜ `pure-ftpd.pem` | Sim: reutiliza o certificado que já está no volume | — | O certificado existente nunca é sobrescrito |
| 7b | certificado existe? ➜ `openssl` | Não: gera um autoassinado | — | RSA 3072, SHA-256, 825 dias, SAN `IP:` ou `DNS:` conforme `FTP_CERT_CN` |
| 8 | `openssl` ➜ `pure-ftpd.pem` | Grava o certificado novo, `0600` | — | Em `/etc/ssl/private`, no volume `DATA_DIR/certs` |
| 9 | `pure-ftpd.pem` ➜ `pure-ftpd` | O servidor lê o certificado na partida | — | As variáveis de senha são apagadas (`unset`) antes de os processos subirem; o vigia e o `pure-authd` sobem antes do `pure-ftpd` |
| 10 | `pure-ftpd` ➜ healthcheck | Porta de controle conferida a cada 20 s | TCP `2121` | `start_period` de 20 s, 5 tentativas |
| 11 | healthcheck ➜ FTP pronto | Saudação recebida: container `healthy` | — | Confere que o servidor atende, sem fazer login |

**Apoio**

| Quem | Usa | Como |
|---|---|---|
| `deploy.sh` | `.secrets/ftp-usuario-inicial-senha.txt` | gera a senha se o arquivo estiver vazio, `0600` |
| Docker Compose | `.env` | lê |
| entrypoint | `.secrets/ftp-usuario-inicial-senha.txt` | lê, somente leitura |
| entrypoint | `/data` | cria a pasta do usuário |
| `pure-pw` | PureDB (`/auth/pureftpd.pdb`) | grava |
| `pure-ftpd` | PureDB | consulta |
| `pure-ftpd` | vigia e `pure-authd` | pergunta ao `pure-authd` a cada entrada, antes de conferir a senha, e avisa o vigia de cada senha errada; em `/auth`, o porteiro lê os bloqueios, por tentativa e por endereço, e a `sem-tls.lista`, de quem entra sem TLS, e o vigia grava os bloqueios |

</details>

Nas subidas seguintes a senha do usuário inicial é **regravada** a partir do segredo (`pure-pw passwd`), a não ser que tenha sido trocada pelo painel e o segredo continue o mesmo, e o certificado existente é **mantido**. O usuário inicial removido pelo painel **não é recriado**: a marca `/auth/usuario-inicial.criado` diz que ele já foi criado uma vez. Com o FTP `healthy`, o Compose inicia o painel e, com o painel `healthy`, o nginx: o que cada entrypoint confere está em [Scripts](scripts.md#painel-entrypoint), nas seções do painel e do [nginx](scripts.md#nginx-entrypoint). Nos modos `0` e `1` de `FTP_TLS_MODE`, e quando há usuário dispensado do TLS, o entrypoint do FTP grava um `AVISO` no log antes de subir: [Segurança](seguranca.md#ftp-sem-tls).

<details>
<summary>Detalhe técnico — quem é o processo 1</summary>

Com `init: true` no [`compose.yaml`](../../compose.yaml), o processo 1 do container é o `tini` (`docker-init`), que repassa os sinais e recolhe processos órfãos. Ele inicia o entrypoint, que continua vivo e sobe três filhos, nesta ordem: o vigia (`allsafe-ftp-vigia`), o `pure-authd` e o `pure-ftpd`. Se um dos três sair, o entrypoint encerra os outros e termina com código `1`, e o Docker sobe o container de novo: sem o vigia ninguém seria bloqueado, e sem o `pure-authd` o `pure-ftpd` aceitaria a entrada sem a conferência do porteiro.

Com o [TLS por usuário](seguranca.md#tls-por-usuario) valendo, há um quarto filho: o observador da lista dos dispensados, uma função do próprio entrypoint que relê `/auth/sem-tls.lista` a cada segundo. Quando a lista sai de vazia ou volta a ficar vazia, o entrypoint troca só o processo do `pure-ftpd` que escuta a porta, com o `-Y` novo: o container não reinicia e as sessões em andamento, que são processos à parte, continuam até terminar.

Ao terminar a subida, o entrypoint escreve no log: `FTP pronto em 2121/tcp; TLS=<modo>; passivo=<inicio>-<fim>`. Com o TLS por usuário valendo, a linha diz também como está a entrada sem TLS: `TLS=2; TLS por usuário: nenhum dispensado, sessão sem TLS recusada antes da senha` ou `TLS=2 com exceção por usuário (<n> dispensado(s) do TLS)`. A linha se repete a cada troca de modo, depois de `TLS por usuário: a lista dos dispensados mudou; o FTP troca o modo de entrada sem derrubar as sessões em andamento.` O motivo de cada processo está em [Segurança](seguranca.md#bloqueio-por-tentativa), nas seções do bloqueio por tentativa e do [TLS por usuário](seguranca.md#tls-por-usuario).

</details>

---

<a name="flags-do-pure-ftpd"></a>

## 🚩 Opções do `pure-ftpd`

Linha final do [`ftp/entrypoint.sh`](../../ftp/entrypoint.sh):

| Opção | Efeito |
|---|---|
| `-A` | `chroot` de **todos** os usuários no próprio diretório |
| `-E` | Proíbe login anônimo |
| `-H` | Não resolve DNS reverso do cliente |
| `-j` | Cria o diretório home do usuário se não existir |
| `-R` | Proíbe `chmod` pelo cliente |
| `-c <n>` | Máximo de clientes simultâneos (`FTP_MAX_CLIENTS`) |
| `-C <n>` | Máximo de clientes por IP (`FTP_MAX_CLIENTS_PER_IP`) |
| `-I 15` | Tempo máximo de ociosidade: 15 minutos |
| `-L 10000:8` | Limite de `ls`: 10000 arquivos, profundidade 8 |
| `-u 10000` | UID mínimo autorizado a logar (bloqueia contas de sistema) |
| `-U 133:022` | `umask`: 133 para arquivos, 022 para diretórios |
| `-l extauth:/run/pure-authd.sock` | Antes do PureDB: o `pure-authd` chama o porteiro, que decide se a entrada pode seguir para a conferência da senha ([bloqueio por tentativa](seguranca.md#bloqueio-por-tentativa) e [TLS por usuário](seguranca.md#tls-por-usuario)) |
| `-l puredb:/auth/pureftpd.pdb` | Backend de autenticação |
| `-p INICIO:FIM` | Faixa de portas passivas |
| `-P <ip>` | IP anunciado no `PASV` (`FTP_PASSIVE_IP`) |
| `-S 0.0.0.0,2121` | Escuta na porta 2121 (não privilegiada), só em IPv4. Com `REDE_IPV6=sim` vai `-S 2121`, que escuta em IPv4 e IPv6 |
| `-Y <modo>` | Política TLS (`FTP_TLS_MODE`): veja [Configuração](configuracao.md#tls). Com o TLS por usuário valendo e pelo menos um usuário dispensado, vai `-Y 1`, e a exigência do TLS passa a ser feita usuário por usuário pelo porteiro; sem nenhum dispensado, vai o `-Y 2`: [Segurança](seguranca.md#tls-por-usuario) |

---

<a name="healthcheck"></a>

## 🩺 Healthcheck

```yaml
test: ["CMD", "/usr/local/sbin/allsafe-ftp-saude"]
interval: 20s   timeout: 6s   retries: 5   start_period: 20s
```

Abre a porta de controle (`2121`), de dentro do container, e espera a saudação do servidor: um `pure-ftpd` vivo que não atende deixa de contar como saudável, e o container passa a `unhealthy` depois de cinco verificações seguidas sem resposta. Servidor no limite de conexões (`421`) conta como atendendo. Antes de abrir a porta, o teste exige o soquete do `pure-authd` e o `/dev/log` do vigia. O teste não faz login: veja [`ftp/saude.sh`](scripts.md#ftp-saude). Para conferir também o usuário no PureDB, use `./scripts/validate.sh --runtime`: veja [Scripts](scripts.md#validate).

O painel tem o dele, que pede `/saude` pelo soquete Unix, do jeito que o nginx faz. É um arquivo à parte, que não carrega os módulos do painel: a verificação gasta por volta de 10 ms de processador e cabe na cota do container, sem somar no contador de limite atingido da aba Servidor.

```yaml
test: ["CMD", "python3", "-I", "-S", "/opt/painel/saude.py"]
interval: 20s   timeout: 8s   retries: 5   start_period: 20s
```

E o nginx, que abre uma conexão TLS de verdade na própria porta e pede `/saude`: só fica `healthy` se o caminho inteiro (nginx, soquete e painel) responder.

```yaml
test: ["CMD", "/usr/local/sbin/allsafe-nginx-saude"]
interval: 20s   timeout: 8s   retries: 5   start_period: 20s
```

---

<a name="endurecimento-resumo"></a>

## 🧱 Endurecimento

| Medida | Onde |
|---|---|
| Raiz somente leitura | `read_only: true` |
| Sem privilégios além do necessário | `cap_drop: ALL`; o `ftp` recebe só as capabilities que o `pure-ftpd` usa (chroot, troca de uid e gid, `nice`), o `painel`, só três (`CHOWN`, `DAC_OVERRIDE`, `FOWNER`), e o `nginx`, nenhuma |
| Frente web sem root | o `nginx` roda como uid e gid `10001` (`user: "10001:10001"`) e escuta em porta alta |
| Uma porta só para o painel | só o `nginx` publica porta; o `painel` atende por soquete Unix |
| Sem controle do Docker | nenhum container monta o socket do Docker |
| Sem ganho de privilégio | `no-new-privileges: true` |
| Limites de recurso | `pids_limit`, `mem_limit`, `memswap_limit` igual ao de memória (sem swap), `cpus` (no painel, `cpu_period` e `cpu_quota`), `ulimits.nofile` |
| Log com rotação | `logging: local`, 10 MB × 3 |

Justificativa de cada diretiva e de cada `cap_add`: [Segurança](seguranca.md#hardening-do-compose-yaml-linha-a-linha).

---

⬅️ [Perfis](perfis.md) · 🏠 [Documentação](README.md) · ➡️ [Segurança](seguranca.md)
