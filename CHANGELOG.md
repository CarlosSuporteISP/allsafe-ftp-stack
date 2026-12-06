# 🏷️ Changelog — allsafe-ftp-stack

Histórico de mudanças por versão. A versão segue o formato `MAJOR.MINOR.PATCH` e fica registrada em [`VERSION`](VERSION).

Neste projeto a versão sobe sempre no número do meio (`1.1.0`, `1.2.0`) ou no primeiro: o número de correção fica em zero. As versões foram renumeradas em 2026-10-10 e em 2026-10-11, com o mesmo conteúdo em cada uma; a [tabela de correspondência](#renumeracao) mostra os números de antes e o de agora.

↩ [README do projeto](README.pt-BR.md)

## [1.18.0] - 2026-12-06

O painel ganha um visual novo, de vidro, com o mapa do servidor e dos equipamentos na Visão geral, uma barra de cima com busca, estado do FTP, sino de alertas, tema e perfil, e um script opcional. As listas ficam mais limpas: cada linha mostra uma ação à vista e guarda as demais num menu **⋯** (Mais ações).

### Alterado

- **Lista de Usuários**: cada linha mostra só uma ação à vista e o botão **Mais ações** (ícone ⋯, com o rótulo `Mais ações de <nome>` para leitor de tela), que abre um menu com as demais. Usuário do FTP: **Editar** à vista; no menu, **Dispensar TLS** ou **Exigir TLS** (com `FTP_TLS_EXCECOES=sim`), **Segundo fator** (quando ligado), **Trocar senha** e **Remover**. Administrador: **Trocar senha** à vista; no menu, **Trocar nome**, **Segundo fator** (quando aplicável) e **Remover**, que não aparece na própria conta.
- **Lista de Arquivos**: na aba Arquivos, em **Meus arquivos** e nas pastas liberadas do usuário do FTP de perfil completo, **Abrir** (pasta) ou **Baixar** (arquivo) ficam à vista. No menu **⋯** da linha ficam os botões de envio a destino (Telegram, rclone e S3, quando há destino pronto), **Renomear** e **Apagar**. O item que não abre no painel (link simbólico ou arquivo especial) mantém o texto à vista e leva **Renomear** e **Apagar** no menu.
- **Menu da linha**: fecha com Esc ou com um clique fora, sem script, porque usa o popover nativo do navegador.
- **Tela de entrada**: sem a cena em três dimensões e sem o botão **Pausar movimento**; o formulário fica num cartão de vidro, com os botões de idioma e de tema.
- **Visual**: barra lateral de vidro flutuante, com a marca ALL SAFE FTP e as abas em dois grupos, **Operação** (Visão geral, Usuários, Arquivos) e **Sistema** (Servidor, Destinos, Serviço, Segurança, Bloqueios, Log). Destinos mudou de grupo e vem logo depois de Servidor. A barra recolhe para só os ícones e, no celular, vira uma tab bar flutuante com Visão, Usuários, Arquivos, Servidor e **Mais**. A faixa azul que abria cada aba saiu, o fundo é de seda (claro e escuro) e os painéis de conteúdo são transparentes.
- **Visão geral**: traz o aviso de TLS, a faixa **O que pede ação** (disco, usuários sem enviar há mais de 7 dias e certificado), o mapa do servidor e dos equipamentos, os arquivos recebidos por dia, **Servidor e containers** (processador, memória e disco do servidor e processador e memória dos containers), os dados para configurar o equipamento e a atividade recente. Saíram as caixas de quantidade de usuários, espaço usado e último envio e o gráfico **Último envio por usuário**.
- **Arquivos**: a trilha começa em **Pasta de dados**, sem o caminho do servidor, e os formulários **Enviar arquivo** e **Nova pasta** dizem `Pasta de dados/<pasta>`. A lista ao lado leva as pastas da raiz, como no Finder, e, com o script, um clique seleciona a linha.
- **Servidor**: em tela de 721 a 1279 px, os três containers ficam um por linha.
- **Documentação, nos três idiomas**: o painel, o guia de operação, a instalação, a configuração, a solução de problemas, a aplicação e os READMEs passam a dizer que as ações de linha estão no menu **⋯** (Mais ações). O painel, a segurança, a arquitetura, a aplicação e os READMEs descrevem o visual novo, a barra de cima, o tema, o mapa, o `vidro.js`, a CSP com `script-src 'self'` e os estáticos novos.

### Adicionado

- **Barra de cima**: **Buscar nesta tela** (filtra Usuários, Arquivos na pasta aberta, Meus arquivos e pastas liberadas e Log; sem script é um `GET` com `q`, com o script filtra enquanto se digita), a pílula **FTP no ar** ou **FTP fora do ar**, o sino com os alertas reais (`painel/alertas.py`), o tema e o idioma, e o perfil com **Administradores** e **Sair**. A pílula e o sino são só do administrador.
- **Tema**: claro, escuro ou do sistema, por `POST /tema` com o `csrf`, que grava o cookie `__Host-tema` por um ano (`painel/tema.py`). Também está na tela de entrada.
- **Mapa do servidor e dos equipamentos** (`painel/mapa.py`): o escudo no centro, com o estado do FTP, o modo de TLS e a validade do certificado, e cada usuário do FTP como um equipamento, ligado por um traço que diz o frescor do último arquivo; o traço cortado marca o equipamento sem TLS. Até 10 equipamentos, o resto em `e mais N`, com a legenda de todos; em tela estreita vira uma lista equivalente.
- **`web/vidro.js`**: script opcional que troca o tema na hora do clique, lembra a barra recolhida (no `localStorage` do navegador, chave `allsafe-nav`), filtra a busca enquanto se digita e marca a linha selecionada. Liga o movimento do traço de circuito do fundo só em Chromium de máquina com 4 núcleos e 4 GB ou mais e sem pedido de menos movimento, menos transparência ou mais contraste. Sem ele, tudo funciona.
- **Estáticos servidos pelo nginx**, em lista fechada de nomes: `/vidro.js` (com `?v=<hash>`), `/fundo/claro.jpg`, `/fundo/escuro.jpg`, `/fundo/circuito.svg` e as fontes Inter e Inter Display em `/fontes/`, em subconjunto latino, sob a SIL Open Font License 1.1, com a licença em `web/fontes/OFL.txt`, na imagem e no `NOTICE`.
- **Removido**: `painel/cena.py` e o botão **Pausar movimento**.

### Segurança

- **CSP do painel**: passa a ter `script-src 'self'`; antes era sem script. Continua sem script inline, sem `style` inline, sem `data:` e sem nada de fora: `default-src 'none'; style-src 'self'; img-src 'self'; font-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'`.
- **Casos de teste**: o caso 20 confere também o script, o fundo e as fontes (`200`, o tipo, conteúdo igual ao do projeto e nomes fora da lista recusados), e o caso 39, a linha SPDX também em `web/*.js`. A contagem não muda: 113 funcionais, 162 de segurança e 20 de rede.
- **Segundo fator**: o emissor continua `AllSafe FTP`, para não quebrar o cadastro nos aplicativos.

## [1.17.0] - 2026-10-23

Os perfis passam a aceitar de fato o número de sessões que anunciam: o FTP aceita no máximo metade das portas passivas em sessões ao mesmo tempo, e a faixa de cada perfil tinha uma porta por sessão. A imagem base troca para a versão do Debian com a correção da `libpcre2`.

### Corrigido

- **Faixa passiva dos perfis**: o Pure-FTPd limita as sessões a metade das portas passivas, mesmo com `FTP_MAX_CLIENTS` maior. O `small` anunciava 50 sessões e aceitava 25; acima disso, o equipamento recebia `421`. As faixas passam a ter o dobro de `FTP_MAX_CLIENTS`: `small` 30000-30099, `medium` 30000-30239, `large` 30000-30599, `xlarge` 30000-31199 e `extended` 30000-32399. O `.env.example` e os valores padrão do compose, do FTP e do painel seguem o `small`.
- **Imagem base**: `debian:trixie-slim` de 2026-10-20, com a `libpcre2-8-0` corrigida (CVE-2026-103111), nas três imagens.
- **`./deploy.sh --size` sem o perfil**: sai com o código 64 e a mensagem `Informe o perfil depois de --size.`, sem tocar em nada.

### Alterado

- **Instalação que já existe**: o `.env` não muda sozinho. Com a faixa curta, o `./deploy.sh` e o `./deploy.sh --check-only` mostram um `AVISO` com quantas sessões valem de fato e o fim da faixa que chega a `FTP_MAX_CLIENTS`. Para corrigir, amplie `FTP_PASSIVE_PORT_END` (e libere as portas novas no firewall) ou rode `./deploy.sh --size <perfil>`.
- **`scripts/validate.sh`**: recusa o `.env.example` e o perfil cuja faixa passiva tenha menos que o dobro de `FTP_MAX_CLIENTS`.
- **Casos de teste**: um de rede, que confere na saudação do FTP o número de sessões aceitas. A bateria passa a ter 113 casos funcionais, 162 de segurança e 20 de rede.
- **Documentação, nos três idiomas**: seção **Instalação avançada** no README, logo depois da instalação rápida, e no menu; guia de perfis com a regra da metade, o aviso do `deploy.sh` e o custo de memória do Docker por porta publicada; linha do `421` na solução de problemas; versões do rclone, do age e do Perl em Tecnologias; os programas do FTP em Perl na estrutura de arquivos; diagramas sem sobreposição; versão das fotos igual nos três idiomas.

## [1.16.0] - 2026-10-14

A linha **Limite de processador atingido** do container do painel, na aba Servidor, deixa de acusar a cada entrada no painel: a cota de processador do painel passa a ser medida em períodos de 500 ms, com a mesma média de antes.

### Corrigido

- **Cota de processador do painel**: conferir uma senha gasta uns 65 ms de processador de uma vez, e `cpus: 0.5` dava 50 ms a cada 100 ms. Toda entrada no painel esgotava a cota de um período e somava na linha **Limite de processador atingido**, sem faltar processador. O painel passa a ter a mesma média de `PAINEL_CPU_LIMIT` em períodos de 500 ms: 250 ms a cada 500 ms, no padrão. Em container de prova, 20 conferências de senha, uma a cada 0,4 s, esgotavam a cota em 19 períodos; agora, em nenhum.

### Alterado

- **`PAINEL_CPU_LIMIT`**: o `deploy.sh` confere o valor, calcula a cota de cada período (`PAINEL_CPU_QUOTA`) e a grava no `.env` quando o valor não é `0.5`. Depois de mudar o limite, rode `./deploy.sh`. A média não muda; em carga contínua, a pausa mais longa com a cota esgotada passa de 50 para 250 ms.
- **Aba Servidor**: a porcentagem de **Limite de processador atingido** usa o período da cota de cada container: 500 ms no painel, 100 ms no FTP e no nginx, que continuam com `cpus`.
- **Casos de teste**: um funcional, para a cota de processador do painel. A bateria passa a ter 113 casos funcionais, 162 de segurança e 19 de rede.

## [1.15.0] - 2026-10-13

O painel ganha a aba **Serviço**, de monitoramento: o que o serviço guarda e, para cada destino gravado, o que já foi enviado, o que não foi e o que está na fila, com o nome dos arquivos. A Visão geral traz o resumo. A aba só lê: nada é enviado, repetido nem apagado por ela.

### Adicionado

- **Aba Serviço**, no grupo **Sistema** do menu, só do administrador: as contas do FTP por perfil, os arquivos, o espaço usado, com o que resta livre no disco, e as pastas, com a maior.
- **Envio aos destinos, destino a destino**: uma faixa soma os destinos ligados, os arquivos enviados, a fila e os não enviados, e cada destino gravado, S3, remoto do rclone ou bot do Telegram, em qualquer quantidade, tem um cartão com a pasta, a fila, os não enviados, a última passada e três listas recolhidas: **Próximos da fila**, **Últimos enviados** e **Últimos não enviados**, esta com o motivo de cada arquivo. A cópia do sistema tem um cartão próprio.
- **Tamanho das pastas**: a pasta de cada usuário, da maior para a menor, com quantas contas a usam, os arquivos, o espaço e o último envio.
- **Faixa Envio aos destinos na Visão geral**: destinos ligados, enviados, na fila e não enviados, com o atalho para a aba Serviço, quando há destino gravado.
- **Histórico de envio por destino**: a passada guarda, no andamento de cada destino, os últimos 30 arquivos enviados e os últimos 30 não enviados, com o motivo, e a contagem dos não enviados.
- **Casos de teste**: um funcional e um de segurança, para a aba Serviço. A bateria passa a ter 112 casos funcionais, 162 de segurança e 19 de rede.

### Alterado

- **Menu**: o grupo **Sistema** passa a ter Servidor, Serviço, Segurança, Bloqueios e Log.
- **Fotos**: as da aplicação foram refeitas, nos três idiomas, com a aba Serviço e a faixa nova da Visão geral.
- **Andamento dos destinos**: o gravado por versão anterior continua valendo. As listas e a contagem dos não enviados começam vazias e se enchem com as passadas seguintes; o total enviado continua o de antes.

## [1.14.0] - 2026-10-13

Dois ajustes de tela pedidos pelo uso: a tela Editar usuário passa a acompanhar a largura da janela e o zoom, e nas telas de arquivos os formulários de envio e de nova pasta ficam lado a lado.

### Alterado

- **Formulários de arquivo lado a lado**: nas telas Arquivos, Meus arquivos e Pasta liberada, os cartões **Enviar arquivo** e **Nova pasta** ficam um ao lado do outro, na mesma altura, a partir de 748 px de largura; em tela mais estreita, um embaixo do outro.
- **Cartões Outras pastas e Bloqueios da tela Editar**: passam a ter a largura dos outros cartões, e as listas deles ficam em blocos em qualquer largura, com o rótulo de cada dado.
- **Fotos**: as da aplicação foram refeitas, nos três idiomas.

### Corrigido

- **Tela Editar usuário em janela larga ou com zoom reduzido**: de 1920 a 3840 px de largura, os cartões ficavam presos em três colunas, e a partir de 2560 px, estreitos à esquerda, com o resto da tela vazio. Agora eles se distribuem em colunas de pelo menos 440 px, de uma a cinco, conforme a largura e o zoom, e a tela fica mais curta. O cartão Outras pastas não parte mais a grade em dois blocos. A aba Destinos usa a mesma grade.

## [1.13.0] - 2026-10-13

O administrador passa a liberar a um usuário do FTP outras pastas no painel web, além da pasta do cadastro, cada uma com a permissão dela. Serve para a pasta comum a vários usuários e para a conta que consulta a pasta de outra sem poder alterá-la. A pasta do cadastro continua privada, e o FTP não muda.

### Adicionado

- **Cartão Outras pastas**, na tela **Editar** do usuário: o administrador libera uma pasta com a permissão Leitura, Envio ou Completo, troca a permissão e retira. A lista mostra, para cada pasta, quem mais a alcança, e o cartão avisa quando a pasta é a de outro usuário, contém a pasta dele ou fica dentro dela.
- **Tela Pasta liberada**, do usuário do FTP: cada pasta liberada ganha uma entrada no menu, no grupo **Pastas liberadas**, e abre como a Meus arquivos, com o que a permissão dada naquela pasta deixa fazer. A tela não diz quais outras contas alcançam a pasta.
- **Permissão por pasta, e não pelo perfil**: Leitura navega e baixa; Envio também cria pasta e, com a permissão de envio pelo painel, envia arquivo; Completo também troca o nome e apaga, com a senha do FTP da conta. O perfil continua valendo na pasta do cadastro e no FTP.
- **Conferência a cada pedido**: o painel relê a lista e procura a pasta só entre as do usuário da sessão; liberar, trocar e retirar valem no pedido seguinte, sem encerrar a sessão. Pasta que não foi liberada, pedida direto pelo endereço, responde `404`, com o evento `recusa_pasta`.
- **`./manage-user.sh outras <usuario> [<pasta> leitura|envio|completo|nenhuma]`**: mostra, libera, troca e retira pelo terminal, com as mesmas conferências do painel.
- **Lista `/auth/pastas.lista`**, em `DATA_DIR/auth`, com modo `0600`: uma linha por usuário, gravada só pelo `allsafe-ftp-user`. Entra na cópia do `backup.sh` com o resto do cadastro.
- **Regras da liberação**: até 20 outras pastas por usuário; a pasta do próprio cadastro não entra; o perfil Só envio não recebe, e a troca para esse perfil retira todas; remover o usuário retira as pastas dele; pasta liberada a alguém não tem o nome trocado nem é apagada pelo painel enquanto a liberação existir.
- **Eventos do Log**: `pasta_liberada`, `pasta_retirada` e `recusa_pasta`.
- **Etapa 39 da bateria**: onze casos das outras pastas, três funcionais, seis de segurança e dois de rede. A bateria passa a 111 casos funcionais, 161 de segurança e 19 de rede.
- **Documentação nos três idiomas**: seção Outras pastas no guia do painel, as duas telas novas no guia de fotos, o comando no guia de scripts e os casos novos no guia de segurança.

### Alterado

- **Remoção de usuário com a pasta junto**: recusada também quando outro usuário alcança a pasta por liberação no painel, e não só pelo cadastro.
- **Aba Arquivos**: mostra a quem cada pasta está liberada e não troca o nome nem apaga a pasta liberada, nem a que tem uma liberada dentro.
- **nginx**: a rota de envio da pasta liberada aceita corpo grande, como as outras rotas de envio; o resto de `/pastas/` fica no limite dos formulários.

## [1.12.0] - 2026-10-13

O FTP e o painel passam a atender também por IPv6, por opção de quem instala. Fica desligado por padrão, e nada muda para quem não liga.

### Adicionado

- **`REDE_IPV6`** (`nao` por padrão): com `sim`, a rede dos containers ganha uma sub-rede IPv6 e o FTP, a faixa passiva e o painel são publicados também em IPv6. Liga e desliga pelo `.env` e pelo `./deploy.sh`, que refaz a rede dos containers; os dados ficam.
- **`FTP_SUBNET_IPV6`, `FTP_BIND_IPV6` e `PAINEL_BIND_IPV6`**: a sub-rede IPv6 dos containers, uma faixa local única `/64` (`fd29:1::/64`), e o endereço IPv6 do servidor em que o FTP e o painel são publicados (`::1`).
- **`compose.ipv6.yaml`**: sobreposição do Compose lida só com `REDE_IPV6=sim`. O `deploy.sh` grava `COMPOSE_FILE` no `.env`, para o `docker compose` direto ler os mesmos arquivos; quem nunca ligou o IPv6 não ganha a linha.
- **Mesma regra de rede privada em IPv6**: por padrão só `::1` e faixa local única (`fc00::/7`); endereço global só com `REDE_PERMITIR_IP_PUBLICO=sim`, com o mesmo alerta; `::`, enlace local, multicast, IPv4 escrito em IPv6, zona e colchetes são sempre recusados.
- **`PAINEL_REDES_PERMITIDAS`, `PAINEL_PROXY_CONFIAVEL` e `PAINEL_CERT_CN` aceitam IPv6**: o certificado autoassinado do painel leva `::1` e o `PAINEL_BIND_IPV6` entre os nomes, e o painel aceita ser aberto por endereço IPv6 entre colchetes.
- **Conferências do `deploy.sh` antes de ligar**: IPv6 ligado no kernel do servidor, Docker 27 ou mais novo e ao menos uma rede IPv6 em `PAINEL_REDES_PERMITIDAS`; a rede dos containers é conferida depois da subida. O deploy não muda a configuração do Docker, do kernel nem do firewall do servidor.
- **Bloqueio por endereço com o IPv6 ligado**: o vigia do FTP e o painel leem também as redes IPv6 da stack; o endereço de saída em IPv6 é poupado, como o do IPv4.
- **Aba Segurança**: com o IPv6 ligado, mostra o endereço do FTP e o do painel em IPv6.
- **Etapa 38 da bateria**: nove casos de IPv6, dois funcionais, quatro de segurança e três de rede. A bateria passa a 108 casos funcionais, 155 de segurança e 17 de rede; em servidor sem IPv6 no kernel, os nove ficam de fora.
- **Documentação nos três idiomas**: seção de IPv6 no guia de configuração, pré-requisito na instalação, rede e escuta na arquitetura, regra e exemplo de firewall no guia de segurança, e as mensagens novas na solução de problemas e no guia de scripts.

### Alterado

- **Pure-FTPd**: escuta em IPv4 e IPv6 (`-S 2121`) só com `REDE_IPV6=sim`; sem a opção, continua em `-S 0.0.0.0,2121`.
- **nginx**: com a opção, escuta também em `[::]:8443`, com as mesmas regras `allow` e `deny`.
- **`scripts/validate.sh`**: valida o Compose também com a sobreposição do IPv6.

### Corrigido

- **Guia de solução de problemas, nos três idiomas**: cinco linhas de tabela tinham barra vertical sem escape dentro de comando, e a linha aparecia cortada na página.

## [1.11.0] - 2026-10-12

A documentação passa a existir também em espanhol, completa, ao lado do inglês e do português.

### Adicionado

- **Documentação em espanhol**: `README.es.md`, `SECURITY.es.md` e `MARCA.es.md` na raiz, e a pasta `doc/es/` com os treze guias: índice, instalação, configuração, arquitetura, segurança, segredos, scripts, operação, cópia de segurança, perfis, painel, solução de problemas e o guia das telas. As seções e as âncoras são as mesmas dos outros dois idiomas. Comando, variável, nome de arquivo, valor do `.env` e saída de programa ficam como são; o texto de tela é citado como aparece no painel em espanhol.
- **Diagramas em espanhol**: os 21 diagramas, com a fonte em `doc/es/diagramas/` e o visualizador da pasta.
- **Fotos do painel em espanhol**: as 80 telas do guia das telas e as 10 do README, em `doc/es/aplicacion/imagenes/` e `doc/es/imagenes/`, capturas reais da versão `1.11.0` com o painel em espanhol e os mesmos dados de exemplo; na seção de idioma, as telas de comparação são as do português e do inglês.
- **Três selos de idioma no topo de toda página**, em inglês, português e espanhol, com o da página em destaque, no lugar da linha de troca entre dois idiomas.
- **`scripts/validate.sh` confere os três idiomas**: toda variável do `.env.example` tem de estar também no guia de configuração em espanhol, o `SECURITY.es.md` passa pela mesma conferência dos outros dois e o `MARCA.es.md` tem de existir.

### Alterado

- **`.dockerignore`**: `README.es.md`, `SECURITY.es.md` e `MARCA.es.md` ficam fora do contexto da imagem, como os pares em inglês e em português.
- **Tabela de arquivos dos README** e seção de como as fotos foram feitas, no guia das telas: citam os três idiomas.

### Corrigido

- **Seção Versão dos README em inglês e em português**: dizia `1.1.0`; passa a dizer a versão publicada.
- **Guia de solução de problemas**: o limite da sessão do painel é de `1` a `720` minutos; o texto dizia `120`.
- **Guia de segurança**: uma frase cortada na parte do FTP sem TLS, uma vírgula que faltava na lista de versões e a contagem de casos da tabela de testes, que agora diz 106 funcionais e 151 de segurança; a lista do `.dockerignore` cita o `README.es.md`.

## [1.10.0] - 2026-10-12

O remoto do rclone passa de seis para 41 tipos, com o Mega, o FTP com TLS e os armazenamentos dos provedores de nuvem.

### Adicionado

- **35 tipos novos no remoto do rclone**, 41 no total, em quatro grupos: servidores de arquivos (SFTP, WebDAV, FTP com TLS e Seafile), nuvens de arquivos (Google Drive, OneDrive, Dropbox, pCloud, Box, Mega, Proton Drive, Yandex Disk e outras), armazenamento de provedores de nuvem (Azure Blob Storage, Azure Files, Backblaze B2, Google Cloud Storage, OpenStack Swift, QingStor, Storj e Akamai NetStorage) e transferência de arquivos para empresas. O remoto continua só recebendo: nenhum tipo lista, baixa, move ou apaga.
- **FTP só com TLS**: o remoto FTP envia com TLS explícito ou implícito e com o certificado do servidor conferido. Não existe combinação do formulário que grave FTP sem TLS.
- **Mega só por HTTPS**: o padrão do rclone é transferir os arquivos do Mega por HTTP sem TLS; o painel fixa o HTTPS e recusa o arquivo do remoto em que ele falta ou está desligado.
- **Lista fechada**: cada tipo entra com os campos que o painel conhece e a forma de cada valor. Comando a executar, arquivo local, proxy, certificado sem conferência e remoto que embrulha outro não estão nela, e o arquivo do remoto é conferido de novo antes de cada envio. Dos 69 tipos do rclone desta versão, 28 ficam de fora, com o motivo no guia do painel.
- **Servidor em endereço interno recusado** nos 14 tipos em que o administrador escolhe o servidor, pela mesma regra do S3 e do WebDAV.
- **Comando do token na tela**: nos doze tipos que pedem o **Token da conta**, o formulário mostra o comando `rclone authorize` pronto.
- **Pasta no remoto obrigatória nos tipos de bucket**, começando pelo nome do bucket ou do contêiner, que já precisa existir; o painel não cria bucket.
- **Bateria**: dois casos funcionais e três de segurança para os tipos novos, com a lista do painel conferida contra o rclone da imagem em container sem rede e o FTP com TLS provado em um servidor da própria stack. São 106 casos funcionais, 151 de segurança e 14 de rede.

### Alterado

- **Tela de escolha do tipo**: as seis opções dão lugar a uma lista de seleção com os quatro grupos, sem script.
- **Fluxograma dos destinos**: o remoto do rclone passa a mostrar servidor, nuvem ou serviço de arquivos, e a gravação por HTTPS, SSH ou FTP com TLS.
- **Guias do painel, de segurança, de telas, de scripts e de solução de problemas**: os 41 tipos, com a tabela do que cada um pede, em português e em inglês; no guia de telas, a foto da escolha do tipo refeita e a do formulário do Mega.

## [1.9.0] - 2026-10-12

O segundo fator passa a ser obrigatório para toda conta do painel, e quem ainda não cadastrou cadastra na própria entrada.

Quem atualiza de uma versão anterior: na primeira entrada depois da atualização, cada conta do painel, administrador e usuário do FTP, é levada a cadastrar um aplicativo autenticador antes de entrar. Para manter a entrada como era, grave `PAINEL_SEGUNDO_FATOR_OBRIGATORIO=nao` no `.env` e rode `./deploy.sh`. O FTP não muda.

### Adicionado

- **Segundo fator obrigatório**: variável `PAINEL_SEGUNDO_FATOR_OBRIGATORIO`, `sim` por padrão. Toda conta que entra no painel, administrador e usuário do FTP, passa pela senha e pelo código de seis dígitos do aplicativo autenticador. Com `nao`, vale o modo da `1.7.0`: cada administrador liga o dele. Valor fora de `sim` e `nao` é recusado pelo `deploy.sh` e pelo container do painel.
- **Cadastro na entrada**: a conta sem segundo fator, depois da senha, vê o código QR e a chave e só entra com o primeiro código certo do aplicativo. A chave só é gravada nesse momento, a espera vale 10 minutos e não abre tela nenhuma do painel; código errado não grava nada. Conta que já tem o fator não recebe cadastro novo por esse caminho.
- **Segundo fator do usuário do FTP**: quem entra no painel com a conta do FTP também cadastra o aplicativo. Vale só para o painel: no FTP, a conta continua entrando com a senha. A chave fica em `.secrets/segundo-fator/ftp.<nome>.txt`, `0600`.
- **Zerar o segundo fator de um usuário do FTP**: botão **Segundo fator** na linha do usuário, na aba Usuários, para quem já cadastrou, com a senha do administrador; pelo terminal, `--segundo-fator desligar ftp.NOME`. O administrador nunca vê a chave. Remover o usuário pelo painel apaga a chave dele.
- **Auditoria**: `fator_cadastrado_na_entrada` e `usuario_fator_desligado`, com a descrição nos três idiomas na aba Log.
- **Bateria**: quatro casos funcionais e quatro de segurança para o cadastro na entrada, com o administrador e o usuário do FTP. São 104 casos funcionais, 148 de segurança e 14 de rede.

### Alterado

- **Desligar o segundo fator**: com a obrigação ligada, desligar o de uma conta é mandá-la cadastrar de novo na entrada seguinte, com uma chave nova. A tela avisa para trocar também a senha quando o aparelho foi perdido ou roubado.
- **Aba Usuários e aba Segurança**: a linha de cada administrador mostra quem ainda cadastra na próxima entrada, e o item do segundo fator da conferência diz se a obrigação está ligada.
- **Fluxograma da entrada do painel**: ganha o cadastro do segundo fator, com a sequência renumerada nos guias e nos README.
- **Telas da entrada**: o atalho **Voltar para usuário e senha** fica afastado da caixa de aviso, na tela do código e na do cadastro.
- **Guia de telas**: fotos refeitas na `1.9.0`, com o segundo fator obrigatório, em português e em inglês; entram a tela **Cadastre o segundo fator**, da entrada, e a de desligar o segundo fator de um usuário do FTP.

## [1.8.0] - 2026-10-12

O painel passa a ter espanhol, ao lado do português e do inglês.

### Adicionado

- **Painel em espanhol**: botão **ES**, com a bandeira, ao lado de **PT** e **EN**, embaixo do menu de todas as telas e na tela de entrada. Mudam todas as telas, os avisos, os erros dos formulários e a descrição de cada registro da aba Log; a data e os números ficam como em português.
- **Catálogo do espanhol**: `painel/idioma_es.py`, com os mesmos textos do catálogo do inglês e as mesmas mensagens do comando de usuários. O tratamento é formal.
- **Bot do Telegram em espanhol**: o campo **Idioma das mensagens** do destino passa a oferecer Español, para a legenda de cada arquivo e os avisos.
- **Conferência dos dois catálogos**: `./scripts/validate.sh` exige a tradução de cada texto das telas em inglês e em espanhol, com os mesmos nomes entre chaves e as mesmas marcas de HTML do texto em português.
- **Bateria**: um caso funcional percorre todas as telas em espanhol, com o administrador e os quatro perfis de usuário do FTP. São 100 casos funcionais, 144 de segurança e 14 de rede.

### Alterado

- **Escolha do idioma**: o cookie da tela de entrada e a escolha gravada de cada conta passam a aceitar `es`, além de `pt` e `en`.
- **Fotos da aplicação**: refeitas com os três botões de idioma, mais a tela de entrada e a Visão geral em espanhol.

## [1.7.0] - 2026-10-12

A entrada do painel ganha o segundo fator: depois da senha, o código de um aplicativo autenticador.

### Adicionado

- **Segundo fator na entrada do painel**: cada administrador liga o dele na aba Usuários, botão **Segundo fator** da própria linha. Com ele ligado, usuário e senha certos não abrem sessão: o painel pede o código de seis dígitos do aplicativo autenticador (TOTP, RFC 6238), e só então entra. É opcional, por conta, e vale só para o painel: o FTP não muda.
- **Chave por código QR**: a tela de ligar mostra a chave em código QR, desenhado pelo próprio painel, e em texto, para digitar. O fator só liga depois de um código certo e da senha da conta, o que prova que o aplicativo ficou com a chave.
- **Código de uso único**: o mesmo código não entra duas vezes. O código vale 30 segundos, com um passo de folga para cada lado.
- **Erros contados**: código errado conta no bloqueio do endereço, como a senha errada. Cinco códigos errados encerram a espera e a entrada recomeça pela senha; dez códigos recusados para a mesma conta em 15 minutos pausam a entrada dela.
- **Desligar**: o próprio administrador ou outro desliga na aba Usuários, com a senha de quem está na sessão. Para quem perdeu o aparelho e não tem outro administrador, `servidor.py --segundo-fator desligar <nome>`, pelo terminal; `--segundo-fator` mostra a situação de cada conta.
- **Chave guardada como segredo**: um arquivo `0600` por administrador, em `SECRETS_DIR/segundo-fator`, fora da cópia de segurança. Depois de ligado, a chave não volta para a tela, e nunca vai para a aba Log.
- **Aba Segurança e aba Log**: a aba Segurança diz quais administradores entram só com a senha; a aba Log registra a senha aceita à espera do código, o código recusado e o fator ligado e desligado.
- **Bateria**: cinco casos funcionais e quatro de segurança para o segundo fator. São 99 casos funcionais, 144 de segurança e 14 de rede.

### Alterado

- **Fluxograma da entrada do painel**: ganha a conferência do segundo fator, com a sequência escrita.
- **Guia de segurança**: o tempo da bateria passa a dizer cerca de 1 hora e 40 minutos, que é o que ela leva.

## [1.6.0] - 2026-10-12

Dois ajustes de tela pedidos pelo uso: a aba Destinos fica mais curta e a aba Segurança perde uma frase.

### Alterado

- **Cartão Cópia do sistema recolhido**: na aba Destinos, o cartão mostra só o título e a marca da situação, e abre com um clique no título. Ele já vem aberto quando há cópia em andamento, cópia que não foi concluída ou segredos faltando. O que o cartão mostra e faz depois de aberto não mudou.
- **Fotos**: as da aba Destinos e a da aba Segurança foram refeitas, nos dois idiomas.

### Removido

- **Frase ao pé da aba Segurança**: sai a frase que mandava conferir a impressão digital antes de aceitar o certificado. A validade e a impressão digital dos dois certificados continuam na lista da aba.

## [1.5.0] - 2026-10-12

A aba Destinos ganha um terceiro tipo de destino: o remoto do rclone, para o que o S3 não alcança.

### Adicionado

- **Remoto do rclone**: o cartão **Remoto do rclone**, na aba Destinos, envia os arquivos de uma pasta a um servidor SFTP ou WebDAV, ou a uma nuvem de arquivos (Google Drive, OneDrive, Dropbox e pCloud). O administrador escolhe o tipo, preenche o acesso e a pasta no remoto, tudo pela web, e cada tipo aceita até 20 destinos, como o S3 e o bot.
- **Só envia**: o painel pede ao rclone que grave cada arquivo, e nada mais. Não lista, não baixa, não sincroniza e não apaga nada no remoto, pela tela, pela rotina ou pelo terminal, e o arquivo continua no servidor.
- **Acesso guardado como segredo**: senha, chave privada, frase e token ficam em um arquivo `0600` por destino, em `SECRETS_DIR/destinos`, e não voltam para a tela nem para a aba Log, que registra só o tipo do remoto. Para manter o acesso gravado, os campos ficam em branco; **Novo com o mesmo acesso** o copia dentro do servidor.
- **Chave do servidor conferida no SFTP**: o **Testar** guarda a chave que o servidor apresenta e o cartão mostra a impressão digital dela, para conferir com a do servidor. Sem a chave guardada nada é enviado, e se ela mudar o envio para. No WebDAV e nas nuvens, o certificado do servidor é conferido.
- **Um arquivo só**: na aba Arquivos, o botão **rclone** da linha envia aquele arquivo ao remoto na hora, com a tela de escolha quando há mais de um.
- **Pelo terminal**: `servidor.py --destinos` mostra os remotos junto com os outros destinos, e `--destinos enviar <destino>` faz a passada de um deles.
- **Motivo da falha em uma frase**: o cartão diz por que a passada parou (chave do servidor trocada, acesso recusado, nome não encontrado, sem espaço e os demais), sem o texto do rclone, que pode trazer servidor, usuário e caminho.
- **Fluxograma do envio aos destinos**, com a sequência escrita, no guia do painel.
- **Bateria**: quatro casos funcionais e sete de segurança para o remoto do rclone, contra um servidor SFTP e WebDAV de teste. São 94 casos funcionais, 140 de segurança e 14 de rede.

### Alterado

- **Imagem do painel**: passa a ter o binário do rclone `1.75.2`, com a soma conferida na construção, que falha se o arquivo baixado for outro. A imagem cresce de 273 MB para 388 MB. A versão só muda com a troca do número e das somas no `Dockerfile`: o rclone não se atualiza sozinho.
- **Ordem da passada**: primeiro os bots, depois os remotos do rclone, depois os S3 que copiam e, por último, os que guardam.
- **Rota do formulário do remoto**: `/destinos/rclone` aceita até 32 KiB, para caber a chave privada ou a credencial; o teto vale só nela, no painel e no nginx.
- **Bateria**: passa a pedir `ssh-keygen` e `setsid` no computador que a roda.
- **Fotos da aba Destinos**, nos dois idiomas, com as telas desta versão.

## [1.4.0] - 2026-10-11

O painel passa a mandar a cópia do sistema inteiro para um armazenamento S3, pelo botão ou por rotina.

### Adicionado

- **Cópia do sistema para o S3**: o cartão **Cópia do sistema**, no alto da aba Destinos, junta as pastas `auth`, `dados`, `certs` e `painel` em um arquivo só, cifrado com a chave pública da cópia, e o envia a um dos armazenamentos S3 gravados. É a mesma cópia que o `scripts/backup.sh` faz, e o `scripts/restaurar.sh` a abre sem mudança, com a soma conferida pelo arquivo `.sha256` que vai junto.
- **Botão e rotina**: **Copiar e enviar agora** pede a cópia na hora; a rotina a faz a cada 1 a 30 dias, na hora marcada. O cartão mostra a cópia em andamento, a última cópia e, quando ela não é concluída, o motivo em uma frase.
- **Pelo terminal**: `servidor.py --copia` mostra a situação, e `--copia enviar` faz a cópia e só volta quando ela termina.
- **Nada é apagado no destino**: as cópias se acumulam no bucket, e o prazo delas é da regra do próprio bucket. A cópia que para no meio não deixa objeto no destino.
- **Só o administrador**: o cartão, o formulário, que pede a senha atual, e o botão. Cada passo fica na aba Log: `copia_gravada`, `copia_pedida`, `copia_enviada`, `copia_falhou` e `copia_sem_destino`.
- **Bateria**: quatro casos funcionais e um de segurança para a cópia do sistema. São 90 casos funcionais, 133 de segurança e 14 de rede.

### Alterado

- **Container do painel**: passa a ter o `age`, a pasta dos certificados só para leitura e a chave pública da cópia como segredo montado. A chave privada continua fora dele. A cópia roda em um processo à parte, com a prioridade mais baixa, dentro dos limites de memória e de processador do painel.
- **`deploy.sh`**: quando a chave pública da cópia muda, recria o painel, para a cópia enviada ao S3 sair cifrada com a chave atual.
- **Fotos da aba Destinos**, nos dois idiomas, com as telas desta versão.
- **Selos do README**: o estágio da versão e o suporte da linha passam a ter um selo cada (`estável` e `LTS`), no lugar do selo único.

## [1.3.0] - 2026-10-11

Cada tipo de destino aceita vários: várias pastas ligadas ao S3 e ao Telegram, e o mesmo acesso S3 ou o mesmo bot servindo a outra pasta, outro bucket ou outra conversa.

### Adicionado

- **Vários destinos de cada tipo**: até 20 armazenamentos S3 e 20 bots do Telegram, cada um com a pasta, o intervalo, o andamento e os segredos dele, e um cartão por destino na aba Destinos. O campo **Nome**, opcional, identifica o destino na tela.
- **Novo com o mesmo acesso**: o destino novo aproveita as chaves ou o token e a conversa de um destino que já funciona. O segredo deixado em branco é copiado dentro do servidor, de arquivo para arquivo, sem passar pelo navegador. **Novo S3** e **Novo bot** abrem o formulário em branco.
- **Destino repetido recusado**: dois destinos não levam a mesma pasta, ou uma pasta de dentro dela, ao mesmo lugar (o mesmo endereço, bucket e prefixo, ou o mesmo bot com a mesma conversa).
- **Escolha do destino no envio de um arquivo**: na aba Arquivos, com mais de um destino pronto do tipo, o botão **Telegram** ou **S3** abre a tela que pergunta qual recebe. Com um só, o envio continua direto.
- **Bateria**: três casos funcionais e um de segurança para os vários destinos. São 86 casos funcionais, 132 de segurança e 14 de rede.

### Alterado

- **Guardar no S3 espera todos os outros destinos da pasta**: o arquivo só sai do servidor depois de gravado nesse S3 e entregue por todos os outros destinos ligados que levam aquele arquivo, bots e outros S3. A linha do cartão passa a se chamar **À espera de outro destino**. Em cada passada, os bots entregam primeiro, depois os S3 que copiam e, por último, os que guardam.
- **Nome fixo de cada destino**: o primeiro de cada tipo continua `s3` e `telegram`, e os seguintes são `s3-2` a `s3-20` e `telegram-2` a `telegram-20`. É o nome que aparece na aba Log, nos arquivos de segredo e no terminal: `--destinos` mostra uma linha por destino, e `--destinos enviar <destino>` faz a passada de um. A instalação com os destinos da `1.2.0` sobe com eles ligados, sem reenvio e sem mudança nos arquivos.
- **Fotos da aba Destinos**, nos dois idiomas, com as telas desta versão.

### Corrigido

- **Botões com e sem ícone na mesma linha**: ficavam alguns pixels desalinhados, como **Testar** e **Enviar agora** no cartão de um destino. Agora assentam na mesma altura em todas as telas.

## [1.2.0] - 2026-10-11

Nada apaga nem lê no destino, por nenhum caminho: o que o painel pode pedir a um bucket e a um bot virou lista fechada. A explicação da aba Destinos foi para o alto da tela, e a linha do limite de processador da aba Servidor passou a mostrar o que acontece agora, e não o que aconteceu desde a subida.

### Adicionado

- **Lista fechada do que sai do painel para um destino**: no S3, só gravar um objeto e criar, concluir ou abandonar um envio em partes; no bot, só enviar arquivo e enviar mensagem. O pedido que não está na lista é recusado antes de sair do servidor, com o motivo "o painel não faz esse pedido a um destino". Apagar ou ler objeto, apagar vários, mexer no bucket ou nas regras dele, e apagar, editar ou ler mensagem não saem do painel pela tela, pela rotina nem pelo terminal.
- **Bateria**: caso de segurança novo, que chama os módulos de saída direto, dentro do container do painel, com 28 pedidos de apagar, ler e alterar, e confere pelo registro do serviço de exemplo que nenhum chegou. São 83 casos funcionais, 131 de segurança e 14 de rede.

### Alterado

- **Explicação "Como o painel envia" no alto da aba Destinos**, na largura da tela e recolhida, como a explicação das outras abas. Os cartões dos destinos mudam de tamanho conforme o que está gravado, e a explicação não muda mais de lugar com eles.
- **Fotos da aba Destinos e da aba Servidor**, nos dois idiomas, com as telas desta versão.

### Corrigido

- **"Limite de processador atingido" contando vezes que não voltavam**: a linha da aba Servidor mostrava o contador do grupo de controle do container, que vale desde a subida, soma cada período de 100 ms em que a cota acabou e nunca volta. Toda subida deixava algumas vezes na tela para sempre, sem faltar processador. A linha passa a mostrar a parte dos últimos 10 minutos em que a cota acabou: `nunca`, `menos de 1% do tempo` ou a porcentagem. Vale a pena aumentar `FTP_CPU_LIMIT`, `PAINEL_CPU_LIMIT` ou `NGINX_CPU_LIMIT` só quando a porcentagem é alta e não baixa.

## [1.1.0] - 2026-10-11

O administrador liga uma pasta dos dados a um armazenamento S3 e a um bot do Telegram pelo painel, e o painel passa a enviar sozinho o que chega nela. Cada arquivo também pode ser enviado na hora, por um botão na aba Arquivos.

### Adicionado

- **Aba Destinos, só do administrador**: um cartão para o armazenamento S3 e outro para o bot do Telegram, cada um com a pasta enviada, o intervalo das passadas (de 5 a 1440 minutos), a última passada, o total enviado e os botões **Testar**, **Enviar agora**, **Alterar** e **Remover**. Gravar e remover pedem a senha do administrador; testar e enviar agora levam o token do formulário. Cada alteração, teste, passada e falha fica na aba Log, sem segredo nenhum.
- **Armazenamento S3**: qualquer serviço que fale o protocolo, com endereço, região, bucket e prefixo. O painel só grava no bucket, com assinatura versão 4 e envio em partes acima de 32 MiB. Em **Copiar**, o arquivo fica também no servidor; em **Guardar no S3**, o arquivo é apagado do servidor depois que o serviço confirma o recebimento. Só é enviado o arquivo que está há dois minutos sem mudar, e a primeira passada envia o que já está na pasta.
- **Bot do Telegram, só de envio**: o bot manda cada arquivo novo da pasta para uma pessoa ou um grupo, com o caminho, o tamanho e a data, no idioma escolhido. O painel nunca lê mensagens nem aceita comando pelo bot. Arquivo maior que o limite não é enviado: a conversa recebe só o aviso com o nome e o tamanho. Só vai o que chega depois de o destino ser ligado.
- **Envio imediato pelo bot**: o arquivo que chega inteiro por FTP ou pelo painel sai pelo bot em poucos segundos, sem esperar a passada. O vigia do FTP avisa o painel de cada envio concluído (`/auth/chegadas`), e o aviso só dispensa a espera de um arquivo que a passada encontraria de qualquer jeito.
- **Botões Telegram e S3 em cada arquivo da aba Arquivos**: com o destino gravado, o administrador envia aquele arquivo na hora. Esse envio não apaga o arquivo, não mexe no andamento das passadas, serve para qualquer pasta e funciona com o destino desligado. O usuário do FTP não vê os botões nem alcança a rota.
- **`PAINEL_DESTINOS`** (`sim` por padrão): com `nao`, a aba some do menu, as rotas dela respondem como caminho desconhecido e nada sai do servidor. **`PAINEL_TELEGRAM_MAX_MB`** (`50` por padrão, de 1 a 2000) é o maior arquivo que o bot envia de uma vez, e **`PAINEL_TELEGRAM_API`** é o endereço da API de bot, para quem roda um servidor próprio dela.
- **Segredos dos destinos em `SECRETS_DIR/destinos`**: as chaves do S3, o token do bot e a conversa que recebe, um por arquivo, gravados pelo painel. Nenhum volta para a tela, para o registro ou para a cópia do `scripts/backup.sh`; depois de uma restauração, são digitados de novo em **Alterar**.
- **Saída do painel só por HTTPS**, com o certificado conferido e sem seguir redirecionamento. O painel não fala com endereço que não seja o do destino gravado.
- **`--destinos`**, no comando do painel: mostra o estado de cada destino pelo terminal e pede uma passada.
- **Bateria**: etapa dos destinos, com um serviço de exemplo próprio de S3 e de bot dentro da rede da instância de teste (`tests/apoio/simulador_destinos.py`). São 10 casos funcionais e 6 de segurança novos: 83 funcionais, 130 de segurança e 14 de rede.
- **Documentação nos dois idiomas**: seção Destinos no guia das telas, com as fotos de cada tela, e os guias do painel, de configuração, de solução de problemas, de scripts, de segurança, de arquitetura, de backup e de segredos.

### Alterado

- **Numeração das versões**: todas as versões publicadas foram renumeradas em sequência, sem número de correção, e a última delas virou a `1.0.0`, primeira da linha de longo prazo `1.x`. Esta entrega é a `1.1.0`. O conteúdo de cada versão é o mesmo; a [tabela de correspondência](#renumeracao) liga os números de antes ao de agora.
- **Selo de estado do README**: estável, na linha de longo prazo.
- **Ícone do Log no menu**: o relógio de histórico no lugar da lista.
- **Menu do administrador com oito abas**: Destinos entra entre Arquivos e Servidor.
- **Galeria do README**: uma foto por aba, na ordem do menu, com a aba Destinos.
- **Fotos do painel**: todas tiradas de novo nos dois idiomas, com a aba Destinos no menu e os botões de envio na lista de arquivos.

### Corrigido

- **Contador "Limite de processador atingido" do painel subindo sem carga**: a verificação de saúde do container subia o painel inteiro a cada 20 s só para fazer um pedido, gastava por volta de 100 ms de processador de uma vez e batia duas vezes no limite a cada verificação. Passa a ser um arquivo à parte (`painel/saude.py`), que só usa o soquete e gasta por volta de 10 ms, dentro da cota. O painel em si não estava lento: o gasto era só da verificação.

## [1.0.0] - 2026-10-10

Primeira versão pronta para produção: abre a linha de longo prazo (LTS) `1.x`. O número veio da [renumeração de 2026-10-11](#renumeracao).

Só documentação e fotos: os guias que faltavam em inglês e as telas do painel fotografadas de novo, nos dois idiomas. O código da stack é o da `0.52.0`.

### Adicionado

- **Guia das telas em inglês** (`doc/en/application/README.md`), com as mesmas seções e âncoras do guia em português e as fotos do painel em inglês.
- **Guias do painel e de segurança em inglês** (`doc/en/panel.md` e `doc/en/security.md`): na `0.52.0` os dois só existiam em português.
- **Fotos do painel em cada idioma**: 55 telas do guia e 9 da raiz, em `doc/pt-BR/` com o painel em português e em `doc/en/` com o painel em inglês, cada pasta com o seu `visualizador.html`.

### Alterado

- **Guia das telas em português**: passa a mostrar o envio de arquivo pelo painel e a permissão de envio, o bloqueio de endereço e de prefixo feito pelo administrador, com mudar prazo e desbloquear, o cartão Limpeza automática, a tela Envio de arquivos do perfil Só envio e a tela de entrada nova.
- **`README.md` e guias em inglês**: os links e as fotos, que na `0.52.0` levavam ao guia das telas e às imagens em português, apontam para o guia e para as imagens em inglês.

### Corrigido

- **Textos alternativos das fotos da raiz**: a aba Bloqueios, a aba Arquivos, a aba Usuários e a tela Meus arquivos descreviam a tela de antes do envio pelo painel, da limpeza automática e do bloqueio feito pelo administrador.
- **Frases desatualizadas nos guias do painel e de segurança**, em português, conferidas contra as telas e o código da `0.52.0`.

## [0.52.0] - 2026-10-10

O painel passa a receber arquivo, o bloqueio por endereço vale para IPv4 e IPv6 e ganha o bloqueio feito pelo administrador, de endereço e de prefixo, e cada conta pode ter a limpeza automática dos arquivos antigos. A tela de entrada mostra que a stack guarda arquivos de equipamentos de rede, câmeras, empresas e pessoas.

### Adicionado

- **Envio de arquivo pelo painel**: na aba Arquivos, o administrador envia um arquivo para a pasta aberta; na tela Meus arquivos, o usuário do FTP envia para a pasta dele. O arquivo nasce como o que chega por FTP (do usuário `ftpdata`, modo `0644`), só ganha nome na pasta depois de chegar inteiro e nunca substitui o que existe: nome repetido responde `409`, e na conta de perfil Só envio o arquivo novo é guardado com a data e a hora no nome. O envio que cai no meio não deixa pedaço. O painel recebe até 4 arquivos por vez, um por usuário do FTP, na taxa de envio da conta. Veja [Enviar arquivo pelo painel](doc/pt-BR/painel.md#enviar-arquivo).
- **Permissão de envio pelo painel, por usuário**: a caixa **Permitir que este usuário envie arquivo pelo painel**, em Usuários ➜ Editar, ou `./manage-user.sh limites <usuario> enviar=1`. Sem ela, o usuário só envia por FTP. Vale para os perfis Só envio, Envio e Completo, na hora e sem encerrar a sessão dele; o perfil Leitura não envia. O envio sem a permissão responde `403` e fica na auditoria (`recusa_envio`).
- **`PAINEL_ENVIO_MAX_MB`** (`1024` por padrão, de 1 a 102400): o tamanho máximo de cada arquivo enviado pelo painel. O nginx recebe corpo desse tamanho só nas duas rotas de envio e repassa ao painel enquanto chega, sem arquivo temporário; nas demais rotas o limite continua em 16 KiB.
- **Bloqueio por endereço em IPv6**: o vigia do FTP, o porteiro e o painel leem e escrevem o endereço de origem do mesmo jeito (`ftp/endereco.pl` e `painel/enderecos.py`), IPv4 ou IPv6, e o bloqueio feito em um vale no outro. O IPv6 que carrega um IPv4 vale como o IPv4.
- **Bloqueio feito pelo administrador, de endereço e de prefixo**: na aba Bloqueios, **Bloquear endereço** recebe um endereço ou um prefixo, IPv4 ou IPv6, e o prazo em dias; pelo terminal, `./manage-user.sh endereco-bloquear <endereco ou prefixo> [dias]`. Prefixo só é bloqueado pelo administrador: a stack nunca bloqueia uma rede sozinha. O painel recusa o bloqueio que pegaria o endereço de quem está pedindo, a rede interna da stack, um proxy confiável ou o próprio servidor. Os prefixos ficam em `DATA_DIR/auth/prefixos`, até 1.000.
- **Limpeza automática por usuário**: em Usuários ➜ Editar, cartão **Limpeza automática**, o administrador manda guardar só os últimos arquivos de cada pasta, só os dos últimos dias, ou as duas regras juntas, com a senha dele; pelo terminal, `./manage-user.sh retencao <usuario> [ultimos=N] [dias=N]`. O painel aplica a regra de tempos em tempos (`PAINEL_RETENCAO_MINUTOS`, `60` por padrão; `0` desliga), sem sair da pasta do usuário, sem seguir link simbólico e sem tocar em arquivo oculto. Nasce desligada, e trocar a pasta do usuário desliga a regra. Veja [Limpeza automática](doc/pt-BR/painel.md#limpeza).
- **Bandeiras no botão de idioma**: a do Brasil ao lado de **PT** e a dos Estados Unidos ao lado de **EN**, desenhadas na própria página, sem arquivo de imagem.
- **Tela de entrada para uso geral**: a chamada passa a ser `Backups e arquivos, guardados em um lugar só`, e a cena mostra, além de OLT, rádio, roteador e switch, a câmera, a empresa e a pessoa enviando para o mesmo servidor.
- **Documentação em dois idiomas**: o `README.md` da raiz passa a ser em inglês, com o botão para o `README.pt-BR.md`; os guias ficam em `doc/en/` e em `doc/pt-BR/`, com as mesmas seções e as mesmas âncoras, e cada um abre com o botão de troca de idioma. Os diagramas têm o fonte em cada idioma (`doc/en/diagrams/` e `doc/pt-BR/diagramas/`).
- **`SECURITY.md` em inglês**, com o par `SECURITY.pt-BR.md`, e **`TRADEMARK.md`**, o par em inglês do `MARCA.md`.
- **Casos de teste** funcionais 66 a 73 e de segurança 115 a 124: o bloqueio de endereço e de prefixo, IPv4 e IPv6, pela aba e pelo terminal, com estender, encurtar e desbloquear; a entrada certa zerando a contagem no FTP e no painel; o bloqueio novo recusado para o próprio endereço, a stack e o servidor; o envio pelo painel do administrador e do usuário do FTP, só com a permissão e dentro do perfil; o envio forjado, com nome fora da regra, malformado, para fora da pasta, acima do tamanho e além do limite de envios ao mesmo tempo; e a limpeza automática, definida só pelo administrador, mantendo os mais recentes, apagando o que passou do prazo, rodando sozinha e sem sair da pasta do usuário.

### Alterado

- **Entrada certa zera a contagem do endereço**: a entrada com usuário e senha certos, no FTP ou no painel, apaga os erros somados daquele endereço. O bloqueio já gravado não sai com ela: só no prazo ou pelo administrador.
- **A aba Atividade passa a se chamar Log.** O endereço da aba continua `/atividade`. Ela registra também o envio pelo painel, o envio interrompido e o bloqueio feito pelo administrador.
- **Sessão do painel mais longa**: `PAINEL_SESSAO_MINUTOS` passa de `15` para `240` (4 horas sem uso), com valores de 1 a 720, e toda sessão acaba em 12 horas, com uso ou sem.
- **Trocar o nome de arquivo ou pasta pede a senha** de quem está na sessão, como apagar já pedia, na aba Arquivos e na tela Meus arquivos.
- **Porteiro do FTP em Perl** (`ftp/porteiro.pl` no lugar de `ftp/porteiro.sh`), para ler o endereço de origem com a mesma rotina do vigia.
- **`BLOQUEIO_ENDERECO_DIAS`** é também o prazo do bloqueio feito pelo administrador quando ele não informa outro.
- **`scripts/validate.sh`** confere o `SECURITY.md` e o `SECURITY.pt-BR.md`, a presença do `TRADEMARK.md` e cada variável do `.env.example` nos guias de configuração dos dois idiomas.

### Corrigido

- **Rotas de envio sem sessão**: `POST /arquivos/enviar` e `POST /meus-arquivos/enviar` respondiam `415` a quem não tinha entrado, quando o corpo não era de formulário de arquivo, e com isso contavam o que o envio aceita. Agora respondem como qualquer outra rota sem sessão, com `303` para `/entrar` e corpo vazio, antes de olhar o tamanho e o formato do que chegou.
- **Texto da aba Arquivos**: o aviso dizia que só apagar pedia a senha; trocar o nome também pede, e o aviso passa a dizer isso, nos dois idiomas.
- **Contagem dos casos de teste** no guia dos scripts: 73 funcionais e 124 de segurança.

## [0.51.0] - 2026-10-10

O painel foi redesenhado: menu na lateral, gráficos na Visão geral, ícones desenhados no lugar dos emojis, paleta medida nos dois temas e uma tela de entrada nova. Quem quiser pode publicar só o painel por proxy ou túnel, sem expor o FTP.

### Adicionado

- **Menu na lateral**: em tela de 1280 px de largura ou mais, as abas ficam à esquerda, em dois grupos (Operação e Sistema), com o nome e o papel de quem entrou e o botão Sair embaixo. Em tela mais estreita, o menu vira a faixa de cima, com as abas numa linha que rola para o lado. O usuário do FTP vê só a aba Meus arquivos.
- **Gráficos na Visão geral**: arquivos recebidos por dia nos últimos 14 dias, o último envio de cada usuário e o espaço de cada pasta. São SVG montados pelo painel (`painel/graficos.py`), sem script e sem estilo dentro do HTML, e todo número do desenho está também escrito ao lado dele.
- **Aba Servidor**, só para administrador, em duas partes. **Containers da stack**: um cartão para o servidor FTP, um para o painel e um para a frente web, cada um com o que usa de processador, memória e processos contra o que foi alocado a ele, o histórico do processador e quantas vezes o limite o segurou ou faltou memória; no alto, a soma do alocado e do uso, ao lado do que o servidor tem. **Recursos do servidor**: processador, memória, disco e rede do FTP da máquina inteira, com o estado, a medida de agora e o histórico dos últimos minutos. O painel lê o `/proc` e o grupo de controle que o container dele já enxerga; o ftp e o nginx leem o grupo de controle deles e publicam uma linha de doze números (`/auth/recursos.estado` e a pasta de estado do nginx), e o vigia do ftp publica a rede em `/auth/rede.estado`. O painel lê esses arquivos sem seguir link e só aceita números. Nenhum soquete do Docker, pasta do servidor ou script entra nisso. Os cartões se arrumam sozinhos pela largura da tela: cada um tem pelo menos 236 px e cabem tantos por linha quantos a tela comporta, de um no celular a cinco em tela larga. **Atualizar sozinha** refaz a leitura a cada 10 s e não conta como uso da sessão. Detalhe em [Painel web](doc/pt-BR/painel.md#servidor).
- **Faixa Servidor e containers na Visão geral**: processador e memória do servidor e dos containers da stack em quatro medidas, cada uma com o uso contra o que há ou o que foi alocado, e o atalho para a aba Servidor.
- **Perfis de usuário**: cada conta do FTP passa a ter um perfil. **Completo** envia, baixa, renomeia e apaga; **Envio** envia e baixa, sem apagar, renomear nem gravar por cima do que já chegou; **Leitura** só lista e baixa. O limite é aplicado pelo sistema de arquivos do servidor, com um usuário de sistema por perfil (`ftpdata`, `ftpenvio` e `ftpleitura`), e vale para qualquer comando do FTP. O perfil é escolhido em **Novo usuário**, trocado em **Editar**, cartão **Perfil**, e pelo terminal, com `./manage-user.sh add <usuario> <pasta> <perfil>` e `./manage-user.sh perfil <usuario> [perfil]`. Quem já existe continua Completo. Detalhes e limites em [Painel web](doc/pt-BR/painel.md#perfis) e [Segurança](doc/pt-BR/seguranca.md#perfis).
- **Perfil valendo também no painel**: na tela Meus arquivos, o usuário de perfil **Leitura** navega e baixa; o de **Envio** também cria pasta; o de **Completo** também troca o nome e apaga, com a caixa de confirmação e a senha do FTP dele. Cada perfil tem a tabela de rotas dele: a ação que o perfil não tem responde `404` mesmo pedida direto pelo endereço e fica na auditoria (`recusa_papel`, com o perfil). O painel continua sem receber arquivo.
- **Casos de teste** funcionais 56 a 58 e de segurança 99 a 103: o que cada perfil faz e não faz no FTP e no painel, o modo das pastas depois de trocar perfil, trocar pasta e remover usuário, a tela única de usuários, a troca de perfil recusada sem sessão, sem token, por usuário do FTP e com valor fora da lista, e a ação fora do perfil, a senha errada e a saída da própria pasta recusadas na tela Meus arquivos.
- **Perfil Só envio**: a conta envia e não vê os backups. Ela entra por FTP em uma área de entrada só dela, fora da pasta dos backups, e o servidor leva cada arquivo para a pasta do usuário assim que ele termina de chegar. Não lista, não baixa, não apaga e não troca o nome de nada, nem do que ela mesma enviou; arquivo que chega com nome repetido ganha a data e a hora no nome, sem substituir o anterior. No painel, a conta vê só a tela **Envio de arquivos**, com os dados para enviar por FTP. Usuário de sistema próprio (`ftpsoenvio`), escolhido em **Novo usuário** e em **Editar**, ou com `./manage-user.sh add <usuario> <pasta> soenvio`. Comportamentos e limites em [Painel web](doc/pt-BR/painel.md#perfis).
- **Casos de teste** funcionais 59 e 60 e de segurança 104 e 105: o envio do perfil Só envio entregue na pasta do usuário, o nome repetido com data e hora, a lista vazia, o download, o tamanho, o apagamento e a troca de nome recusados, a pasta de destino fora do alcance da sessão, a entrega do que ficou na área na partida do serviço, na troca de perfil e na remoção, e, no painel, a tela sem arquivo nenhum, as rotas de arquivo respondendo `404` e a área de entrada fora da aba Arquivos.
- **Bloqueio por endereço, no FTP e no painel** (`BLOQUEIO_ENDERECO_ERROS`, `BLOQUEIO_ENDERECO_HORAS` e `BLOQUEIO_ENDERECO_DIAS`; `5`, `24` e `120` por padrão): o endereço que passa de 5 erros de usuário e senha em 24 horas, com qualquer nome de usuário, fica 120 dias sem entrar no FTP (com TLS ou sem, em modo passivo ou ativo) e no painel, com conta nenhuma. O bloqueio feito por um serviço vale no outro e atravessa o reinício. O próprio servidor, a rede interna da stack e os proxies de `PAINEL_PROXY_CONFIAVEL` nunca são bloqueados sozinhos; `BLOQUEIO_ENDERECO_ERROS=0` desliga. Veja [bloqueio por endereço](doc/pt-BR/seguranca.md#bloqueio-por-endereco).
- **Aba Bloqueios**, só para administrador: a lista dos endereços bloqueados, com quem bloqueou, quantos erros, desde quando e até quando, a busca, **Mudar prazo**, para bloquear por mais tempo ou encurtar, e **Desbloquear**. A aba Segurança ganhou o item `Bloqueio por endereço`, e a Atividade registra o bloqueio, a mudança de prazo, o desbloqueio e cada pedido recusado.
- **Bloqueio por endereço pelo terminal**: `./manage-user.sh enderecos`, `endereco-bloquear <endereco> [dias]` e `endereco-liberar <endereco>`.
- **Casos de teste** funcionais 61 e 62 e de segurança 106 a 112: o sexto erro bloqueando o endereço no FTP com TLS e sem, em modo passivo e ativo, e no painel; o bloqueio de um serviço valendo no outro; o endereço de saída do container, a rede interna e o proxy aceito fora do bloqueio; a aba, a mudança de prazo e o desbloqueio; o terminal; as recusas sem sessão, sem token, com a sessão de um usuário do FTP e com valor fora da regra; o bloqueio desligado e as variáveis fora da faixa.
- **Painel em português e em inglês**: o botão **PT** e **EN** fica no menu e na tela de entrada. Cada conta, administrador ou usuário do FTP, escolhe o idioma das telas dela; a escolha fica gravada no servidor (`DATA_DIR/painel/idiomas`) e vale para todas as sessões da conta e para as próximas entradas, em qualquer navegador. Antes da entrada, vale o que o navegador guardou. O português continua sendo o padrão. Em inglês mudam todas as telas, os avisos, os erros e a descrição dos registros da aba Atividade, e a data passa a `ano-mês-dia`; o arquivo de auditoria, as mensagens do FTP e as do terminal ficam como são. Os textos ficam em `painel/idioma_en.py`, e o `./scripts/validate.sh` passa a recusar texto de tela sem tradução.
- **Casos de teste** funcionais 63 a 65 e de segurança 113 e 114: o idioma na tela de entrada, a escolha gravada por conta, valendo em toda sessão dela, acompanhando o nome novo e saindo com a conta, todas as telas de administrador e dos quatro perfis em inglês sem sobra de português, a troca recusada sem token, de outra origem, por `GET` e para idioma que não existe, o cookie de idioma sem valor de sessão e a volta só para tela do próprio painel.
- **Resumo da conferência na aba Segurança**: quantos itens estão em ordem, quantos pedem atenção e quantos são conferidos no servidor, em uma faixa dividida com a legenda.
- **Atividade recente na Visão geral**: os últimos registros do painel, com o atalho para a aba Atividade. A tela lê só o fim do arquivo de auditoria.
- **Só o painel publicado, por proxy ou túnel** (`PAINEL_PROXY_CONFIAVEL`, vazia por padrão): com o endereço do proxy ou do túnel na variável, o nginx passa a usar o último endereço do `X-Forwarded-For` como endereço de quem acessa, e só em conexão vinda desse proxy. O limite de tentativas de senha, a sessão, a auditoria e os limites de pedidos contam por quem acessa, e não pelo proxy. O FTP não passa por ele. É opção de quem instala: o `deploy.sh`, os containers do painel e do nginx e o painel (tela de entrada, rodapé e aba Segurança) avisam quando está ligada. O passo a passo, com o exemplo de nginx de borda, está em `doc/seguranca.md`.
- **Aviso de exposição só para administrador, e opção de quem instala** (`PAINEL_AVISO_EXPOSICAO`, `sim` por padrão): com o painel publicado por proxy, por túnel ou em endereço público, o administrador lê isso em três lugares: no sinal ao lado de Segurança no menu, no começo da aba Segurança e no rodapé. A tela de entrada e as telas do usuário do FTP não dizem como a instalação foi publicada. Com `nao`, os três avisos somem. O estado continua nas linhas da aba Segurança, que só administrador vê, e o alerta continua na saída do `deploy.sh` e no registro dos containers. Caso de teste de segurança 96.
- **Casos de teste** de segurança 93 a 95 e de rede 14: cabeçalho de endereço escrito pelo cliente ignorado, só o proxy aceito informa o endereço, senha errada e sessão contam pelo endereço de quem acessa, e as recusas do `deploy.sh` e dos containers a rede inteira, endereço público, `0.0.0.0`, mais de oito endereços e endereço fora das redes permitidas.
- **Casos de teste** funcional 55 e de segurança 97 e 98: a aba Servidor coerente com a máquina, com os limites que o Docker aplica a cada container e com um envio por FTPS, os três containers sem swap, a aba fora do alcance de quem não é administrador, o arquivo da rede e o dos recursos do nginx trocados por texto com marcação e por link para o cadastro, e a sessão que não fica aberta só com a atualização automática.
- **Boas práticas antes de produção, em fluxograma**, no guia de [Segurança](doc/pt-BR/seguranca.md#boas-praticas): as quatro decisões de quem instala (onde o FTP escuta, equipamento sem TLS, por onde o painel é aberto, para onde vai a cópia), com o caminho recomendado e a opção de cada uma.
- **Testes executados**, no guia de [Segurança](doc/pt-BR/seguranca.md#testes-executados): o que a bateria de segurança tenta, alvo por alvo, com o número de cada caso, e o que cada versão passa além da bateria.

### Alterado

- **Uma aba só para as contas**: os administradores do painel saem da aba Administradores e passam para a aba Usuários, no começo da lista, com o perfil **Administrador**. Criar um administrador é **Novo usuário** com esse perfil; trocar a senha, trocar o nome e remover ficam na linha de cada um. O endereço `/administradores` leva à aba Usuários.
- **Pasta dos dados fechada no container do FTP**: `/data` passa a `0700`, do `root`. Cada conta continua presa à própria pasta pelo `chroot`; o que muda é que nenhum processo do container, fora o `root`, percorre a pasta dos dados.
- **IP público é opção de quem instala**: os avisos do `deploy.sh`, dos containers, do painel e da documentação passam a dizer que aceitar endereço público (`REDE_PERMITIR_IP_PUBLICO=sim`) é escolha de quem instala o serviço. O padrão continua `nao`, e as exigências com a opção ligada não mudaram.
- **Limites de pedidos e registro do nginx pelo endereço de quem acessa**: sem proxy configurado, é o mesmo endereço da conexão de antes.
- **Ícones próprios no lugar dos emojis**: 33 desenhos de linha, em grade de 24, saem dentro do HTML da própria tela (`painel/icones.py`). Nenhum arquivo de imagem, fonte ou script é pedido a mais, e a política de conteúdo do painel não muda.
- **Paleta em OKLCH**, com papéis nomeados (fundo, superfície, texto, ação, estados) e contraste calculado nos temas claro e escuro. As misturas de cor dos avisos e das marcas são feitas em OKLab.
- **Tela de entrada nova**, sem a barra de cima: de um lado a marca, o que o servidor faz e uma cena em três dimensões do caminho do backup (os equipamentos, o FTPS e a pasta de cada um); do outro, o formulário. A cena é HTML e CSS do próprio painel, sem script nem imagem, e só anima `transform` e `opacity`. Tem botão de pausar, que funciona pelo teclado, e já chega parada no navegador configurado para movimento reduzido. No celular a marca vira uma faixa curta acima do formulário, sem a cena.
- **Telas de dentro com a identidade da tela de entrada**: o menu e a faixa que abre cada aba ficam no azul da marca, nos dois temas. A faixa traz o ícone da aba, o título, uma linha que diz o que a tela mostra, a cena do caminho do backup em miniatura (em tela com mais de 900 px de largura) e a ação principal, à direita. Na miniatura, os pacotes atravessam uma vez, na chegada à tela, e param; com **Atualizar sozinha** ligada ou com o sistema pedindo menos movimento, nada se mexe. Tela de formulário leva a faixa fina, só com o título. No menu, a aba em que se está fica marcada e a conta de quem entrou ganhou um símbolo; no celular, a barra do navegador acompanha o azul.
- **Listas em blocos na tela estreita**: até 640 px de largura, as listas de Usuários, Arquivos, Meus arquivos e Atividade mostram um bloco por item, com o rótulo de cada dado e as ações à vista, sem rolagem lateral. A lista de Usuários segue em blocos até 1095 px, com o nome e o perfil em cima e os dados lado a lado; a de arquivos, até 899 px, com as ações embaixo do nome; a de Atividade, até 959 px, com a data, o endereço e o fato em uma linha e o detalhe embaixo. Na aba Segurança, cada item da conferência fica com a marca e o nome em cima e a situação embaixo, na largura inteira.
- **Listas com conteúdo no limite do cadastro**: nome de 32 caracteres parte, de preferência no hífen, antes de a lista de usuários rolar para o lado; no celular, o endereço IPv6 por extenso parte quando não cabe na linha.
- **Ações com ícone**: Editar, Trocar senha, Trocar nome, Remover, Baixar, Renomear e Apagar ganharam ícone. Na lista de arquivos, os botões têm a mesma largura e formam colunas, a pasta ganhou o botão **Abrir**, além do nome, e o item que o painel não abre mostra **não abre aqui** no lugar do botão.
- **Lista vazia que explica**: pasta vazia e atividade sem registro mostram o que falta e quando passa a aparecer.
- **Explicações recolhidas**: o texto longo de cada tela (os perfis e as etiquetas da aba Usuários, o que dá para fazer em Arquivos e em Meus arquivos, o que a Atividade registra e como a aba Servidor lê as medidas) fica em uma linha que abre com um clique, sem script.
- **Tela do perfil Só envio** com o caminho de cada arquivo em três passos: o equipamento envia, o servidor recebe e o arquivo é guardado.
- **Visão geral** com o estado do servidor em uma faixa e as quatro medidas lado a lado, cada uma com o atalho para a aba dela; a do certificado mostra a data de validade e, embaixo, quantos dias faltam. Cartões, letras e gráficos menores, para caber mais na mesma tela.
- **Containers sem swap**: os três serviços ganharam `memswap_limit` igual ao limite de memória. O limite de `*_MEMORY_LIMIT` passa a ser o teto de verdade; antes, o container podia usar o mesmo tanto a mais em swap.
- **Pasta de estado do nginx**: o nginx passa a gravar em uma pasta, `DATA_DIR/nginx/estado` (`0700`, do usuário dele), só a linha com os recursos do container. O resto de `DATA_DIR/nginx` continua somente leitura para ele.
- **Aba Atividade**: a data e o endereço de origem aparecem inteiros na linha, sem quebra, com largura para endereço IPv6. A data passa a `dd/mm/aaaa hh:mm:ss`, o registro feito pelo próprio painel mostra `no servidor` no lugar do traço, e o detalhe ganhou nomes legíveis (administrador, usuário, versão, tamanho) no lugar de `chave=valor`. O arquivo de auditoria não mudou de formato.
- **Tabelas de borda a borda no cartão**, com a linha de títulos em faixa, e página até 1392 px de largura: em tela de 1024 px ou mais, nenhuma tabela precisa de rolagem lateral com o cadastro de exemplo.
- **Aba Usuários**: a coluna da pasta mostra só a pasta do usuário, e o caminho do servidor aparece uma vez, na explicação da lista; as marcas ganharam uma linha de explicação cada; as ações da linha ficaram discretas, duas por linha, e em linha única a partir de 1600 px de tela; a pasta aparece inteira e, se faltar largura, quem desce de linha é a marca.
- **Cartão Bloqueios da tela Editar mais largo**: a origem, inclusive um endereço IPv6, as senhas erradas e as duas datas cabem sem rolagem lateral.
- **Tamanho e data não quebram de linha** entre o número e a unidade nem entre o dia e a hora.
- **Endereço do estilo com a marca do conteúdo**: cada página aponta para `/estilo.css?v=` seguido dos 12 primeiros dígitos do SHA-256 do arquivo, gravados na construção da imagem do painel. Estilo novo é endereço novo: o navegador e um proxy ou túnel no caminho que guardem o estilo por conta própria deixam de entregar o antigo depois de uma atualização, o que desarrumava a tela nova. O arquivo continua só na imagem do nginx, que o entrega como antes. O caso de teste funcional 20 confere a marca na página contra o arquivo.
- **Fonte do sistema mantida**: nenhuma fonte é baixada.
- **Repositório oficial na documentação**: a instalação, a política de segurança e a seção Versão apontam para `github.com/allsafe-inf/allsafe-ftp-stack`, onde as versões saem primeiro e onde issues e pull requests são recebidos; a cópia na conta pessoal é espelho.
- **Documentação com os nomes das telas novas**: abas citadas sem emoji e a coluna **Pasta** da aba Usuários com o nome que a tela mostra.
- **Fotos da aplicação refeitas**: as 58 capturas mostram as telas novas, e o guia de [fotos](doc/pt-BR/aplicacao/README.md) descreve a tela de entrada, o menu lateral, os perfis, os administradores na aba Usuários, a tela de cada perfil do usuário do FTP, as abas Servidor e Bloqueios e o painel em inglês.
- **Caso de teste funcional 28**: a conferência do menu do usuário do FTP conta só os links, e não o endereço interno do ícone.
- **Casos de teste de segurança 45, 93, 94 e 96**: passam a conferir que a tela de entrada não diz como a instalação foi publicada e que o sinal do menu aparece só com a instalação publicada e o aviso ligado.

## [0.50.0] - 2026-10-09

A lista de usuários e a Visão geral deixam de comparar a pasta de cada usuário com a de todos os outros, o que pesava em instalação com centenas de usuários.

### Alterado

- **Pasta dividida conferida em uma passada**: para marcar `dividida` na aba Usuários, o painel comparava a pasta de cada usuário com a de todos os outros, e a Visão geral fazia o mesmo para somar o uso sem contar duas vezes a pasta que fica dentro de outra. O custo crescia com o quadrado do cadastro. Agora as duas telas percorrem o cadastro uma vez. Medido com 501 usuários, na mediana de 30 pedidos: a aba Usuários foi de 33,2 ms para 8,5 ms e a Visão geral de 17,0 ms para 5,1 ms. O que a tela mostra não muda.
- **Releitura do cadastro mantida**: o painel continua lendo o arquivo de usuários a cada pedido, sem cópia em memória. Medido com 501 usuários, a leitura leva 1,2 ms; guardar em memória traria o risco de mostrar cadastro velho por um ganho que não aparece na tela.

### Adicionado

- **Caso de teste** `Pasta dividida em cadastro grande` (funcional 54): um cadastro de 2003 usuários, montado em memória dentro do container do painel, com a resposta nova comparada com a conferência de todos contra todos, usuário por usuário e pasta por pasta.

## [0.49.0] - 2026-10-09

As marcas de estado das tabelas e a impressão digital dos certificados deixam de ser o menor texto do painel.

### Corrigido

- **Marcas de estado em 12 px**: as marcas ao lado do nome nas tabelas (`sem TLS`, `bloqueado`, `limites`, `inicial`, `dividida`, `você`) sobem para 14 px, o tamanho do resto do texto de tabela. Medido antes da troca, com a linha mais carregada da aba Usuários: a tabela continua cabendo em janelas de 1024, 1280 e 1440 px, e a página segue sem rolagem lateral em qualquer largura.
- **Impressão digital dos certificados em 12 px**, na aba Segurança: passa aos 14 px dos demais valores em código, e a classe que só servia para encolher o texto sai do painel e da folha de estilo.

### Alterado

- **Fotos da aplicação refeitas** nesta versão, com as marcas no tamanho novo.

## [0.48.0] - 2026-10-09

A cópia de segurança passa a sair cifrada: quem pegar o arquivo não lê nada dele sem a chave privada, que fica em `.secrets/` e deve ser guardada também fora do servidor.

### Adicionado

- **Cópia de segurança cifrada**: o `scripts/backup.sh` grava `<STACK_NAME>-AAAAMMDD-HHMMSS.tar.gz.age`, cifrado com `age` para a chave pública de `.secrets/backup-chave-publica.txt`. A cifra é feita em fluxo, dentro do container da cópia: nada sem cifra chega ao disco. Não há opção para desligar.
- **Par de chaves da cópia em `.secrets/`**: o `deploy.sh` cria `backup-chave-privada.txt` e `backup-chave-publica.txt` (`0600`) quando nenhum dos dois existe, nunca regrava a privada e refaz a pública a partir dela a cada execução. Com só a pública no servidor, ele faz cópia e não restaura.
- **Restauração com a chave**: o `scripts/restaurar.sh` abre a cópia inteira com `.secrets/backup-chave-privada.txt` antes de tocar em qualquer coisa. Sem a chave, com a chave de outra instalação, com a cópia cortada ou com um byte trocado, para com `Nada foi tocado.`
- Caso 53 da bateria funcional e casos 90, 91 e 92 de segurança: cópia cifrada e ilegível sem a chave, recusas da restauração, cópia antiga sem cifra e regras das chaves. O caso 77 de segurança passa a pedir pela web também a chave privada da cópia, e os casos 14, 39 e 10 de segurança e o 21 funcional contam os dois arquivos novos de `.secrets/`.

### Alterado

- **Cópia antiga, sem cifra, continua restaurando**, com o aviso `esta cópia não é cifrada`, e o `--listar` a marca com `(sem cifra: feita antes da 0.48.0)`.
- **Saída do `backup.sh`**: a linha `Cópia gravada` mostra o tamanho e `cifrada`, sem a contagem de itens, e uma linha nova lembra de guardar a chave privada fora do servidor. A contagem de itens segue na saída do `restaurar.sh`.
- **O `tar` deixa de ser exigido no host pelo `backup.sh`**: o empacotamento já era feito no container.
- **Imagem do FTP com o pacote `age` do Debian**: de 208 MB para 218 MB. As imagens do painel e do nginx não mudam e nada novo é instalado no host.

### Corrigido

- **Erros do container da cópia apareciam pela metade**: uma linha do `backup.sh` descartava as mensagens de erro do `tar` dali em diante. Agora o motivo da falha aparece inteiro.

### Segurança

- Uma cópia que saia do servidor (mídia perdida, outra máquina, pasta de rede) deixa de entregar os hashes das senhas, as chaves privadas dos certificados e os arquivos dos equipamentos. Cada bloco da cópia é autenticado: alteração ou corte faz a abertura falhar.

### Ao atualizar

- Rode `./deploy.sh`: ele reconstrói a imagem do FTP, com o `age`, e cria o par de chaves da cópia. Nada muda no `.env` nem nos dados.
- **Guarde `.secrets/backup-chave-privada.txt` fora do servidor**, em um cofre de senhas, separada das cópias. Sem ela nenhuma cópia cifrada abre, e não há como recuperá-la.
- As cópias feitas antes desta versão ficam como estão em `BACKUP_DIR`, sem cifra. Faça uma cópia nova e apague as antigas.
- Rotina que procura as cópias por `*.tar.gz` passa a procurar por `*.tar.gz.age`; o padrão `*.tar.gz*` da documentação pega os dois.

## [0.47.0] - 2026-10-09

Revisão de usabilidade do painel: o topo deixa de repetir o nome da aba, todo cartão da Visão geral leva ao detalhe, e as telas ficam confortáveis no celular.

### Corrigido

- **Título repetido nas abas**: em tela larga, o título da página dizia o mesmo que a aba marcada no topo, com o mesmo ícone. O título continua no documento para leitor de tela e aparece em tela estreita, onde as abas rolam para o lado.
- **Cartões da Visão geral sem saída**: só Usuários e Certificado levavam ao detalhe. Agora os cinco cartões terminam num atalho, com o mesmo peso e na mesma posição: Segurança, Usuários e Arquivos.
- **Atalho "ver a lista" pequeno demais**: os atalhos dos cartões ganharam tamanho de texto normal, peso e seta.
- **Dados para configurar o equipamento**: a tabela esticava o valor para longe do rótulo; virou uma lista de rótulo e valor juntos, e o endereço do servidor não quebra mais no meio.
- **Topo no celular**: a marca e a saída ficam numa linha e as abas em outra, rolando para o lado, em vez de empilhar em várias linhas. Em tela larga, o topo se alinha à coluna do conteúdo.
- **Alvos de toque**: abas, botões e campos passam a ter 44 px de altura; os botões das tabelas ganham essa altura em tela de toque.

### Alterado

- **Avisos, erros e confirmações** deixam a faixa colorida na lateral e ficam com a borda inteira na cor do estado.
- **Telas que acompanham a largura e o zoom**: com o menu na lateral, o conteúdo usa toda a largura que sobra ao lado dele; antes parava em 1392 px e ficava no meio, com margem vazia dos dois lados, quando a janela era mais larga ou o zoom do navegador era reduzido. Tabelas, gráficos e faixas se alargam; na aba Servidor, as duas partes ficam lado a lado a partir de 2080 px, numa linha só de sete cartões; em **Editar usuário**, os formulários se distribuem em duas ou três colunas, e em cinco a partir de 2560 px, em vez de uma coluna estreita à esquerda. Aumentando o zoom, as mesmas telas voltam a uma coluna e ao menu em cima. A tela de entrada não muda.
- **Texto do rodapé e do cabeçalho das tabelas** sobe para 14 px, e os cartões ficam com cantos de 12 px.
- **Cores dos botões e larguras** passam a variáveis da folha de estilo, sem valor solto repetido.
- **Fotos da aplicação refeitas** nesta versão, com o topo e a Visão geral novos.

## [0.46.0] - 2026-10-07

Duas correções de leitura nas telas de usuário do painel, e a documentação revisada de ponta a ponta: fotos refeitas, guia da aplicação com as telas novas e diagramas redesenhados.

### Corrigido

- **Caixa "Equipamento sem suporte a TLS" em Novo usuário**: o texto ficava repartido em pedaços ao lado da caixa; agora é um bloco só, com "sem TLS" em destaque.
- **Endereço de origem no cartão Bloqueios da tela Editar**: o endereço quebrava em duas linhas; agora fica inteiro numa linha.

### Alterado

- **Fotos da aplicação refeitas** nesta versão: 38 no guia da aplicação e 7 no README, com a coluna TLS, a etiqueta `inicial` e as telas das versões `0.40.0` a `0.45.0`.
- **Guia da aplicação** com as telas que faltavam: Editar, Limites, Bloqueios, Renomear e Apagar arquivo, usuário novo já dispensado do TLS, cartão TLS e remoção do usuário inicial com a pasta.
- **Diagramas redesenhados** para caber na tela sem linha cruzada: o fluxograma do painel foi dividido em dois, a entrada e os pedidos de uma sessão aberta, e o mapa da arquitetura deixou o `.env`, os segredos e o registro para o modelo da subida. As sequências escritas abaixo de cada um acompanham os números novos.

## [0.45.0] - 2026-10-07

O equipamento sem suporte a TLS passa a ser liberado pelo painel, usuário por usuário, ao criar ou ao editar, sem mexer no `.env`. Enquanto ninguém é dispensado, nada muda: a sessão sem TLS é recusada antes de a senha ser enviada.

### Adicionado

- **Caixa "Equipamento sem suporte a TLS" em Novo usuário**: o usuário já nasce dispensado do TLS, com o alerta de que a senha e os arquivos dele passam em texto puro.
- **Cartão TLS na tela Editar** do usuário, para dispensar e para voltar a exigir, além dos botões **Dispensar TLS** e **Exigir TLS** da aba Usuários.
- Caso 52 da bateria funcional e caso 89 de segurança: usuário criado já dispensado, cartão do TLS, troca do modo de entrada com sessões abertas e opção sem efeito.

### Alterado

- **`FTP_TLS_EXCECOES=sim` passa a ser o padrão.** A opção sozinha não libera ninguém: o servidor exige TLS de todos até um administrador dispensar um usuário.
- **Sessão sem TLS só é aceita enquanto houver usuário dispensado.** Sem nenhum, o Pure-FTPd recusa a sessão sem TLS antes da senha, como no modo `2` puro. Ao dispensar o primeiro, o serviço `ftp` troca o processo que escuta a porta, sem reiniciar o container e sem derrubar as sessões em andamento, e volta ao modo fechado quando o último volta a ser obrigado. Antes, com a opção ligada, toda sessão sem TLS era aceita até a recusa do porteiro, mesmo sem nenhum dispensado.
- **Fora das condições, a opção fica sem efeito em vez de impedir a subida.** Com `FTP_TLS_MODE` diferente de `2` ou com `REDE_PERMITIR_IP_PUBLICO=sim`, a stack sobe, ninguém é dispensado, e o `./deploy.sh`, o registro do container e o painel dizem o motivo. Só o valor fora de `sim` e de `nao` continua recusado.
- O resumo e os avisos do `./deploy.sh` e a linha `FTP pronto` do registro dizem quantos usuários estão dispensados; a aba Segurança e a Visão geral do painel seguem o mesmo texto.

### Segurança

- A senha de um equipamento configurado sem TLS por engano deixa de passar em texto puro nas instalações em que ninguém foi dispensado: o servidor recusa na resposta ao nome do usuário, antes de a senha ser enviada.
- O serviço `ftp` encerra o container se o observador da lista dos dispensados parar, como já fazia com o `pure-authd`, o vigia e o `pure-ftpd`.

### Ao atualizar

Instalação anterior a esta versão traz `FTP_TLS_EXCECOES=nao` gravado no `.env`, e o `./deploy.sh` respeita o que está lá: a opção continua fora do painel. Para tê-la, troque para `FTP_TLS_EXCECOES=sim` e rode `./deploy.sh`. Quem já usava `sim` não precisa fazer nada: os usuários dispensados continuam dispensados.

## [0.44.0] - 2026-10-07

O usuário inicial do FTP passa a ser removido pelo painel, como os outros, com ou sem a pasta. Ele é criado uma vez, na instalação, e não volta sozinho.

### Adicionado

- **Remover o usuário inicial pelo painel.** O usuário de `FTP_USER` ganha o botão **Remover** na aba Usuários, com a mesma tela dos demais: a caixa para apagar também a pasta pede a senha do administrador. Pelo terminal, `./manage-user.sh del <usuario>` faz o mesmo, sem apagar a pasta.
- Caso 51 da bateria funcional: remoção sem e com a pasta, subidas seguintes sem o usuário, criação de novo com o mesmo nome e volta pelo terminal.

### Alterado

- **O usuário inicial é criado uma vez.** O serviço `ftp` deixa a marca `/auth/usuario-inicial.criado` ao criá-lo e, nas subidas seguintes, não o recria se ele foi removido: o log diz `removido pelo administrador; não é recriado`. Antes, ele voltava a cada subida, com a senha do arquivo do segredo.
- **Criado de novo com o mesmo nome, vale a senha informada**, no painel ou no `./manage-user.sh add`, até o arquivo `.secrets/ftp-usuario-inicial-senha.txt` ser alterado.
- `./scripts/validate.sh --runtime` aceita o usuário inicial removido pelo administrador, e o resumo do `./deploy.sh` diz quando ele não existe mais.
- A resposta `409` do painel para a remoção do usuário inicial deixa de existir.

### Ao atualizar

Nada a fazer. Na primeira subida depois da atualização, o usuário inicial que já existe recebe a marca e continua como está.

## [0.43.0] - 2026-10-07

O padrão das três pastas da stack deixa de ser a pasta do computador onde ela é desenvolvida e passa a ser `/srv/allsafe-ftp-stack`. Instalação que já existe não muda: o `.env` dela continua valendo.

### Alterado

- **Pastas padrão em `/srv/allsafe-ftp-stack`.** No `.env.example`, `DATA_DIR`, `BACKUP_DIR` e `TEMP_DIR` passam a `/srv/allsafe-ftp-stack/data`, `/srv/allsafe-ftp-stack/backups` e `/srv/allsafe-ftp-stack/tmp`. Quem instala sem ser root cria a pasta de cima uma vez (`sudo install -d -o "$USER" /srv/allsafe-ftp-stack`) ou aponta as três para outro lugar no `.env`.
- **`deploy.sh` diz o que fazer quando não consegue criar a pasta de dados**: a mensagem traz o comando que cria a pasta de cima para o usuário e a alternativa de trocar as três pastas. Nada é construído nem sobe antes disso.
- **Guias sem caminho de um computador**: os comandos de [Backup e restauração](doc/pt-BR/backup.md), [Operação](doc/pt-BR/operacao.md) e [Solução de problemas](doc/pt-BR/solucao-de-problemas.md) leem `DATA_DIR`, `BACKUP_DIR` e `TEMP_DIR` do `.env`, e [Configuração](doc/pt-BR/configuracao.md) mostra o padrão novo.

### Adicionado

- **`scripts/validate.sh` recusa pasta pessoal em arquivo do repositório**: caminho que só existe em um computador não é publicado. O `.env` local fica fora da conferência.
- Caso 88 de segurança na bateria: o padrão do `.env.example`, a recusa do `validate.sh` com um arquivo plantado e a mensagem do `deploy.sh` para a pasta que não dá para criar.

### Ao atualizar

Nada a fazer. Instalação nova feita a partir desta versão usa `/srv/allsafe-ftp-stack`, salvo se o `.env` disser outro lugar.

## [0.42.0] - 2026-10-07

A frente web ficou mais rápida, com medida de antes e depois na instância de teste: o painel passa a abrir em HTTP/2, o estilo vai comprimido e a conexão do navegador é mantida entre um clique e outro. Nenhuma tela, variável ou comando mudou.

### Alterado

- **HTTP/2 no painel.** O nginx fala HTTP/2 com o navegador que pede e continua em HTTP/1.1 com quem não pede. A página, o estilo e as imagens chegam por uma conexão só, com um aperto de mão do TLS: a tela de entrada inteira passou de 11,0 ms, em cinco conexões, para 8,8 ms, em uma. Cada conexão leva no máximo 16 pedidos ao mesmo tempo, o mesmo número do limite de conexões por endereço.
- **Estilo comprimido.** O `estilo.css` vai com 2175 bytes para o navegador que aceita gzip, em vez de 6957. A cópia comprimida é feita uma vez, na construção da imagem do nginx: nada é comprimido a cada pedido.
- **Conexão parada mantida por 60 segundos**, em vez de 15. O clique feito depois de 20 ou de 45 segundos parado reaproveita a conexão: 0,8 ms, contra 2,0 ms com conexão nova.
- **O que a medida deixou como estava.** Página do painel continua sem compressão, porque traz o token do formulário. As imagens da marca continuam revalidadas a cada uso, para a troca da marca aparecer na hora: a revalidação custa 0,04 ms. O nginx continua com um processo em todos os portes, e o cache de arquivo aberto não mostrou diferença.
- **Custo medido do HTTP/2 no download.** O arquivo de 300 MiB baixado pelo painel levou 0,69 s em HTTP/2 e 0,45 s em HTTP/1.1, com o nginx no limite de meio processador. Os dois ficam acima do que uma rede de 1 Gbit/s entrega.

### Adicionado

- **Casos de teste 50 (funcional) e 87 (segurança)**, em `tests/etapas/25-http2-e-compressao.sh`: os dois protocolos com a mesma sessão, o estilo comprimido e inteiro, a tela de entrada em uma conexão, a página com token sempre sem compressão, a cópia comprimida sem endereço e os limites de pedidos e de tamanho nos dois protocolos, com o campo de 8300 bytes recusado e o de 4000 aceito em cada um. A bateria passa a 50 casos funcionais, 87 de segurança e 13 de rede.

### Segurança

- **Limite de tamanho por endereço e por cabeçalho: 5 KiB, com 20 KiB no conjunto.** Antes valia o padrão do nginx, 8 KiB por campo e 32 KiB no conjunto. Em HTTP/2 o nginx mede o campo ainda comprimido, e com 8 KiB passavam endereço e cabeçalho de até 13 mil bytes; com 5 KiB, nenhum campo acima de 8192 bytes passa em nenhum dos dois protocolos. Em HTTP/1.1 a recusa continua com `414` ou `400`; em HTTP/2, o nginx encerra a conexão. Achado pela bateria, no caso 75 de segurança, que passa a fazer cada pedido grande ou malformado nos dois protocolos.

### Ao atualizar

Rode `./deploy.sh`: ele refaz a imagem do nginx, com a cópia comprimida do estilo, e sobe a configuração nova. Nada muda no `.env`, nos segredos nem nos dados.

## [0.41.0] - 2026-10-07

O FTP passa a bloquear quem erra a senha vezes demais: o endereço que erra a senha de um usuário cinco vezes em 15 minutos fica bloqueado para aquele usuário pelo mesmo tempo. O administrador ajusta o limite e o tempo de cada usuário no painel, vê quem está bloqueado e desbloqueia. O registro do container passa a trazer cada entrada e cada transferência do FTP.

### Adicionado

- **Bloqueio por tentativa no FTP.** As senhas erradas são contadas por usuário e por endereço de origem. No limite, o endereço fica bloqueado para aquele usuário: até o fim do prazo, nem a senha certa entra dali. Os outros endereços, os outros usuários e a entrada do usuário no painel continuam como estavam. A entrada certa zera a contagem.
- **Variáveis `FTP_BLOQUEIO_TENTATIVAS` e `FTP_BLOQUEIO_MINUTOS`** no `.env`, com o padrão da stack: `5` senhas erradas (de 0 a 100; `0` desliga) e `15` minutos (de 1 a 1440). Os minutos são também o tempo em que as senhas erradas se somam.
- **Limite próprio de cada usuário, no cartão Limites da tela Editar:** os campos **Senhas erradas no FTP até o bloqueio** e **Minutos de bloqueio**. Em branco, vale o padrão da stack; `0` no primeiro quer dizer que o usuário nunca é bloqueado.
- **Cartão Bloqueios na tela Editar e marca `bloqueado` na lista de usuários.** O cartão mostra cada endereço bloqueado, as senhas erradas, a hora do bloqueio e até quando ele vale, com o botão **Desbloquear**.
- **Comandos `./manage-user.sh bloqueios [usuario]` e `./manage-user.sh desbloquear <usuario> [origem]`**, e as chaves `tentativas` e `minutos` no comando `limites`.
- **Vigia do FTP (`ftp/vigia.pl`).** Processo novo do serviço `ftp`, que recebe o registro do `pure-ftpd` dentro do container, conta as senhas erradas e grava os bloqueios em `/auth/bloqueios`. É escrito em Perl, com o `perl-base` que a imagem do Debian já traz: nenhum pacote novo.
- **Entradas do FTP no registro do container.** Cada entrada, cada senha errada e cada bloqueio sai em uma linha `vigia:`, com o usuário e o endereço, sem senha.
- **Transferências do FTP no registro do container.** Cada arquivo enviado, baixado, renomeado e apagado pelo FTP sai em uma linha `vigia: envio:`, `vigia: download:`, `vigia: renomeado:` ou `vigia: apagado:`, com o usuário, o endereço, o arquivo e, nos dois primeiros, o tamanho.
- **Evento `bloqueio_removido` na auditoria**, a linha `Bloqueio do usuário no FTP removido` na aba Atividade e o item **Bloqueio por tentativa no FTP** na aba Segurança, com quem está bloqueado agora.
- **Casos de teste 47, 48 e 49 (funcional) e 85 e 86 (segurança).** A bateria passa a 49 casos funcionais, 86 de segurança e 13 de rede.

### Alterado

- **O `pure-authd` e o porteiro rodam sempre.** Antes só rodavam com `FTP_TLS_EXCECOES=sim`. O porteiro (`ftp/porteiro.sh`, antes `ftp/porteiro-tls.sh`) confere a cada entrada se o usuário está bloqueado para o endereço e, com a exceção de TLS ligada, se ele pode entrar sem TLS.
- **O serviço `ftp` tem três processos, e a queda de qualquer um encerra o container**, que o Docker sobe de novo: vigia, `pure-authd` e `pure-ftpd`. A mensagem de `FALHA` passa a dizer qual saiu. O healthcheck exige os dois soquetes antes de abrir a porta.
- **Trocar a senha de um usuário tira os bloqueios dele**, e mudar o limite ou os minutos também. Remover o usuário tira os bloqueios e os limites.
- **O backup leva os bloqueios em vigor**, junto com o resto de `auth/`. Bloqueio vencido ou com conteúdo fora do formato não bloqueia ninguém.
- **Guia de segurança.** Seção nova do bloqueio por tentativa, com o fluxograma, o que conta e o que não conta como senha errada e os limites da proteção; a recomendação de `fail2ban` saiu, porque o bloqueio agora é da própria stack.

### Corrigido

- **Registro das transferências do FTP.** A opção `-O clf:/dev/stdout` do `pure-ftpd` nunca gravou linha nenhuma: o servidor não abre o arquivo de registro por link simbólico, e `/dev/stdout` é um. O registro do container não trazia as transferências, embora a documentação dissesse que sim. A opção saiu, e as transferências passam a sair pelo vigia.

### Segurança

- **Nome de arquivo no registro.** O nome vem do cliente: caractere de controle e de direção do texto vira `?` antes de a linha ser escrita, o nome vai por último na linha, o tamanho é lido do fim do aviso do servidor e o tipo do aviso, do começo dele. Um nome escolhido pelo cliente não quebra a linha, não se passa por outro campo nem faz um arquivo apagado sair como enviado.
- **Não contam como senha errada:** a rede interna da stack, de onde o painel confere a senha de quem entra nele; a entrada sem TLS recusada pelo porteiro; a tentativa feita durante o bloqueio; o nome que não está no cadastro e o nome fora da regra. Assim, quem não tem a senha não estende o bloqueio de um usuário nem enche a lista com nomes inventados.
- **Quem pode ser bloqueado de propósito.** Quem alcança a porta do FTP a partir do mesmo endereço de um equipamento pode errar a senha dele e bloqueá-lo para aquele endereço. O bloqueio não alcança os outros endereços, e o administrador o tira no painel; para a conta que não pode parar, use `0` no limite do usuário.
- **Entrada fora do horário do usuário conta como senha errada**, porque o servidor responde às duas do mesmo jeito.

### Ao atualizar

Rode `./deploy.sh`. O bloqueio já sobe ligado, com 5 senhas erradas e 15 minutos. Para mudar o padrão, defina `FTP_BLOQUEIO_TENTATIVAS` e `FTP_BLOQUEIO_MINUTOS` no `.env`; para desligar, `FTP_BLOQUEIO_TENTATIVAS=0`. Equipamento que hoje tenta entrar com senha errada gravada passa a ser bloqueado: confira o registro (`docker compose logs ftp | grep 'vigia: entrada recusada'`) depois da subida.

## [0.40.0] - 2026-10-07

Cada usuário do FTP passa a ter limites próprios, gravados pelo administrador no painel: quantas sessões abre, a que velocidade baixa e envia, em que horário entra e quantos arquivos baixa por vez pelo painel. Vale para a conta de um equipamento e para a de uma pessoa.

### Adicionado

- **Limites por usuário, na tela Editar da aba Usuários.** O cartão **Limites** tem cinco campos, todos opcionais: sessões no FTP ao mesmo tempo, taxa de download e taxa de envio em KB/s, horário de entrada (início e fim, com janela que atravessa a meia-noite) e downloads ao mesmo tempo pelo painel. Campo em branco deixa o usuário sem aquele limite. Na lista, a marca **limites** mostra quem tem limite próprio e, ao passar o ponteiro, quais.
- **Comando `./manage-user.sh limites <usuario>`.** Com pares `chave=valor` (`sessoes`, `download`, `envio`, `horario`, `baixar`), grava; sem par, mostra os limites do usuário; valor vazio tira o limite. É o mesmo comando que o painel chama.
- **A taxa de download vale também no painel.** O arquivo que o usuário baixa em **Meus arquivos** sai na mesma taxa do FTP. O download do administrador não tem taxa.
- **Evento `limites_alterados` na auditoria**, com o administrador, o usuário e os cinco valores, e a linha `Limites do usuário alterados` na aba Atividade.
- **Módulo `limites.py` no painel**, que lê os limites, confere o formulário e monta o resumo da lista.
- **Casos de teste 45 e 46 (funcional) e 84 (segurança).** A bateria passa a 46 casos funcionais, 84 de segurança e 13 de rede.

### Alterado

- **Quem aplica os limites do FTP é o próprio Pure-FTPd.** Sessões, taxas e horário ficam no cadastro dos usuários virtuais (`pure-pw usermod -y`, `-t`, `-T` e `-z`); o limite de downloads pelo painel fica em `/auth/limites.lista`, com dono `root` e modo `0600`. Os limites valem na próxima entrada do usuário.
- **Limite do FTP trocado encerra a sessão do usuário no painel**, como já acontecia com a senha e com a pasta. Trocar só o limite de downloads pelo painel não encerra.
- **Entrada no painel fora do horário ou com as sessões ocupadas.** Quem confere a senha do painel é o FTP: o usuário fora do horário dele, ou com todas as sessões dele ocupadas, recebe a mesma resposta de usuário ou senha errados.
- **Limite de downloads ao mesmo tempo.** Continua em 2 por usuário do FTP quando o campo está em branco, e passa a ser o valor do campo, de 1 a 8, quando preenchido. Acima dele, a resposta continua `503` com `Retry-After`.
- **Usuário removido sai da lista dos limites**, e os limites do usuário inicial atravessam o reinício do servidor.

### Observações

- **Taxa de envio e arquivo pequeno.** Com taxa de envio, o Pure-FTPd segura cada arquivo enviado por pelo menos 256 ÷ taxa segundos, seja qual for o tamanho: a 50 KB/s, cerca de 5 segundos por arquivo. Para equipamento que envia muitos arquivos pequenos, use taxa alta ou deixe o campo em branco.
- **Fuso do horário.** O horário é conferido no relógio do servidor FTP, no fuso da variável `TZ`.

## [0.39.0] - 2026-10-06

O painel passa a renomear e apagar arquivo e pasta, e a remover o usuário do FTP junto com a pasta dele. O que antes pedia um cliente de FTP ou o terminal do servidor agora é feito pelo navegador.

### Adicionado

- **Renomear, na aba Arquivos.** O botão **Renomear** de cada linha troca o nome do arquivo ou da pasta, dentro da mesma pasta. O nome novo segue a regra do nome de pasta, e renomear nunca substitui outro item: nome que já existe é recusado.
- **Apagar, na aba Arquivos.** O botão **Apagar** abre a tela de confirmação, que mostra o que vai sair e, para pasta, quantos arquivos ela tem. Apagar pede a caixa de confirmação marcada e **a senha atual do administrador**. A pasta sai com tudo o que tem dentro. **Não há lixeira:** o que foi apagado só volta do backup.
- **Remover o usuário com a pasta, na aba Usuários.** A tela **Remover** ganha a caixa **Apagar também a pasta e tudo o que há nela**, que também pede a senha atual. Sem a caixa, tudo continua como antes: a conta sai e os arquivos ficam.
- **Eventos `item_renomeado` e `item_apagado` na auditoria**, com o administrador, o tipo e o caminho, e as linhas `Arquivo ou pasta renomeado` e `Arquivo ou pasta apagado` na aba Atividade. O `usuario_removido` passa a levar `pasta=` quando a pasta saiu junto.
- **Casos de teste 43 e 44 (funcional) e 82 e 83 (segurança).** A bateria passa a 44 casos funcionais, 83 de segurança e 13 de rede.

### Alterado

- **Pasta de usuário do FTP só sai junto com o usuário.** A aba Arquivos não renomeia nem apaga a pasta que é a de um usuário, nem a que tem a de um usuário dentro: o cadastro ficaria apontando para uma pasta que não existe. O que está dentro dela é renomeado e apagado normalmente.
- **Remoção com a pasta recusada em pasta dividida.** A caixa não aparece, e o pedido é recusado, quando outro usuário usa a mesma pasta, uma de dentro ou uma de fora dela.
- **Limites do apagamento.** Um pedido apaga até 50.000 itens ou trabalha por até 20 segundos; pasta maior é apagada em mais de um pedido, com a tela `Apagado em parte` e o botão de repetir. O painel faz um apagamento por vez.
- **Link simbólico e arquivo especial.** Continuam sem abrir nem baixar, e passam a poder ser renomeados e apagados. Apagar um link apaga só o link, nunca aquilo para onde ele aponta.
- **Usuário do FTP no painel.** Nada muda para ele: continua só navegando e baixando na própria pasta.
- **Código do painel.** A conferência da senha atual, que era da aba Administradores, vai para o módulo `confirmacao.py`, usado também por tudo o que apaga.
- **Ao atualizar:** nada muda no `.env`, nos segredos nem nos dados. São recriados os três containers.

### Segurança

- O caminho de renomear e de apagar passa pelas mesmas conferências da leitura: `..`, caminho absoluto e byte nulo recebem `400`, e caminho por dentro de link simbólico, `403`. A ação é feita em relação à pasta já aberta, e o apagamento não segue link.
- A senha atual errada em um apagamento conta para o bloqueio do endereço, como a da entrada: cinco erros em 15 minutos.

## [0.38.0] - 2026-10-06

O painel passa a editar o usuário do FTP: troca a pasta de quem já existe e troca a senha e a pasta do usuário inicial, que antes só mudava pelo arquivo do segredo.

### Adicionado

- **Tela Editar, na aba Usuários.** O botão **Editar** de cada usuário abre a tela dele, com a troca da pasta. Valem as regras da criação: a pasta fica dentro de `DATA_DIR/dados`, é criada se não existir, e link simbólico ou arquivo no caminho são recusados. A troca vale na entrada seguinte do usuário, não mexe na senha e **não move nem apaga arquivo**: o que estava na pasta anterior continua nela.
- **`./manage-user.sh pasta <usuario> <pasta>`.** A mesma troca pelo terminal, com as mesmas regras e a resposta `Pasta do usuario <nome>: /data/<pasta>. Os arquivos de /data/<anterior> continuam la.`
- **Senha e pasta do usuário inicial pelo painel.** O usuário inicial (`FTP_USER`) ganha os botões **Editar** e **Trocar senha**, e o `./manage-user.sh passwd` vale para ele. Continua sem o botão **Remover**.
- **Evento `pasta_trocada` na auditoria**, com o administrador, o usuário, a pasta nova e a anterior, e a linha `Pasta do usuário trocada` na aba Atividade.
- **Casos de teste 41 e 42 (funcional) e 81 (segurança).** A bateria passa a 42 casos funcionais, 81 de segurança e 13 de rede.

### Alterado

- **Senha do usuário inicial: vale a troca mais recente.** O serviço `ftp` deixa de regravar a senha do segredo em toda subida. Trocada pelo painel ou pelo `manage-user.sh passwd`, a senha nova sobrevive aos reinícios; o arquivo `.secrets/ftp-usuario-inicial-senha.txt` volta a valer na subida seguinte a uma alteração dele. Sem troca pelo painel, nada muda: a senha do arquivo continua sendo aplicada. Veja [Segredos](doc/pt-BR/segredos.md#trocar-a-senha).
- **Dois arquivos novos em `DATA_DIR/auth`**, modo `0600`: `senha-inicial.aplicada`, uma impressão do segredo aplicado (`sha512-crypt` com sal próprio, nunca a senha), e `senha-inicial.trocada`, só com o nome do usuário. Os dois entram no backup, com o cadastro.
- **Resumo do `deploy.sh`.** Com a senha do usuário inicial trocada pelo painel, a linha do FTP diz `senha trocada pelo painel` e avisa que a do arquivo volta a valer quando ele for alterado.
- **Pasta do usuário inicial.** O entrypoint do FTP só cria `DATA_DIR/dados/<FTP_USER>` enquanto ela é a pasta dele; trocada, a pasta escolhida é mantida nas subidas seguintes.
- **Custo das senhas, na aba Segurança.** A referência passa a ser o custo do porte, calculado de `FTP_MAX_CLIENTS`, e não mais o da senha do usuário inicial. O resultado mostrado é o mesmo.
- **Sessão do usuário do FTP no painel.** A troca de pasta encerra as sessões dele, como a troca de senha já fazia.
- **Ao atualizar:** nada muda no `.env`, nos segredos nem nos dados; a senha de cada usuário continua a mesma. São recriados os containers do FTP e do painel. O usuário inicial continua na pasta `DATA_DIR/dados/<FTP_USER>` e com a senha do arquivo do segredo.

## [0.37.0] - 2026-10-06

O projeto ganha a política de segurança, sem endereço fixo: quem acha uma falha é mandado para o contato que cada instalação publica, definido por quem a opera em `SEGURANCA_CONTATO_EMAIL`, no `.env`.

### Adicionado

- **[`SECURITY.md`](SECURITY.md).** Diz para quem avisar de uma falha, o que mandar, o que não mandar e quais versões recebem correção. O contato não fica escrito no arquivo: é o que a instalação publica em `/.well-known/security.txt`, com a variável `SEGURANCA_CONTATO_EMAIL`, que existe desde a `0.28.0`.
- **Linha do contato no resumo do `deploy.sh`.** O resumo passa a terminar com `Contato de segurança: <e-mail>, publicado em /.well-known/security.txt do painel.` ou, com a variável vazia, `Contato de segurança: não publicado.`, com o que preencher. A instalação não é bloqueada.
- **Conferência no `scripts/validate.sh`.** O `SECURITY.md` tem de existir, citar a variável e não trazer endereço de e-mail fixo; a linha nova é `política de segurança OK: SECURITY.md aponta para SEGURANCA_CONTATO_EMAIL, sem endereço fixo`.

### Alterado

- **Comentário da variável no [`.env.example`](.env.example) e guia de [Configuração](doc/pt-BR/configuracao.md#contato-de-seguranca)** dizem que a política do projeto aponta para o contato da instalação. [Segurança](doc/pt-BR/seguranca.md#contato-de-seguranca), [Instalação](doc/pt-BR/instalacao.md), [Scripts](doc/pt-BR/scripts.md#deploy) e o índice da [documentação](doc/pt-BR/README.md) acompanham.
- **Caso 36 da bateria** confere também as duas linhas do resumo do `deploy.sh`, com o contato e sem ele. O número de casos não muda.
- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados; a variável continua vazia até ser preenchida. É recriado o container do painel, porque a imagem dele leva o número da versão; o do FTP continua em execução.

## [0.36.0] - 2026-10-06

A regra da marca fica com um pedido só: a stack é livre para usar e distribuir, e a logo da ALL-SAFE sai quando houver contrato ou venda para terceiros. Nenhum código da stack mudou.

### Alterado

- **[`MARCA.md`](MARCA.md) reescrito.** Usar, copiar, alterar e distribuir continua livre pela [Licença Apache 2.0](LICENSE), de graça ou cobrando, e não depende de contrato com a ALL-SAFE. O pedido é um: quem entrega a stack em contrato ou a vende para terceiros tira ou troca a logo e o ícone. No uso próprio e na distribuição de graça, os dois podem ficar.
- **Linha de autoria do rodapé.** Continua vindo de fábrica no painel, mas deixa de ser pedida de quem altera o código. O [`NOTICE`](NOTICE) continua acompanhando toda cópia, como a licença determina.
- **[`NOTICE`](NOTICE), seção Licença do [README](README.pt-BR.md#licenca) e [Marca do painel](doc/pt-BR/painel.md#marca)** com o mesmo texto.
- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados. O `NOTICE` entra nas três imagens: os três containers são recriados.

## [0.35.0] - 2026-10-06

Sem alteração. A tag `v0.35.0` foi criada por engano no commit da `0.34.0` e, como tag publicada não é apagada nem movida, a numeração seguiu para a `0.36.0`. Não tem Release.

## [0.34.0] - 2026-10-06

Os créditos do README passam a citar o nginx e o Python, que a stack usa desde as versões `0.7.0` e `0.5.0`. Nenhum código da stack mudou.

### Adicionado

- **nginx e Python nos créditos.** A tabela dos [projetos oficiais usados](README.pt-BR.md#creditos) ganha os dois, com o uso de cada um na stack, a licença, a página oficial e o código-fonte.

### Corrigido

- **Frase "Ao atualizar" das notas `0.31.0` e `0.33.0`.** As duas diziam que os três containers eram recriados. Medido na atualização da `0.30.0` para a `0.33.0`: o do FTP continuou em execução, porque nada do que entra na imagem dele mudou nessas versões.

### Alterado

- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados. É recriado o container do painel, porque a imagem dele leva o número da versão; o do FTP continua em execução.

## [0.33.0] - 2026-10-05

O painel passa a responder ao método `HEAD`, que a RFC 9110 pede de todo servidor HTTP.

### Corrigido

- **`HEAD` respondia `501` no painel.** Nas telas, no `security.txt` e no download, o `HEAD` agora traz o código e os cabeçalhos que o `GET` traria, sem o corpo. O `HEAD` de um arquivo devolve o tamanho e o nome e não conta como download: não ocupa vaga nem entra na auditoria. Na [tabela de conformidade](doc/pt-BR/seguranca.md#conformidade-rfc), a linha da RFC 9110, seção 9.1, passa de desvio a atendida: 23 normas atendidas e uma parcial.
- **Duração da bateria no guia.** O [guia dos scripts](doc/pt-BR/scripts.md) dizia perto de cinco minutos; a bateria completa leva perto de 25.

### Adicionado

- Um caso na bateria funcional, que passa a 40: `GET` e `HEAD` comparados em doze endereços, sem sessão, com o administrador e com o usuário do FTP, no código e nos cabeçalhos; dezoito `HEAD` de um arquivo sem nenhum registro de download; e o pedido cru, sem nenhum byte depois dos cabeçalhos.

### Alterado

- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados. As imagens são reconstruídas e só é recriado o container cuja imagem mudou: o do FTP continua em execução.

## [0.32.0] - 2026-10-05

A documentação ganha as fotos de todas as telas do painel, a tabela de conformidade com as RFCs e a medida do peso de cada serviço. Nenhum código da stack mudou.

### Adicionado

- **Fotos de todas as telas:** [fotos da aplicação](doc/pt-BR/aplicacao/README.md) passa de 12 para 26 capturas, menu por menu, com as abas Arquivos e Administradores, a tela Meus arquivos do usuário do FTP, o download de um backup, a criação de pasta e o TLS por usuário. O [README](README.pt-BR.md#imagens) mostra uma foto de cada aba.
- **Conformidade com as RFCs:** [tabela](doc/pt-BR/seguranca.md#conformidade-rfc) com as 24 normas que a stack usa no FTP, no TLS, no HTTP, nos cookies, no download, nas senhas e nos endereços, o que ela faz de cada uma e a situação: 22 atendidas, uma parcial (a memória do `argon2id`, abaixo da que a RFC 9106 recomenda) e um desvio (o `HEAD` responde `501` nas telas do painel, e a RFC 9110 pede que seja atendido).
- **Peso das linguagens e dos serviços:** no [README](README.pt-BR.md#tecnologias), a memória em repouso, o tamanho das imagens, o tempo de resposta do painel e o tamanho do código, medidos na instância de teste.

### Alterado

- **Fotos refeitas na versão atual:** as 12 capturas que já existiam foram refeitas com a marca, os administradores e as colunas novas da aba Usuários.
- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados.

## [0.31.0] - 2026-10-05

A lista de usuários do painel deixa de cortar os botões de ação em telas de computador.

### Corrigido

- **Botão `Remover` cortado na aba Usuários.** Com `FTP_TLS_EXCECOES=sim` a lista ganha a coluna TLS e o botão `Dispensar TLS`. Em janelas de 1024 a 1440 px de largura a tabela passava de 55 a 131 px da área visível: o botão `Remover` ficava cortado e o caminho da pasta quebrava em até oito linhas. Agora os botões de ação descem para a linha de baixo quando falta espaço, a área útil do painel vai de 1100 para 1280 px e as etiquetas (`inicial`, `dividida`, `sem TLS`, `você`) não quebram no meio. Em tela de celular nada muda.

### Alterado

- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados. As imagens são reconstruídas e só é recriado o container cuja imagem mudou: o do FTP continua em execução.

## [0.30.0] - 2026-10-05

O projeto passa a ter licença: o código é livre pela Apache 2.0, e o nome, a logo e o ícone da ALL-SAFE têm regra própria.

### Adicionado

- **Licença do código:** [`LICENSE`](LICENSE), com o texto oficial da Licença Apache 2.0. Qualquer pessoa ou empresa pode usar, copiar, alterar e redistribuir a stack, de graça ou cobrando, levando junto o `LICENSE` e o `NOTICE`.
- **Autoria:** [`NOTICE`](NOTICE), com a linha `Desenvolvido pela allsafe.inf.br` e o endereço do GitHub. Ele acompanha toda cópia e toda versão derivada.
- **Regra da marca:** [`MARCA.md`](MARCA.md). No uso próprio, a logo e o ícone podem ficar. Quem vende, revende ou entrega como serviço sem contrato com a ALL-SAFE troca os dois e não liga o produto à empresa. A linha de autoria é mantida em todos os casos.
- As três imagens levam o `LICENSE` e o `NOTICE` em `/usr/share/doc/allsafe-ftp-stack/`.
- Linha `SPDX-License-Identifier: Apache-2.0` no começo de cada arquivo de código.
- `./scripts/validate.sh` confere o `LICENSE` pelo sha256 do texto oficial, a autoria no `NOTICE`, o `MARCA.md` e a linha da licença em cada arquivo de código, e imprime `licença OK: ...`.
- Bateria: etapa 19, com 1 caso funcional: licença e autoria no projeto e dentro das três imagens.
- Documentação: seção [Licença](README.pt-BR.md#licenca) e selo no README, e a regra de venda e revenda em [Marca do painel](doc/pt-BR/painel.md#marca).

### Alterado

- **Ao atualizar:** nada muda no `.env`, nos segredos, no cadastro nem nos dados. As imagens são reconstruídas e os três containers, recriados.

## [0.29.0] - 2026-10-05

A bateria de segurança passa a responder a quatro perguntas a cada versão: abre alguma coisa sem senha, abre com senha aleatória, dá para derrubar por exaustão e dá para ler o cadastro das senhas sem passar pela entrada. Ela achou dois defeitos, corrigidos nesta versão.

### Corrigido

- **Rajada de senhas erradas segurava a entrada de quem tinha a senha certa.** A senha de cada usuário do FTP era gravada com o custo que o `pure-pw` usa quando supõe 8 sessões: cerca de 3 segundos de processador por conferência. Na máquina de teste, 7 senhas erradas ao mesmo tempo, de um só endereço, seguravam por cerca de 50 segundos a entrada de quem tinha a senha certa. O custo passa a acompanhar o porte (`pure-pw -C FTP_MAX_CLIENTS`): a conferência leva menos de 1 segundo e a mesma rajada atrasa a entrada em cerca de 8 segundos.
- **A senha do usuário inicial não era reaplicada do segredo.** A documentação dizia que a senha de `.secrets/ftp-usuario-inicial-senha.txt` valia a cada subida, mas ela só era gravada na criação do usuário: trocar o arquivo e reiniciar o `ftp` deixava a senha antiga valendo. Agora o `ftp/entrypoint.sh` regrava a senha a cada subida.

### Adicionado

- Validação de `FTP_MAX_CLIENTS` e `FTP_MAX_CLIENTS_PER_IP` no container do `ftp`: valor que não é inteiro maior que zero para o serviço com `FALHA: FTP_MAX_CLIENTS deve ser um inteiro maior que zero`.
- Aba Segurança: item `Custo das senhas do FTP`, com os usuários que ainda estão com a senha gravada com o custo anterior. O painel lê só o parâmetro de memória de cada linha do cadastro; o hash não aparece na tela.
- Bateria: etapa 18, com 2 casos funcionais (tudo em Docker, sem systemd; senha do usuário inicial reaplicada do segredo) e 12 de segurança: nenhuma rota do painel e nenhum comando do FTP sem login, senha aleatória no FTP e no painel, rajada de senhas, de pedidos e de conexões, conexão parada, pedido grande ou malformado, cadastro das senhas fora do alcance da web, do FTP, dos outros containers e do host, e custo da senha conforme o porte. São 38 casos funcionais, 80 de segurança e 13 de rede.
- Documentação: [o que a bateria tenta e o que acontece](doc/pt-BR/seguranca.md#sem-senha-e-exaustao) e o [custo das senhas do FTP](doc/pt-BR/seguranca.md#custo-das-senhas), com os limites conhecidos.

### Alterado

- **Ao atualizar:** as senhas já gravadas continuam com o custo anterior até serem trocadas. A do usuário inicial é regravada na primeira subida; as demais aparecem na aba Segurança e são acertadas com a troca da senha, na aba Usuários ou com `./manage-user.sh passwd`. As senhas desses usuários continuam valendo.
- **Ao atualizar:** se a senha do usuário inicial foi trocada só com `./manage-user.sh passwd`, sem atualizar `.secrets/ftp-usuario-inicial-senha.txt`, a senha do arquivo volta a valer na primeira subida. Grave no arquivo a senha em uso antes de atualizar.
- O serviço `painel` recebe `FTP_MAX_CLIENTS`, para gravar as senhas com o mesmo custo do serviço `ftp`.

## [0.28.0] - 2026-10-04

O painel passa a publicar o contato de segurança da instalação, em `/.well-known/security.txt`, e o `robots.txt`. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **Contato de segurança (RFC 9116):** a variável `SEGURANCA_CONTATO_EMAIL` do `.env` recebe o e-mail para onde quem achar uma falha na instalação deve escrever. Preenchida, o painel publica `/.well-known/security.txt` com o contato, a validade e o idioma, sem pedir senha, para as redes de `PAINEL_REDES_PERMITIDAS`. Vazia, que é o padrão, o endereço responde `404`. Guia em [Configuração](doc/pt-BR/configuracao.md#contato-de-seguranca).
- **Validade que não vence:** a linha `Expires` é calculada a cada pedido, 90 dias à frente; o arquivo sai sempre da configuração em vigor.
- **`robots.txt` (RFC 9309):** [`web/robots.txt`](web/robots.txt), entregue pelo nginx, pede aos robôs de busca que não indexem nada do painel.
- **Aba Segurança:** item `Contato de segurança`, com o e-mail publicado ou, com a variável vazia, o aviso de que não há para onde escrever; em alerta quando endereço público é aceito.
- **Validação do e-mail** no `deploy.sh`, no container do painel e no painel: só um endereço, sem `mailto:`, espaço, `%`, `<`, `>` nem quebra de linha. Valor fora da regra para com `SEGURANCA_CONTATO_EMAIL inválido`.
- Seção [Contato de segurança e robôs de busca](doc/pt-BR/seguranca.md#contato-de-seguranca) em Segurança, com o que os dois endereços entregam e o que não entregam.
- Bateria de testes: dois casos funcionais (`robots.txt` entregue pelo nginx; `security.txt` publicado com o contato de segurança) e um de segurança (os dois endereços, abertos sem senha, não entregam mais nada).

### Alterado

- O `.env.example` passa a ter 45 variáveis, com a seção Contato de segurança.

## [0.27.0] - 2026-10-04

O painel passa a mostrar a logo e o ícone da ALL-SAFE e, no rodapé de todas as telas, a autoria: desenvolvido pela allsafe.inf.br. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **Logo e ícone no painel:** ícone na aba do navegador (`favicon.ico`, com 16, 32 e 48 pixels, e PNG de 32, 180 e 192 pixels), símbolo no topo de todas as telas e logo na tela de entrada. Guia em [Marca do painel](doc/pt-BR/painel.md#marca).
- **Autoria no rodapé de todas as telas**, inclusive na de entrada, na de tela não encontrada e na do usuário do FTP: `Desenvolvido pela allsafe.inf.br`, com os endereços [allsafe.inf.br](https://allsafe.inf.br) e [github.com/allsafe-inf](https://github.com/allsafe-inf). Os links abrem em outra aba e o site de destino não recebe o endereço do painel.
- **Pasta [`web/marca/`](web/marca/):** os seis arquivos que o painel usa, 22 KB no total, e, em `fonte/`, as duas artes de origem, sem alteração.
- **[`scripts/gerar-marca.sh`](scripts/gerar-marca.sh):** gera os seis arquivos a partir das artes de origem, sobre uma placa clara, para a arte escura aparecer no fundo escuro do painel e em aba escura do navegador. `MARCA_PLACA` troca a cor da placa. Só roda quando a logo muda: a instalação não depende dele nem do ImageMagick.
- **Entrega pelo nginx:** em `/favicon.ico` e em `/marca/` só existem os seis nomes, só para leitura, com os cabeçalhos de segurança; as artes de origem não entram na imagem.
- **`./scripts/validate.sh`** confere que os seis arquivos existem e são PNG ou ICO: `marca OK: 6 arquivos em web/marca/`.
- Bateria de testes: dois casos funcionais (logo e ícone entregues pelo nginx; autoria no rodapé de todas as telas) e um de segurança (a pasta da marca entrega só os seis arquivos, só para leitura).

### Alterado

- O topo das telas e a tela de entrada mostram a logo no lugar do emoji que fazia esse papel.
- O rodapé passa a ter duas linhas: a versão com o aviso de rede privada, e a autoria.
- README com a logo no cabeçalho e a ALL-SAFE nos créditos.

### Removido

- O ícone em SVG que o painel gerava em `/favicon.svg`: o endereço deixa de existir.

## [0.26.0] - 2026-10-04

O administrador passa a escolher, no painel, quais usuários entram no FTP sem TLS: serve para o equipamento antigo que não fala TLS, sem abrir mão do TLS dos demais. A opção nasce desligada. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **TLS por usuário (`FTP_TLS_EXCECOES`):** com `sim`, o servidor continua exigindo TLS de todos, menos dos usuários que um administrador dispensar, um a um. O padrão é `nao`, e nada muda para quem não ligar. Guia em [TLS por usuário](doc/pt-BR/seguranca.md#tls-por-usuario).
- **Dispensa pelo painel:** na aba Usuários, a coluna **TLS** mostra quem é obrigado e quem entra sem TLS, e os botões **Dispensar TLS** e **Exigir TLS** alteram um usuário por vez, com confirmação. Qualquer administrador altera; vale na entrada seguinte do usuário, sem reiniciar.
- **Dispensa pelo terminal:** `./manage-user.sh tls-dispensar <usuario>`, `tls-exigir <usuario>` e `tls-lista`.
- **Recusa antes da senha:** sem TLS, o usuário que não foi dispensado recebe `530` com a senha certa ou errada, e a recusa fica no registro do container, com o usuário e a origem. Quem é removido sai da lista: um usuário novo com o mesmo nome não herda a dispensa.
- **Falha fechada:** se o processo que consulta a lista dos dispensados (`pure-authd`) parar, o container do FTP encerra e o Docker o sobe de novo; ninguém entra sem a conferência. O healthcheck do FTP passa a exigir esse processo quando a exceção está ligada.
- **Combinações recusadas** pelo `deploy.sh` e pelos containers do FTP e do painel: valor fora de `nao` e de `sim`, `sim` com `FTP_TLS_MODE` diferente de `2` e `sim` junto com `REDE_PERMITIR_IP_PUBLICO=sim`.
- **Avisos:** o `AVISO` no fim do `./deploy.sh` e no registro do container, a faixa de alerta nas abas Visão geral e Segurança com a quantidade e os nomes dos dispensados, e os eventos `tls_dispensado` e `tls_exigido` na auditoria, com o administrador que fez.
- Bateria de testes: dois casos funcionais (dispensa e volta pelo painel; pelo terminal e com o padrão desligado) e três de segurança (sem TLS só entra quem foi dispensado; `pure-authd` morto encerra o FTP; combinações recusadas e quem altera a lista).

### Alterado

- Com `FTP_TLS_EXCECOES=sim`, o container do FTP roda dois processos, `pure-authd` e `pure-ftpd`, vigiados pelo entrypoint. Com `nao`, continua como antes: só o `pure-ftpd`.
- A seção de equipamento sem TLS do guia de segurança passa a comparar os quatro caminhos: segunda instância, exceção por usuário, modo `1` e modo `0`.

### Segurança

- Com a exceção ligada, o servidor só sabe quem é o usuário depois de receber o nome. O equipamento de um usuário **não dispensado** que esteja configurado sem TLS manda a senha em texto puro antes de ser recusado: a entrada é negada e registrada, e a senha tem de ser trocada. Com `nao`, a sessão sem TLS é recusada antes de a senha ser enviada.

### Atualização a partir da 0.15.x

Rode `./deploy.sh`. A variável nova é opcional: sem ela no `.env`, vale `nao`, e o TLS continua obrigatório para todos, como antes. Para usar, defina `FTP_TLS_EXCECOES=sim`, com `FTP_TLS_MODE=2` e `REDE_PERMITIR_IP_PUBLICO=nao`, rode `./deploy.sh` e dispense os usuários no painel. Não há mudança nos dados.

## [0.25.0] - 2026-10-04

O dono dos arquivos passa a baixar os próprios backups pelo navegador: cada usuário do FTP entra no painel com o nome e a senha do FTP e vê só a pasta dele. A administração continua só com os administradores. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **Entrada do usuário do FTP no painel:** na mesma tela de entrada, o usuário do FTP digita o nome e a senha do FTP e chega à tela **Meus arquivos**, com a pasta do cadastro dele: navega pelas subpastas e baixa os arquivos. Não cria, não envia, não renomeia e não apaga. Guia em [Usuário do FTP no painel](doc/pt-BR/painel.md#usuario-ftp).
- **Senha conferida pelo servidor FTP:** o painel faz um login no serviço `ftp`, pela rede interna da stack, em TLS e com o certificado dele conferido; não lê o hash do cadastro. Com `FTP_TLS_MODE=0`, essa conferência vai em texto puro, sem sair da rede interna, e a aba Segurança avisa.
- **Variável `PAINEL_ACESSO_USUARIOS_FTP`:** `sim` (padrão) liga a entrada dos usuários do FTP; `nao` deixa o painel só para administradores. Valor diferente é recusado pelo `deploy.sh` e pelo container do painel.
- **Sem alcance à administração:** para o usuário do FTP, as abas e os formulários de administração respondem `404`, com o evento `recusa_papel` na auditoria. Nome igual ao de um administrador entra só como administrador, com a senha de administrador.
- **Sessão que acompanha o cadastro:** trocar a senha do usuário, removê-lo, recriá-lo com outra pasta, criar um administrador com o mesmo nome ou desligar a entrada encerra a sessão dele no pedido seguinte, com o evento `sessao_encerrada` e o motivo.
- **Limites por usuário do FTP:** até 3 sessões, a quarta entrada encerra a mais antiga, e até 2 downloads ao mesmo tempo, dentro do teto de 8 do painel. Os erros de entrada contam no mesmo limite de cinco em 15 minutos por endereço.
- **Aba Segurança:** linha nova com a entrada dos usuários do FTP, ligada ou desligada, e como a senha é conferida.
- Bateria de testes: três casos funcionais (entrada e download do usuário do FTP; sessão que acompanha o cadastro e a variável que desliga; entrada em cada modo de TLS) e quatro de segurança (administração fora do alcance; preso à própria pasta; entrada sem brecha; limites de sessões e de downloads).

### Alterado

- Na auditoria, os eventos `entrada_ok`, `saida`, `arquivo_baixado`, `arquivo_interrompido` e `recusa_caminho`, que levam `admin=<nome>`, levam `usuario=<nome>` quando quem fez foi um usuário do FTP; a entrada recusada porque o servidor FTP não pôde conferir a senha leva `conferencia=ftp_indisponivel`.
- Com a entrada dos usuários ligada, a senha errada na tela de entrada demora de 3 a 9 segundos para ser recusada, também para nome de administrador: o tempo é o do servidor FTP, que confere todo nome válido. A entrada do administrador com a senha certa continua imediata.
- A tela de entrada explica os dois tipos de conta quando a entrada dos usuários está ligada.

### Atualização a partir da 0.14.x

Rode `./deploy.sh`. A variável nova é opcional: sem ela no `.env`, vale `sim`, e os usuários do FTP que já existem passam a entrar no painel com a senha que têm. Para manter o painel só com administradores, acrescente `PAINEL_ACESSO_USUARIOS_FTP=nao` ao `.env` antes de rodar. Não há mudança nos dados.

## [0.24.0] - 2026-10-04

Quem administra passa a escolher a pasta de cada usuário do FTP e a criar pastas pelo navegador. Sem escolha, nada muda: a pasta continua sendo a do nome do usuário. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **Pasta escolhida por usuário:** o cadastro de usuário, no painel, ganhou o campo **Pasta**, e o [`manage-user.sh`](manage-user.sh), um terceiro parâmetro: `./manage-user.sh add olt01 clientes/olt-01`. A pasta fica sempre dentro de `DATA_DIR/dados`, com até 4 níveis, e é criada se não existir. Em branco, continua sendo a do nome do usuário. Guia em [Usuários pelo painel](doc/pt-BR/painel.md#usuarios).
- **Nova pasta na aba Arquivos:** o formulário **Nova pasta** cria uma pasta vazia dentro da que está aberta, com o dono e a permissão que o FTP usa; o botão **Novo usuário nesta pasta** abre o cadastro com a pasta preenchida. O painel continua sem enviar, renomear e apagar. Guia em [Arquivos e download](doc/pt-BR/painel.md#arquivos).
- **Pasta dividida avisada:** dois usuários com a mesma pasta, ou com uma dentro da outra, alcançam os arquivos um do outro. O painel aceita e avisa: alerta no cadastro, a marca **dividida** na lista, com o nome de quem mais alcança a pasta, e o mesmo aviso na tela de remoção. Na linha de comando, o `add` escreve uma linha `Aviso:` por usuário.
- **Só dentro da pasta dos dados:** pasta com `..`, barra no início, nível começando por ponto ou caractere fora da regra é recusada (`400`), no painel e na linha de comando; pasta que passa por link simbólico ou por um arquivo também. A pasta nova é criada em relação à pasta já aberta, sem seguir link; nome já usado recebe `409`.
- **Auditoria:** evento `pasta_criada`, com o administrador e o caminho, e a pasta no evento `usuario_criado`.
- Bateria de testes: dois casos funcionais (pasta criada pelo painel; pasta escolhida e pasta dividida) e três de segurança (criar pasta sem sessão e sem token, nome de pasta que tenta sair, usuário preso à pasta escolhida).

### Alterado

- A aba Usuários mostra a pasta real de cada usuário, lida do cadastro, e a aba Visão geral soma o espaço sem contar duas vezes a pasta dividida.
- `./manage-user.sh del` responde com a pasta real do usuário removido.
- `./manage-user.sh add` de um nome que já existe responde `Usuario ja existe`, sem criar pasta e sem alterar o usuário; a senha é trocada com `passwd`.

### Atualização a partir da 0.13.x

Rode `./deploy.sh`. Não há variável nova nem mudança nos dados: os usuários que já existem continuam na pasta deles.

## [0.23.0] - 2026-10-04

Os backups recebidos passam a ser consultados e baixados pelo navegador, na aba nova Arquivos do painel. O painel só lê: enviar, renomear e apagar continuam sendo feitos por FTP. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **Aba Arquivos:** as pastas de `DATA_DIR/dados`, uma por usuário do FTP, com nome, tamanho e data de cada arquivo, navegação por subpasta e o caminho no alto da lista. Guia em [Arquivos e download](doc/pt-BR/painel.md#arquivos).
- **Download pelo navegador:** o botão **Baixar** entrega o arquivo com o nome original, em blocos, sem carregá-lo na memória e sem limite de tamanho. O arquivo sai sempre como anexo (`application/octet-stream` e `Content-Disposition: attachment`, com o nome nas formas da RFC 6266 e da RFC 8187): o navegador salva, nunca abre.
- **Só dentro da pasta dos dados:** o caminho é conferido parte por parte e aberto só para leitura, sem seguir link simbólico. Caminho com `..`, absoluto ou com byte nulo recebe `400`; link simbólico, `403`; link simbólico e arquivo especial aparecem na lista sem botão.
- **Limite de downloads:** até 8 ao mesmo tempo, somando todos os administradores; o nono recebe `503` com `Retry-After`, e as outras telas continuam respondendo.
- **Auditoria:** eventos `arquivo_baixado`, `arquivo_interrompido` e `recusa_caminho`, com o administrador, o caminho e os bytes entregues, visíveis na aba Atividade.
- Na aba Usuários, a coluna **Pasta no host** abre a pasta do usuário na aba Arquivos.
- Bateria de testes: dois casos funcionais (download pelo painel; subpasta, nome com acento e arquivo de 40 MiB) e cinco de segurança (aba Arquivos sem sessão, fuga da pasta, link simbólico, arquivo só como anexo e limite de downloads ao mesmo tempo).

### Alterado

- [`nginx/nginx.conf.modelo`](nginx/nginx.conf.modelo): o nginx repassa a resposta do painel no ritmo do navegador, sem arquivo temporário (`proxy_max_temp_file_size 0`), para o download não depender do `/tmp` do container.

### Atualização a partir da 0.12.x

Rode `./deploy.sh`. Não há variável nova nem mudança nos dados: a aba Arquivos aparece para todos os administradores.

## [0.22.0] - 2026-10-04

O painel deixa de ter uma senha só: cada administrador entra com o próprio usuário e a própria senha, e os administradores são criados, alterados e removidos pelo próprio painel. Quem atualiza continua entrando com a senha que já usava, agora com o usuário `admin`. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **Entrada com usuário e senha:** a tela de entrada pede os dois. A recusa é a mesma para usuário que não existe e para senha errada, e o nome digitado em uma entrada recusada não vai para a auditoria nem para os logs.
- **`PAINEL_ADMIN_USER`** (padrão `admin`) no [`.env.example`](.env.example): o nome do primeiro administrador, criado na primeira subida com a senha inicial de `.secrets/`. Depois disso, a variável não é mais consultada. Nome fora da regra é recusado pelo `deploy.sh` e pelo container.
- **Aba Administradores:** lista com as sessões abertas de cada um, criação (com senha informada ou gerada pelo painel, mostrada uma única vez), troca de senha, troca de nome e remoção. Até 20 administradores, todos com o mesmo acesso: [Administradores do painel](doc/pt-BR/painel.md#administradores).
- **Senha atual em toda alteração de administrador:** criar, trocar senha, trocar nome e remover pedem a senha de quem está na sessão. A recusa conta no mesmo limite da tela de entrada: cinco erros em 15 minutos bloqueiam o endereço.
- **Sessões encerradas na alteração:** trocar a senha, trocar o nome ou remover um administrador encerra as sessões dele. Ninguém remove a própria conta.
- **Auditoria com o administrador:** as entradas e as alterações de usuário passam a registrar quem fez (`admin=`), e há eventos novos para os administradores (`admin_inicial_criado`, `admin_criado`, `admin_senha_trocada`, `admin_renomeado`, `admin_removido`, `admin_senha_atual_recusada`, `admin_definido_no_host`). O nome de quem está na sessão aparece no topo do painel.
- [`scripts/painel-senha.sh`](scripts/painel-senha.sh): opção `--usuario NOME`, para definir pelo host a senha de qualquer administrador ou criar um novo, com o painel no ar ou parado.
- Bateria de testes: dois casos funcionais (administradores pelo painel e recuperação do acesso pelo host) e seis de segurança (administrador inexistente não é revelado, alteração só com a senha atual, sessão de administrador alterado, ninguém remove a própria conta, arquivo de administradores só com hash e nome de administrador inválido).

### Alterado

- **Onde a senha do painel fica:** o nome e o hash `scrypt` da senha de cada administrador ficam em `DATA_DIR/painel/administradores` (`0600`, do `root`), gravado pelo painel. O segredo `.secrets/painel-admin-inicial-senha-hash.txt` passa a servir só para criar o primeiro administrador.
- **Cópia de segurança:** os administradores entram na cópia do `scripts/backup.sh`, só com o hash, e voltam na restauração; a mensagem final do [`scripts/restaurar.sh`](scripts/restaurar.sh) diz isso.
- [`scripts/painel-senha.sh`](scripts/painel-senha.sh): passa a ser o caminho de recuperação do acesso. A mensagem final muda para `Administrador NOME com a senha trocada; painel reiniciado e sessões abertas encerradas.`
- [`deploy.sh`](deploy.sh): o resumo mostra o usuário do painel ao lado do arquivo da senha inicial, e o `LEIAME.txt` de `.secrets/` explica o papel novo de cada arquivo.
- Bateria de testes: a instância de teste sobe com o primeiro administrador `gestor` (`TESTE_ADMIN`), de propósito diferente do padrão.

### Atualização a partir da 0.11.x

Rode `./deploy.sh`. Na primeira subida, o painel cria o administrador `admin` com a senha que já valia; para outro nome, defina `PAINEL_ADMIN_USER` no `.env` **antes** de atualizar, ou troque o nome depois, na aba Administradores. As sessões abertas são encerradas.

## [0.21.0] - 2026-10-04

O código do painel, que era um arquivo só, passa a ser dividido em módulos, um assunto por arquivo. Nada muda para quem usa: as mesmas telas, as mesmas respostas, a mesma auditoria. **Por padrão, uso só em rede privada, atrás de firewall.**

### Alterado

- **Painel em módulos:** o `painel/servidor.py` fica como ponto de entrada (servidor e modos `--hash` e `--saude`) e o restante vai para treze módulos ao lado dele: configuração, senha, sessão, auditoria, estado da stack, moldura das telas, atendimento, rotas, entrada e uma aba por arquivo. Lista em [Painel web](doc/pt-BR/painel.md#modulos). Os caminhos usados pelo `compose.yaml`, pelo entrypoint e pelo `scripts/painel-senha.sh` são os mesmos.
- [`Dockerfile`](Dockerfile): o alvo `painel` copia todos os módulos de `painel/` para `/opt/painel`.
- [`scripts/validate.sh`](scripts/validate.sh): confere a sintaxe de cada módulo do painel e que todo nome usado em cada um está definido ou importado nele; a linha de resultado passa a ser `painel OK: <n> módulos Python`.

## [0.20.0] - 2026-10-04

A stack ganha uma opção para aceitar endereço público, desligada por padrão e acompanhada de alerta. Quem não ligar a opção não percebe diferença. **Por padrão, uso só em rede privada, atrás de firewall.**

### Adicionado

- **`REDE_PERMITIR_IP_PUBLICO`** (`nao` ou `sim`, padrão `nao`) no [`.env.example`](.env.example), com o alerta nos comentários da variável: [IP público](doc/pt-BR/seguranca.md#ip-publico). Com `sim`, `FTP_BIND_IP`, `FTP_PASSIVE_IP`, `PAINEL_BIND_IP` e `PAINEL_CERT_CN` aceitam IPv4 público de servidor e `PAINEL_REDES_PERMITIDAS` aceita rede pública de `/8` a `/32`.
- **Alerta em execução:** com a opção ligada, o `deploy.sh` (também no `--check-only`), o registro dos três containers e o painel (tela de entrada, rodapé e a linha **Endereço público** da aba Segurança) avisam que a stack aceita endereço público e que a proteção passa a ser o firewall do servidor.
- **Travas que continuam com a opção ligada:** `0.0.0.0`, multicast e endereços reservados são recusados; rede mais larga que `/8`, como `0.0.0.0/0`, é recusada; `FTP_TLS_MODE` em `0` ou `1` é recusado; valor diferente de `nao` e de `sim` para tudo antes de qualquer outra conferência.
- Bateria de testes: seis casos de segurança (funções da opção, IP público só com a opção, "todos" sempre recusado, TLS obrigatório, valor inválido e alerta em execução) e um de rede (rede pública no painel só com a opção). A opção é testada com endereços de documentação, sem publicar porta fora do IP de teste.

### Alterado

- As mensagens de recusa dizem que a rede privada é o padrão e apontam a opção: `Por padrão esta stack é só para rede interna` e `IP público só com REDE_PERMITIR_IP_PUBLICO=sim, e com firewall`.
- O resumo do `./deploy.sh --check-only` e a linha do painel ao final do `deploy.sh` trazem `rede privada` ou `endereço público aceito`, conforme a opção.
- A tela de entrada do painel mostra o mesmo aviso de rede das outras telas.
- [`scripts/rede-privada.sh`](scripts/rede-privada.sh): `exigir_ip` e `exigir_rede` no lugar de `exigir_ip_privado`, mais `conferir_opcao_ip_publico` e `aviso_ip_publico`, usadas pelo `deploy.sh` e pelos três entrypoints.

## [0.19.0] - 2026-10-04

O [`.env.example`](.env.example) passa a explicar cada variável. Nenhum valor, nome ou comportamento muda. **Uso só em rede privada, atrás de firewall.**

### Alterado

- **`.env.example` comentado:** as 40 variáveis vêm agrupadas por assunto (geral, nomes, pastas, rede, servidor FTP, painel, perfil e limites) e cada uma tem, na linha de cima, um comentário dizendo para que serve. O `.env` de quem já instalou não é tocado.
- [`scripts/validate.sh`](scripts/validate.sh) confere que nenhuma variável do exemplo fica sem comentário nem fora do guia de [Configuração](doc/pt-BR/configuracao.md).

### Corrigido

- [Configuração](doc/pt-BR/configuracao.md) citava `FTP_PASSWORD_FILE`, que deixou de existir na `0.3.0`, entre os padrões do Compose; o texto agora traz as variáveis que de fato não têm padrão (`DATA_DIR` e `FTP_PASSIVE_IP`).
- [Scripts](doc/pt-BR/scripts.md) lista todas as pastas de script que o `validate.sh` confere.

## [0.18.0] - 2026-10-04

Os arquivos de `.secrets/` passam a dizer no nome o que guardam, e a pasta ganha um `LEIAME.txt` que explica cada um. As senhas não mudam. **Uso só em rede privada, atrás de firewall.**

### Alterado

- **Nomes dos arquivos de segredo:** [Segredos](doc/pt-BR/segredos.md#o-que-fica).

  | Antes | Agora | O que guarda |
  |---|---|---|
  | `ftp_password.txt` | `ftp-usuario-inicial-senha.txt` | Senha do usuário inicial do FTP |
  | `painel_password.txt` | `painel-admin-inicial-senha.txt` | Senha inicial do painel, em texto |
  | `painel_password_hash.txt` | `painel-admin-inicial-senha-hash.txt` | Hash da senha do painel |

- Os segredos do [`compose.yaml`](compose.yaml) acompanham: `ftp_usuario_inicial_senha` e `painel_admin_inicial_senha_hash`, em `/run/secrets/` de cada container.

### Adicionado

- **`.secrets/LEIAME.txt`**, gravado pelo [`deploy.sh`](deploy.sh) com modo `0600`: diz para que serve cada arquivo da pasta e não guarda segredo nenhum. O resumo do `deploy.sh` aponta para ele.
- **Conversão automática dos arquivos no `deploy.sh`:** os três arquivos antigos só mudam de nome, sem que o conteúdo seja lido ou copiado. Com `--check-only`, só avisa. Se o antigo e o novo existirem, vale o novo.
- Um caso na bateria de segurança, que passa a 39: o `LEIAME.txt` existe, tem modo `0600`, explica os três arquivos e não traz senha nem hash. O caso da conversão na bateria funcional passa a cobrir também os três arquivos.

### Ao atualizar

Rode `./deploy.sh` uma vez: ele dá o nome novo aos arquivos e recria os containers do FTP e do painel, porque o nome do segredo dentro deles mudou. Dados, usuários e senhas ficam como estavam: [Segredos](doc/pt-BR/segredos.md#nomes-antigos).

## [0.17.0] - 2026-10-04

A variável do IP anunciado no modo passivo muda de nome: `FTP_PUBLIC_IP` vira `FTP_PASSIVE_IP`. O valor e o comportamento são os mesmos; o nome antigo sugeria IP de internet, e a stack só aceita IP privado. **Uso só em rede privada, atrás de firewall.**

### Alterado

- **`FTP_PUBLIC_IP` vira `FTP_PASSIVE_IP`** no [`.env.example`](.env.example), no [`compose.yaml`](compose.yaml), no FTP e no painel. É o IP que o servidor informa ao cliente no modo passivo: [Configuração](doc/pt-BR/configuracao.md#ftp-passive-ip).

### Adicionado

- **Conversão automática no [`deploy.sh`](deploy.sh):** em `.env` de instalação anterior, troca o nome da variável no mesmo ponto do arquivo, com o mesmo valor, e guarda o `.env` de antes em `BACKUP_DIR/<data>-antes-da-migracao-de-nomes/env`. A troca do nome, sozinha, não recria container; na atualização a partir de uma versão anterior, os três são recriados uma vez, porque as imagens mudam, e usuários, senhas e arquivos ficam como estavam. Com `--check-only`, só avisa.
- Um caso na bateria funcional, que passa a 21: instalação com o nome antigo, convertida pelo `deploy.sh` sem perder o valor, a senha nem os containers.

### Ao atualizar

Rode `./deploy.sh` uma vez. Até ele rodar, os comandos que chamam o Compose param com `defina FTP_PASSIVE_IP no .env`.

## [0.16.0] - 2026-10-04

As imagens do FTP e do painel deixam de levar dois pacotes que nada na stack usava. Nada muda para quem usa. **Uso só em rede privada, atrás de firewall.**

### Removido

- **`procps` e `ca-certificates` fora das imagens do FTP e do painel.** Nenhum script da stack chama `ps`, `pgrep` ou `top`, e nenhum serviço abre conexão de saída que precise conferir certificado de terceiros: os certificados do FTP e do painel são gerados na própria instalação. Com eles sai `libproc2-0` e, na imagem do FTP, `libncursesw6` (no painel, o Python continua a usá-la). O `pidof`, usado pela bateria de testes, vem de outro pacote e continua na imagem.

### Tamanho das imagens

Medido com `docker image inspect`, as duas versões construídas no mesmo host e no mesmo dia.

| Imagem | Antes (`0.15.0`) | Agora (`0.16.0`) | Pacotes |
|---|---|---|---|
| FTP | 211,3 MB | 207,5 MB | 104 ➜ 100 |
| Painel | 261,1 MB | 257,8 MB | 117 ➜ 114 |
| nginx | 145,2 MB | 145,2 MB | sem mudança |

## [0.15.0] - 2026-10-04

As pastas do projeto passam a seguir a divisão por serviço. Nada muda para quem usa: os comandos do dia a dia, o `.env`, os segredos e os dados continuam iguais. **Uso só em rede privada, atrás de firewall.**

### Alterado

- **Uma pasta por serviço**, com o que vai dentro de cada imagem: [`ftp/`](ftp/), [`painel/`](painel/) e [`nginx/`](nginx/). A pasta [`scripts/`](scripts/) fica só com o que roda no servidor.
- **Arquivos estáticos em [`web/`](web/)**, entregues direto pelo nginx. O painel deixa de servir a folha de estilo; a aparência é a mesma.
- **Cabeçalhos de segurança do nginx em um arquivo só**, [`nginx/cabecalhos.conf`](nginx/cabecalhos.conf), usado nas páginas de erro e nos arquivos estáticos.
- **Bateria de testes em [`tests/`](tests/)**: `tests/testar.sh` chama as funções de `tests/comum.sh` e os casos de `tests/etapas/`, um arquivo por etapa. O comando passa de `./scripts/testar.sh` para `./tests/testar.sh`.
- Um caso na bateria funcional, que passa a 20: a folha de estilo chega pelo nginx, com os cabeçalhos de segurança, e o painel não a entrega mais.

### Arquivos que mudaram de lugar

| Antes | Agora |
|---|---|
| `scripts/entrypoint.sh` | `ftp/entrypoint.sh` |
| `scripts/ftp-saude.sh` | `ftp/saude.sh` |
| `scripts/ftp-user.sh` | `ftp/usuario.sh` |
| `scripts/painel-entrypoint.sh` | `painel/entrypoint.sh` |
| `scripts/nginx-entrypoint.sh` | `nginx/entrypoint.sh` |
| `scripts/nginx-saude.sh` | `nginx/saude.sh` |
| `painel/estilo.css` | `web/estilo.css` |
| `scripts/testar.sh` | `tests/testar.sh`, `tests/comum.sh` e `tests/etapas/` |

## [0.14.0] - 2026-10-04

O painel passa a aceitar a entrada pelo navegador e a documentação ganha as fotos de todas as telas. **Uso só em rede privada, atrás de firewall.**

Esta versão foi publicada primeiro como `1.0.0`, em 2026-10-04, e renumerada no mesmo dia: a `1.0.0` ficava reservada para a primeira versão pronta para produção, que é a [`1.0.0` de 2026-10-10](#renumeracao). O conteúdo é o mesmo; o número atual, `0.14.0`, vem das [renumerações](#renumeracao).

### Adicionado

- Guia [Fotos da aplicação](doc/pt-BR/aplicacao/README.md): todas as telas do painel, menu por menu, com capturas reais, para que serve cada uma, como chegar e o que há na tela.
- Imagem principal e uma imagem de cada aba do painel no [README](README.pt-BR.md#imagens).
- Um caso na bateria de segurança, que passa a 38: a resposta traz `Referrer-Policy: same-origin` e o envio com `Origin: null` é recusado.

### Alterado

- **`Referrer-Policy`:** de `no-referrer` para `same-origin`, no painel e nas respostas do nginx. O endereço da página continua sem sair para outro site; só o próprio painel o recebe.
- Lista de usuários do painel: o nome não quebra de linha e a coluna da pasta ganha a largura que sobrava na de ações.

### Corrigido

- **O painel recusava todo envio feito por navegador, inclusive a entrada**, com `403` e a mensagem `O envio não partiu deste painel.` Com `Referrer-Policy: no-referrer`, o navegador manda `Origin: null` em todo formulário, e o painel exige `Origin` igual ao próprio endereço. O defeito existia desde a `0.5.0`, quando o painel foi criado, e não aparecia nos testes porque a bateria envia os formulários com `curl`, informando o `Origin` certo. A correção foi conferida com o Google Chrome: entrada, cadastro, troca de senha e remoção de usuário.

## [0.13.0] - 2026-10-04

Backup e restauração em um comando e healthcheck do FTP que confere se o servidor atende. **Uso só em rede privada, atrás de firewall.**

### Adicionado

- **`scripts/backup.sh`:** grava `dados/`, `auth/`, `certs/` e `painel/` de `DATA_DIR` em um arquivo `.tar.gz` de `BACKUP_DIR`, com data e hora no nome, modo `0600` e a soma `.sha256` ao lado. Funciona com a stack no ar; a leitura é feita por um container sem rede. O `.env` e os segredos de `.secrets/` não entram na cópia.
- **`scripts/restaurar.sh`:** confere a cópia antes de tocar em qualquer coisa (soma, formato e conteúdo), para a stack, guarda o estado atual em um arquivo com `antes-da-restauracao` no nome, troca o conteúdo e sobe de novo. A restauração pode ser desfeita com um comando.
- **`scripts/ftp-saude.sh`:** healthcheck do FTP, instalado na imagem como `/usr/local/sbin/allsafe-ftp-saude`.
- Guia [Backup e restauração](doc/pt-BR/backup.md): o que entra na cópia, o que guardar à parte, restauração em outro servidor e cópia agendada.
- Dois casos na bateria funcional, que passa a 19: o ciclo de backup e restauração e o healthcheck do FTP.

### Alterado

- **Healthcheck do FTP:** abre a porta de controle e espera a saudação do servidor; antes conferia só se o processo existia. Um `pure-ftpd` vivo que não atende passa a deixar o container `unhealthy`.
- A seção de backup de [Operação](doc/pt-BR/operacao.md#backup-dos-volumes) usa os dois scripts no lugar dos comandos manuais.
- [Segurança](doc/pt-BR/seguranca.md#hardening-do-compose-yaml-linha-a-linha): a capacidade `NET_BIND_SERVICE` é exigida pelo `pure-ftpd` na partida; o texto anterior a dava como reservada.

### Corrigido

- `scripts/testar.sh` acusava segredo nos resultados (saída `3`) quando a bateria parava antes de a instância de teste ter senhas.

## [0.12.0] - 2026-10-04

Testes automatizados: um comando roda a bateria funcional, de segurança e de rede. **Uso só em rede privada, atrás de firewall.**

### Adicionado

- **`scripts/testar.sh`:** sobe uma instância de teste separada (em `127.0.0.2`, com nomes, portas, sub-rede, dados e segredos próprios), roda 18 casos funcionais, 37 de segurança e 12 de rede, grava um arquivo de resultado por bateria e remove tudo o que criou. A instalação em uso não é tocada. Opções `--resultados`, `--manter` e `--limpar`.
- A bateria confere os próprios resultados contra as senhas, o hash, o cookie e o token que usou: se algum aparecer, o arquivo é apagado e a saída é `3`.
- `ENV_FILE` no `manage-user.sh` e no `validate.sh --runtime`, para operar e conferir a instalação de outro arquivo de ambiente.
- Seção do `testar.sh` em [Scripts](doc/pt-BR/scripts.md#testar) e a bateria na seção Testes do README e em [Solução de problemas](doc/pt-BR/solucao-de-problemas.md#ferramentas-de-validacao).

### Alterado

- `validate.sh --runtime` confere os três serviços (`ftp`, `painel` e `nginx`) em `running` e `healthy` e lê o usuário inicial de `FTP_USER` no `.env`; antes conferia só o `ftp` e lia a variável do shell.

## [0.11.0] - 2026-10-04

Mapa da arquitetura aberto no README. Nenhuma mudança no funcionamento da stack.

### Alterado

- **Dois diagramas abertos no README:** o da abertura e o mapa da arquitetura, que saiu do menu recolhido e aparece direto na seção Arquitetura, com a sequência escrita. Os fluxogramas completos do FTP e do painel e as tabelas continuam em menus recolhidos.

## [0.10.0] - 2026-10-04

Documentação mais limpa: menos emojis e sem avisos de coisa que falta. Nenhuma mudança no funcionamento da stack.

### Alterado

- **Emojis só no essencial:** ficam um por título de seção, os alertas de rede privada e de atenção, as marcas de estado, a seta das sequências e a navegação do rodapé. Saíram das tabelas, das listas, dos textos de link, dos menus recolhidos e das legendas dos diagramas. No README, de 270 para 59, dos quais 39 são a seta das sequências.
- **Legenda dos diagramas mais curta:** nível, tipo e link da fonte.

### Removido

- **Avisos de falta:** as marcas de captura pendente, a frase sobre testes que ainda não existem, a linha de status do plano e a seção de licença sem licença definida. Cada item entra na documentação quando existir.
- **Coluna de ícones** da tabela de destaques.

## [0.9.0] - 2026-10-04

Página do repositório mais leve: só o principal fica aberto. Nenhuma mudança no funcionamento da stack.

### Alterado

- **Menus recolhidos no README:** os fluxogramas completos do FTP e do painel, o mapa da arquitetura, a tabela de peças, as tecnologias, as portas, os perfis, a lista de proteções, a estrutura de arquivos e os projetos oficiais passaram para menus recolhidos, cada um com uma frase de resumo fora do menu. Ficam abertos o que é, os destaques, a instalação rápida, o aviso de rede privada e o índice da documentação.
- **Um diagrama aberto por página:** no README e nos guias de arquitetura e do painel, só o diagrama da abertura fica aberto; os outros carregam quando o menu é aberto. Medido na página do repositório: quatro diagramas carregados na abertura antes, um depois.

## [0.8.0] - 2026-10-04

Diagramas mais leves para abrir no repositório. Nenhuma mudança no funcionamento da stack.

### Alterado

- **Diagramas sem emoji:** os 13 arquivos `.mmd` de `doc/diagramas/` e os blocos de diagrama dos guias e do README perderam os emojis dos nós, dos grupos e das setas; ficam a forma de cada nó, o nome real e a função. Os emojis continuam no texto da documentação e nas tabelas de sequência e de apoio, logo abaixo de cada diagrama.

## [0.7.0] - 2026-10-04

nginx na frente do painel, cinco portes, base Debian 13 e opção de FTP sem TLS para equipamento antigo. **Uso só em rede privada, atrás de firewall.**

### Adicionado

- **nginx na frente do painel:** serviço `nginx` (container `allsafe-ftp-nginx`), a única porta publicada do painel. Fecha o HTTPS (TLS 1.2 e 1.3), recusa quem está fora de `PAINEL_REDES_PERMITIDAS`, limita a taxa de pedidos (20 por segundo, rajada de 40) e as conexões (16) por endereço e o tamanho do pedido (16 KiB). Roda sem root, sem nenhuma capability e com a raiz somente leitura.
- Portes **`xlarge`** e **`extended`**, em `profiles/xlarge.env` e `profiles/extended.env`: a stack passa a ter cinco perfis (`small`, `medium`, `large`, `xlarge`, `extended`), até 1200 sessões e 1600 portas passivas.
- **Conferência dos recursos do servidor:** o `deploy.sh` recusa, sem alterar nada, o perfil que pede mais CPU ou memória do que o servidor tem.
- **`FTP_TLS_MODE=0`, FTP sem TLS, só para equipamento antigo que não fala TLS.** Senhas e arquivos trafegam em texto puro: o `deploy.sh`, o registro do container e o painel (telas Visão geral e Segurança) avisam enquanto o modo `0` ou `1` estiver ligado. O padrão continua `2`, TLS obrigatório no login.
- Variáveis `NGINX_IMAGE`, `NGINX_CONTAINER_NAME`, `NGINX_MEMORY_LIMIT`, `NGINX_CPU_LIMIT` e `NGINX_PIDS_LIMIT` no `.env.example`; pasta `DATA_DIR/nginx`, criada pelo `deploy.sh`.
- `scripts/nginx-entrypoint.sh`, `scripts/nginx-saude.sh`, `nginx/nginx.conf.modelo` e as páginas de erro em `nginx/erro/`.
- Seção sobre o FTP sem TLS em [Segurança](doc/pt-BR/seguranca.md#ftp-sem-tls), o porquê do nome `FTP_PUBLIC_IP` em [Configuração](doc/pt-BR/configuracao.md#ftp-public-ip) e o serviço `nginx` em todos os guias e diagramas.

### Alterado

- **Base Debian 13 (trixie)** nas três imagens, fixada por digest, no lugar do Debian 12: Pure-FTPd 1.0.50-2.2, OpenSSL 3.5, Python 3.13 e nginx 1.26.
- **O painel não escuta mais em porta de rede:** atende só o nginx, por soquete Unix em `DATA_DIR/nginx`, e recebe dele o endereço do cliente (`X-Real-IP`). O endereço e a porta de acesso continuam os mesmos (`PAINEL_BIND_IP` e `PAINEL_PORT`).
- O healthcheck do painel passa a ser feito pelo soquete; o do nginx pede `/saude` por TLS e confere os dois de uma vez.
- O `deploy.sh` espera os **três** containers ficarem `healthy`, com prazo proporcional à faixa passiva (180 s mais um quarto de segundo por porta), e avisa quando a publicação das portas vai demorar.
- `./deploy.sh --remover --apagar-dados` apaga também a pasta `nginx/` de `DATA_DIR`.
- O resumo do `deploy.sh` e a tela Visão geral do painel mostram o modo de TLS em uso.

### Atualização e retorno

- **Atualizar da `0.6.0`:** troque os arquivos e rode `./deploy.sh`. Usuários, senhas, dados, certificados e o `.env` são preservados; o container do painel deixa de publicar porta e o nginx assume a mesma.
- **Voltar para a `0.6.0`:** rode `./deploy.sh --remover` ainda com os arquivos da `0.7.0`, volte os arquivos e rode `./deploy.sh`. Com `FTP_TLS_MODE=0`, troque antes para `1`, `2` ou `3`: a `0.6.0` não aceita o `0`.

## [0.6.0] - 2026-10-04

### Adicionado

- **Instalação em um comando:** `./deploy.sh`, sem perguntas. Sem `.env`, o script cria um a partir do exemplo (tudo em `127.0.0.1`) e segue, em vez de parar e pedir uma segunda execução.
- Conferência dos requisitos antes de agir: `docker`, plugin `docker compose`, serviço do Docker e portas livres (FTP, painel e faixa passiva).
- `./deploy.sh --atualizar`: reconstrói as imagens sem cache, com os pacotes atuais do Debian.
- `./deploy.sh --remover`: derruba os containers e a rede, preservando dados, segredos, `.env` e imagens. Com `--apagar-dados`, apaga também as pastas de `DATA_DIR`, depois de confirmação (ou `--sim`).
- Resumo final com os endereços do FTP e do painel, o usuário inicial e o arquivo onde está cada senha, sem mostrar senha.
- Variável `FTP_PROFILE` no `.env`, com o nome do perfil em uso.

### Alterado

- **O perfil passa a ser gravado no `.env`:** `./deploy.sh --size <perfil>` copia os limites de `profiles/<perfil>.env` para o `.env`. O Compose lê só o `.env`, e um `docker compose up -d` direto mantém os limites.
- Sem `--size`, o `deploy.sh` não reaplica mais o `small`: mantém o perfil em uso. **Quem instalou com `--size medium` ou `large` antes desta versão precisa rodar uma vez `./deploy.sh --size <perfil>`** para gravar o perfil no `.env`.
- O `deploy.sh` espera os dois containers ficarem `healthy` (`up -d --wait`, limite de 180 s) e falha com a indicação do log quando isso não acontece.
- `./deploy.sh --check-only` sem `.env` valida com o `.env.example` e não cria nada.

### Corrigido

- Um `docker compose up -d` fora do `deploy.sh` devolvia os limites e a faixa passiva aos valores do `.env`, desfazendo o perfil escolhido.
- A documentação indicava `docker compose build --pull` para atualizar; com a base fixada por digest e a camada de pacotes em cache, ele não atualizava nada.

## [0.5.0] - 2026-10-04

Painel web seguro. **Uso só em rede privada, atrás de firewall**: o painel recusa por código endereço e rede que não sejam privados.

### Adicionado

- Painel web no serviço `painel` (container `allsafe-ftp-painel`): cria, troca a senha e remove os usuários do FTP pelo navegador, sem reiniciar o servidor. Abas de visão geral, usuários, segurança e atividade.
- Proteções do painel: só HTTPS (TLS 1.2 ou mais novo), uma senha guardada como hash `scrypt`, sessão de 15 minutos presa ao endereço do cliente, bloqueio depois de cinco senhas erradas, token CSRF e conferência do `Origin`, recusa de cliente fora das redes permitidas e de `Host` desconhecido, cabeçalhos de segurança, nenhum JavaScript e auditoria de cada ação em `DATA_DIR/painel/auditoria.log`.
- Variáveis `PAINEL_IMAGE`, `PAINEL_CONTAINER_NAME`, `PAINEL_BIND_IP`, `PAINEL_PORT`, `PAINEL_REDES_PERMITIDAS`, `PAINEL_SESSAO_MINUTOS`, `PAINEL_CERT_CN`, `PAINEL_MEMORY_LIMIT`, `PAINEL_CPU_LIMIT` e `PAINEL_PIDS_LIMIT` no `.env.example`.
- `scripts/painel-senha.sh`, que troca a senha do painel gravando só o hash; `scripts/painel-entrypoint.sh`; `scripts/ambiente.sh`, que lê uma chave do `.env` sem executar o arquivo.
- Trava (`flock`) nas alterações de usuário: o `manage-user.sh` e o painel nunca gravam o PureDB ao mesmo tempo.
- Guia [Painel web](doc/pt-BR/painel.md), diagramas `painel-diagrama.mmd` e `painel-fluxograma.mmd`, e o painel nos guias de configuração, segredos, segurança, arquitetura, scripts, operação, instalação e solução de problemas.

### Alterado

- `Dockerfile` com uma base e dois alvos (`ftp` e `painel`); o Compose passa a ter dois serviços, e o painel só inicia depois de o FTP ficar `healthy`.
- `deploy.sh` confere também os endereços do painel, cria `DATA_DIR/painel`, gera a senha inicial do painel em `.secrets/painel_password.txt`, constrói as imagens antes de subir e mostra o endereço do painel no fim. Recusa `PAINEL_PASSWORD` e `PAINEL_PASSWORD_HASH` no `.env`.
- O entrypoint do FTP grava em `DATA_DIR/auth` uma cópia do certificado **sem a chave**, para o painel mostrar a impressão digital.
- `scripts/validate.sh` confere a sintaxe do painel quando o host tem `python3`.
- Mapa da arquitetura e modelo da subida redesenhados com o painel.

### Corrigido

- `./manage-user.sh list` falhava com `Unable to open the passwd file`: o `pure-pw list` não aceita `-f` logo depois da ação.
- A conferência do usuário inicial no `validate.sh --runtime` casava com qualquer nome que terminasse igual; agora compara o nome inteiro.
- A documentação dizia que `docker compose down -v` apaga os dados: desde a `0.3.0` eles ficam em pastas do host, que o Docker não remove.

## [0.4.0] - 2026-10-04

### Alterado

- O plano de criação e mudança deixa de ser publicado neste repositório: fica na pasta local `doc/planos/` (fora do Git da stack) e em um repositório privado próprio. A documentação passa a citá-lo sem link.
- A legenda dos diagramas aponta só para o fonte `.mmd`.

### Removido

- Imagens SVG dos diagramas (44 arquivos, 5,1 MB): os guias mostram o diagrama direto do `.mmd`; os SVG são gerados no computador pelo `renderizar.sh` e ficam só na pasta local (`*.svg` no `.gitignore`).
- `doc/planos/` do repositório (`doc/planos/` no `.gitignore`).

## [0.3.0] - 2026-10-04

Pastas fixas, segredos fora do `.env` e recusa de IP público. **Quem já tinha a `0.1.x` instalada precisa migrar**: veja [Migrar dos volumes nomeados](doc/pt-BR/operacao.md#migracao).

### Adicionado

- `DATA_DIR`, `BACKUP_DIR`, `TEMP_DIR` e `SECRETS_DIR` no `.env.example`: dados em `DATA_DIR/dados`, `DATA_DIR/auth` e `DATA_DIR/certs`.
- `STACK_NAME`, `FTP_CONTAINER_NAME` e `FTP_NETWORK_NAME`: uma segunda instância no mesmo host não colide com a primeira.
- `scripts/rede-privada.sh`: `deploy.sh` e container recusam `0.0.0.0`, IP público e CGNAT em `FTP_BIND_IP` e `FTP_PUBLIC_IP`.
- `deploy.sh` cria as pastas e gera a senha do usuário inicial em `.secrets/ftp_password.txt` (`0600`), sem nunca regravar a que já existe; `ENV_FILE` permite outro arquivo de ambiente.
- Roteiro de migração dos volumes nomeados e resultado datado do portão da fase.

### Alterado

- Volumes nomeados do Docker viram _bind mount_ nas pastas de `DATA_DIR`.
- A senha chega ao container só por `secrets:` do Compose, em `/run/secrets/ftp_password`; a pasta `.secrets/` deixa de ser montada inteira.
- Guias de configuração, segredos, segurança, operação, scripts, instalação e solução de problemas atualizados; coleta de diagnóstico em `TEMP_DIR`.

### Removido

- `FTP_PASSWORD` e `FTP_PASSWORD_FILE`: o `deploy.sh` recusa o `.env` que ainda os traz e explica a migração.

## [0.2.0] - 2026-10-04

Documentação e plano refeitos. O código da stack é o mesmo da `0.1.0`.

### Adicionado

- Aviso de uso **só em rede privada, atrás de firewall**, no README e em `doc/seguranca.md`, com exemplo de regra na cadeia `DOCKER-USER`.
- Plano refeito com as fases 04 a 09: pastas fixas, segredos e rede privada; painel web seguro; instalação em um comando; testes automatizados; backup e restauração; documentação final. Um fluxograma por fase.
- Diagramas direto do fonte `.mmd` em todos os guias, com fundo escuro e controles de aproximar e mover no próprio diagrama. O SVG escuro, o de fundo branco e o `visualizador.html` ficam só na pasta `diagramas/`.
- Sequência de versões até a `1.0.0`, registrada no plano mestre.
- `*.pdf` e todo o conteúdo de `.secrets/` no `.gitignore`.
- Plano mestre em `doc/planos/`, com as fases entregues e as fases a fazer, `PROGRESSO.md` e as pastas de teste por tipo (`testes/`, `seguranca/`, `rede/`).
- Diagramas sem cor própria, com fonte `.mmd`: 11 em `doc/diagramas/` e 11 em `doc/planos/diagramas/`.
- Guia `doc/segredos.md` ampliado, com a troca da senha do usuário inicial.
- Resultado datado da validação estática.
- `VERSION` e este `CHANGELOG.md`.

### Alterado

- README da raiz e todos os guias de `doc/` reescritos em dois níveis: explicação para leigo e detalhe técnico recolhido.
- Créditos revistos, com os projetos oficiais citados com licença, origem e fonte.

### Corrigido

- Tabela dos modos de TLS: o modo `2` exige TLS no login e aceita dados sem criptografia se o cliente pedir; só o modo `3` recusa.
- Documentação do processo 1 do container: é o `tini`, não o entrypoint.
- Lista do `.dockerignore`, padrão de `FTP_PASSWORD_FILE` e recriação do container sem o perfil.
- Referências a arquivos inexistentes (`dev/README.md`, `dev/install.sh`) retiradas.

## [0.1.0] - 2026-10-04

Estado da stack na adoção do versionamento: servidor FTP, perfis e operação pelo terminal.

### Adicionado

- Imagem do Pure-FTPd sobre Debian 12, fixada por digest.
- `compose.yaml` endurecido: raiz somente leitura, `cap_drop: ALL`, `no-new-privileges`, limites de memória, CPU e processos, healthcheck.
- Usuários virtuais em PureDB, com `chroot` e senha mínima de 12 caracteres.
- FTPS explícito obrigatório, com certificado autoassinado gerado na primeira subida.
- Senha do usuário inicial em `.secrets/`, fora do Git e da imagem.
- Perfis `small`, `medium` e `large`.
- Scripts `deploy.sh`, `manage-user.sh` e `scripts/validate.sh`.
- Sub-rede Docker fixa e configurável (`FTP_SUBNET`).

<a name="renumeracao"></a>

## 🔢 Renumerações

As versões mudaram de número duas vezes. O conteúdo de cada uma é o mesmo: mudaram o número, a tag e a Release, e os números de antes deixaram de existir.

| Quando | O que mudou |
|---|---|
| 2026-10-10 | Algumas versões tinham mais de duas correções seguidas (a `0.18.x` da época chegou a nove). Cada versão passou a levar no máximo duas correções, e a terceira abriu a versão seguinte: das 51 publicadas até então, 42 mudaram de número |
| 2026-10-11 | A numeração passou a subir sempre no número do meio, sem número de correção: as 53 versões publicadas viraram `0.1.0`, `0.2.0` e assim por diante, na ordem em que saíram, e a última delas virou a `1.0.0`, que abre a linha de longo prazo `1.x` |

A tabela liga o número de agora de cada versão aos dois anteriores. O traço marca a versão que saiu depois de 2026-10-10.

<details>
<summary>Tabela de correspondência: os números de antes e o de agora</summary>

| Até 2026-10-10 | De 2026-10-10 a 2026-10-11 | Agora |
|---|---|---|
| 0.1.0 | 0.1.0 | 0.1.0 |
| 0.1.1 | 0.1.1 | 0.2.0 |
| 0.2.0 | 0.2.0 | 0.3.0 |
| 0.2.1 | 0.2.1 | 0.4.0 |
| 0.3.0 | 0.3.0 | 0.5.0 |
| 0.4.0 | 0.4.0 | 0.6.0 |
| 0.5.0 | 0.5.0 | 0.7.0 |
| 0.5.1 | 0.5.1 | 0.8.0 |
| 0.5.2 | 0.5.2 | 0.9.0 |
| 0.5.3 | 0.6.0 | 0.10.0 |
| 0.5.4 | 0.6.1 | 0.11.0 |
| 0.6.0 | 0.7.0 | 0.12.0 |
| 0.7.0 | 0.8.0 | 0.13.0 |
| 0.8.0 | 0.9.0 | 0.14.0 |
| 0.8.1 | 0.9.1 | 0.15.0 |
| 0.8.2 | 0.9.2 | 0.16.0 |
| 0.9.0 | 0.10.0 | 0.17.0 |
| 0.10.0 | 0.11.0 | 0.18.0 |
| 0.10.1 | 0.11.1 | 0.19.0 |
| 0.11.0 | 0.12.0 | 0.20.0 |
| 0.11.1 | 0.12.1 | 0.21.0 |
| 0.12.0 | 0.13.0 | 0.22.0 |
| 0.13.0 | 0.14.0 | 0.23.0 |
| 0.14.0 | 0.15.0 | 0.24.0 |
| 0.15.0 | 0.16.0 | 0.25.0 |
| 0.16.0 | 0.17.0 | 0.26.0 |
| 0.17.0 | 0.18.0 | 0.27.0 |
| 0.18.0 | 0.19.0 | 0.28.0 |
| 0.18.1 | 0.19.1 | 0.29.0 |
| 0.18.2 | 0.19.2 | 0.30.0 |
| 0.18.3 | 0.20.0 | 0.31.0 |
| 0.18.4 | 0.20.1 | 0.32.0 |
| 0.18.5 | 0.20.2 | 0.33.0 |
| 0.18.6 | 0.21.0 | 0.34.0 |
| 0.18.7 | 0.21.1 | 0.35.0 |
| 0.18.8 | 0.21.2 | 0.36.0 |
| 0.18.9 | 0.22.0 | 0.37.0 |
| 0.19.0 | 0.23.0 | 0.38.0 |
| 0.20.0 | 0.24.0 | 0.39.0 |
| 0.21.0 | 0.25.0 | 0.40.0 |
| 0.22.0 | 0.26.0 | 0.41.0 |
| 0.22.1 | 0.26.1 | 0.42.0 |
| 0.22.2 | 0.26.2 | 0.43.0 |
| 0.23.0 | 0.27.0 | 0.44.0 |
| 0.24.0 | 0.28.0 | 0.45.0 |
| 0.24.1 | 0.28.1 | 0.46.0 |
| 0.24.2 | 0.28.2 | 0.47.0 |
| 0.25.0 | 0.29.0 | 0.48.0 |
| 0.25.1 | 0.29.1 | 0.49.0 |
| 0.25.2 | 0.29.2 | 0.50.0 |
| 0.26.0 | 0.30.0 | 0.51.0 |
| — | 0.31.0 | 0.52.0 |
| — | 0.31.1 | 1.0.0 |

</details>
