# 🖥️ Web panel — allsafe-ftp-stack

[![English](https://img.shields.io/badge/English-0969da?style=for-the-badge)](panel.md)
[![Português (Brasil)](https://img.shields.io/badge/Portugu%C3%AAs_(Brasil)-6e7781?style=for-the-badge)](../pt-BR/painel.md)
[![Español](https://img.shields.io/badge/Espa%C3%B1ol-6e7781?style=for-the-badge)](../es/panel.md)

↩ [Project README](../../README.md) · [Documentation index](README.md)

## 💡 In a few words

The panel is a page, opened in the browser **from inside the internal network**, to create users, change their passwords and remove them from the FTP, choose the folder of each one, create folders and download the backups received, without using the command line. Each administrator signs in with their own user name and password, over HTTPS only. The owner of the files signs in too: each FTP user uses the FTP name and password and reaches only their own folder, where they do what their [profile](#perfis) allows. The browser is served by nginx, the front door: it stops whoever is outside the internal network and only then passes the request on to the panel. What is done in the panel takes effect on the FTP right away, without restarting anything.

<!-- diagrama: diagrams/panel-diagram.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    usuario@{ shape: person, label: "User<br>browser on the<br>internal network" }
    nginx@{ shape: rect, label: "nginx<br>allsafe-ftp-nginx, HTTPS" }
    painel@{ shape: rect, label: "Web panel<br>allsafe-ftp-painel" }
    cmd@{ shape: rect, label: "allsafe-ftp-user<br>creates, changes the password, removes" }
    puredb@{ shape: cyl, label: "PureDB<br>virtual users" }
    fim@{ shape: stadium, label: "user ready on the FTP" }

    usuario --> nginx --> painel --> cmd --> puredb --> fim
```

<sub>Level 1 · Diagram · [source](diagrams/)</sub>

**Sequence:** User (browser on the internal network) ➜ nginx (`allsafe-ftp-nginx`, HTTPS) ➜ Web panel (`allsafe-ftp-painel`) ➜ `allsafe-ftp-user` ➜ PureDB ➜ user ready on the FTP

> 🧱 **For use on a private network only, behind a firewall.** The panel manages the accounts that hold the configuration of your network. By default, it listens **only on a private IP**, refuses clients from outside the internal networks and must not be published on the internet nor receive a port forward from the edge. Whoever needs to reach it from outside comes in by VPN to the internal network. See [private network and firewall](security.md#rede-privada); a public address only with the option described in [public IP](security.md#ip-publico).

---

<details>
<summary>Contents — click to expand</summary>

[Open the panel](#abrir) · [What is in each tab](#abas) · [Top bar and theme](#barra-de-cima) · [Language of the screens](#idioma) · [Users through the panel](#usuarios) · [Profiles](#perfis) · [Files and download](#arquivos) · [FTP user in the panel](#usuario-ftp) · [Destinations: S3, rclone and Telegram bot](#destinos) · [Server: containers and resources](#servidor) · [Service: what it holds and what it sends](#servico) · [Panel administrators](#administradores) · [Second factor at sign-in](#segundo-fator) · [Recover access](#senha) · [Panel certificate](#certificado) · [Open to the internal network](#rede-interna) · [Panel brand](#marca) · [How the panel decides](#como-decide) · [Audit log](#auditoria) · [What protects the panel](#protecoes)

</details>

---

<a name="abrir"></a>

## 🚪 Open the panel

`./deploy.sh` starts the panel together with the FTP and shows the address at the end:

```text
Painel: https://127.0.0.1:8443  (pelo nginx; certificado autoassinado; rede privada, atrás de firewall)
```

1. Open the address in the browser. In the default installation, only the server itself reaches it (`127.0.0.1`).
2. The browser warns that the certificate is self-signed: check the fingerprint (command below) before accepting.
3. Type the administrator user name and password. In the first installation, the user is the one in `PAINEL_ADMIN_USER` (`admin`, if you did not change it in the `.env`) and the password is in `.secrets/painel-admin-inicial-senha.txt`:

```bash
cat .secrets/painel-admin-inicial-senha.txt
```

**Expected result:** the **Overview** screen, with the FTP `Up` and, in the menu, the name of the administrator who signed in. The [second factor](#segundo-fator) comes before it: at the first sign-in, the screen that sets up the authenticator app; at the following ones, the one that asks for its code.

Fingerprint of the panel certificate, to compare with the one the browser shows:

```bash
docker compose exec painel openssl x509 -in /painel/tls/painel-cert.pem -noout -fingerprint -sha256
```

> ⚠️ Change the initial password after the first access: [Panel administrators](#administradores). Never paste the password into a document, screenshot or message.

---

<a name="abas"></a>

## 🗂️ What is in each tab

| Tab | What it shows | What can be done |
|---|---|---|
| Overview | The TLS notice, when there is one; the **What needs action** strip (FTP down, disk from 85%, user with no upload for more than 7 days and the certificate); the **map of the server and the devices**, with the shield in the center (FTP state, TLS mode and certificate validity) and each FTP user as a device, linked by a line that says how long ago the last file arrived; the files received per day in the last 14 days; **Server and containers** (processor, memory and disk of the server and processor and memory of the containers); the **Sending to destinations** strip (destinations on, sent, queued and not sent, when a destination is saved); the data to set up the device (server, control port, passive ports, protocol) and the latest records of the activity | Read only; each device on the map opens the Users tab already searching for its name, and **View the server** leads to the Server tab |
| Users | All the accounts in one list, each with the **profile** under the name. First the panel administrators, with the **you** mark on the account of whoever is using the panel and how many sessions each one has open; then the FTP users, one per row: folder, with the **shared** mark when another user also reaches it, and the name, with the **blocked** mark when the FTP is refusing it because of too many wrong passwords, space used, number of files and last upload; the **TLS** column says whether the user is required to use TLS | Create, choosing the profile (Administrator, Full, Upload, Upload only or Read only), the folder and, for a device without TLS support, already exempt from TLS; edit, to change the profile, the folder and the limits and to lift a block; change the password; remove, with their folder or without it; open the user's folder in the Files tab; exempt a user from TLS and require it again; change the password and the name of an administrator and remove them. In each row one action is in plain sight (**Edit**, on the FTP user; **Change password**, on the administrator) and the others are in the **⋯** (More actions) menu of the row |
| Files | The folders of the FTP users and what is in each one: name, size and date of each file | Enter the folders, by the name or by the **Open** button, download a file through the browser, upload a file to the open folder, create a folder, change the name of and delete files and folders, send a file right away to a saved [destination](#destinos), and open the user form already with the open folder. In each row, **Open** or **Download** is in plain sight and the other actions are in the **⋯** (More actions) menu of the row |
| Server | The three containers of the stack (FTP server, panel and web front end), each with what it uses of processor, memory and processes against what was allocated to it, and, separately, the resources of the server the stack runs on: processor, memory, disk and FTP network, with the state, the current measurement and the history of the last minutes | View only; **Auto-refresh** redoes the reading every 10 s, without counting as use of the session: see [Server](#servidor) |
| Destinations | The outside places to which the panel sends by itself the files of the folders, S3 storages, rclone remotes and Telegram bots: whether each one is on, the folder, the interval, the last run and the total sent, without showing the secrets | **Configure**, **Test**, **Send now**, **Change** and **Remove** each destination; with the destination saved, the Files tab gets the button to send a file right away: see [Destinations](#destinos) |
| Service | What the service holds (users per profile, files, space used and the size of each folder) and the sending to the destinations: for each saved destination, what has already been sent, what was not, with the reason, and what is in the queue, with the names of the files | View only; nothing is sent, repeated or deleted by it: see [Service](#servico) |
| Security | Check of the installation, with the summary of how many items are in order, need attention or are checked on the server: whether a public address is accepted, whether the panel is published through a proxy or tunnel, addresses of the FTP and of the panel, TLS mode, with the per-user exception and who is exempt, the sign-in of the FTP users, the web front end (nginx), validity and fingerprint of the two certificates, networks that can open the panel, session rules, the cost of the FTP passwords, with the users that still have the previous cost, the security contact published at `/.well-known/security.txt`, container isolation and the firewall reminder | View only |
| Blocks | The addresses and the prefixes, IPv4 and IPv6, with [blocking by address](security.md#bloqueio-por-endereco): the rule in force, the total and, per block, who blocked it (the FTP, the panel or the administrator), with how many errors, since when and until when. Below, when there are any, the users with blocking by attempts on the FTP | **Block address**, to block an address or a prefix by hand, search for an address, **Change period**, to block for longer or shorten it, and **Unblock**; open the user that has blocking by attempts |
| Log | The last 300 records of the panel: sign-ins, refusals, downloads, uploads, folders created, blocks and changes to users and administrators, with date, source address and who did it, administrator or FTP user | View only |

The menu is a glass bar that floats on the left, on a screen 721 px wide or more: the **ALL SAFE FTP** brand, the tabs in two groups (**Operation**, with Overview, Users and Files, and **System**, with Server, Destinations, Service, Security, Blocks and Log) and the tab in use marked. The button at the foot of the bar collapses it to icons only; with `vidro.js`, the browser remembers the choice. On a screen 721 to 1023 px wide the bar is already icons only, and the name of the tab appears when you point at it. Up to 720 px, the bar becomes a floating tab bar at the bottom, with Overview, Users, Files, Server and **More**, which opens the other tabs. With the installation published (public address accepted or panel through a proxy or tunnel), the administrator sees a warning sign next to **Security**, in whatever tab they are. The charts are drawn by the panel itself, on the server, and every number in the drawing is also written next to it. In the footer of every screen are the version and the authorship: see [Panel brand](#marca).

Each tab opens with the title and a line that says what the screen shows; on the right is the main action. The background is a silk paper, one for the light theme and one for the dark, and the content panels are transparent. The profile, the language, the theme and the sign-out are in the [top bar](#barra-de-cima).

The lists adjust to the width of the screen, without sideways scrolling of the page:

| List | Up to 640 px wide | Medium screen | Wide screen |
|---|---|---|---|
| Users | One block per account, with the label of each piece of data and the actions below | From 641 to 1095 px, one block per account: name and profile at the top, the data side by side and the actions below | From 1096 px, a table, with the actions two per row; from 1600 px, in one row |
| Files and My files | One block per item, with the size, the date and the actions under the name | From 641 to 899 px, the name, the size and the date in one row and the actions in the row below | From 900 px, a table |
| Log | One block per record | From 641 to 959 px, the date, the address and the fact in one row and the detail below | From 960 px, a table |
| Blocks | One block per address, with the label of each piece of data and the actions below | From 641 to 1095 px, one block per address, with the data side by side and the actions below | From 1096 px, a table |
| Check in the Security tab | The mark and the item at the top and the situation below, in the full width | Table | Table |

A list with nothing to show (empty folder, Log without records) says what is missing and when it starts to appear. The long text of each screen, such as the explanation of the profiles and of the labels in the Users tab, stays collapsed in one line under the list and opens with a click.

The form screens follow the same rule. On the user's **Edit** screen, on the Destinations tab and on the Service tab, the cards spread across columns of at least 440 px, from one to five, according to the window width and the browser zoom; the lists inside those cards, the one of the other folders and the one of the user's blocks, always appear as blocks. On the file screens, the **Upload file** and **New folder** forms sit side by side from 748 px of width up and one below the other on a narrower screen.

Whoever signs in with the FTP account sees none of these tabs: they see a single screen, **My files**, described in [FTP user in the panel](#usuario-ftp).

The picture of each screen, with the explanation item by item, is in [Application screenshots](application/README.md).

> ⚠️ With `FTP_TLS_MODE` at `0` or `1`, the Overview and Security tabs open with an alert at the top of the screen: the FTP is accepting passwords and files in plain text. The alert only goes away when the variable goes back to `2` or `3`. See [Security](security.md#ftp-sem-tls).

> ⚠️ With at least one user exempt from TLS, the same tabs open with the alert of how many and which users sign in to the FTP without TLS. It goes away when the last one is required to use TLS again. See [Security](security.md#tls-por-usuario).

---

<a name="barra-de-cima"></a>

## 🔝 Top bar and theme

After sign-in, every screen has a glass bar at the top:

| Item | What it does |
|---|---|
| **Search this screen** | Filters the list of the screen: Users, Files (in the open folder), My files and the released folders, and Log. Without script, it is a `GET` with `q` and the server returns the filtered list; with `vidro.js`, the list filters as you type. A screen that lists nothing has no search |
| **FTP up** · **FTP down** | Administrator only. Says the state of the FTP and leads to the Server tab |
| **Bell** | Administrator only. The alerts the panel read just now: users without TLS, disk from 85% (attention) and from 95%, users with no upload for more than 7 days and the FTP certificate (expired, less than 30 days from expiring or in order). The number on the bell counts those that need attention, and each alert leads to the tab that solves it |
| **Theme** | Light, dark or system |
| **Language** | **PT**, **EN** and **ES**: see [Language of the screens](#idioma) |
| **Profile** | The name, the role, **Administrators** (administrator only) and **Sign out** |

The theme has three choices: **light**, **dark** and **system**, which is the default and follows what the browser reports. The switch is a `POST /tema`, with the `csrf` token of the session; on the sign-in screen, with the token of the sign-in form, where the theme button is also found. The panel writes the cookie `__Host-tema` (`Secure`, `HttpOnly`, `SameSite=Lax`, one year) and goes back to the screen it came from. The choice stays only in the browser and holds for any account opened in it; the server keeps nothing. A value outside the three choices gets `400`. With `vidro.js`, the theme changes at the moment of the click and the same `POST` follows. The code is in [`painel/tema.py`](../../painel/tema.py), and the alerts are in [`painel/alertas.py`](../../painel/alertas.py).

---

<a name="idioma"></a>

## 🌍 Language of the screens

The panel speaks **Portuguese**, which is the default, **English** and **Spanish**. The switch is the **PT**, **EN** and **ES** button, each part with the flag of the language (Brazil's, that of the United States and Spain's), which stays in the top bar and also on the sign-in screen. The language in use appears marked.

| Where the button is used | What changes | Where the choice is kept |
|---|---|---|
| On the sign-in screen | The sign-in screen of that browser | In the browser, for one year |
| After signing in | The screens of the account: all its open sessions and the next sign-ins, in any browser | On the server, one per account |

Each account chooses its own, administrator or FTP user: the choice of one does not change the screen of any other. The account that has never chosen signs in with the language the browser kept on the sign-in screen and, without that, in Portuguese. After the switch, the panel goes back to the screen where the button was used.

In English and in Spanish, all the screens, the notices, the form errors and the description of each record in the Log tab change. In English, the date becomes `year-month-day` and the numbers use a decimal point and a thousands comma; in Spanish, the date and the numbers stay as in Portuguese. The names of users, folders and files, the audit file, the FTP messages and those of the terminal scripts do not change.

<details>
<summary>Technical detail — how the language is kept and switched</summary>

- **Per account:** `DATA_DIR/painel/idiomas` (`/painel/idiomas` in the container), `0600`, owned by `root`, one line `admin:<nome>:<pt|en|es>` or `usuario:<nome>:<pt|en|es>` per account that has chosen. The file is written alongside and swapped at once. The line follows the administrator who changes name and goes away when the account is removed through the panel. That of a user removed through the terminal goes away at the next language switch, of any account; until then, a user created with the same name signs in with the language of the previous one.
- **In the browser:** `__Host-idioma` cookie, with `Secure`, `HttpOnly`, `SameSite=Lax` and a validity of one year, written at the switch and at every sign-in. Only `pt`, `en` and `es` are read: any other value is ignored. It is not a session and does not open any screen.
- **Switch:** `POST /idioma`, with the token of the other forms of the session; before signing in, with the token of the sign-in form. There is no switch by `GET`, and a language outside the list gets `400`. The return comes from the path of the source screen and only when it is a screen of the session's role: otherwise, the start of the panel.
- **Texts:** the Portuguese text is the one in the code, and each other language has its catalogue: [`painel/idioma_en.py`](../../painel/idioma_en.py), for English, and [`painel/idioma_es.py`](../../painel/idioma_es.py), for Spanish. A text without translation would come out in Portuguese; `./scripts/validate.sh` refuses code in which a translation is missing or left over in either of them.
- **Flags:** they are drawn inside the page itself, by [`painel/icones.py`](../../painel/icones.py), like the other icons: they are neither emoji nor image files, and nothing is fetched from outside the panel.
- **Audit log:** the language switch does not generate a record. Its refusals are those of any form: `recusa_csrf` and `recusa_origem`.

</details>

---

<a name="usuarios"></a>

## 👥 Users through the panel

| I want to | Where | What happens |
|---|---|---|
| Create a user | Users ➜ **New user** | Creates the account, with the profile selected, and its folder: `DATA_DIR/dados/<usuario>` with the **Folder** field blank, or the folder chosen. With the password blank, the panel generates a strong password and shows it **only once** |
| Choose what the user can do | Users ➜ **New user**, **Profile** field; afterwards, **Edit**, **Profile** card | The user gets the chosen profile at their next sign-in to the FTP: see [Profiles](#perfis) |
| Create a user for a device without TLS support | Users ➜ **New user**, with the **Device without TLS support** box | The user is created already exempt from TLS and the device signs in right after. Without ticking the box, the user only signs in with TLS |
| Change the password | Users ➜ **Change password**, in the **⋯** (More actions) menu of the row | The old password stops working at the next login |
| Change the folder | Users ➜ **Edit** | The user starts entering the new folder at the next sign-in. **The files of the previous folder stay in it**, without being moved or deleted |
| Limit a user | Users ➜ **Edit**, **Limits** card | Simultaneous sessions, download and upload rate, sign-in hours and simultaneous downloads through the panel, for that user only. Blank field: the stack limit applies. It takes effect at their next sign-in to the FTP |
| Grant another folder to a user | Users ➜ **Edit**, **Other folders** card | The user starts opening that folder in the panel, with the permission chosen for it alone: Read only, Upload or Full. The folder of the record stays theirs alone, and by FTP nothing changes: see [Other folders](#outras-pastas) |
| Remove a user | Users ➜ **Remove**, in the **⋯** (More actions) menu of the row | Asks for confirmation. The account goes away; **the files of the folder are preserved** |
| Remove a user and their folder | Users ➜ **Remove**, in the **⋯** (More actions) menu of the row, with the **Also delete the folder and everything in it** box | Also asks for your current password. The account goes away and the folder is deleted with everything inside it, **with no recycle bin**. The box only appears when the folder is theirs alone |
| Let a user sign in without TLS | Users ➜ **Exempt from TLS**, in the **⋯** (More actions) menu of the row, or the **Device without TLS support** box in **New user** | Asks for confirmation and takes effect in moments, without dropping whoever is connected; the others are still required to use TLS |
| Require TLS from a user again | Users ➜ **Require TLS**, in the **⋯** (More actions) menu of the row, or **Edit**, **TLS** card | Asks for confirmation and takes effect in moments, for their next sign-ins. Change their password, which travelled in plain text |

**Expected result:** the user created signs in by FTPS right after, without restarting the FTP.

The forms, the refusal messages and the screen of the generated password are in [Application screenshots](application/README.md#usuarios).

Rules, the same as those of [`manage-user.sh`](../../manage-user.sh):

- Name with lowercase letters, numbers, `_` and `-`, starting with a letter or `_`, up to 32 characters.
- Password with at least 12 characters.
- Folder: blank, it is the name of the user. Chosen, it always stays inside `DATA_DIR/dados`, with up to 4 levels separated by `/` (`clientes/olt-01`); each level has letters, numbers, `_`, `-` and dot, does not start with a dot and goes up to 64 characters. The folder is created if it does not exist, and the field suggests those that already exist at the first level.
- A folder that goes through a symbolic link, or through a name that already belongs to a file, is refused.
- The folder is chosen at creation and changed later in **Edit**, with the same rules. The change does not touch the password or the files: what was in the previous folder stays there, and the new folder is created if it does not exist.
- The **initial user** (`FTP_USER`) has the password and the folder changed and is removed like the others. It is created once, by the installation: once removed, it does not come back on the next startups of the FTP, and to have it again just create a user with the same name, which gets the password given. The password changed through the panel is valid until the file `.secrets/ftp-usuario-inicial-senha.txt` is changed: at the next startup of the FTP, the one in the file takes over. See [Secrets](secrets.md#trocar-a-senha).

<a name="perfis"></a>

Profile of each account, chosen in **New user** and changed in **Edit**, **Profile** card. The profile applies on the FTP and when the user signs in to the panel:

| Profile | On the FTP | In the panel |
|---|---|---|
| Administrator | Not an FTP account | All the tabs: see [Panel administrators](#administradores) |
| Full | Lists, downloads, uploads, creates folders, renames, deletes and overwrites | My files screen: browses, downloads, creates folders, changes names and deletes |
| Upload | Lists, downloads, uploads and creates folders. Does not delete, does not rename and does not overwrite what has already arrived | My files screen: browses, downloads and creates folders |
| Upload only | Uploads and creates folders. Does not list and does not download anything, not even what it uploaded itself | File upload screen: the data to upload by FTP and, with the administrator's permission, the upload through the panel |
| Read only | Only lists and downloads | My files screen: browses and downloads |

- A user created before `0.51.0`, or with no profile given, is **Full**: nothing changes for whoever already uses the stack.
- **Upload keeps what it received.** The file becomes the server's as soon as it finishes arriving: from then on the user does not delete it, does not rename it and does not overwrite it. A device that always uploads with the same file name needs the Full profile, or a name with the date.
- **Upload only does not see the backups.** The account signs in to an entry area of its own, outside the backup folder, and the server takes each file to the user's folder as soon as it finishes arriving. Whoever has the password of that device uploads, and nothing else: they do not list, download, delete or rename any file already received.
- **Read only writes nothing:** neither file nor folder, at any level of its folder.
- **Shared folder:** whoever has the same folder, or one inside the other, reaches the files of the other as far as their own profile allows. A Read only downloads what the Upload sent; an Upload does not delete what the Full wrote.
- **In the panel, the profile decides what exists:** the screen shows only the buttons of the profile, and the action it does not have answers `404` even when requested directly by the address. Uploading a file through the panel depends on a permission of its own, given by the administrator: see [Upload a file through the panel](#enviar-arquivo).
- **Profile change:** it takes effect at the user's next sign-in to the FTP and ends their session in the panel. The FTP session already open goes on with the previous profile until it leaves.
- **Administrator and FTP user are separate records**, with the password kept in different places: there is no switching from one to the other. Remove the account and create the other.

Three limits of the Upload profile, so as not to count on what it does not do:

- Between the end of the upload and the handover to the server there is an instant, of milliseconds, in which the file still belongs to the user.
- A folder created by the Upload itself stays theirs while it is empty: they remove or rename it until they write the first file in it.
- A folder created **by FTP** by a Full user only receives files from the Upload after the Full writes the first file in it. A folder created through the Files tab receives right away.

Five behaviours of the Upload only profile, to choose knowingly:

- **A repeated name does not replace:** the file that arrives with the name of one already in the folder gets the date and the time before the extension (`backup.rsc` becomes `backup-20261009-153000.rsc`), and the previous one stays as it was.
- **The client does not check the upload by the list:** the list of the account comes empty, and the size of the uploaded file is not given. A program that uploads with a temporary name and renames at the end, or that lists the folder to confirm, needs the Upload profile.
- **An interrupted upload is delivered as it arrived:** the piece received goes to the folder with the name of the file, and the new attempt gets the date and the time. Resuming the upload from where it stopped does not work in this profile.
- **Folders in the path:** the folder the client creates before uploading is born in the user's folder together with its first file. A folder created and left empty does not reach the user's folder.
- **Same folder for several:** an Upload only can share the folder with a Full, an Upload or a Read only. They see and download what the Upload only sent; it does not see what the others wrote.

<details>
<summary>Technical detail — how the profile is applied</summary>

- **User database:** the profile is the system identity of the account in the PureDB, and not a separate list: Full is `ftpdata:ftpdata` (`10000:10000`), Upload is `ftpenvio:ftpdata` (`10002:10000`), Read only is `ftpleitura:ftpleitura` (`10003:10003`) and Upload only is `ftpsoenvio:ftpsoenvio` (`10004:10004`). What refuses the deletion or the writing is the file system, for any FTP command.
- **Entry area of Upload only:** the folder of its session in the user database is `/data/.entrada/<usuário>`, `0700` owned by `ftpsoenvio`, inside `/data/.entrada`, `0700` owned by `root`. The destination folder is kept in the description field of the record. At each upload, the FTP watcher links the file into the destination folder without replacing what exists, checks that it is the same file, hands it to `ftpdata` and takes it out of the area. Both ends are opened level by level from `/data`, without following symbolic links; only a regular file goes in, with a single name and still owned by `ftpsoenvio`. The Files tab does not show the area nor open it by the address.
- **Folder mode:** calculated by who reaches it. Only Full: `0750`. With an Upload: `1770`, in which the group writes and each one only deletes what is theirs. With a Read only: plus reading for the others (`0755` or `1775`). The folders inside follow when the mode changes. `DATA_DIR/dados` stays `0700`, owned by `root`: no FTP account leaves its own folder.
- **Handover:** at each upload into a folder with Upload or Read only, the FTP watcher hands the file to `ftpdata`, and the folders in the path, to `ftpdata` with the mode of the user's folder. It only touches a regular file, with a single name and still owned by `ftpenvio`. What could not be handed over stays in the `ftp` log as `entrega nao feita`.
- **Start of `ftp`:** with Upload, Upload only or Read only in the user database, the startup redoes the mode of the folders and hands over what was left without handover, before accepting the first session. In the entry area, it deletes the folders left empty; what is not a regular file owned by `ftpsoenvio` stays where it is, with `AVISO: ficou arquivo sem entrega` in the `ftp` log.
- **Change and removal of Upload only:** when leaving the profile and when removing the user, what is still in the area is handed over and the area is deleted. The files of the destination folder stay.
- **Panel session:** the mark of the FTP user's session is the digest of their line in the user database; the profile change alters the line, and the session ends by itself, with `sessao_encerrada` and the reason `cadastro_alterado`.

</details>

<a name="outras-pastas"></a>

**Other folders.** In the **Other folders** card of the **Edit** screen, the administrator grants a user folders beyond the one of the record, each with its own permission. It serves the folder common to several users and the account that consults the folder of another without being able to change it. The folder of the record stays private: only its owner and the administrator see it.

| Permission on the folder | What the user does in it, through the panel |
|---|---|
| Read only | Browses and downloads |
| Upload | Browses, downloads and creates folders; uploads files if the account has the [permission to upload through the panel](#enviar-arquivo) |
| Full | The same as Upload, plus renaming and deleting, with the FTP password of the account |

1. In the Users tab, click **Edit** on the user's row.
2. In the **Other folders** card, type the folder in **Folder to grant**, with the same rule as the user's folder. The field suggests the ones that already exist at the first level.
3. Mark the permission and click **Grant folder**.
4. To change the permission, grant the same folder again, with the other permission marked. To take it away, click **Take away** on the folder's row.

**Expected result:** the card comes back with the notice `Folder granted. It applies on the user's next request in the panel.` and the folder enters the list, with the permission and who else reaches it. In the user's panel, the menu gains the **Granted folders** group, with one entry per folder; each opens the **Granted folder** screen, which works like My files.

- **Only the administrator** grants, changes and takes away; for the FTP user, the request answers `404`.
- **It applies only in the panel.** By FTP, the account keeps signing in only to the folder of the record.
- **The permission belongs to the folder, not to the profile:** an account with the Read only profile can be Full in a granted folder, and a Full one, only Read only in another. The profile keeps applying in the folder of the record and on the FTP.
- **It applies on the next request**, with the session open: granting, changing and taking away do not end the user's session.
- **The same folder for several users**, each with their own permission. The user's screen says that other accounts may have access to it, without saying which; the names appear only to the administrator.
- Up to **20** other folders per user. The folder of the record itself does not count: they already reach it.
- **The Upload only profile does not receive** other folders, and changing a user to that profile takes away all the ones they had.
- A folder that does not exist is created empty. Taking away deletes nothing: the files stay in the folder.
- Removing the user takes away their folders. Changing the folder of the record to one that was granted to them takes away that grant.
- A folder granted to someone **is not renamed nor deleted** through the panel, nor is one that has a granted folder inside: take away the grant first. What is inside it is changed item by item.

> ⚠️ **Folder of another user:** granting the folder of a user, one that contains it or one inside it gives whoever receives it access to that user's files. The panel accepts it, because it serves the consulting account, and warns: the card says whose the folder is, and the **Who else reaches it** column lists the accounts of each row.

<details>
<summary>Technical detail — the other folders</summary>

- `POST /usuarios/outras` grants, changes and takes away, with the CSRF token of the session and the fields `usuario`, `pasta` and `permissao`: `leitura`, `envio`, `completo` or `nenhuma`, which takes away. Once done, it goes back to **Edit** (`303`). A folder outside the rule or through a symbolic link and an unknown permission answer `400`; the folder of the record itself, the same permission again, the 21st folder, the Upload only profile and taking away what they do not have, `409`; a user that does not exist, `404`. On refusal, nothing is written.
- **Who keeps it:** `/auth/pastas.lista` (`0600`, owned by `root`), with one line per user and the `pasta=permissao` pairs, written by `allsafe-ftp-user` (action `outras`), the same command as `manage-user.sh`, which repeats the checks. The panel only reads.
- **Who enforces it:** the panel, at each request. The screen of each folder is at `/pastas/<identificador>`, and the identifier is the first 16 digits of the SHA-256 of the folder's path. It is neither a secret nor an authorization: at each request the panel rereads the list and looks, only among the folders of the session's user, for the one with that identifier. Without a grant, the answer is `404`, with the event `recusa_pasta`; an action the permission does not have, `404`, with `recusa_papel`.
- **Routes:** those of `/meus-arquivos`, under `/pastas/<identificador>`: the list, `/baixar`, `/pasta`, `/enviar`, `/renomear` and `/apagar`, by the table of the permission given on that folder. The actions are the same functions, with the granted folder as the root and the same path checks: part by part, without `..` and without following symbolic links.
- **Reading the list:** the panel ignores the line of a user that does not exist or has the Upload only profile, the folder outside the format, the one equal to the folder of the record and whatever goes beyond 20 per user.
- **Upload in nginx:** `/pastas/<identificador>/enviar` accepts a large body, like the other upload routes; the rest of `/pastas/` stays at the limit of the forms.
- **Audit:** `pasta_liberada`, with the administrator, the user, the folder, the permission and the previous one; `pasta_retirada`, with the permission they had; `recusa_pasta`, with the user and the path requested.

</details>

<a name="limites"></a>

Per-user limits, in the **Limits** card of the **Edit** screen. They serve both the account of a device, which only uploads, and that of a person, who signs in, uploads and downloads:

| Limit | Where it applies | Value | Blank |
|---|---|---|---|
| Simultaneous sessions | FTP | From 1 to the stack's `FTP_MAX_CLIENTS` | Only the stack limits: `FTP_MAX_CLIENTS` in total and `FTP_MAX_CLIENTS_PER_IP` per address |
| Download rate | FTP and their downloads through the panel | From 1 to 10,000,000 KB per second | No ceiling |
| Upload rate | FTP and their uploads through the panel | From 1 to 10,000,000 KB per second | No ceiling |
| Sign-in hours | FTP and their sign-in to the panel | Start and end, in hours and minutes; it can go past midnight (`22:00` to `06:00`) | Signs in at any time |
| Simultaneous downloads | Panel | From 1 to 8 | 2 |
| Wrong FTP passwords before the block | FTP | From 1 to 100; `0`: this user is never blocked | The stack default, `FTP_BLOQUEIO_TENTATIVAS` (5) |
| Minutes of block | FTP | From 1 to 1440 | The stack default, `FTP_BLOQUEIO_MINUTOS` (15) |
| Upload through the panel | Panel | **Allow this user to upload files through the panel, to their folder** box, ticked or not; it applies to the Upload only, Upload and Full profiles | Unticked: the user only uploads by FTP |

**Expected result:** the list of users comes back with the notice `Limits saved` and the **limits** mark next to the name; hovering the mouse over it shows each limit the user has. To remove a limit, clear the field and save again. The permission to upload through the panel is given in the edit, after the user exists, and takes effect right away, without ending their session: see [Upload a file through the panel](#enviar-arquivo).

<a name="bloqueios"></a>

**Blocking by attempts.** The address that gets the password of a user wrong on the FTP too many times is blocked for that user, for the configured time: until then, not even the right password gets in from there. The other addresses, the other users and their sign-in to the panel stay as they were. To lift the block before the period ends:

1. In the Users tab, the name appears with the **blocked** mark; hovering the mouse over it shows the addresses.
2. Click **Edit**. The **Blocks** card lists each address, with the wrong passwords, the time of the block and until when it holds.
3. Fix the password on the device and click **Unblock**.

**Expected result:** the list of users comes back with the notice `Block removed. The user can sign in to FTP again.`, without the **blocked** mark, and the next sign-in of the device goes through. What counts and what does not count as a wrong password is in [Security](security.md#bloqueio-por-tentativa).

> ⚠️ **What changes for the user:** outside the hours, the FTP refuses the sign-in the way it refuses a wrong password, and with all their sessions taken, it answers that it accepts no more connections from the same user. In both cases they do not sign in to the panel either, because it is the FTP that checks the password.

> ⚠️ **Device with the wrong password stored:** it tries again by itself, reaches the limit and is blocked; if it keeps trying after the period, it is blocked again. Fix the password on the device before unblocking. Devices that reach the FTP from the same address, with the same user, are blocked together.

> ⚠️ **Upload rate and small files:** with the upload rate set, the server holds each uploaded file for about `256 ÷ rate` seconds, on top of the upload time. With 50 KB per second, a 1 KB file takes 5 seconds; with 1,000, a quarter of a second. For a device that sends many small files, use a high rate or leave it blank.

> ⚠️ **Shared folder:** two users with the same folder, or with one inside the other, read, write and delete each other's files. The panel accepts it, because it serves a query account on the folder above, and warns: the list marks the folder with **shared** and shows who else reaches it, and the removal screen repeats the warning. For a device not to reach the backup of another, give each one its own folder.

> ⚠️ **Deleting the folder along cannot be undone:** the panel has no recycle bin, and what leaves from there only comes back from the [backup](backup.md). The removal screen shows how many files the folder has before asking for confirmation. The box does not appear, and the request is refused, when another user uses the same folder, one inside it or one outside it, or reaches it through a [granted folder](#outras-pastas): first remove the others, change their folder or take away the grant, in **Edit**.

> ⚠️ **Exemption from TLS:** the exempt user sends passwords and files in plain text. Use it only for the old device that does not speak TLS, on an isolated internal network, with a user and a password of its own. The conditions and what the stack guarantees are in [Security](security.md#tls-por-usuario).

<a name="limpeza"></a>

**Automatic cleanup.** In the **Automatic cleanup** card of the **Edit** screen, the administrator chooses what the panel deletes on its own in the user's folder and in the folders inside it. It comes turned off: without a rule, nothing is deleted.

| Rule | What it does | Value | Blank |
|---|---|---|---|
| Keep only the most recent files | In **each folder**, the files with the newest modification date stay, in the chosen number; the older ones go | From 1 to 100,000 | Does not count the files |
| Delete after so many days | The file that has been on the server for more days than that goes | From 1 to 3,650 | Does not look at the age |

With both filled in, the file that exceeds either one goes. The count is per folder: with `30` in the folder of a user that keeps each device in a subfolder, the 30 most recent files of each device stay.

1. In the Users tab, click **Edit** on the user.
2. In the **Automatic cleanup** card, fill in one rule or both.
3. Type your password and click **Save cleanup**.

**Expected result:** the list of users comes back with the notice that the cleanup was saved and the **cleanup** mark next to the name; hovering the mouse over it shows the rule. The rule applies on the next run, which happens every `PAINEL_RETENCAO_MINUTOS` (60 minutes, by default). To turn it off, clear both fields and save again. The user sees the rule on the My files screen, in a notice above the list.

> ⚠️ **The cleanup cannot be undone:** the panel has no recycle bin, and what leaves from there only comes back from the [backup](backup.md). Before turning it on, see what would go with `--simular`, in the technical detail below.

> ⚠️ **Rule by days on device backups:** if the device stops uploading, the files it has already sent keep ageing and all go when the period ends. For device backups, prefer keeping the most recent ones, which always leaves the last ones in the folder.

> ⚠️ **Shared folder:** the rule reaches the user's folder and everything inside it, including the folder of another user that sits there. The card warns which users are reached, through the record or through a [granted folder](#outras-pastas).

<details>
<summary>Technical detail — the exemption from TLS in the panel</summary>

- The exemption is valid with `FTP_TLS_EXCECOES=sim`, which is the default, `FTP_TLS_MODE=2` and without `REDE_PERMITIR_IP_PUBLICO=sim`. Outside that it has no effect: the **TLS** column, the buttons and the box in **New user** disappear, the confirmation screen answers `404`, the **TLS** card in **Edit** and the Security tab state the reason, and the list of the exempt stays stored without applying.
- The box in **New user** sends `sem_tls=sim`. The user is created and then exempted: if the exemption fails, they remain required to use TLS and the notice tells you to repeat it in **Edit**. With the exemption without effect, the field is ignored.
- With nobody exempt, the FTP refuses the session without TLS before the password is sent. With the first exempt user, and again when the last one is required once more, the FTP changes the sign-in mode in about one second, without restarting the container and without dropping the sessions in progress.
- `GET /usuarios/tls?usuario=<nome>` shows the confirmation, opened from the list or from the **TLS** card in **Edit**; `POST /usuarios/tls` saves, with the session's CSRF token and the `acao` field at `dispensar` or `exigir`. A user that does not exist and a name outside the rule answer `404`; a different `acao` goes back to the confirmation without changing anything.
- The one that writes is `allsafe-ftp-user`, the same script as `manage-user.sh`, in the `sem-tls.lista` of `DATA_DIR/auth`. The panel only reads the list to build the screens.
- Removing the user takes their name off the list: a new user with the same name does not inherit the exemption.
- Each change stays in the audit log, with the administrator and the user: `tls_dispensado` and `tls_exigido`.

</details>

<details>
<summary>Technical detail — the per-user limits</summary>

- `POST /usuarios/limites` saves all of them at once, with the session's CSRF token and the fields `usuario`, `sessoes`, `download`, `envio`, `inicio`, `fim`, `baixar`, `tentativas` and `minutos`. A blank field removes the limit. A value outside the rule, a start without an end or a start equal to the end answer `400`, with the screen back and what was typed; a user that does not exist and a name outside the rule, `404`. Nothing is saved halfway.
- **Who keeps and who applies:** sessions, rates and hours stay in the user's line in `/auth/pureftpd.passwd`, written with `pure-pw usermod`, and the one that applies them is `pure-ftpd`, at each sign-in. The limit of downloads through the panel stays in `/auth/limites.lista` (`0600`), and the one that applies it is the panel. The two fields of blocking by attempts stay in the same list, and the one that applies them is the watcher of the `ftp` service: [Scripts](scripts.md#vigia). All are written by `allsafe-ftp-user limites`, the same command as [`manage-user.sh`](../../manage-user.sh).
- **Hours:** they apply in the time zone of the container, that of the `TZ` variable. `pure-pw` keeps the hours without the leading zeros (`08:00` to `18:00` becomes `800-1800`); the panel and `manage-user.sh` always show four digits.
- **Download rate in the panel:** the downloads the user makes on the My files screen go out at their rate. Those the administrator makes in the Files tab do not.
- **User session in the panel:** changing a limit that stays in the FTP user database alters their line, and their sessions in the panel are ended at the next request. Changing only the limit of downloads through the panel ends nothing and applies at the next download.
- **Sign-in refused by the limit:** outside the hours, the FTP answers `530`, and the panel, `401`, as for a wrong password: it counts as a sign-in error. With the sessions taken, the FTP answers `421` after checking the password, and the panel, `401`, with `entrada_falha conferencia=ftp_indisponivel` in the audit log.
- **Initial user:** its limits stay from one startup to the next; the `ftp` service only reapplies the password.
- **Block:** changing `tentativas` or `minutos` lifts the blocks the user has; saving the other limits does not. Changing their password and removing them also lift them. `POST /usuarios/desbloquear`, with the session's CSRF token and the `usuario` field, lifts all the blocks of the user at once and writes `bloqueio_removido` to the audit log, with the administrator, the user and the number of addresses; a user that does not exist and a name outside the rule answer `404`. The panel only reads `/auth/bloqueios` to build the screens: the one that writes the block is the watcher, and the one that lifts it is `allsafe-ftp-user desbloquear`, the same command as `manage-user.sh`. To lift the block of a single address, use the terminal: [Operation](operation.md#usuarios).
- Removing the user takes their name off `limites.lista`: a new user with the same name does not inherit the limit.
- Each save stays in the audit log as `limites_alterados`, with the administrator, the user and the value of each limit (`-` for what was left blank).

</details>

<details>
<summary>Technical detail — the automatic cleanup</summary>

- `POST /usuarios/limpeza` saves the rule, with the session's CSRF token and the fields `usuario`, `ultimos`, `dias` and `senha_atual`, the password of whoever is in the session. A wrong or blank password gets `403`, and nothing is saved; turning the rule off asks for the password in the same way. Only an administrator has this route.
- **Who keeps it:** the rule stays in the user's line in `/auth/limites.lista`, in the keys `ultimos=` and `dias=`, written by `allsafe-ftp-user` (action `retencao`), the same command as `manage-user.sh`. A user without a folder inside `DATA_DIR/dados` does not have the card.
- **Who applies it:** [`limpeza.py`](../../painel/limpeza.py), in a thread of the panel itself: the first run goes 2 minutes after the startup, and the next ones, every `PAINEL_RETENCAO_MINUTOS`. With `0`, no run happens and the screen says so.
- **What goes:** only regular files. Symbolic links, everything whose name starts with a dot (file or folder), the entry area of the Upload only profile and what is on another file system mounted inside the folder stay as they are.
- **Which date counts:** keeping the most recent ones sorts by the modification date of the file. Deleting by days looks at the newer date between the modification one and the change one on the server: the file that arrived today with an old date does not go on the same day.
- **Subfolders:** the rule goes down the folders inside, up to 64 levels and 10,000 subfolders per folder in each run. The subfolder the cleanup emptied goes along; the one that was already empty does not. The user's folder never goes.
- **Path:** the folder is opened level by level, without following symbolic links, and walked through its descriptor, as in the Files tab. The files go in batches of 1,000, with a pause between one batch and the next, so that the disk and the panel requests keep being served.
- **Two users in the same folder with the same rule:** the folder is walked once per run.
- **Changing the user's folder turns their rule off:** it was turned on looking at the previous folder. The list of users comes back with the notice, and the rule needs to be saved again. Removing the user takes their name off `limites.lista`.
- **Through the terminal:** `docker compose exec painel python3 /opt/painel/servidor.py --retencao --simular` shows, per user, how many files and bytes would go now, without deleting anything; without `--simular`, it does the run right away. `./manage-user.sh retencao <usuario>` shows and saves the rule: see [Operation](operation.md#usuarios).
- **Audit log:** `retencao_alterada`, with the administrator, the user and the rule; `retencao_aplicada`, at each run in which something went or failed, with the user, the folder, the files, the folders, the bytes, the errors and the rule; `retencao_falhou`, when a run does not finish. The last two have no address: the one that did it was the panel.

</details>

<details>
<summary>Technical detail — the removal with the folder</summary>

- `POST /usuarios/remover` with the field `apagar_pasta=sim` also asks for the field `senha_atual`, the password of whoever is in the session. A wrong or blank password gets `403`, writes `admin_senha_atual_recusada` and counts as a sign-in error: five block the address for 15 minutes (`429`). Nothing is removed.
- A user without a folder inside `DATA_DIR/dados`, or with the folder reached by another user (the same one, one inside it or one outside it, through the record or through a folder granted in the panel), gets `409` and nothing is removed.
- The order is fixed: first the account leaves the user database, through `allsafe-ftp-user`, then the folder is deleted. If the account does not leave, the folder is not touched.
- The folder is deleted as in the Files tab, with the same limits per request: see [Files and download](#arquivos). A folder too large for one request is partly deleted, with the account already removed, and the screen points to the Files tab to finish.
- The audit log writes `usuario_removido`, with `pasta=<pasta>`, and `item_apagado`, with the number of items and the `usuario=` that was the owner.

</details>

The command line still applies: panel and `manage-user.sh` change the same accounts. See [Operation](operation.md#usuarios).

---

<a name="arquivos"></a>

## 📁 Files and download

The Files tab shows the folders of `DATA_DIR/dados`, delivers through the browser any file a device uploaded, receives files into the open folder, creates folders, changes the name of and deletes files and folders. The everyday upload, that of the device, is still by FTP; that of the panel serves the one-off file, sent from the browser: see [Upload a file through the panel](#enviar-arquivo).

1. Open the **Files** tab. The first level has the folders of the users and those created through the panel. In the Users tab, the address in the **Folder** column opens the folder of that user directly.
2. Click the name of a folder to enter. The path at the top of the list starts at **Data folder**, without the path of the server, shows where you are and goes back to any level. Beside the list, the folders of the root stay in a column, as in the Finder; with `vidro.js`, a click on a row marks it as selected. The **Send file** and **New folder** forms say `Data folder/<folder>`. The search of the top bar filters the open folder.
3. Click **Download** on the row of the file. The browser saves the file with the original name.
4. To create a folder, enter the folder where it will stay, write the name in **New folder** and click **Create folder**.
5. To upload a file, enter the folder where it will stay, choose the file in the **Upload file** card and click **Upload file**. To save it with another name, fill in **Save as**.
6. To tie a user to a folder, enter it and click **New user in this folder**: the form opens with the **Folder** field filled in.
7. To change the name of a file or a folder, open the **⋯** (More actions) menu of its row, click **Rename**, write the new name, type your current password and click **Change name**. The item stays in the same folder.
8. To delete a file or a folder, open the **⋯** (More actions) menu of its row, click **Delete**, tick the confirmation box, type your current password and click **Delete for good**.
9. To send a file to the Telegram bot, to the rclone remote or to S3 right away, open the **⋯** (More actions) menu of its row and click **Telegram**, **rclone** or **S3**. The buttons appear after the destination is saved: see [Destinations](#destinos).

**Expected result:** the saved file is identical to the one the device uploaded, and the Log tab gets the line `File downloaded`, with the administrator, the path and the size. The folder created appears in the list with the notice `Folder created.`, empty, already with the owner and the permission the FTP uses, and stays in the Log tab as `Folder created`. The uploaded file appears in the list with the notice `File uploaded.`, with the owner and the permission of the files that arrive by FTP, and stays in the Log tab as `File uploaded through the panel`. The renamed item appears with the new name and the notice `Name changed.`, with the same content, owner and permission; the deleted one disappears from the list with the notice `Deleted.`. Both stay in the Log tab, as `File or folder renamed` and `File or folder deleted`.

> ⚠️ **Deleting cannot be undone.** The panel has no recycle bin: the folder goes with everything inside it, and what was deleted only comes back from the [backup](backup.md). The confirmation screen shows the path and, for a folder, how many files it has.

| In the list | What appears | What can be done |
|---|---|---|
| Folder | Name and date of the last change; inside it, the line `Folder of the FTP user` says whose it is | Enter, by the name or by the **Open** button; rename and delete, in the **⋯** (More actions) menu of the row |
| File | Name, size and date of the last change | Download; rename and delete and, with a saved destination, send to the Telegram bot, to the rclone remote or to S3, in the **⋯** (More actions) menu of the row |
| Item marked `symbolic link` or `special file` | Name and date | Rename and delete, in the **⋯** (More actions) menu of the row; the panel neither opens nor downloads it, and shows **does not open here** in place of the button. Deleting a symbolic link deletes only the link, never what it points to |

Limits:

- The name of the new folder has letters, numbers, `_`, `-` and dot, does not start with a dot and goes up to 64 characters. One folder at a time: to create `clientes/olt-01`, create `clientes`, enter it and create `olt-01`.
- The new name of a renamed item follows the same rule. Renaming does not move the item to another folder and does not replace another: a name that already exists in the folder is refused. The change asks for the current password of whoever is in the session, like the deletion.
- **A folder of an FTP user is not renamed or deleted through the Files tab**, nor the folder that has that of a user inside: the user database would stop pointing to a folder that exists. What is inside it can be renamed and deleted. To take the whole folder out, remove the user with the **Also delete the folder** box, in [Users through the panel](#usuarios); to change the name, create the new folder and change the user's in **Edit**.
- A delete request removes up to **50,000 items** or works for up to **20 seconds**. A folder larger than that is partly deleted: the `Partly deleted` screen says how many items went and brings the button to repeat, with the confirmation and the password again.
- **One deletion at a time** in the whole panel. The second, requested while the first is working, gets the `Nothing was deleted` screen (`503`), with the notice that the panel is already deleting another folder: wait and repeat.
- Up to **8 downloads at the same time**, adding administrators and FTP users. The ninth gets the `Too many downloads at the same time` screen (`503`): wait for one to finish and repeat.
- The list shows up to **2000 items** per folder, with a notice when there are more. A folder larger than that is consulted by FTP.
- The download **is not resumed**: if the connection drops, it starts again.
- A connection that receives less than about 4 KiB per second is cut, and the download appears in the Log tab as `Download interrupted`.

<a name="enviar-arquivo"></a>

**Upload a file through the panel.** The **Upload file** card stays under the list and writes into the folder that is open. The administrator always uploads, through the Files tab. The FTP user uploads through their screen, and only with the **Allow this user to upload files through the panel** box ticked in their [limits](#limites); the permission serves the Upload only, Upload and Full profiles, and the Read only profile does not upload.

| Rule | How it works |
|---|---|
| Size | Up to `PAINEL_ENVIO_MAX_MB` per file, 1024 MB by default; the card shows the ceiling in force. A larger file goes by FTP. See [Configuration](configuration.md#painel) |
| Name | That of the chosen file or that of the **Save as** field: letters, numbers, `_`, `-` and dot, does not start with a dot, up to 64 characters |
| Name that already exists | It is never replaced: the upload is refused. In the Upload only profile, which does not see the folder, the new file is stored with the date and the time in the name (`-AAAAMMDD-HHMMSS` before the extension) and the screen says so |
| Owner and permission | The same as those of the files that arrive by FTP: the file uploaded through the panel is read, downloaded and deleted like any other |
| Rate | The user's upload rate applies here too; the administrator uploads with no ceiling |
| At the same time | One file at a time per FTP user and up to 4 in the whole panel |
| Upload that drops midway | Nothing stays in the folder: the file only gets a name after arriving whole. The upload is not resumed: repeat |

| The screen answers | Reason | What to do |
|---|---|---|
| `Upload not allowed` (`403`) | The FTP account does not have the permission to upload through the panel | An administrator ticks the box in Users ➜ **Edit** ➜ **Limits** |
| `No file chosen` (`400`) | The form was sent without a file | Choose the file and send again |
| `Name not accepted` (`400`) | The name of the file is outside the rule | Change the name of the file or fill in **Save as** |
| `Name already in use` (`409`) | There is already a folder or a file with the name, and nothing was replaced | Upload with another name, or delete or rename what is there |
| `File too large` (`413`) | The file exceeds the ceiling | Upload by FTP, or raise `PAINEL_ENVIO_MAX_MB` and run `deploy.sh` |
| `Too many uploads at the same time` (`503`) | The account is already uploading a file, or the panel is already receiving 4 | Wait for it to finish and repeat |
| `No space left` (`507`) | The server has no free space for the file | Free space in `DATA_DIR/dados` and repeat |
| `File not saved` (`500`) | The system refused the writing | Check the Log tab and the panel log: see [Troubleshooting](troubleshooting.md) |

**Expected result:** the folder comes back with the notice `File uploaded.` and the file in the list; in the Upload only profile, the screen comes back with `File uploaded.` or, when the name already existed, with `File uploaded. There was already one with this name: the new one was stored with the date and time in its name.`.

<details>
<summary>Technical detail — how the panel opens, delivers and receives the file, creates the folder, renames and deletes</summary>

- **Routes:** `GET /arquivos?pasta=<caminho>` lists and `GET /arquivos/baixar?arquivo=<caminho>` delivers. `POST /arquivos/pasta` creates a folder, with the fields `pasta` (where) and `nome` and the CSRF token. `GET /arquivos/renomear?item=<caminho>` and `GET /arquivos/apagar?item=<caminho>` show the screen of each action; `POST /arquivos/renomear` takes the fields `item`, `nome` and `senha_atual`, and `POST /arquivos/apagar`, the fields `item`, `confirmar=sim` and `senha_atual`, both with the CSRF token. `POST /arquivos/enviar` receives a file. All require an administrator session; without a session, the request goes to the sign-in screen.
- **Path:** always relative to `DATA_DIR/dados` (`/data` in the container). A path with a `..`, `.` or empty part, with a null byte, with a part of more than 255 bytes or with more than 4096 characters gets `400` and the event `recusa_caminho`.
- **Opening:** the panel opens the data folder and then each part of the path relative to the previous one, read-only and without following symbolic links (`O_RDONLY`, `O_NOFOLLOW`). What was checked is the same that stays open: swapping a folder for a link in the middle of the request does not change what is read. A symbolic link at any level, even pointing inside the folder itself, gets `403` and the event `recusa_caminho`.
- **New folder:** the destination folder is opened the same way as in the listing, and the new one is created relative to it (`mkdir` through the descriptor of the open folder), with owner `ftpdata` and mode `0750`, the same as those of the folders created by the FTP. A name outside the rule, with `/`, `..` or a null byte, gets `400` and the event `recusa_caminho`; a destination that goes through a symbolic link, `403`; a destination that does not exist, `404`; a name already used by a folder, file or link, `409`.
- **Upload:** `POST /arquivos/enviar`, in `multipart/form-data`, with the fields `csrf`, `pasta` and `nome` first and the file last. Only this form is accepted: another gets `400` (`Malformed submission.`), and a request that is not `multipart/form-data`, `415`. The origin, the session and the token are checked before the file is read, and its size comes from the `Content-Length`. The file is written without a name in the destination folder itself (`O_TMPFILE`), in blocks, without staying whole in memory nor going through a temporary file; it gets the owner `ftpdata` and the mode `0644`, goes to the disk (`fsync`) and only then gets the name, by `link()`. A name that already exists makes the `link()` fail, and the answer is `409`; a cut upload leaves no remains in the folder, answers `400` and writes `envio_interrompido`. Before receiving, the panel compares the size with the free space of the folder (`507`). Up to 4 uploads at the same time; the next one gets `503` with `Retry-After: 30`.
- **Upload in nginx:** only `/arquivos/enviar`, `/meus-arquivos/enviar` and `/pastas/<identificador>/enviar` accept a large body, of up to `PAINEL_ENVIO_MAX_MB` plus 1 MB; in the other routes the limit is that of the forms. nginx passes the body on to the panel while it arrives, without writing to disk (`proxy_request_buffering off`), and waits up to 300 seconds for data. A body above the ceiling is refused by nginx with `413` and a short text, before reaching the panel; an upload with no declared size, in chunks, gets `411`.
- **Rename:** the folder where the item is gets opened the same way as in the listing, and the change is made relative to it, by a single call (`renameat2` with `RENAME_NOREPLACE`): if the new name already exists, the system refuses, and there is no interval in which another process could put something in its place. A file system that does not accept this option falls back to the check followed by the change. A new name outside the rule gets `400` and the event `recusa_caminho`; a name equal to the current one or already in use, `409`; a path through a symbolic link, `403`; an item that does not exist, `404`. The current password of whoever is in the session is checked after the name and before the change, the same way as in the deletion: wrong or blank, `403`, the event `admin_senha_atual_recusada` and one more sign-in error for the address.
- **Delete:** it asks for the `confirmar=sim` box (`400` without it) and the current password of whoever is in the session: a wrong or blank password gets `403`, writes `admin_senha_atual_recusada` and counts as a sign-in error, and five errors block the address for 15 minutes (`429`). The folder is emptied from the inside out, always through the descriptor of the open folder and without following symbolic links (`O_NOFOLLOW`): a link inside it is deleted as a link, and what is on the other side of it is not touched, whether inside or outside `DATA_DIR/dados`. The panel goes down up to 64 folders one inside the other.
- **Limits of the deletion:** 50,000 items or 20 seconds per request, below the 30 seconds nginx waits for the panel. On hitting one of them, the panel stops, answers `200` with the `Partly deleted` screen and writes `item_apagado` with `completo=nao`. One deletion at a time: the second gets `503` with `Retry-After: 30`. An item that could not be removed (permission, disk error) stops the request with the `Nothing was deleted` screen (`500`) or `Partly deleted`.
- **User folder:** before renaming or deleting, the panel rereads the FTP user database. If the item is the folder of a user, or has the folder of a user inside, the screen and the `POST` answer `409`, with the names of the users. The same goes for the folder granted to a user in [Other folders](#outras-pastas) and for the one that has a granted folder inside.
- **`item` field:** it goes to the screen percent-encoded and comes back the same way, so that a name with a byte outside UTF-8 reaches the panel whole.
- **Only regular files in the download:** FIFO, socket and device appear in the list as `special file`, without the download button, and the direct download request gets `404`.
- **Delivery:** `Content-Type: application/octet-stream` and `Content-Disposition: attachment`, with the name in two forms (RFC 6266 and RFC 8187): reduced to ASCII and whole, in UTF-8. With the `nosniff` and the `Content-Security-Policy` of every response, the browser saves the file and never opens it, even if it is an HTML page.
- **Memory and disk:** the file goes out in blocks of 64 KiB, without being loaded into memory. nginx passes it on at the pace of the browser, without writing a temporary file (`proxy_max_temp_file_size 0`), so the size of the file is not limited by the `/tmp` of the container.
- **No resuming:** the response carries `Accept-Ranges: none` and the panel ignores the `Range` header.
- **Headers only (`HEAD`):** the `HEAD` request of the same address returns the size and the name of the file, without the content. It does not take a download slot nor go into the audit log.
- **Minimum pace:** each block has 15 seconds to go out; after that, the panel closes the connection and frees the download slot.
- **Name outside UTF-8:** it appears in the list with the replacement sign in place of the invalid byte, and is downloaded the same way.
- **Audit log:** `pasta_criada` records the administrator and the path; `arquivo_enviado`, who uploaded, the path and the bytes; `envio_interrompido`, the upload that stopped before the end; `item_renomeado`, the administrator, the type (`arquivo`, `pasta`, `link` or `especial`) and the paths before and after; `item_apagado`, the administrator, the type, the path and the number of items removed; `arquivo_baixado` and `arquivo_interrompido` record who downloaded, the path and the bytes delivered; the content of the file is never recorded.

</details>

---

<a name="usuario-ftp"></a>

## 📥 FTP user in the panel

The owner of the files gets their own backups through the browser, without depending on whoever administers: they sign in at the same address as the panel, with **the FTP name and password**, and see a single screen, **My files**, with their folder and what their [profile](#perfis) allows. The [other folders](#outras-pastas) the administrator granted to them appear in the menu, under **Granted folders**. There is no new account to create nor new password to keep.

1. Open the address of the panel, from a network that is in `PAINEL_REDES_PERMITIDAS`.
2. Type the FTP user name and password, the same ones the device uses. The sign-in takes a few seconds: the one that checks the password is the FTP server itself.
3. On the **My files** screen, click the name of a folder, or **Open**, to enter; the path at the top of the list goes back to any level, starting from **Home**.
4. Click **Download** on the row of the file. The browser saves the file with the original name.
5. With the Upload or Full profile, the **New folder** card, below the list, creates an empty folder inside the one that is open.
6. With the permission to upload through the panel, given by the administrator, the **Upload file** card writes a file into the folder that is open: see [Upload a file through the panel](#enviar-arquivo).
7. With the Full profile, the **⋯** (More actions) menu of each row has **Rename** and **Delete**. Both ask for the FTP password of the account itself; deleting also asks for the confirmation box, and there is no recycle bin.
8. Click **Sign out** when done.

**Expected result:** the saved file is identical to the one the device uploaded, and the Log tab, which only the administrator sees, gets the lines `Sign-in` and `File downloaded`, with the name of the FTP user, the path and the size. Folder created, file uploaded, name changed and item deleted get their line, with the same user.

| The FTP user | In the panel |
|---|---|
| Sees | Only the folder of their record and what is inside it: name, size and date. The path of the folder on the server does not appear. The folders the administrator granted to them stay apart, in the menu, each with its own permission |
| Does | Read only: browses and downloads. Upload: also creates folders. Full: also changes names and deletes, the way of the [Files tab](#arquivos) and only inside their folder. Upload only: sees no file at all; its screen, **File upload**, shows the address, the port and the mode to upload by FTP. Uploading a file is by FTP, as far as the [profile](#perfis) allows, and also through the panel when the administrator gives the account the [upload permission](#enviar-arquivo): in the Upload and Full profiles, into the open folder; in Upload only, through its screen, without seeing what is already stored |
| Does not reach | Any administration tab: Users, everyone's Files, Server, Security, Blocks and Log answer `404` to them. The action the profile does not have answers `404` too, and so does the folder that was not granted to them, asked for directly by the address |
| Shares with another user | Only what they already share on the FTP: whoever has the same folder, or one folder inside the other, sees through the panel the same files they see by FTP. Beyond that, only the folder the administrator granted to more than one account |

Rules:

- Every user of the FTP user database signs in, including the initial user (`FTP_USER`), with the password valid on the FTP at that moment.
- The session follows the user database: changing the password, the folder, the profile or an FTP limit of the user, or removing them, through the panel or through `manage-user.sh`, ends their sessions at the next request. Giving or taking away the permission to upload through the panel and saving the automatic cleanup do not end the session.
- A name equal to that of an administrator signs in **only** as administrator, with the administrator password. If an administrator is created with the name of an FTP user, the session of that user is ended and they stop signing in to the panel; by FTP, nothing changes.
- **Deleting and renaming ask for the FTP password** of whoever is in the session, checked by the FTP server as at sign-in: a wrong or blank password gets `403`, writes `usuario_senha_atual_recusada` and counts as a sign-in error. The limits of the deletion are those of the [Files tab](#arquivos).
- **Uploading through the panel depends on the permission of the account**, read at each upload: the administrator gives or takes it away, and it applies right away. Without it, the **Upload file** card does not appear and the direct request gets `403` and the event `recusa_envio`. The rules of the upload are those of [Upload a file through the panel](#enviar-arquivo): one file at a time per account, at its upload rate.
- **A folder of another user** inside theirs is not renamed nor deleted by them (`409`); the screen does not say whose the folder is. The same goes for the folder granted to another account. What is inside it they change item by item, as they already do by FTP.
- Up to **3 sessions** per FTP user: the fourth sign-in ends the oldest. Up to **2 downloads at the same time** per user, or the number the administrator saved in their [limits](#limites); the next one gets the `Too many downloads at the same time` screen (`503`).
- The [limits](#limites) of the user apply here too: the downloads go out at their download rate, and outside their hours, or with all their FTP sessions taken, the sign-in is refused.
- Five user or password errors in 15 minutes block the address, the same way as in the administrator sign-in.
- With the FTP server stopped, whoever is already in keeps browsing, downloading, uploading and creating folders; renaming and deleting answer `503`, because the password cannot be checked, and nobody new signs in with an FTP account. The administrator signs in normally.

For the panel to accept **administrators only**, change the variable in the `.env` and run `deploy.sh`:

```bash
PAINEL_ACESSO_USUARIOS_FTP=nao
```

**Expected result:** the sign-in screen goes back to the text `Administration panel of the stack.`, the FTP account gets `Could not sign in.` and the Security tab shows the sign-in of the FTP users as off. The FTP keeps accepting the same users.

> ⚠️ With `FTP_TLS_MODE=0` the FTP server has no TLS, and the password check goes in plain text from the panel to it. That stretch does not leave the internal network of the stack, inside the server itself, and the Security tab shows the warning. From the browser to the panel it is still HTTPS.

<details>
<summary>Technical detail — how the FTP account signs in and what it reaches</summary>

- **Order of the sign-in:** first the administrator account, by the `scrypt` hash. If it is not an administrator with that password, and the sign-in of the users is on, the panel checks on the FTP server. The check is made for every valid name, whether it exists or not and whether it is an administrator's or not; the result is only used when the name is not an administrator's.
- **Who checks the password:** `pure-ftpd`. The panel opens a connection to `ftp:2121`, on the Compose network, logs in and leaves; it does not read the hash from the user database nor redo its calculation. In TLS modes `1`, `2` and `3`, the connection is TLS 1.2 or higher and the certificate received is compared, byte by byte, with the public part the `ftp` service writes to `/auth/ftp-cert.pem`; if it is another, the password is not sent and the sign-in is refused.
- **Time of the sign-in:** the hash in the user database is `argon2id`, and the FTP server takes less than 1 second to check a password stored with the cost of the profile and 3 to 6 seconds more, drawn at random, to refuse. The panel passes this time on. As only the name that exists has the password checked, it takes a little longer to be refused than the name that does not exist, the same difference measured directly on the FTP port ([Security](security.md#custo-das-senhas)); the screen and the response code are the same in both cases.
- **Limits of the check:** two checks at a time, with up to 5 seconds of waiting for the turn and 15 seconds per step of the conversation. With no answer in that time, server down, full or with another certificate, the sign-in is refused with `401`, counts as an error and stays in the audit log as `entrada_falha conferencia=ftp_indisponivel`.
- **Session:** it keeps the name, the folder of the record, the profile and the SHA-256 digest of the user's whole line in `/auth/pureftpd.passwd`, read before and after the check, which have to be equal. At each request, the panel rereads the line: if it changed, if it is gone, if the name became an administrator's or if the sign-in was turned off, the session is ended, the cookie is deleted and the event `sessao_encerrada` records the user and the reason (`cadastro_alterado`, `nome_de_administrador` or `acesso_desligado`).
- **Routes:** each profile has its own route table, chosen by the profile kept in the session. Read only: `GET /` (leads to `/meus-arquivos`), `GET /meus-arquivos?pasta=<caminho>`, `GET /meus-arquivos/baixar?arquivo=<caminho>` and `POST /sair`. Upload: plus `POST /meus-arquivos/pasta` and `POST /meus-arquivos/enviar`. Full: plus `GET` and `POST` on `/meus-arquivos/renomear` and on `/meus-arquivos/apagar`. Upload only: `GET /`, `GET /meus-arquivos`, which shows the File upload screen without reading any folder, `POST /meus-arquivos/enviar` and `POST /sair`. The upload route exists for the profile, and the permission of the account is checked at each request. Any other route answers `404`; when it is an administration route or one of another profile, the event `recusa_papel` stays, with the user, the path and the profile. In the [other folders](#outras-pastas), the same routes apply under `/pastas/<identificador>`, by the permission given on that folder and not by the profile. For the administrator, `/meus-arquivos` and `/pastas/` do not exist.
- **Actions:** they are the same functions as the Files tab, with the folder of the record as the root: form token, `Origin` check, new name validated, without moving the item to another folder nor replacing another, and deletion from the inside out without following symbolic links.
- **Password at the confirmation:** the FTP server checks the password, and the panel only accepts it if the line in the user database is the same with which the session was opened. With no answer from the FTP server, it answers `503`, writes `falha_comando` with `acao=confirmar_senha` and nothing is deleted or renamed.
- **Path:** always relative to the folder of the record, which is its root. It goes through the same checks as the [Files tab](#arquivos): part by part, without `..`, without following symbolic links, regular files only, delivery as an attachment, in blocks and without resuming. In the audit log, the path goes whole, from the data folder.
- **Folder not created yet:** the folder of a new user is born at the first login by FTP; before that, the screen shows the empty list.
- **Sessions full:** when the panel reaches the ceiling of 50 sessions, the least used session of an FTP user goes first; the sign-in of a user does not drop that of an administrator.

</details>

---

<a name="destinos"></a>

## ☁️ Destinations: S3, rclone and Telegram bot

In the **Destinations** tab, the administrator connects folders of the data to places outside the server, and the panel starts sending by itself whatever arrives in them. There are three types of destination: the **S3 storage**, to hold the second copy or to keep the files elsewhere and free the disk, the **rclone remote**, for what S3 does not reach (a file server, a file cloud, the storage of a cloud provider or a file transfer service, in 41 types), and the **Telegram bot**, which delivers each new file to a person, a group or a channel. Each type accepts up to 20 destinations, each one with its own folder, interval and secrets, and one does not depend on the other. The tab comes with none: until the administrator saves one, nothing leaves the server. Only an administrator opens the tab.

| Destination | What it sends | When | What stays on the server |
|---|---|---|---|
| S3 storage | Every file in the chosen folder and in the folders inside it, including the ones already there when the destination was turned on | At each saved interval, 5 to 1440 minutes | With **Copy**, everything; with **Keep in S3**, the file leaves after the destination confirms it was stored |
| rclone remote | Every file in the chosen folder and in the folders inside it, including the ones already there when the destination was turned on | At each saved interval, 5 to 1440 minutes | Everything: the remote only receives |
| Telegram bot | Only the files that arrive after the destination is turned on, one per message, with the path, the size and the date | Within a few seconds, when the file arrives whole by FTP or through the panel; what shows up in the folder any other way, at each saved interval, 5 to 1440 minutes | Everything: the bot never deletes |

What each destination has already sent, what was left out and what waits in the queue, with the names of the files, is on the [Service](#servico) tab.

<details>
<summary>Flowchart of the sending to the destinations, with the written sequence — click to expand</summary>

<!-- diagrama: diagrams/destinations-flowchart.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    subgraph ORIGEM["Origin"]
        equip@{ shape: hex, label: "Network device<br>FTP client" }
    end
    subgraph SERVIDOR["Server · painel container"]
        pasta@{ shape: lin-cyl, label: "folder sent<br>DATA_DIR/data" }
        passada@{ shape: rect, label: "run of the destination<br>painel/destinos.py" }
        inteiro@{ shape: diam, label: "file<br>arrived whole?" }
        https@{ shape: rect, label: "way out by HTTPS<br>painel/saida.py" }
        rclone@{ shape: rect, label: "rclone<br>painel/rclone.py" }
    end
    subgraph FORA["Outside the server"]
        bot@{ shape: cloud, label: "Telegram bot or S3 bucket<br>chat, Copy or Keep in S3" }
        remoto@{ shape: cloud, label: "rclone remote<br>file server, cloud or service" }
    end
    subgraph RESULTADO["Result"]
        confirmou@{ shape: diam, label: "the destination<br>confirmed?" }
        enviado@{ shape: stadium, label: "file sent<br>only once" }
        parou@{ shape: stadium, label: "run ended<br>reason on the card" }
        depois@{ shape: stadium, label: "still arriving<br>left for the next run" }
    end

    equip -- "1 · sends the file, FTP" --> pasta
    pasta -- "2 · read at every interval" --> passada
    passada -- "3 · checks each new file" --> inteiro
    inteiro -- "4a · no" -----> depois
    inteiro -- "4b · yes: bot and S3" --> https
    inteiro -- "4c · yes: rclone remote" --> rclone
    https -- "5a · sends the message or writes the object, HTTPS" ---> bot
    rclone -- "5b · writes the file, HTTPS, SSH or FTP with TLS" ---> remoto
    bot -- "6a · answers" --> confirmou
    remoto -- "6b · answers" --> confirmou
    confirmou -- "7a · yes: records and goes on" --> enviado
    confirmou -- "7b · no: stops" --> parou
```

<sub>Level 2 · Map · [source](diagrams/)</sub>

| No. | From ➜ To | What happens |
|---|---|---|
| 1 | Network device ➜ folder sent | The file arrives over FTP, or through the upload of the panel, in the folder the destination sends |
| 2 | folder sent ➜ run of the destination | At every saved interval, or with the **Send now** button, the panel reads the folder and the folders inside it |
| 3 | run of the destination ➜ file arrived whole? | The panel checks, in the order of arrival, each file the destination has not received yet |
| 4a | file arrived whole? ➜ still arriving | No: the file changed less than two minutes ago and is left for a next run |
| 4b | file arrived whole? ➜ way out by HTTPS | Yes, with a bot or S3: the request goes out by HTTPS, with the certificate and the address checked. The bot does not wait the two minutes for the file the FTP or the panel announced as finished |
| 4c | file arrived whole? ➜ rclone | Yes, with an rclone remote: the panel calls rclone, one file at a time, only to write |
| 5a | way out by HTTPS ➜ Telegram bot or S3 bucket | Bot: it delivers the file to the chat, in one message; above the bot limit only the notice goes. S3: the panel writes the object in the bucket, in parts when it is large |
| 5b | rclone ➜ rclone remote | rclone writes the file in the folder of the remote: by HTTPS or by FTP with TLS, with the certificate checked, or, for SFTP, by SSH with the server key checked |
| 6a | Telegram bot or S3 bucket ➜ the destination confirmed? | The bot or S3 service answers the request |
| 6b | rclone remote ➜ the destination confirmed? | rclone finishes and says whether it wrote |
| 7a | the destination confirmed? ➜ file sent | Yes: the panel records the file as sent and goes on to the next one; with **Keep in S3**, the file leaves the server after being delivered by every destination that takes it |
| 7b | the destination confirmed? ➜ run ended | No: the run stops, the card shows the reason and the next one resumes from the same file |

**Support**

| Who | Uses | How |
|---|---|---|
| run of the destination | progress of the destination (`DATA_DIR/painel/destinos`) | reads the settings and writes how far the sending went |
| way out by HTTPS | secrets of the destination (`SECRETS_DIR/destinos`) | reads the S3 keys, the bot token and the chat |
| rclone | secrets of the destination (`SECRETS_DIR/destinos`) | reads the remote access and works on a copy of it |

</details>

**S3 storage.** Any service that speaks the S3 protocol works, in the cloud or on the internal network. Before you start, create the bucket at the service and a key that can only write to it.

1. In the Destinations tab, click **Configure** on the **S3 storage** card.
2. Fill in the **Service address** (`https://name` or `https://name:port`, without the bucket), the **Region**, the **Bucket** and, if you want, the **Prefix**, which is the folder inside the bucket.
3. Under **Bucket address**, choose **In the path** (`https://name/bucket/file`) or **In the name** (`https://bucket.name/file`), as the service requires.
4. Type the **Access key** and the **Secret key**.
5. Fill in the **Folder sent** (blank is the whole data folder) and the **Interval between runs**.
6. Under **After sending**, choose **Copy** or **Keep in S3**.
7. Type your password and click **Save**.
8. Back in the tab, click **Test**.

**Expected result:** the tab comes back with the notice **Destination saved**, and the card shows the **on** tag, the address, the bucket, the folder and that the keys are saved, without showing them. **Test** writes a small object, `allsafe-ftp-stack-teste.txt`, under the chosen prefix and answers **Test finished: the destination received it**. The first run starts within a minute and sends everything already in the folder; the **Last run** line says how many files went.

> ⚠️ **Keep in S3 leaves a single copy:** the file leaves the server once it is stored at the destination, and the panel has no recycle bin and does not download it back. The first run sends everything already in the folder and, with Keep in S3, all of that leaves the server. Start with **Copy**, check the objects in the bucket and only then switch: the switch applies to what is sent from then on.

> ⚠️ **Changing the address, the bucket, the prefix, the form of the address or the folder starts from scratch:** everything in the folder is sent again, to the new place.

**rclone remote.** rclone is the file sending program that comes inside the panel image, in a fixed version. Through it, the folder goes to one of **41 remote types**, in four groups: **file servers** (SFTP, WebDAV, FTP with TLS and Seafile), **file clouds** (Google Drive, OneDrive, Dropbox, pCloud, Box, Mega and others), **cloud provider storage** (Azure, Backblaze B2, Google Cloud Storage and others) and **file transfer for businesses**. Everything is filled in on the screen: the panel asks for nothing on the server terminal.

1. In the Destinations tab, click **Configure** on the **rclone remote** card.
2. Choose the **Remote type** in the list, which comes split into the four groups, and click **Continue**.
3. Fill in the **Folder on the remote**, which is where the files are written (blank is the folder the remote opens in), the **Folder sent** and the **Interval between runs**.
4. Under **Remote access**, fill in the fields of the chosen type, as in the tables below.
5. Type your password and click **Save**.
6. Back in the tab, click **Test**.

| Remote type | What the access asks for | Optional |
|---|---|---|
| SFTP | **Server**, **User** and the **Password** or the **Private key**, with the **Private key passphrase** when the key is encrypted | **Port** (blank means 22) and **Server public key** (when blank, Test stores the one the server presents) |
| WebDAV | **Address**, HTTPS only, and the **User** with the **Password**, or the **Access token** | **Server software** |
| Google Drive | **Account token**, or **Service account credential** | **Scope**, **Starting folder**, **Shared drive**, **Application ID** and **Application secret** |
| OneDrive | **Account token**, **Drive ID** and **Drive type** | **Region**, **Organization**, **Application ID** and **Application secret** |
| Dropbox | **Account token** | **Application ID** and **Application secret** |
| pCloud | **Account token** | **Account region**, **Application ID** and **Application secret** |

<details>
<summary>The other 35 remote types — click to expand</summary>

The name is the one that shows in the list of the screen, and the group is the one of the list.

| Remote type | Group | What the access asks for | Optional |
|---|---|---|---|
| FTP | File servers | **Server**, **User**, **Password** and **TLS type** | **Port** |
| Seafile | File servers | **Address**, **User** and **Library**; **Password**, or **Access token**: one way only | **Library password** |
| Box | File clouds | **Account token** | **Application ID**, **Application secret** and **Account type** |
| Mega | File clouds | **User** and **Password** | — |
| Proton Drive | File clouds | **User** and **Password** | **Mailbox password** |
| Koofr | File clouds | **Service**, **User** and **Password** | **Service address** |
| Yandex Disk | File clouds | **Account token** | **Application ID** and **Application secret** |
| Mail.ru Cloud | File clouds | **User** and **Password** | — |
| HiDrive | File clouds | **Account token** | **Application ID** and **Application secret** |
| Huawei Drive | File clouds | **Account token** | **Application ID** and **Application secret** |
| Zoho WorkDrive | File clouds | **Account token** and **Account region** | **Application ID** and **Application secret** |
| put.io | File clouds | **Account token** | **Application ID** and **Application secret** |
| premiumize.me | File clouds | **API key** | — |
| OpenDrive | File clouds | **User** and **Password** | — |
| Filen | File clouds | **Account e-mail**, **Password** and **API key** | — |
| 1Fichier | File clouds | **API key** | — |
| FileLu | File clouds | **rclone key** | — |
| Gofile | File clouds | **Access token** | — |
| Pixeldrain | File clouds | **API key** | **Starting folder** |
| Drime | File clouds | **Access token** | — |
| Linkbox | File clouds | **Access token**, **Account e-mail** and **Password** | — |
| Uloz.to | File clouds | **Application token**, **User** and **Password** | — |
| Shade FS | File clouds | **Drive ID** and **API key** | — |
| Azure Blob Storage | Cloud provider storage | **Account** and **Key**, or **Signed address (SAS)**: one way only | — |
| Azure Files | Cloud provider storage | **Share**; **Account** and **Key**, or **Signed address (SAS)**: one way only | — |
| Backblaze B2 | Cloud provider storage | **Account ID or key ID** and **Application key** | — |
| Google Cloud Storage | Cloud provider storage | **Account token**, or **Service account credential**: one way only | **Application ID**, **Application secret** and **Bucket with uniform access** |
| OpenStack Swift | Cloud provider storage | **Authentication address**, **User** and **Password or key** | **Authentication version**, **User domain**, **Project**, **Project domain** and **Region** |
| QingStor | Cloud provider storage | **Access key** and **Secret key** | **Zone** and **Service address** |
| Storj | Cloud provider storage | **Access grant** | — |
| Akamai NetStorage | Cloud provider storage | **Server**, **Account** and **Key** | — |
| Files.com | File transfer for businesses | **Site**; **API key**, or **User** and **Password**: one way only | — |
| Quatrix | File transfer for businesses | **Server** and **API key** | — |
| Citrix ShareFile | File transfer for businesses | **Account token** and **Service address** | **Application ID**, **Application secret** and **Starting folder** |
| Enterprise File Fabric | File transfer for businesses | **Address** and **Permanent token** | **Starting folder** |

</details>

**Expected result:** the tab comes back with the notice **Destination saved**, and the card shows the **on** tag, the remote type, the folder on the remote, the folder sent and that the access is saved, without showing it. **Test** writes a small file, `allsafe-ftp-stack-teste.txt`, to the remote folder and answers **Test finished: the destination received it**. The first run starts within a minute and sends everything already in the folder; the **Last run** line says how many files went out.

- **The remote only receives.** The panel asks rclone to write each file, and nothing else: it does not list, download, sync or delete anything on the remote. The file stays on the server.
- **SFTP needs Test before the first send.** The card keeps the **test pending** tag until the test stores the key the server presents. After it, the **Server key** line shows the fingerprint of that key: compare it with the one on the server. Without the stored key nothing is sent, and, if it changes later, the sending stops with the reason on the screen.
- **The token of the clouds is obtained outside the panel**, on a computer with a browser and rclone: the `rclone authorize` command followed by the type opens the account page and prints the token, which is pasted into the **Account token** field. It applies to the twelve types that ask for that field (`drive`, `onedrive`, `dropbox`, `pcloud`, `box`, `yandex`, `hidrive`, `huaweidrive`, `zoho`, `putio`, `gcs` and `sharefile`), and the screen of each one shows the command ready. The panel does not open that page. Once saved, the panel keeps by itself the token the service renews.
- **The type is fixed once saved.** For another type, create another destination.
- **The access does not come back to the screen.** In **Change**, the access fields left blank keep the saved one; to change any part of it, fill in the whole access again. In SFTP, an access saved again without the **Server public key** asks for another **Test**.
- **The path on the remote is the same as in the data.** `backups/router/config.rsc`, with the folder on the remote `copies`, becomes `copies/backups/router/config.rsc`, and writes over whatever has the same name. The test file stays on the remote.
- **Certificate checked.** In WebDAV, in Seafile and in the cloud services, the panel only speaks HTTPS with the certificate checked; in Mega, where the rclone default is to transfer by HTTP, the panel fixes HTTPS. A server with an authority of the network itself uses the same `ca.pem` as S3, described further below.
- **FTP only with TLS.** The FTP remote only sends with TLS, **explicit** (the common one, on port 21) or **implicit** (usually on port 990), and with the certificate of the server checked. An FTP server without TLS does not work as a destination.
- **Bucket types: the folder on the remote starts with the bucket.** In Azure Blob Storage, Backblaze B2, Google Cloud Storage, OpenStack Swift, QingStor and Storj, the **Folder on the remote** is required and starts with the name of the bucket or of the container, which must already exist: `bucket/folder`. The panel does not create a bucket. In Seafile, the **Library** must also already exist.
- **Account with two-step verification.** In Mega and in Proton Drive, the account that asks for a code at each sign-in does not work as a destination: the panel has no way to give the code at each send. In Seafile, it only gets in with the **Access token**. In Koofr and in Mail.ru Cloud, the password is an application password, created in the account for this use.
- **User and password: one sign-in per file.** In the types that get in with user and password, each file sent is a new sign-in to the account. A folder with many small files may hit the sign-in limit of the service.
- **Storj: protocol and address of the service itself.** Storj does not speak HTTPS: it uses its own encrypted protocol, and the address of the service comes inside the **Access grant**, without going through the address check of the panel.
- **What does not get in.** The rclone of this version has 69 types, and 28 stay out: those that wrap another remote or write on the server itself, those that only read, the one that only stores photos and videos, those that publish what they receive, those that only open the account with an interactive sign-in or with a file on the server, and SMB, HDFS and Sia, which have no way to check the server or to encrypt the connection the way the panel requires. S3-compatible storage uses the **S3 storage** destination.

> ⚠️ **Changing the folder on the remote, the folder sent or the place of the access starts from scratch:** everything in the folder is sent again, to the new place. The place of the access is the server, the port and the user, in SFTP and in FTP; the address and the user, in WebDAV; and, in the other types, what tells which account it is and where it stores: the user, the address, the library, the starting folder, the drive or the account region.

**Telegram bot.** Before you start, create the bot with the Telegram bot creator and keep the token it hands over. Add the bot to the group or the channel that will receive; for a person, they must have started the chat with the bot.

1. In the Destinations tab, click **Configure** on the **Telegram bot** card.
2. Type the **Bot token** and the **Receiving chat**: the number of the person or of the group (a group one starts with `-`) or the `@name` of the channel.
3. Fill in the **Folder sent** and the **Interval between runs**, and choose the **Message language**.
4. Type your password and click **Save**.
5. Back in the tab, click **Test**.

**Expected result:** the chat receives the test message from the panel, and the tab answers **Test finished: the destination received it**. From then on, each file that arrives in the folder by FTP or through the panel goes to the chat within a few seconds, as a document, with the path, the size and the date in the caption.

The bot **only sends**. The panel uses the file sending and the message sending of the bot API, and nothing else: it does not read the chat, does not register a return address and accepts no command.

The largest file the bot sends at once is the one in [`PAINEL_TELEGRAM_MAX_MB`](configuration.md#painel), 50 MB by default, which is the ceiling of the public API. A larger file is not sent: the chat receives a notice with the path, the size and the date, and the file stays on the server. An empty file is not sent, because the API does not accept it.

**Several destinations of the same type.** After the first destination of a type, the tab gets the **New S3**, **New remote** or **New bot** button at the top, and each card gets **New with the same access**. It is the way to send another folder to the same bucket, the same folder to another bucket, another folder to the same server through rclone or another folder to another group through the same bot.

1. On the card of the destination that already works, click **New with the same access**.
2. Give the destination a **Name**, to recognise it on the screen.
3. Change the **Folder sent** or the place: the prefix or the bucket, in S3; the folder on the remote, in rclone; the chat, in the bot.
4. Leave blank the secrets that are the same, type your password and click **Save**. In rclone, the access is a single one: left blank, the whole access of the source destination applies and, to use another, it is filled in whole.

**Expected result:** the tab comes back with the notice **Destination saved** and one more card, with the type and the given name, such as **S3 storage: Customers**. A secret left blank is copied from the source destination inside the server, without going through the browser, and **Test** on the new card confirms it works. An SFTP remote created this way takes along the server key already stored, and does not ask for another test.

- **New S3**, **New remote** and **New bot** open the blank form, for a destination with other keys, with another remote or with another bot.
- Two destinations do not take the same folder, or a folder inside it, to the same place: the panel refuses with **This destination already exists**. The same place is the same address, bucket and prefix, in S3; the same remote type, with the same place of the access and the same folder on the remote, in rclone (in the type that gets in with a key or a token only, the type and the folder on the remote); and the same bot with the same chat, in Telegram.
- Each type accepts up to 20 destinations. With the 20 saved, the buttons for a new destination disappear until one is removed.
- Each destination has its own progress: changing, testing or removing one does not touch the others.
- A new bot sends only what arrives after it is saved; a new S3 and a new rclone remote send everything already in the folder.

**Several destinations on the same folder.** In each run, the bots deliver first, then the rclone remotes, the S3 destinations that copy and, last, the ones that keep. With an S3 in **Keep in S3**, the file only leaves the server after it is stored there and delivered by all the other destinations turned on that take that file, bots, rclone remotes and other S3 ones; while one of them has not delivered, the card of that S3 shows the **Waiting for another destination** line.

**The buttons on each card:**

| Button | What it does | Asks for the password |
|---|---|---|
| Test | Writes the test object to S3 or the test file to the rclone remote, or sends the test message through the bot, with what is saved. On an SFTP remote, it also stores the server key. It works with the destination turned off | No |
| Send now | Requests a run out of schedule. The panel starts in a moment, and the page does not wait for it: refresh to follow | No |
| Change | Opens the form with what is saved. A blank secret field keeps the saved one | Yes, to save |
| New with the same access | Opens the form of a new destination of the same type. A blank secret field copies the one of this destination, on the server | Yes, to save |
| Remove | Deletes the settings, the progress and the secrets of this destination, and only of it. What was already sent stays there, and no file on the server is deleted | Yes |

**Send one file right away.** Once a destination is saved, each file in the [Files](#arquivos) tab gets a button with its name, **Telegram**, **rclone** or **S3**, in the **⋯** (More actions) menu of the row, next to **Download**. The button sends that file to the destination at that moment, with what is saved.

1. Open the **Files** tab and enter the folder of the file.
2. In the **⋯** (More actions) menu of the file row, click **Telegram**, **rclone** or **S3**.
3. With more than one destination of that type ready, choose the **Destination that receives** on the next page and click **Send**.

**Expected result:** the page comes back to the same folder with the notice **Telegram bot: file sent**, **rclone remote: file sent** or **S3 storage: file sent**, with the name of the destination when it has one. When the send takes more than 20 seconds, the notice says it continues in the background, and the result appears in the Log tab. When it does not work, the notice gives the reason in one sentence.

- The button works for any file of the data, inside or outside the folder of the destination, and works with the destination turned off.
- The file is never deleted by this send, not even with S3 in **Keep in S3**, and what the runs send does not change: a file that has not gone yet keeps its turn.
- Through the bot, an empty file and one above the limit do not go, and the notice says why. Sending again a file that already went delivers another message to the chat; in S3 and in rclone, it writes over the same name.
- One send requested by the button at a time: while one has not finished, the next is refused with the notice to try again.
- Through rclone, the file goes to the folder on the remote with the same path it has inside the data. For an SFTP remote that has not been through **Test** yet, the button answers that the server key is missing.
- Only the administrator has the button, and it only appears for the type that has a destination saved with its secrets.

**What enters a run:**

- Regular files only. Symbolic links and everything whose name starts with a dot, file or folder, stay out.
- A file enters after two minutes without changing, so that what is still arriving does not leave half done. The **Send now** button respects this wait, and the card shows in the **Still arriving** line how many files were left for a later run.
- The bot does not wait the two minutes for a file the FTP server announced as finished, nor for one sent through the panel: that one goes within a few seconds. S3 and the rclone remote always wait.
- A file renamed or moved by FTP, and one copied straight onto the server, has no arrival notice: it waits the two minutes and, while it waits, holds the ones that arrived after it, so the order is not lost.
- The order is the order of arrival at the server. A failure at the destination ends the run, and the next one resumes from the same file: nothing is skipped or sent twice.
- In S3, the object name is the prefix plus the path of the file inside the data: `backups/router/config.rsc`, with the prefix `copies`, becomes `copies/backups/router/config.rsc`. In rclone, the rule is the same, with the folder on the remote in place of the prefix.
- A file that is renamed is sent again, under the new name. A folder that is renamed does not resend the files inside it.

When the last run stops before the end, the card shows the reason in one sentence. What each reason means and what to do is in [Troubleshooting](troubleshooting.md#destinos).

<a name="copia-do-sistema"></a>

**System copy to S3.** At the top of the tab, the **System copy** card sends the whole system to one of the saved S3 storages: the panel puts the folders `auth`, `dados`, `certs` and `painel` into a single file, encrypted with the public key of the copy. It is the same copy that [`scripts/backup.sh`](backup.md#fazer) writes to `BACKUP_DIR`, and `scripts/restaurar.sh` opens it with the private key: see [Copy in S3, by the panel](backup.md#no-s3). The card stays collapsed, with the title and the tag visible, and opens with a click on the title; it already comes open when there is a copy in progress, a copy that was not finished or secrets missing. Open, it offers **Configure** once there is an S3 with its secrets saved.

1. Click the title of the **System copy** card, to open it, and click **Configure**.
2. Choose the **S3 storage that receives it**.
3. Fill in the **Folder in the bucket**, which is only for the system copies: `copia-do-sistema` by default; blank is the root of the bucket.
4. In **Schedule**, type every how many days the copy is made, from 1 to 30, and the **Time of the schedule**, in server time. With `0`, the copy only goes by the button or by the terminal.
5. Type your password and click **Save**.
6. Back on the tab, open the card again and click **Copy and send now**.

**Expected result:** the tab comes back with the notice **System copy saved. The schedule applies from now on.**, and the card shows the destination, the bucket and the folder, the schedule and the tag **schedule on** or **button only**. After the button, the notice is **System copy requested: it runs in the background. Refresh the screen to follow it.** While the copy runs, the card has the tag **in progress** and the **Now** line, with the size and the parts already sent; at the end, the **Last copy** line brings the date, the size, the number of files and the name of the object.

- Each copy is two objects in the chosen folder: `<STACK_NAME>-AAAAMMDD-HHMMSS.tar.gz.age` and its `.sha256`, with the sum the restore checks.
- The panel only sends. No old copy is deleted: they pile up in the bucket, and how long each one stays is up to the expiration rule of the bucket itself.
- The copy uses the address, the bucket and the keys of the chosen S3, and works with that destination turned off. Its folder is the one of the copy form, not the prefix of the destination.
- The `.env` and the secrets of the installation do not go in, nor those of the destinations: keep them apart, with the private key of the copy, as in [Keeping the `.env` and the secrets](backup.md#segredos).
- One copy at a time: with one in progress, the button leaves the card, and another request is refused with the reason.
- The copy runs in the background, with the lowest priority, within the processor limit of the panel. The time grows with the size of the data: set the schedule to the hour of least use.
- A file that changes while it is read goes in as it was read, and the card says how many changed: it is the one of an upload in progress, which may be incomplete in the copy.
- When the copy stops before the end, no object stays in the destination, and the card shows **The last copy, from (date), was not completed**, with the reason in one sentence. The schedule tries again on the next day, at the same time.
- A copy made by the button or by the terminal counts for the schedule: the next one goes when the last one that worked completes the saved days.
- Removing the S3 that receives the copy leaves the copy without a destination, and its schedule stops: the removal screen warns first, and the card goes back to **not configured**.
- Only the administrator has the card, the form and the button.

From the terminal, the state of the copy and a copy right away, which only returns when it ends:

```bash
docker compose exec painel python3 /opt/painel/servidor.py --copia
docker compose exec painel python3 /opt/painel/servidor.py --copia enviar
```

**Expected result:** the first shows `cópia do sistema: s3 (<bucket>/<pasta>); a cada 1 dia(s), às 03:00` and the line `última cópia:`, or `nenhuma cópia ainda` (no copy yet). The second ends with `cópia do sistema: s3:<bucket>/<pasta>/<objeto>; <n> bytes em <n> parte(s); <n> arquivo(s), 0 mudaram durante a leitura, 0 de fora (soquete, fila ou dispositivo); sha256 <soma>` and exits with `0`. When the copy is not completed, the line is `cópia do sistema: falhou: <motivo>; nenhum objeto ficou no destino` (it failed; no object stayed in the destination), and the exit is `1`.

**Where the secrets are kept.** The keys of each S3, the access of each rclone remote and the token and the chat of each bot stay on the server, one per file, in the `destinos` folder of `SECRETS_DIR`, and never go back to the screen, to the Log or to the audit log. Like the other secrets of the installation, they are not part of the [backup](backup.md): after restoring a backup, the card shows the **secrets missing** tag and nothing is sent until they are saved again, in **Change**.

**S3 or WebDAV on the internal network with its own authority.** The panel only speaks HTTPS and checks the certificate of the service. If the certificate of your S3 or of your WebDAV server was issued by an authority of the network itself, hand its certificate to the panel, in PEM:

```bash
docker compose exec -T painel sh -c 'cat > /painel/destinos/ca.pem' < network-authority.pem
```

**Expected result:** the command returns with no message, and the next **Test** already accepts the certificate, with nothing restarted.

**Turn everything off.** With [`PAINEL_DESTINOS=nao`](configuration.md#painel) in the `.env` and a `./deploy.sh`, the tab leaves the menu, no run happens and the panel opens no connection to the outside. What was saved is kept and takes effect again with `sim`.

<details>
<summary>Technical detail — the outside destinations</summary>

- **Routes:** `GET /destinos` shows one card per destination; `GET` and `POST /destinos/s3`, `/destinos/rclone` and `/destinos/telegram` show and save the form of the type, and the `id` field says which destination: blank, the first of the type; `novo`, a new destination; or the name of an existing one. With `id=novo`, the `copiar` field takes the name of the destination the secrets left blank come from; `POST /destinos/testar` and `POST /destinos/agora` take the `destino` field, with the name of the destination; `GET /destinos/arquivo` takes `tipo` and `arquivo` and shows the choice of the destination, when the type has more than one ready; `POST /destinos/arquivo` takes `destino` and `arquivo`, the path inside the data; `GET` and `POST /destinos/remover` confirm and remove. Every `POST` carries the CSRF token of the session. Saving and removing also ask for `senha_atual`, the password of whoever is in the session: wrong or blank gets `403`, writes `admin_senha_atual_recusada` and counts as a sign-in error. Only an administrator has these routes: for the FTP user, they answer `404`.
- **Form:** a field outside the rule answers `400`, with the page back and what was typed, except the secrets, which are never returned. The folder must exist inside the data. The rclone form carries the `remoto` field, with the type, which only applies to a new destination, and the access fields, with `r_` in front of the name; because of the private key and the credential, it is the only route that accepts a body of up to 32 KiB, and the others stay at 8 KiB. A destination name outside the rule, of another type or with no settings answers `404`; a repeated destination answers `400`, and a new destination in a type that already has the 20 goes back to the list (`303`) with the notice, saving nothing.
- **Names:** the first destination of each type is called `s3`, `rclone` or `telegram`; the next ones, `s3-2` to `s3-20`, `rclone-2` to `rclone-20` and `telegram-2` to `telegram-20`. A new destination gets the lowest free name of the type, and the name of a removed destination becomes free again. The **Name** field of the form is only what the screen shows, with up to 40 characters: the files, the audit log and the terminal use the fixed name.
- **Who stores it:** the settings are in `DATA_DIR/painel/destinos/<destino>.conf` and the progress, in `<destino>.estado`; both are part of the backup. The progress also keeps the latest files sent and not sent by each destination, which the [Service](#servico) tab shows. The secrets are in `SECRETS_DIR/destinos`, with mode `0600` and the name of the destination in front: `<destino>-chave-de-acesso.txt` and `<destino>-chave-secreta.txt`, in S3; `<destino>-remoto.txt`, in rclone; and `<destino>-token.txt` and `<destino>-conversa.txt`, in the bot. The copy of access between two destinations happens in this folder, from file to file. It is the only secrets folder the panel writes to. Deleting one of these files on the server turns off the sending to that destination on the next run.
- **Who applies it:** [`destinos.py`](../../painel/destinos.py), in a thread of the panel itself, which collects the arrival notices every 2 s and checks every minute which destination is due. One run at a time, in this order: the bots, the rclone remotes, the S3 destinations that copy and, last, the ones that keep.
- **Announced arrival:** the [watcher](scripts.md#vigia) of the FTP server writes a notice in `/auth/chegadas`, a `0700` folder owned by root, for each upload Pure-FTPd logs as finished, and an upload through the panel announces directly. [`chegadas.py`](../../painel/chegadas.py) collects and deletes the notices, and 3 s after a new one the panel does a run of the bot. The notice does not choose what is sent: it only waives the wait of a file the run would find anyway, inside the folder of the destination. It is valid for 4 minutes in the panel, and the watcher deletes what nobody collected in 5. With the FTP user file in use at that instant, or with 2000 notices waiting, the watcher writes no notice, and the file goes after the two-minute wait. When the run of the bot leaves a file waiting, the panel comes back by itself about two minutes later. A run requested from the terminal does not use the notices.
- **One file only:** `POST /destinos/arquivo` opens the file with the same checks as the Files tab (`400`, `403` or `404` for a path outside the rule, a symbolic link, a folder or a file that does not exist) and sends it in a thread of its own. The page waits up to 20 s; after that, the send goes on by itself. It neither reads nor writes the progress of the runs. A file that changes during the send answers with the reason, to be repeated.
- **Panel way out:** [`saida.py`](../../painel/saida.py) is the only door through which the panel talks to anyone outside the stack. HTTPS only, with TLS 1.2 or newer and the certificate checked against the authorities of the image and against the one in `ca.pem`, when it exists. The name is resolved once, and the connection goes to the address that was checked. The panel does not go out to its own container, to a link-local, multicast or reserved address, and does not follow redirects. Each network operation has a 30 s deadline.
- **S3:** [`s3.py`](../../painel/s3.py) signs each request with signature version 4, with the SHA-256 of the body inside it. A file of up to 32 MiB goes in one request; above that, in parts of 16 MiB or more, and the multipart upload is aborted at the destination when it fails. The panel only writes: it does not read, list or delete anything in the bucket, and the key only needs `s3:PutObject` and `s3:AbortMultipartUpload`. The list of what may go out is in `s3.py` itself: writing one object, starting, sending and completing a multipart upload, and aborting a multipart upload that did not finish. Any other request is refused before it leaves the panel, whether it comes from the screen, from the routine or from the terminal. Writing again to the same key replaces the object: to keep what was there before, turn on versioning in the bucket. A file larger than 5 TiB counts as skipped.
- **rclone:** [`rclone.py`](../../painel/rclone.py) calls the `/usr/local/bin/rclone` binary of the image, with the version and the SHA-256 sum fixed in the `Dockerfile`; nothing is downloaded or updated at run time. Two rclone subcommands are used, and no other: `rcat`, which writes to the remote what it receives on standard input, and `obscure`, which encrypts the password for the remote file. Listing, downloading, moving, syncing and deleting are not in the list and are refused before a process exists, whether the request comes from the screen, from the schedule or from the terminal. The remote file is built from a closed list of 41 types, of the fields of each one and of the form of each value: what rclone has that is dangerous for whoever writes the configuration (a command to run, a file to read, a proxy, a certificate without checking, a remote that wraps another, a local folder) is not in the list. In some types the panel writes by itself what the administrator does not choose: TLS, in FTP; HTTPS in the transfers, in Mega; the size and the number of parts of the upload, where it is done in parts, to fit in the memory of the panel; and, in Azure Blob Storage and in Google Cloud Storage, that rclone neither checks nor creates the container or the bucket. The file is checked again at each read, by the same list and with those values: changed from outside, the destination is left without access and rclone is not called. rclone works on a copy of the file, in `/tmp/rclone`, with mode `0600`, deleted after each run; from it the panel only keeps the renewed token of the clouds and, in the SFTP test, the server key. The password goes in through the standard input of `obscure`, never on the command line, and the process list shows only the path of the copy and that of the file on the remote. One rclone at a time, with `GOMAXPROCS=2` and `GOMEMLIMIT=64MiB`, inside the limits of the panel container. In the 14 types in which the administrator chooses the server, the name is resolved first, and the panel does not call rclone for its own container nor for a link-local, multicast or reserved address; in the others, the address is that of the service itself, and, in Storj, it comes inside the access grant. Each network operation has a 30 s deadline, the whole test has 20 s, and an operation that fails is repeated up to three times within the same send. The rclone error text only serves to choose the reason, in one word: it may carry the server, the user and the path, and does not go to the screen, to the Log or to the audit log. In SFTP, rclone does not open a shell on the server nor ask it for the sum of the file.
- **Keep in S3:** the file is only deleted after the destination confirms it was stored, and only if it has not changed since it was sent. When another destination turned on takes the same file, bot, rclone remote or S3, the deletion waits for it. With that other one stopped, the files already stored wait in a queue of up to 20,000; once full, the S3 that keeps stops sending until the other one is back.
- **Telegram:** [`telegram.py`](../../painel/telegram.py) only calls `sendDocument` and `sendMessage`, always by `POST`, at the address in `PAINEL_TELEGRAM_API`; any other operation of the bot API, such as deleting a message, is refused before it leaves the panel. Between one send and the next there is a 3 s pause. When the API asks to slow down, the panel waits the requested time, up to 30 s, and repeats the send once. A file the API refuses for its size, even below `PAINEL_TELEGRAM_MAX_MB`, becomes a notice.
- **File the destination refuses:** a `4xx` answer that is not about permission, timeout (`408`) or rate (`429`), on the third consecutive run with the same file, leaves that file behind, so the following ones can go, and writes `destino_pulado`.
- **Series:** changing the address, the bucket, the prefix, the form of the address or the folder of S3, the folder of the bot, or the folder on the remote, the folder sent or the place of the access of the rclone remote, starts a new series, and the previous progress is forgotten. The same happens when the bot is turned off and on again: it then sends only what arrives from that point on. Changing the interval, the mode, the language or the secrets keeps the progress.
- **System copy:** `GET` and `POST /destinos/copia` show and save the form, with the current password, and `POST /destinos/copia/agora` is the button. The copy is made by [`copia.py`](../../painel/copia.py), in a separate process (`servidor.py --copia enviar`) and with the lowest priority: the screen, the schedule and the terminal start the same command, and a lock file ensures one copy at a time. The `tar` file of the four folders goes through `gzip` and `age` as a stream and leaves in a multipart upload: nothing unencrypted reaches the disk, and each part, already encrypted, is assembled in `DATA_DIR/painel/destinos` before leaving. The part has 16 MiB or more and grows with the disk in use, so that the copy fits in the number of parts of the protocol; without the size of one part plus 64 MiB free, the copy does not start. The panel receives only the public key of the copy, as a mounted secret, and the `certs` folder read-only: the private key does not reach the container. The list of users is read with the lock of whoever changes a user, waiting up to 30 seconds. A symbolic link goes in as a link; socket, queue and device stay out and are counted. The object is `<pasta>/<STACK_NAME>-AAAAMMDD-HHMMSS.tar.gz.age`, and the `.sha256` is written after it: only then the copy counts as made. On failure, the multipart upload is undone in the destination. The bucket key needs the same two permissions of the destinations, `s3:PutObject` and `s3:AbortMultipartUpload`. The settings stay in `DATA_DIR/painel/destinos/copia.conf` and the progress, in `copia.estado`, which does not go into the copy that is sent. The schedule checks every minute and makes one attempt per day, at the set time. On the terminal, the reason of the failure comes as a code: `sem_destino`, `segredo`, `chave`, `cifra`, `cadastro`, `espaco`, `profundo`, `disco`, `interno`, `soma` or the one of the request to the service, such as `http_500`.
- **Audit log of the system copy:** `copia_gravada`, with the administrator, the destination, the folder in the bucket, the days and the time; `copia_pedida`, with the administrator and the result of the button; `copia_enviada`, with the origin (`tela`, `rotina` or `terminal`), the destination, the object, the bytes, the parts, the files, those that changed and those left out; `copia_falhou`, with the origin, the reason and the parts sent until then; `copia_sem_destino`, when the S3 of the copy is removed. `copia_enviada` and `copia_falhou` have no address: the panel did it.
- **From the terminal:** `docker compose exec painel python3 /opt/painel/servidor.py --destinos` shows the state of each destination and the last run, with no secret; `--destinos enviar <destino>`, with the name the list shows, does the run right away and exits with `1` when it stops before the end; with `--sem-espera`, it does not wait for the two minutes of a file without changes. The output of these commands is in Portuguese.
- **Audit log:** `destino_gravado`, with the administrator, the destination, the state, the folder, the interval, the S3 mode or the type of the rclone remote (`remoto=`, and nothing else of the remote: no server, no user, no folder) and whether the secrets were replaced, kept or copied, with the source destination; `destino_teste`, with the result; `destino_pedido`; `destino_removido`; `destino_arquivo`, with the administrator, the destination, the file, the bytes and the result of the send requested by the button; `destino_enviado`, at each run that sent, deleted, warned about the limit or had a file refused, with the files, the bytes, the deleted ones, the ones above the bot limit, the skipped ones and the refused ones; `destino_falhou`, with the reason, when it changes; `destino_pulado`, with the file and the reason. The last three have no address: the panel did it. None carries a secret or text coming from the outside service.

</details>

---

<a name="servidor"></a>

## 📈 Server: containers and resources

The **Server** tab has two separate parts: the containers of this stack, each with what it uses against what was allocated to it, and the server it runs on. Only an administrator opens it. The cards arrange themselves by the width of the screen: each has at least 236 px and as many fit per row as the screen holds, from one on a phone to six on a 1920 px screen; those of the two parts have the same width. From 2080 px wide, which is also what you see when zooming out in the browser, the two parts stay side by side, in a single row of seven cards. On a screen 721 to 1279 px wide, the three containers stay one per row, with the measures side by side.

**Stack containers.** A line at the top adds up what was allocated to the three containers and what they use now, next to what the server has. Below, one card per container:

| In the card | What it shows | When it needs attention |
|---|---|---|
| State | Up or down, the name of the service in `compose.yaml` and how long the container has been up | Down |
| CPU | Cores in use against those allocated (`*_CPU_LIMIT`), with the share in % and the bar | Bar in another colour from 80% and from 95% |
| Memory | Memory in use against the allocated (`*_MEMORY_LIMIT`) | **Attention** from 80%; **Memory at the limit** from 95% |
| Processes | Processes now against the ceiling (`*_PIDS_LIMIT`) | Bar in another colour from 80% and from 95% |
| History | The CPU use in the last minutes, in % of what was allocated, with the peak written below | Informs only |
| CPU limit reached | Share of the period of the history in which the CPU quota of the container ran out: `never`, `less than 1% of the time` or the percentage. The counter of the control group (`nr_throttled`) runs since the start, adds every period of the quota in which it ran out (500 ms in the panel, 100 ms in the FTP and in nginx) and never goes back; the screen uses only how much it moved between the stored readings | Informs only: the start of the container and every heavier request use the whole quota for an instant. CPU is lacking when the percentage is large and does not go down: raise `*_CPU_LIMIT` |
| Killed for lack of memory | How many times the system killed a process of the container for lack of memory | **Attention** when it is not `never` |
| Own line | In the FTP server, the sign-in blocks in force; in the panel, the administrator sessions open; in the web front end, the validity of the certificate | Block in force or certificate near the end |

**Server resources.** The whole machine, and not only what the stack uses of it:

| Card | What it shows | When it needs attention |
|---|---|---|
| CPU | Use now, cores in use against those the server has, average of the last minute, load average (1, 5 and 15 minutes), how long the server has been on and the model | Average of the last minute at 80% or more; problem at 95% or more |
| Memory | In use against the total, available, cached and swap | Less than 15% available; problem with less than 5% |
| Disk | In use against the total of the disk where the data folder is, with the share of the FTP folders, the other data and the free space | Less than 15% free; problem with less than 5% |
| FTP network | Speed now, receiving and sending, the peak of the period, the total since the FTP service started and the errors and drops | Informs only |

- The network is only that of the FTP service: it is through it that the backups of the devices arrive. In the drawing, the solid line is what arrives and the dashed one, what leaves.
- The history covers up to the last 10 minutes, with one reading every 5 s. It stays in the memory of the panel and starts over when the panel restarts. Each drawing goes from zero to a little above the peak of the period, so that the line has shape even with low use; the peak is written below.
- The containers have no swap: the memory limit of each one is the real ceiling. The memory in use does not count the file cache the system releases when it needs to, as in `docker stats`.
- **Auto-refresh** redoes the reading every 10 s; **Stop refreshing** goes back to normal. The automatic refresh does not count as use of the panel: the session ends after the time of `PAINEL_SESSAO_MINUTOS` without action from whoever is on the screen.
- The **Overview** brings the summary in four measurements (CPU and memory of the server and of the containers), with the shortcut to this tab.

<details>
<summary>Technical detail — where the numbers come from</summary>

- **Server:** the panel reads `/proc/stat`, `/proc/meminfo`, `/proc/loadavg`, `/proc/uptime` and `/proc/cpuinfo`, which its container already sees. The disk is that of the `/data` folder.
- **Containers:** each container reads its own control group (`/sys/fs/cgroup`), every 5 s. The panel reads its own directly. The watcher of the ftp service publishes to `/auth/recursos.estado` (`0600`, owned by `root`) and nginx, to `/estado/recursos.estado` (`0600`, owned by its user), which is the only folder nginx writes to (`DATA_DIR/nginx/estado`, `0700`).
- **The published line:** twelve numbers: instant, instant at which the container started, milliseconds of the interval, microseconds of CPU spent in it, quota and period of the CPU limit, memory in use and limit, processes and limit, times the CPU limit held the container back and times memory ran out. Limit `0` means no limit.
- **When it publishes:** on the first two readings, and then when the use changes (1% of a core, 1 MiB of memory, processes or counters) or every minute. The writing is by rename. A reading more than 90 s old is not valid: the card shows **no reading**.
- **Network:** the one that reads the FTP's is the watcher of the ftp service, every 5 s, in `/proc/net/dev` of its container, and it publishes a line of seven numbers to `/auth/rede.estado` (`0600`): instant, interval, bytes received and sent in total and in the interval, and errors and drops. It writes with the lock of the user database, only when the counters change and once more when the traffic stops. A reading more than 12 s old means network stopped.
- **Reading without trust:** the panel opens each file without following symbolic links, does not wait for a file that is not regular, reads only the beginning and only accepts the right number of numbers. Anything else becomes **no reading** in the card, and nothing of the file goes to the screen.
- **What was not used:** no Docker socket, no extra server folder mounted and no script. The refresh is the `Refresh` header, which only goes out on `GET /servidor?auto=1`.
- **Session:** `GET /servidor?auto=1` does not renew the use time of the session. Without a session, the route sends to the sign-in; with the session of an FTP user, it answers `404` and writes `recusa_papel`.
- The version of the system kernel does not appear on the screen.

</details>

---

<a name="servico"></a>

## 📊 Service: what it holds and what it sends

The **Service** tab gathers on one screen what the service holds and what it sends out of the server: the accounts, the files and the size of each folder and, for each saved [destination](#destinos), what has already been sent, what was not and what is in the queue, with the names of the files. Only an administrator opens it. The screen only reads: nothing is sent, repeated or deleted by it.

**What the service holds.** Four measurements, each with the shortcut to where the detail is:

| Measurement | What it shows |
|---|---|
| Users | The FTP accounts, with how many there are of each [profile](#perfis) |
| Files | The files that are now in the folders of the users |
| Space used | What these folders take up and what is left free on the disk |
| Folders | How many user folders exist and the size of the largest |

**Sending to destinations.** A band adds up all the saved destinations, of any type and in any number:

| Measurement | What it counts |
|---|---|
| Destinations | How many are on and with the secrets in place, among the saved ones |
| Sent | The files and the size the destinations have already received. A file that went to three destinations counts three times |
| In the queue | What the destinations that are on still have to send |
| Not sent | What was left out: refused by the destination or outside what it accepts |

Below the band there is one card per destination, with its type, name and status, the same as on the Destinations tab:

| On the card | What it shows |
|---|---|
| Warning | When the last run stopped before the end, the reason. The next run resumes from the same file |
| Folder sent | The data folder linked to the destination |
| In the queue | How many files wait and their size. On a destination that is off or without the secrets, the queue appears with `on hold: the destination is not sending` and does not enter the sum of the band |
| Not sent | How many files were left out since the destination was turned on |
| Last run and total | The same lines as on the Destinations tab: when the last run was, what it did and what the destination has sent since it was turned on |
| **Next in the queue** | Up to 30 files of the queue, the ones that arrived first and leave first, with the size and the date |
| **Latest sent** | The last 30 files sent, from the newest to the oldest, with the size and the time of the sending |
| **Latest not sent** | The last 30 that were left out, each with the reason |

The three lists stay collapsed and open with a click; an empty list does not appear. With the [system copy](#copia-do-sistema) configured, it gets a card of its own, with the last copy and the one in progress.

**Not sent** are of two kinds: the file the destination refused in three runs in a row and the one that is outside what the destination accepts. The queue goes on without them.

| Reason on the screen | When it happens |
|---|---|
| The reason of the refusal, such as `the service answered with code 400` | The destination refused the file in three runs in a row; the reason of the last one stays. The list of reasons is in [Troubleshooting](troubleshooting.md#destinos) |
| `the file is larger than the service accepts` | File above the size the Telegram bot sends or the largest object the S3 keeps |
| `the file is empty, and the bot does not send an empty file` | File of 0 bytes in a folder linked to a Telegram bot |
| `the file name does not fit the destination` | Name longer than the destination keeps |

**Folder sizes.** The folder of each user, from the largest to the smallest, with how many accounts use it, the files, the space and the last upload. A folder that is inside another enters the count of the outer one. The name of the folder opens the Files tab on it.

- **No automatic refresh:** the numbers are those of the moment the screen opened, with the time at the end of it. Reload the page to read again.
- **Files and space** are valid for one minute, as on the Overview. In a folder too large to be read whole, the screen writes `or more`.
- **The queue** is what is in the folder of the destination and arrived after the last file it handled. A file that is still arriving counts too. The measurement of each folder is valid for 20 s; in a folder that is too large, it stops before the end and the screen writes `at least`, or `not measured just now` when the time of the screen runs out before that folder.
- **The lists keep the last 30** of each destination, and the numbers count since the destination was turned on. In an installation updated from a version before `1.15.0`, the lists and the count of not sent start empty and fill up with the following runs; the total sent stays as it was.
- **A file sent one by one**, with the destination button of the Files tab, does not enter the lists or the sums.
- **Nothing of the access appears:** no address, no bucket, no key, no token, no chat, and no server or path of the remote. The screen shows the type and the name the administrator gave to the destination, the data folder and the names of the files.
- With `PAINEL_DESTINOS=nao`, the tab stays, only with what the service holds and the folder sizes, and the band leaves the Overview.
- The **Overview** carries the summary in four measurements (destinations on, sent, in the queue and not sent), with the shortcut to this tab, when there is a saved destination.

<details>
<summary>Technical detail — where the numbers come from</summary>

- **Route:** `GET /servico`, only in the table of the administrator. Without a session, it sends to the sign-in; with the session of an FTP user, it answers `404` and writes `recusa_papel`. There is no `POST /servico`: the screen has no form of its own.
- **What the screen reads:** the user database of the FTP, the data folders and the `<destino>.estado` of each destination. Opening the screen calls no destination and writes nothing.
- **Lists:** at each file handled, the run keeps in `<destino>.estado` the moment, the path and the size, in `historico.enviados` or, with the code of the reason, in `historico.recusados`, and adds the not sent in `total.recusados`. Each list keeps the last 30. A file that changes or leaves the server in the middle of the sending enters none: the new version goes in another run.
- **Queue:** the panel walks the folder of the destination and counts what comes after its mark, the last file handled. One reading per folder serves all its destinations, with 2 s and 50 000 files of ceiling per folder and 6 s for all the folders of the screen; on the Overview, 1 s. The measurement stays in the memory of the panel for 20 s, while the marks are the same.
- **Reason:** the progress keeps a code (`http_400`, `limite`, `vazio`, `nome`), and the screen writes its sentence in the language of whoever is in the session. The answer of the service and the error log of rclone are neither kept nor shown.
- **File names** come out escaped, as on every screen of the panel.
- **Old progress:** the `.estado` written by an earlier version stays valid; the new keys enter on the first run.

</details>

---

<a name="administradores"></a>

## 🛡️ Panel administrators

Each person who administers the panel has their **own user name and password**. All have the same access, and what each one does stays in the Log tab with the name of who did it. The first administrator is born at installation, with the name in `PAINEL_ADMIN_USER`; the others are created in the Users tab, with the **Administrator** profile. The administrators stay at the top of the list of that tab, with the actions on the row of each one.

| I want to | Where | What happens |
|---|---|---|
| Create an administrator | Users ➜ **New user**, with the **Administrator** profile | Creates the account. The folder and TLS fields leave the screen, and that of your current password comes in. With the password blank, the panel generates a strong password and shows it **only once** |
| Change the password, mine or another's | Users ➜ **Change password**, on the row of the administrator | The old password stops working right away and the other sessions of that administrator are ended |
| Change the name, mine or another's | Users ➜ **Change name**, in the **⋯** (More actions) menu of the row of the administrator | The sign-in becomes by the new name; the password stays the same |
| Remove an administrator | Users ➜ **Remove**, in the **⋯** (More actions) menu of the row of the administrator | The account goes away and its sessions are ended |

**Expected result:** the list comes back with the notice of the change (`Administrator created.`, `Password changed.`, `Name changed.` or `Administrator removed.`, with the notice of the sessions closed) and the new administrator signs in right after, without restarting anything.

Rules:

- **Every change asks for your current password**, that of whoever is using the panel, in the **Your current password** field. A browser left open is not enough to create an administrator nor to change the password of another.
- Name with lowercase letters, numbers, `_` and `-`, starting with a letter or `_`, up to 32 characters. Password with at least 12 characters.
- **Nobody removes their own account:** the Remove button only appears on the accounts of the others. That way there is always one administrator left.
- Up to 20 administrators.
- Changing the name of the first administrator through the panel does not touch the `.env`: `PAINEL_ADMIN_USER` is only used while no administrator exists.

<details>
<summary>Technical detail — where the administrators are kept</summary>

- **File:** `DATA_DIR/painel/administradores` (`/painel/administradores` in the container), `0600`, owned by `root`, one line `nome:hash` per administrator. Only the `scrypt` hash is written; the password in text stays nowhere.
- **First startup:** with no administrator in the file, the panel creates the one in `PAINEL_ADMIN_USER` with the hash of the secret `painel_admin_inicial_senha_hash` and records `admin_inicial_criado`. After that, the file rules.
- **Installation earlier than `0.22.0`:** at the first startup after the update, the panel creates the administrator `admin` (or the name in `PAINEL_ADMIN_USER`) with the same password that was already valid.
- **Writing:** the panel writes a file alongside and swaps it at once, one change at a time: a crash in the middle does not leave the panel without an administrator.
- **Current password refused:** it answers `403`, records `admin_senha_atual_recusada` and counts in the same limit as the sign-in screen: five refusals in 15 minutes block the address (`429`).
- **Sessions:** the password change, the name change and the removal end the sessions of the administrator changed. When the change is on one's own account, the session in use goes on and the others drop.
- **Backup copy:** the file goes into the copy of `scripts/backup.sh`, together with the rest of `painel/`, and comes back in the restore: see [Backup and restore](backup.md#restaurar).

</details>

---

<a name="segundo-fator"></a>

## 📱 Second factor at sign-in

Every account that signs in to the panel goes through the password **and** the six-digit code that an authenticator app shows on the phone. Whoever finds out the password does not get in without the device. Any time-based code (TOTP) app works, such as Google Authenticator and Microsoft Authenticator.

- **Only in the web panel.** FTP does not change: the devices keep signing in with user and password.
- **Required for every account of the panel**, administrator and FTP user. It is the default, set in `PAINEL_SEGUNDO_FATOR_OBRIGATORIO`: see [Configuration](configuration.md).
- **Whoever has not set it up yet does it at sign-in**, right after the password. The panel only opens after the first right code.
- **Each account has its own key**, which stays in the device of who signs in. The administrator turns off the second factor of any account and does not see the key of any of them.

| I want to | Where | What happens |
|---|---|---|
| Set mine up | Sign-in screen, after user and password | The **Set up the second factor** screen shows the QR code and the key. Read it with the app and type the code it shows |
| Sign in after the setup | Sign-in screen | After user and password, the **Verification code** screen asks for the code from the app |
| Change device or app | Users ➜ **Second factor**, in the **⋯** (More actions) menu of the row of the account | Asks for the password of who is in the panel. The key is deleted and, at the next sign-in, the account sets up again, with a new key |
| See who has set it up | Users: in the row of the administrator, `second factor on` or `sets up the second factor at the next sign-in`; in the row of the FTP user, the **Second factor** button appears for who has set it up | The Security tab, item **Second factor**, lists the administrators who have not set it up yet |

**Setting it up, step by step:**

1. On the sign-in screen, type user and password. The panel opens the **Set up the second factor** screen.
2. In the authenticator app, add an account and read the QR code on the screen. Without a camera, choose to type the key, of the time-based kind, and copy the one shown below the code.
3. Type in **Code from the app** the six digits the app shows.
4. Click **Set up and sign in**.

**Expected result:** the panel opens, on the Overview for the administrator and on My files for the FTP user. At the following sign-in, after user and password, the panel asks for the code.

> ⚠️ The key appears only on that screen, until it is confirmed. Whoever has it generates your codes: do not keep it in a photo or in a message. Without the right code, nothing is saved; whoever goes back to user and password gets a new key.

**Signing in:** type user and password as always. The next screen asks for the code; type the one the app shows at that moment and click **Confirm**. The panel only opens after the right code.

**I lost or replaced the device:** ask an administrator to turn off the second factor of your account, in Users ➜ **Second factor**, in the **⋯** (More actions) menu of its row. At the following sign-in, the panel asks for the setup again. Without another administrator, whoever has access to the server turns it off from the terminal:

```bash
docker compose exec painel python3 /opt/painel/servidor.py --segundo-fator desligar NAME
```

```text
NAME: segundo fator desligado
```

For the FTP user, the name takes `ftp.` in front: `--segundo-fator desligar ftp.NAME`. The same command, without `desligar NAME`, shows the situation of each administrator and the FTP users who have already set it up.

> ⚠️ Lost or stolen device: change the password of the account too. Between the turning off and the new setup, whoever knows the password sets up the app in place of the owner.

**Without the requirement (`PAINEL_SEGUNDO_FATOR_OBRIGATORIO=nao`):** the second factor becomes the choice of each administrator, and the FTP user signs in with user and password only.

| I want to | Where | What happens |
|---|---|---|
| Turn mine on | Users ➜ **Second factor**, in the **⋯** (More actions) menu of my row | The panel shows the QR code and the key. Read it with the app and confirm with the code it shows and your password |
| Turn off mine or someone else's | Users ➜ **Second factor**, in the **⋯** (More actions) menu of the row of the account | Asks for your password. The key is deleted and the account goes back to signing in with user and password only |
| See who is without it | Users, in the row of each administrator, or Security tab, item **Second factor of the administrators** | `second factor on` or `no second factor` |

Whoever already had the second factor keeps it when the value of the variable changes, in both directions: the saved key does not change.

Rules:

- **Setting up at sign-in asks for the password and the first code**, which proves that the app read the key. **Turning on and off in the panel ask for the current password** of who is using the panel.
- **Any administrator turns off the second factor of any account**, of an administrator or of an FTP user. Nobody sets it up for someone else: the key only appears to who is signing in.
- **The FTP user does not reach any second factor screen of the administration**, nor the key of another account.
- **Each code is valid once** and for about 30 seconds. The panel also accepts the previous code and the next one, for a clock that is slightly off.
- **A wrong code at sign-in counts as a sign-in error:** five errors in a row send back to user and password, and the errors add up to the blocking of the address, like the password ones. Ten refused codes for the same account in 15 minutes pause its checking, from any address.
- **A wrong code in the setup does not count as a sign-in error:** the key is on the screen of who is typing and nothing has been saved yet.
- **The right password is not enough to reset the count** of errors of the address: that only happens after the code is accepted.
- **Changing the name** of the administrator takes the second factor along. **Removing** the administrator or the FTP user deletes their key; a user created later with the same name sets up from scratch.
- **The server clock and the phone clock must be right.** With more than a minute of difference, the code is refused.

<details>
<summary>Technical detail — how the second factor works</summary>

- **Standard:** TOTP (RFC 6238) with SHA-1, six digits and a 30-second step, what authenticator apps read. The key has 160 bits, drawn by the panel. The QR code is drawn by the panel itself, in SVG, with no outside library and no JavaScript ([`qr.py`](../../painel/qr.py)).
- **Where it stays:** the list of who has the second factor on stays in `DATA_DIR/painel/segundo-fator`, with the panel data. The key of each account stays in `.secrets/segundo-fator/`, outside Git and the image: `<name>.txt` for the administrator and `ftp.<name>.txt` for the FTP user, both with mode `0600`. The dot does not fit in any name, and so the two accounts are never mixed up, not even when they have the same name. See [Secrets](secrets.md#o-que-fica).
- **Backup:** the list goes into the `scripts/backup.sh` copy; the keys do not. With the copy restored on a server without the keys, the account with the second factor on **does not sign in** (`503`, event `entrada_fator_sem_segredo`) until someone turns its factor off: the missing key closes the sign-in, it does not open it, and the account gets no new setup while it is on the list. See [Backup and restore](backup.md#segredos).
- **Two-step sign-in:** with the right password, the panel does not open a session. It keeps the wait in memory, tied to the source address, and hands over the cookie `__Host-etapa` (`Secure`, `HttpOnly`, `SameSite=Strict`), which only serves the code screen or the setup screen, never both. The wait for the code lasts 5 minutes; the one for the setup, 10. The session is born after the code is accepted.
- **Setup at sign-in:** the key is drawn when the password matches and stays only in the memory of the wait; the screen opened again shows the same one. It is only saved with the first right code, and only for an account that has no second factor yet: with two sign-ins of the same account open, the one that sets up first wins, and the other goes back to user and password. After the setup, the other sessions of the account are closed.
- **Routes:** `GET` and `POST /entrar/codigo` for the sign-in code and `GET` and `POST /entrar/cadastro` for the setup; `GET /administradores/fator?admin=<name>` for the screen to turn on or off, `POST /administradores/fator/ligar` and `POST /administradores/fator/desligar`; `GET /usuarios/fator?usuario=<name>` and `POST /usuarios/fator/desligar` for the one of the FTP user. The administration ones carry the CSRF token of the session, and the FTP user gets `404` on all of them.
- **Turn-on screen** (without the requirement): the key shown waits for the first code for 10 minutes, kept only in the memory of the session; the screen opened again shows the same one. After that time, the panel draws another.
- **Responses:** code refused at sign-in, `401`; checking paused or address with too many attempts, `429`; code that does not match in the setup or on the turn-on screen, `400`; second factor of another administrator that is off, opened to turn on, `409`.
- **Panel restart:** the waits, the count of refused codes and the mark of the last code used stay in memory and start over. Whoever was on the code screen or on the setup screen types user and password again.
- **Audit:** `entrada_senha_ok` (with `admin=` or `usuario=`), `entrada_codigo_recusado`, `entrada_fator_sem_segredo`, `fator_cadastrado_na_entrada`, `admin_fator_ligado`, `admin_fator_desligado`, `usuario_fator_desligado` and `admin_fator_desligado_no_host`: see [Audit](#auditoria). Neither the key nor the typed code is recorded.

</details>

---

<a name="senha"></a>

## 🔑 Recover access

Lost the password and there is no other administrator to change it through the panel? Whoever has access to the server sets a new one, from the host. There is no recovery through the browser.

| I want to | Command |
|---|---|
| New password for the first administrator (`PAINEL_ADMIN_USER`) | `./scripts/painel-senha.sh --gerar` (shows it only once) |
| Choose the password, instead of generating | `./scripts/painel-senha.sh` (asks twice) |
| New password for another administrator | `./scripts/painel-senha.sh --usuario NAME --gerar` |
| Create an administrator from the host | the same command, with a `NAME` that does not exist yet |
| Turn off the second factor of who lost the device | `docker compose exec painel python3 /opt/painel/servidor.py --segundo-fator desligar NAME` (FTP user: `ftp.NAME`) |

**Expected result:**

```text
Administrador admin com a senha trocada; painel reiniciado e sessões abertas encerradas.
```

After that, the old password is refused and whoever was inside the panel goes back to the sign-in screen. When the administrator is the one in `PAINEL_ADMIN_USER`, the file `.secrets/painel-admin-inicial-senha.txt` (the initial password in text) is deleted. Detail in [Scripts](scripts.md#painel-senha) and [Secrets](secrets.md#senha-do-painel).

The new password does not turn off the second factor: the account that had it keeps asking for the code. Without the device, turn it off with the command in the last row of the table, which restarts nothing: see [Second factor at sign-in](#segundo-fator).

> ⚠️ The script restarts the panel, and nginx with it: the panel stays a few seconds down and all the administrators sign in again.

---

<a name="certificado"></a>

## 🔏 Panel certificate

At the first startup the panel generates a **self-signed** certificate, valid for `localhost`, `127.0.0.1`, the `PAINEL_BIND_IP` and the `PAINEL_CERT_CN`. It is redone by itself when these addresses change or when fewer than 30 days are left before it expires.

To use a certificate from your internal certificate authority:

```bash
install -m 0644 certificado.pem "$DATA_DIR/painel/tls/painel-cert.pem"
install -m 0600 chave.pem       "$DATA_DIR/painel/tls/painel-key.pem"
rm "$DATA_DIR/painel/tls/painel-san.txt"      # sem este arquivo, a stack não refaz o certificado
docker compose restart painel
```

**Expected result:** the browser opens the panel without a warning and the Security tab shows the validity and the fingerprint of the new certificate. The restart of the panel takes the certificate to nginx and restarts nginx with it: the panel stays a few seconds down.

`DATA_DIR/painel` belongs to `root`: run the commands with `sudo`, replacing `$DATA_DIR` with the value in your `.env`.

---

<a name="rede-interna"></a>

## 🌐 Open to the internal network

By default the panel only answers on the server itself. To open it through the management network, adjust the `.env` and run `deploy.sh` again:

| Variable | Change to |
|---|---|
| `PAINEL_BIND_IP` | the **private** IP of the server on the management network (`0.0.0.0` is always refused; a public IP, only with its [own option](security.md#ip-publico)) |
| `PAINEL_REDES_PERMITIDAS` | only the internal networks from which the panel is administered, for example `10.10.0.0/24` |
| `PAINEL_CERT_CN` | the internal name by which the panel is opened, if there is one (the `PAINEL_BIND_IP` already goes into the certificate) |

Then, **open the panel port in the host firewall only to the management network**: [private network and firewall](security.md#rede-privada).

**Expected result:** from a machine on the management network, `https://<PAINEL_BIND_IP>:8443` opens the sign-in screen; from any other network, the port does not answer.

All the variables in [Configuration](configuration.md#painel).

<details>
<summary>Technical detail — the address the panel sees</summary>

nginx sits behind the Docker NAT. A client from the internal network arrives with its own IP; an access made **from the server itself** arrives with the IP of the gateway of the Compose network (`172.29.1.1` in the default subnet `172.29.1.0/29`). Both cases are covered by the default list of `PAINEL_REDES_PERMITIDAS`. When restricting the list to a single network, include the Compose subnet (`FTP_SUBNET`) if you want to keep opening the panel from inside the server.

nginx hands the address it saw to the panel in the `X-Real-IP` header, always overwritten by it: whatever the client sends in that header, or in `X-Forwarded-For`, is discarded. It is this address that counts for the session, for the block by wrong password and for the audit log.

The list is applied twice: by nginx, before the request reaches the panel, and by the panel, before any screen. In front of both is the host firewall, which the stack neither sees nor changes.

</details>

---

<a name="marca"></a>

## 🎨 Panel brand

The panel shows the ALL-SAFE logo in four places and the authorship in one:

| Where | What appears | File |
|---|---|---|
| Browser tab and bookmarks | Icon | `favicon.ico`, `icone-32.png` and `icone-192.png` |
| Shortcut on the phone's home screen | Icon | `apple-touch-icon.png` |
| Menu of every screen | Symbol, next to the name | `simbolo-64.png` |
| Sign-in screen | Full logo | `logo-320.png` |
| Footer of every screen | `Developed by allsafe.inf.br`, with the address of the site and that of GitHub | text of the panel |

The six files are in [`web/marca/`](../../web/marca/) and are served by nginx.

> ⚠️ **Contract or sale to third parties:** whoever uses the stack for themselves may keep the logo and the icon. Whoever delivers it under a contract or sells it to third parties removes or replaces both. It is the only request from ALL-SAFE, explained in [ALL-SAFE trademark](../../TRADEMARK.md).

**Replace the logo and the icon:**

1. Replace the two artworks in [`web/marca/fonte/`](../../web/marca/fonte/), keeping the names: `allsafe-logo-2048.png` (full logo) and `allsafe-simbolo-512.png` (symbol only). Use a square PNG, preferably with a transparent background.
2. Generate the six files:

   ```bash
   ./scripts/gerar-marca.sh
   ```

3. Reapply the stack:

   ```bash
   ./deploy.sh
   ```

**Expected result:** the script lists the six files, with the size of each one, and ends with `Marca gerada em web/marca/. Rode ./deploy.sh para o painel passar a usar.` After `deploy.sh`, the sign-in screen shows the new logo. If the browser tab keeps the old icon, see [Troubleshooting](troubleshooting.md#painel).

The line `Developed by allsafe.inf.br` stays in the footer of every screen, with any logo: it is kept in every copy, for own use or sold.

<details>
<summary>Technical detail — how the brand is served</summary>

- **Without ImageMagick:** `gerar-marca.sh` needs it only on the computer of whoever replaces the logo. Replacing the six files of `web/marca/` directly, with the same names and sizes, also works: the table is in [Scripts](scripts.md#gerar-marca).
- **Light plate:** the artwork is dark and the panel has a dark background; the script puts the artwork on a light plate with rounded corners, without changing its colours. `MARCA_PLACA='#rrggbb'` changes the colour of the plate.
- **Only the six names exist:** nginx serves `/favicon.ico` and the five PNGs of `/marca/`, read-only, with the security headers of [`nginx/cabecalhos.conf`](../../nginx/cabecalhos.conf) and `Cache-Control: no-cache`. Any other name, the listing of the folder and the source artworks are not served, and the source artworks do not even go into the image.
- **No outside content:** the panel keeps `img-src 'self'`: it only loads images from its own address. The two links in the footer open in another tab with `rel="noopener noreferrer"`, and `Referrer-Policy: same-origin` does not pass the address of the panel on to the destination site.
- **Check:** `./scripts/validate.sh` refuses the folder without one of the six files, or with a file that is neither PNG nor ICO.

</details>

---

<a name="como-decide"></a>

## 🔄 How the panel decides

Each request goes through three checks before changing anything: the source network (nginx), the user and the password, with the code from the authenticator app of the account, and the origin and the token of the form (panel). The download of a file goes through the first two and through the check of the requested path. The administrator's password is checked by the panel; that of the FTP user, by the FTP server. The first flowchart goes from opening the page to the session; the second shows what happens with each request of the session.

<details>
<summary>Flowcharts of the panel, with the written sequence — click to expand</summary>

<!-- diagrama: diagrams/panel-flowchart.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    subgraph QUEM["Who uses it"]
        usuario@{ shape: person, label: "User<br>browser,<br>internal network" }
    end
    subgraph FRENTE["Web front end"]
        nginx@{ shape: rect, label: "nginx<br>allsafe-ftp-nginx, HTTPS" }
        rede@{ shape: diam, label: "allowed network<br>and within the limit?" }
    end
    subgraph ENTRADA["Sign-in"]
        painel@{ shape: rect, label: "Web panel<br>allsafe-ftp-painel, Unix socket" }
        senha@{ shape: diam, label: "user and password<br>match?" }
        fator@{ shape: diam, label: "account already has<br>a second factor?" }
        cadastro@{ shape: rect, label: "second factor setup<br>QR code and new key" }
        codigo@{ shape: diam, label: "code from the app<br>matches?" }
    end
    subgraph SESSAO["Session"]
        sessao@{ shape: rect, label: "4 h session<br>cookie and CSRF token" }
        pedidos@{ shape: subproc, label: "session requests<br>requests flowchart" }
    end
    subgraph RESULTADO["Result"]
        atendido@{ shape: stadium, label: "request served" }
        recusa@{ shape: stadium, label: "request refused" }
    end

    usuario -- "1 · opens https, TCP 8443" --> nginx
    nginx -- "2 · checks the source and the request rate" --> rede
    rede -- "3a · yes: forwards through the Unix socket" --> painel
    rede -- "3b · no: 403 or 429" --> recusa
    painel -- "4 · asks for user and password and checks" --> senha
    senha -- "5a · yes: checks whether the account already has a second factor" --> fator
    senha -- "5b · no: 5 errors block the address" --> recusa
    fator -- "6a · yes: asks for the six-digit code" --> codigo
    fator -- "6b · no, and it is required: shows the key" --> cadastro
    fator -- "6c · no, and it is not required: opens the session" --> sessao
    cadastro -- "7 · asks for the first code from the app" --> codigo
    codigo -- "8a · yes: opens the session" --> sessao
    codigo -- "8b · no: 5 errors end the wait" --> recusa
    sessao -- "9 · every request goes through the checks" --> pedidos
    pedidos -- "10a · accepted" --> atendido
    pedidos -- "10b · refused" --> recusa
```

<sub>Level 2 · Flowchart · [source](diagrams/)</sub>

| No. | From ➜ To | What happens |
|---|---|---|
| 1 | User ➜ nginx | The browser opens `https://<address>:8443`; HTTPS only, with TLS 1.2 or 1.3, in HTTP/2 when the browser accepts it |
| 2 | nginx ➜ allowed network and within the limit? | The source address is compared with `PAINEL_REDES_PERMITIDAS`, and the request, with the limits of rate, connections and size |
| 3a | allowed network and within the limit? ➜ Web panel | Yes: nginx forwards the request through the Unix socket, with the address of the client |
| 3b | allowed network and within the limit? ➜ request refused | No: `403` for an outside network, `429` for too many requests; the panel does not even receive the request |
| 4 | Web panel ➜ user and password match? | The panel checks the network and the host name again, shows the sign-in screen, which asks for user and password, and checks what was typed |
| 5a | user and password match? ➜ account already has a second factor? | Yes: before opening the session, the panel checks whether the account, of an administrator or of an FTP user, already has the [second factor](#segundo-fator) set up |
| 5b | user and password match? ➜ request refused | No: `401`, without saying which of the two was wrong; five errors in 15 minutes block the address (`429`) |
| 6a | account already has a second factor? ➜ code from the app matches? | Yes: no session is opened. The panel keeps a 5-minute wait, tied to the address, and asks for the six-digit code of the authenticator app |
| 6b | account already has a second factor? ➜ second factor setup | No, and the second factor is required (`PAINEL_SEGUNDO_FATOR_OBRIGATORIO=sim`, the default): no session is opened. The panel draws a key, keeps a 10-minute wait, tied to the address, and shows the QR code and the key |
| 6c | account already has a second factor? ➜ 4 h session | No, and the second factor is not required: it opens the session with the password only, with cookie and CSRF token |
| 7 | second factor setup ➜ code from the app matches? | The account reads the key with the authenticator app and types the first code. The key is only saved if it matches |
| 8a | code from the app matches? ➜ 4 h session | Yes: it opens the session, with cookie and CSRF token. The administrator's reaches every tab; the FTP user's, only the My files screen. The same code does not work a second time |
| 8b | code from the app matches? ➜ request refused | No: at sign-in, `401`, and the error counts towards the blocking of the address; five errors end the wait and the sign-in starts again from the password. In the setup, `400`: nothing is saved and the same screen comes back |
| 9 | 4 h session ➜ session requests | Each request made with the session open goes through the checks of the requests flowchart, right below |
| 10a | session requests ➜ request served | Accepted: the user is ready on the FTP, the file is downloaded or the change is made |
| 10b | session requests ➜ request refused | Refused: nothing changes, and the refusal stays in the audit log |

**Support**

| Who | Uses | How |
|---|---|---|
| Web panel | administradores (`DATA_DIR/painel/administradores`) | compares the password typed with the administrator's `scrypt` hash, at each sign-in; a name that does not exist goes through the same calculation |
| Web panel | Pure-FTPd (`allsafe-ftp`, internal network of the stack) | it is not an administrator with that password and the sign-in of the FTP users is on: it signs in to the FTP server with the name and the password and leaves right after, in TLS with the certificate checked; the one that says whether the password is valid is the server |
| Web panel | segundo-fator (`.secrets/segundo-fator/`) | setup: saves the key of the account after the first right code. Sign-in: reads the key and computes the code of the moment, with one 30-second step of slack on each side |

**Session requests**

What the panel does with each request after the sign-in: the form that creates, edits or removes a user, and the folder or the file requested in the Files tab or on the My files screen.

<!-- diagrama: diagrams/panel-requests-flowchart.mmd -->
```mermaid
%%{init: {"theme": "dark"}}%%
flowchart LR
    subgraph SESSAO["Session"]
        painel@{ shape: rect, label: "Web panel<br>session open, CSRF token" }
        pedido@{ shape: diam, label: "origin and token<br>match?" }
        auditoria@{ shape: docs, label: "auditoria.log<br>DATA_DIR/painel" }
    end
    subgraph USUARIOS["FTP users"]
        cmd@{ shape: rect, label: "allsafe-ftp-user<br>pure-pw" }
        puredb@{ shape: cyl, label: "PureDB<br>DATA_DIR/auth" }
    end
    subgraph ARQUIVOS["Files"]
        caminho@{ shape: diam, label: "path inside<br>the data folder?" }
        dados@{ shape: lin-cyl, label: "DATA_DIR/dados<br>user folders" }
    end
    subgraph RESULTADO["Result"]
        fim@{ shape: stadium, label: "user ready on the FTP" }
        barrado@{ shape: stadium, label: "403<br>submission refused" }
        feito@{ shape: stadium, label: "file downloaded, uploaded<br>or change made" }
        recusa@{ shape: stadium, label: "request refused" }
    end

    painel -- "1 · submits a form, for a user or for files" --> pedido
    pedido -- "2a · yes, user: runs" --> cmd
    pedido -- "2b · yes, files: checks the path" --> caminho
    pedido -- "2c · no: from outside the panel or without a token" --> barrado
    cmd -- "3 · writes the user and creates the folder, if missing" --> puredb
    puredb -- "4 · valid at the next login, without restarting the FTP" --> fim
    painel -- "5 · in Files or in My files, opens a folder or downloads a file" --> caminho
    caminho -- "6a · yes: opens part by part, without following symbolic links" --> dados
    caminho -- "6b · no: 400, 403, 404 or 409" --> recusa
    dados -- "7 · delivers the file, writes the uploaded one, creates the folder, renames or deletes" --> feito
    painel -. "records every action" .-> auditoria
```

<sub>Level 2 · Flowchart · [source](diagrams/)</sub>

| No. | From ➜ To | What happens |
|---|---|---|
| 1 | Web panel ➜ origin and token match? | Every form submitted is checked twice: the origin has to be the panel itself and the CSRF token has to be that of the session. The user form, only the administrator has; those for files, the administrator and the FTP user, the latter according to their profile |
| 2a | origin and token match? ➜ `allsafe-ftp-user` | Yes, user form: the panel calls the command, with the password through standard input |
| 2b | origin and token match? ➜ path inside the data folder? | Yes, files form, from the Files tab or from the My files screen (upload a file, create a folder, rename or delete): it goes on to the path check |
| 2c | origin and token match? ➜ 403 | No: `403`, without changing anything, for the submission that did not come from the panel or that came without the session token |
| 3 | `allsafe-ftp-user` ➜ PureDB | The account is written in `DATA_DIR/auth`, with a lock for one change at a time, and the folder of the new user is created in `DATA_DIR/dados`, if it does not exist yet; the exemption from TLS of a user stays in `sem-tls.lista`, in the same folder as the database |
| 4 | PureDB ➜ user ready on the FTP | The FTP reads the database at each login: it is valid right away, without restarting |
| 5 | Web panel ➜ path inside the data folder? | In the Files tab, the administrator opens a folder or downloads a file; on the My files screen, the FTP user does the same, only in their folder. These requests carry no form, and the path is checked in the same way |
| 6a | path inside the data folder? ➜ `DATA_DIR/dados` | Yes: the panel opens each part of the path without following symbolic links, starting from the data folder, for the administrator, and from the folder of the record, for the FTP user |
| 6b | path inside the data folder? ➜ request refused | No: `400` for a path or a name that tries to leave the folder, `403` for a symbolic link, `404` for what does not exist, `409` for a name already in use |
| 7 | `DATA_DIR/dados` ➜ file downloaded, uploaded or change made | The file goes out as an attachment, in blocks; the uploaded file only gets a name in the folder after arriving whole, without replacing what exists; the new folder is born empty, owned by the user `ftpdata`; the file or the folder chosen is renamed or deleted |

**Support**

| Who | Uses | How |
|---|---|---|
| Web panel | `auditoria.log` (`DATA_DIR/painel`) | records every sign-in, refusal, download and change |

</details>

---

<a name="auditoria"></a>

## 📜 Audit log

Everything the panel does stays in `DATA_DIR/painel/auditoria.log` (`0600`, owned by `root`) and appears in the Log tab.

```text
2026-10-04T08:33:49-0300 ip=172.29.1.1 evento=usuario_criado admin=admin usuario=equip01 credencial=informada pasta=equip01
2026-10-04T08:33:47-0300 ip=172.29.1.1 evento=entrada_ok admin=admin
2026-10-04T08:33:46-0300 ip=172.29.1.1 evento=entrada_falha
```

| Event | When it happens |
|---|---|
| `painel_iniciado` | The panel started |
| `entrada_ok` · `entrada_falha` · `entrada_bloqueada` | Sign-in accepted, with the administrator (`admin=`) or the FTP user (`usuario=`) · wrong user or password, without the name typed, and with `conferencia=ftp_indisponivel` when the FTP server could not check the password · address blocked for too many errors |
| `entrada_senha_ok` · `entrada_codigo_recusado` · `entrada_fator_sem_segredo` | Sign-in with the [second factor](#segundo-fator), with `admin=` or `usuario=`: password accepted, waiting for the code or for the setup · code from the app refused · account turned on without the key on the server, which does not sign in |
| `fator_cadastrado_na_entrada` | Second factor set up at sign-in, by the account itself (`admin=` or `usuario=`), after the password and the first right code |
| `saida` | Someone clicked **Sign out**, administrator or FTP user |
| `sessao_encerrada` | The session of an FTP user ended before its time, with the user and the reason: `cadastro_alterado` (password or folder changed, user removed), `nome_de_administrador` or `acesso_desligado` |
| `recusa_papel` | An FTP user asked for an administration screen or form, or for an action their profile, or their permission on the granted folder, does not have; with the user, the path requested and the profile or the permission |
| `recusa_pasta` | An FTP user asked by the address for a folder that is not granted to them; with the user and the path requested |
| `pasta_liberada` · `pasta_retirada` | An administrator granted [another folder](#outras-pastas) to an FTP user or changed its permission, with the administrator, the user, the folder, the permission and the previous one (`-` when the folder is new to them) · took the folder away, with the permission they had |
| `usuario_criado` · `senha_trocada` · `pasta_trocada` · `usuario_removido` | Change of an FTP user, with the administrator who made it; the creation also carries the folder and the profile of the user, the change of folder, the new one and the previous one, and the removal, the folder, when it was deleted along with the user |
| `perfil_trocado` | Profile of an FTP user changed, with the administrator, the user, the new profile and the previous one |
| `limites_alterados` | Limits of an FTP user saved, with the administrator, the user and the value of each limit; `-` in what was left blank |
| `retencao_alterada` | Automatic cleanup of an FTP user saved or turned off, with the administrator, the user and the rule; `-` in what was left blank |
| `retencao_aplicada` · `retencao_falhou` | The automatic cleanup deleted old files, with the user, the folder, the files, the empty folders and the bytes that left, the errors and the rule · a run did not finish, with the reason. Without an address: the one who did it was the panel |
| `bloqueio_removido` | An administrator removed the block by attempts of a user on the FTP, with the administrator, the user and the number of addresses unblocked |
| `endereco_bloqueado` | The panel blocked the address that went over the limit of user and password errors, with the number of errors and the days |
| `endereco_bloqueado_manual` | An administrator blocked an address or a prefix by hand, through the Blocks tab, with the administrator, the address or the prefix and the days |
| `endereco_prazo` · `endereco_desbloqueado` | An administrator changed the period of the block of an address or of a prefix · released the block; with the administrator, the address or the prefix and, in the change, the days |
| `recusa_endereco` | Request from a blocked address, refused with `403` before any route |
| `tls_dispensado` · `tls_exigido` | An administrator exempted a user from TLS · required it again; with the administrator and the user |
| `pasta_criada` | Folder created through the Files tab or the My files screen, with who created it (administrator or FTP user) and the path |
| `item_renomeado` · `item_apagado` | File or folder renamed · deleted, through the Files tab, the My files screen or along with the user; with who did it (administrator or FTP user), the type and the path. The renamed one carries the path before and the path after; the deleted one, the number of items removed, `completo=nao` when the request stopped at the limit and `usuario=` when the folder left along with its owner |
| `arquivo_baixado` · `arquivo_interrompido` | Download through the Files tab or the My files screen, complete · cut before the end; with who downloaded, the path and the bytes delivered |
| `arquivo_enviado` · `envio_interrompido` | File uploaded through the panel, through the Files tab or the screen of the FTP user · upload that stopped before the end, with nothing written; with who uploaded, the path and the bytes |
| `recusa_envio` | FTP user who asked for the upload through the panel without having the permission, with the user and the profile |
| `destino_gravado` · `destino_removido` | An administrator saved the settings of a [destination](#destinos), S3, rclone remote or Telegram bot · removed the destination; with the administrator and the destination, and, when saving, the state, the folder, the interval, the S3 mode or the remote type and whether the secrets were replaced or kept |
| `destino_teste` · `destino_pedido` | An administrator clicked **Test**, with the result · **Send now**; with the administrator and the destination |
| `destino_arquivo` | An administrator sent a file to the destination with the button of the Files tab, with the administrator, the destination, the file, the bytes and the result |
| `destino_enviado` · `destino_falhou` · `destino_pulado` | A run sent, deleted, warned about the limit or had a file refused, with the destination and the counts · stopped before the end, with the reason, when it changes · left behind a file the destination refuses, with the file and the reason. No address: the panel did it |
| `copia_gravada` · `copia_pedida` · `copia_sem_destino` | An administrator saved the [system copy to S3](#copia-do-sistema), with the destination, the folder in the bucket, the days and the time · clicked **Copy and send now**, with the result · removed the S3 that received the copy |
| `copia_enviada` · `copia_falhou` | The system copy reached the S3, with the origin (`tela`, `rotina` or `terminal`), the destination, the object, the bytes, the parts and the files · stopped before the end, with the origin and the reason. No address: the panel did it |
| `admin_inicial_criado` | First start: the panel created the administrator of `PAINEL_ADMIN_USER` |
| `admin_criado` · `admin_senha_trocada` · `admin_renomeado` · `admin_removido` | Change of an administrator through the panel, with who made it and who was changed |
| `admin_fator_ligado` · `admin_fator_desligado` · `admin_fator_desligado_no_host` | Second factor turned on by the administrator themselves · turned off through the panel, with who made it (`admin=`) and whose it was (`alvo=`) · turned off from the server terminal |
| `usuario_fator_desligado` | Second factor of an FTP user turned off through the panel, with who made it (`admin=`) and whose it was (`usuario=`) |
| `admin_senha_atual_recusada` | Change of an administrator or deletion refused: the current password of whoever asked did not match; with the administrator and the path requested |
| `usuario_senha_atual_recusada` | Deletion refused on the My files screen: the FTP password of whoever asked did not match; with the user and the path requested |
| `admin_definido_no_host` | `scripts/painel-senha.sh` created an administrator or changed their password |
| `falha_comando` | `allsafe-ftp-user` returned an error, or the system refused to write, rename or delete an item |
| `recusa_csrf` · `recusa_origem` · `recusa_host` · `recusa_rede` | Request refused: without a token, from another origin, with an invalid host name or from a network that is not allowed |
| `recusa_caminho` | Files and Users tabs and My files screen: path or folder name that tries to leave the data folder or that goes through a symbolic link |

Whoever is outside the allowed networks is stopped earlier, by nginx: that refusal stays in its log (`docker compose logs nginx`), not here. `recusa_rede` only appears if such a request reaches the panel.

Password, token and cookie are **never** written. Neither is the name typed in a refused sign-in: it is common for the password to end up in that field by mistake. Neither is the content of the downloaded files. The transfers of the devices do not stay here: they are in the FTP log, in [Operation](operation.md#logs).

---

<a name="protecoes"></a>

## 🛡️ What protects the panel

| Layer | Protection |
|---|---|
| Web front end | nginx is the only published port of the panel; the panel answers only through a Unix socket and does not listen on a network port |
| Network | By default, bind only on a private IP and `PAINEL_REDES_PERMITIDAS` only with private networks, applied by nginx and checked again by the panel; `deploy.sh` and the two containers refuse the rest. With `REDE_PERMITIR_IP_PUBLICO=sim`, the panel shows the alert only to the administrator: in the menu, in the Security tab and in the footer |
| Transport | HTTPS only, TLS 1.2 or 1.3, in HTTP/2 or HTTP/1.1; plain HTTP gets `400` |
| Volume of requests | In nginx, per address: 20 requests per second (burst of 40), 16 connections, 16 KiB per request and 5 KiB per address or header, in HTTP/2 and in HTTP/1.1; what goes over that gets `429`, `413`, `414` or `400`, or has the HTTP/2 connection closed |
| Sign-in | User and password per administrator; password of at least 12 characters, kept only as a `scrypt` hash; the refusal does not say whether the error was in the user or in the password; five errors block the address for 15 minutes |
| Second factor | Required by default for every account of the panel, administrator and FTP user (`PAINEL_SEGUNDO_FATOR_OBRIGATORIO`): six-digit code from an authenticator app (TOTP), asked after the password and only in the web panel. Whoever has not set it up yet does it at sign-in. The right password does not open a session; each code is valid once; a wrong code counts as a sign-in error; the key stays in `.secrets/segundo-fator/`, outside the backup, and its absence closes the sign-in. See [Second factor at sign-in](#segundo-fator) |
| FTP user | Signs in with the FTP name and password, checked by the FTP server itself, and reaches only the My files screen, in the folder of the record, for what their profile allows, and the folders the administrator granted to them, each with its own permission, checked at each request; the administration screens answer `404`; the session ends when their record changes; `PAINEL_ACESSO_USUARIOS_FTP=nao` turns this sign-in off |
| Profiles | What each FTP user does is limited by their profile, applied by the file system of the server and not by the screen: Read only does not write, Upload neither deletes nor changes what has already arrived, Upload only neither lists nor downloads; the change of profile ends their session in the panel |
| Administrators | Every change of an administrator asks for the current password of whoever is making it; the administrator changed has their sessions ended; nobody removes their own account |
| Delete | Every deletion, of a file, of a folder or of the folder along with the user, asks for the confirmation box and the current password of whoever is deleting: a browser forgotten open does not delete a backup |
| Session | Cookie `__Host-sessao` with `Secure`, `HttpOnly` and `SameSite=Strict`, tied to the source address; it ends after 4 hours without use (`PAINEL_SESSAO_MINUTOS`) and, in any case, in 12 hours |
| Files | The Files tab reads, receives files, creates an empty folder, renames and deletes, and only inside `DATA_DIR/dados`: a path that tries to leave the folder is refused, a symbolic link is not followed, renaming does not move the item to another folder nor replace another one and asks for the password of whoever is in the session, like deleting, the folder of an FTP user only leaves along with the user, the file always goes out as an attachment and at most 8 downloads run at the same time, 2 per FTP user; a file uploaded through the panel never replaces another one, only gets a name after arriving whole, has a size ceiling and, for the FTP user, depends on the permission given by the administrator; the FTP user only does, inside their folder, what their profile allows |
| User folders | Each FTP user is confined (`chroot`) to the folder of the record; the folder chosen does not leave `DATA_DIR/dados` nor go through a symbolic link; a folder reached by more than one user appears marked as **shared** |
| Forms | CSRF token per session and check of `Origin`: the submission has to start from the panel itself; body limited to 8 KiB, except in the file upload, which has its own routes and the ceiling of `PAINEL_ENVIO_MAX_MB` |
| Language | The change is a form like the others, with token and `Origin`; the language cookie only carries `pt`, `en` or `es` and is not valid as a session; the return after the change only leads to a screen of the panel itself |
| Outside destinations | Only the administrator configures them, with the current password, and only the administrator sends a file with the button of the Files tab; the panel goes out by HTTPS only, with the certificate checked, or, through the rclone remote, by FTP with TLS, also with the certificate checked, by SSH with the server key checked, in SFTP, and by the encrypted protocol of the service itself, in Storj, and does not go to its own container nor to a reserved address; rclone only writes: listing, downloading, moving, syncing and deleting are refused before a process exists; the S3 keys, the access of the rclone remote, the bot token and the chat stay in `0600` files and never go back to the screen or to the audit log; the bot only sends: the panel does not read the chat nor accept a command; the system copy to S3 leaves encrypted with the public key, and the key that opens it does not reach the panel; `PAINEL_DESTINOS=nao` turns everything off |
| Browser | `Content-Security-Policy` with `default-src 'none'` and only `style`, `img`, `font` and `script` of the panel itself (no inline script, no inline `style`, no `data:` and nothing from outside), `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy: same-origin`, HSTS and `no-store`; the page loads nothing from outside |
| Containers | Read-only root, `cap_drop: ALL`, `no-new-privileges`, no Docker socket, limits of CPU, memory and processes; nginx runs without root and without any capability |

<details>
<summary>Technical detail — implementation</summary>

- **Code:** the modules of [`painel/`](../../painel/), only with the standard library of the Python 3.13 of Debian 13, listed [right below](#modulos); the appearance is in [`web/estilo.css`](../../web/estilo.css), the optional script in [`web/vidro.js`](../../web/vidro.js), the background in [`web/fundo/`](../../web/fundo/), the fonts in [`web/fontes/`](../../web/fontes/) and the logo and the icon in [`web/marca/`](../../web/marca/), which nginx delivers directly, without going through the panel, like [`web/robots.txt`](../../web/robots.txt). Each page points to the style with the mark of its content (`/estilo.css?v=` and the first 12 digits of the SHA-256 of the file, written when the panel image is built): a new style is a new address, and neither the browser nor a proxy on the way delivers the old one after an update. `/.well-known/security.txt` is put together by the panel, at each request, with the e-mail of `SEGURANCA_CONTATO_EMAIL`: [Configuration](configuration.md#contato-de-seguranca). `/vidro.js` carries its own mark the same way (`?v=`, written in `/opt/painel/VIDRO`). `vidro.js` is optional: it changes the theme at the moment of the click, remembers the collapsed bar, filters the search as you type and marks the selected row of the Files list; without it, everything works. The collapsed bar is kept in the browser `localStorage`, under the key `allsafe-nav`, and nothing else is stored. The movement of the circuit line of the background only turns on in Chromium on a machine with 4 cores and 4 GB or more and with no request for less motion, less transparency or more contrast. It is the only script, it belongs to the panel itself, it is not inline and it talks to no other address. The fonts are Inter and Inter Display, in a Latin subset, under the SIL Open Font License 1.1, with the license in [`web/fontes/OFL.txt`](../../web/fontes/OFL.txt) and, in the nginx image, in `/usr/share/doc/allsafe-ftp-stack/fontes-inter-OFL.txt`. There is no font or image from outside.
- **Image:** target `painel` of the [`Dockerfile`](../../Dockerfile), on the same base as the FTP (it brings `pure-pw` and `allsafe-ftp-user`). Image `PAINEL_IMAGE`, container `PAINEL_CONTAINER_NAME`.
- **Container entrypoint:** [`painel/entrypoint.sh`](../../painel/entrypoint.sh) refuses a password in a variable, checks `PAINEL_ADMIN_USER`, the private IP and networks, adjusts owner and mode of `/painel` and of the administrators file, generates the certificate, copies it to the nginx folder and runs the server.
- **Web front end:** target `nginx` of the [`Dockerfile`](../../Dockerfile), nginx 1.26 of Debian 13, configured by [`nginx/nginx.conf.modelo`](../../nginx/nginx.conf.modelo). With the browser, nginx speaks HTTP/2, or HTTP/1.1 if the browser does not ask for it, and keeps an idle connection for 60 seconds; with the panel, HTTP/1.1, one connection per request. The static files `/vidro.js`, `/fundo/claro.jpg`, `/fundo/escuro.jpg`, `/fundo/circuito.svg`, `/fontes/inter-400`, `-500`, `-600` and `-700.woff2` and `inter-display-600` and `-700.woff2` go out by a closed list of names, without going through the panel. `estilo.css` goes compressed to whoever accepts gzip, from the copy made when the image is built; a page of the panel is never compressed. In HTTP/2, the download of a large file uses more processor per byte: 300 MiB took 0.69 s, against 0.45 s in HTTP/1.1, measured with nginx at the limit of half a processor, both above what a 1 Gbit/s network delivers. The panel listens on the socket `/nginx/painel.sock` (`0660`, group `10001`) and only accepts a request with exactly one valid `X-Real-IP`; without it, it answers `400`. Detail in [Security](security.md#painel).
- **Password hash:** `scrypt` with `N=2^15`, `r=8`, `p=1` and a 16-byte salt, in the format `scrypt$15$8$1$<sal>$<resumo>`. Each administrator has their own, in `/painel/administradores`; the file is read at each sign-in and the comparison is in constant time. A user that does not exist goes through the same calculation and gets the same answer. The secret `/run/secrets/painel_admin_inicial_senha_hash` is only used in the start in which no administrator exists yet.
- **Session:** the token of the cookie has 256 random bits and the server keeps only its SHA-256 digest, in memory, with the name of the administrator or of the FTP user who signed in. Restarting the panel ends all the sessions and resets the count of sign-in errors.
- **Sign-in screen:** the form carries a signed token (HMAC) with a short validity, so that the sign-in does not accept a request forged by another site either.
- **Origin of the submission:** every `POST` has to bring `Origin` equal to the address of the panel (`https://` plus the `Host`). The policy `Referrer-Policy: same-origin` makes the browser send the real origin in the submission that starts from the panel itself and `Origin: null` in the one that starts from another address; `null` and an outside origin get `403` and the event `recusa_origem`.
- **Host name:** the `Host` header has to be a private IP, `localhost` or the `PAINEL_CERT_CN`; another name gets `400`. With `REDE_PERMITIR_IP_PUBLICO=sim`, any IPv4 address is accepted in place of the name. With `REDE_IPV6=sim`, an IPv6 address between brackets and without a zone, such as `[::1]`, is also valid: private, or global with the public IP option.
- **Address of whoever accesses:** it is that of the connection that reaches nginx. `X-Forwarded-For` is ignored, except with `PAINEL_PROXY_CONFIAVEL`: then the last address of the header counts, only in a connection coming from the chosen proxy, and the panel shows the warning only to the administrator: in the menu, in the Security tab and in the footer. See [Only the panel published](security.md#painel-por-proxy).
- **FTP users:** the panel mounts the same folders `DATA_DIR/auth` and `DATA_DIR/dados` of the `ftp` service and calls the same `allsafe-ftp-user`, with `flock` on `/auth/.lock`. That is why it does not need the Docker socket.
- **Files:** the Files tab reads the same folder `DATA_DIR/dados`, always opened read-only; the writes are the empty folder of `POST /arquivos/pasta`, the change of name and the deletion, the three relative to the open folder and none with content coming from the browser. Detail in [Files and download](#arquivos).
- **FTP user in the panel:** the password is checked by a login on the `ftp` service, through the Compose network, and their session only has the routes of `/meus-arquivos`, those of the folders granted to them and the sign-out. Detail in [FTP user in the panel](#usuario-ftp).
- **Capabilities given back:** `CHOWN`, `DAC_OVERRIDE` and `FOWNER`, to create the folders with the owner `ftpdata` and write in `/auth`. None of network.
- **Health:** `python3 -I -S /opt/painel/saude.py` requests `/saude` through the Unix socket, without loading the modules of the panel, to fit in the processor quota of the container; `servidor.py --saude` makes the same request. The nginx healthcheck makes the same request over TLS, on `127.0.0.1:8443`, and checks the whole path.
- **Limits:** `PAINEL_MEMORY_LIMIT`, `PAINEL_CPU_LIMIT` and `PAINEL_PIDS_LIMIT`, in [Configuration](configuration.md#painel).

</details>

<a name="modulos"></a>

<details>
<summary>Technical detail — code modules</summary>

The code is in [`painel/`](../../painel/), one subject per file, and goes whole to `/opt/painel` in the image. The entry point is `servidor.py`; the others are imported by it.

| Module | What it has |
|---|---|
| [`servidor.py`](../../painel/servidor.py) | Entry point: starts the server, creates the first administrator and serves the modes `--hash`, `--saude`, `--administrador`, `--retencao`, `--destinos`, `--copia` and `--segundo-fator` |
| [`saude.py`](../../painel/saude.py) | Health check of the container: the `/saude` request through the Unix socket, with the socket library only |
| [`config.py`](../../painel/config.py) | Paths, limits and the reading of the container variables, with the refusals of network and of session |
| [`senha.py`](../../painel/senha.py) | `scrypt` hash of the administrators' passwords and the check in constant time |
| [`administradores.py`](../../painel/administradores.py) | Reading and writing of the administrators file, one change at a time |
| [`fator.py`](../../painel/fator.py) | Second factor: the key of each account, the calculation and the check of the code (TOTP), the code that does not get in twice and the pause for refused codes |
| [`qr.py`](../../painel/qr.py) | QR code in SVG, drawn by the panel, for the authenticator app to read the key |
| [`sessao.py`](../../painel/sessao.py) | Sessions in memory, of administrator and of FTP user, limit of attempts and token of the sign-in form |
| [`auditoria.py`](../../painel/auditoria.py) | Writing and reading of `auditoria.log` |
| [`estado.py`](../../painel/estado.py) | Reading of the state of the stack (users, use of the folders, FTP up, certificates, who signs in without TLS) and the call of `allsafe-ftp-user` |
| [`confirmacao.py`](../../painel/confirmacao.py) | Confirmation by the current password of whoever is in the session, asked in the changes of administrator, in the change of name of a file or folder and in everything that deletes a file or folder |
| [`pagina.py`](../../painel/pagina.py) | Frame of the screens, with the side bar, the top bar, the background and the authorship in the footer, and the texts that more than one tab uses |
| [`idioma.py`](../../painel/idioma.py) | Language of the screens: the text of each request in Portuguese, in English or in Spanish, the format of the date and of the numbers, the cookie of the sign-in screen and the saved choice of each account |
| [`idioma_en.py`](../../painel/idioma_en.py) | English catalogue: each text of the screens in Portuguese and its translation, and the error messages of `allsafe-ftp-user` that the panel shows |
| [`idioma_es.py`](../../painel/idioma_es.py) | Spanish catalogue: the same keys as the English catalogue, each with its translation, and the same error messages of `allsafe-ftp-user` |
| [`icones.py`](../../painel/icones.py) | The icons of the panel, drawn inline: they go inside the HTML of each screen, without an image file |
| [`graficos.py`](../../painel/graficos.py) | The charts (columns per day, split band, bars and timeline), in SVG put together on the server, without style inside the HTML; the numbers are also in text |
| [`mapa.py`](../../painel/mapa.py) | The map of the Overview: the shield in the center and up to 10 devices linked by lines that say the freshness of the last file, in SVG assembled on the server, with the equivalent list for a narrow screen |
| [`alertas.py`](../../painel/alertas.py) | What needs the administrator's action, read from the real state (FTP, TLS, disk, certificate and the last file of each folder): the bell of the top bar and the strip of the Overview |
| [`tema.py`](../../painel/tema.py) | The theme of the screens (light, dark or system) and the `__Host-tema` cookie |
| [`atendimento.py`](../../painel/atendimento.py) | Unix socket, security headers, checks of every request (address of the client, network, `Host`, origin, session and CSRF), routing by role (administrator or FTP user) and the delivery of a file in blocks |
| [`rotas.py`](../../painel/rotas.py) | Tables of method and path to the function that answers: one for the administrator and one for each profile of FTP user |
| [`entrada.py`](../../painel/entrada.py) | Sign-in screen, sign-in with user and password, of the administrator and of the FTP user, and sign-out |
| [`conta_ftp.py`](../../painel/conta_ftp.py) | Account of the FTP user in the panel: reading of their record, check of the password on the FTP server and the reasons that end the session |
| [`aba_visao_geral.py`](../../painel/aba_visao_geral.py) | Overview tab |
| [`limites.py`](../../painel/limites.py) | Own limits of each FTP user: reading of the record and of `limites.lista`, check of the form and the summary of the list |
| [`retencao.py`](../../painel/retencao.py) | Automatic cleanup: the rule of each FTP user, read from `limites.lista`, the check of the form and the summary of the list |
| [`limpeza.py`](../../painel/limpeza.py) | Automatic cleanup: the run that applies the rule of each user in their folder, by the thread of the panel or from the terminal (`servidor.py --retencao`) |
| [`aba_usuarios.py`](../../painel/aba_usuarios.py) | Users tab: single list of administrators and FTP users, creation with the profile and the folder chosen, editing (profile, folder, other folders, limits and blocks), change of password, removal and the exemption from TLS per user |
| [`aba_arquivos.py`](../../painel/aba_arquivos.py) | Files tab: navigation through the user folders, download, file upload, creation of an empty folder, change of name and deletion of a file and of a folder, and the buttons that send a file to a saved destination |
| [`envio.py`](../../painel/envio.py) | File upload through the browser: reading of the `multipart/form-data` body as a stream, from the socket to the disk, without keeping the file in memory |
| [`aba_meus_arquivos.py`](../../painel/aba_meus_arquivos.py) | My files screen, of the FTP user: navigation, download and the actions of the profile inside their folder; for the Upload only profile, the File upload screen. The same screen opens each folder granted to the account |
| [`pastas.py`](../../painel/pastas.py) | Other folders of each FTP user in the panel: the reading of `pastas.lista`, the identifier of the folder in the address and who reaches each path through a grant |
| [`copia.py`](../../painel/copia.py) | System copy to S3: the settings and the progress, the file of the four folders encrypted as a stream and sent in parts, the schedule and the start by the screen or by the terminal (`servidor.py --copia`) |
| [`destinos.py`](../../painel/destinos.py) | Outside destinations: the settings, the secrets and the progress of each one, the run that sends what arrived, by the thread of the panel or from the terminal (`servidor.py --destinos`), the test and the send of a single file |
| [`chegadas.py`](../../painel/chegadas.py) | Arrival notices: the files the FTP server and the upload through the panel report as whole, for the Telegram bot to send without waiting |
| [`saida.py`](../../painel/saida.py) | Way out of the panel to outside the stack: HTTPS with the certificate checked, the refusal of the addresses the panel does not reach and the failure reasons |
| [`s3.py`](../../painel/s3.py) | S3 storage: the version 4 signature of the requests, the upload in one request or in parts and the check of the form fields |
| [`telegram.py`](../../painel/telegram.py) | Telegram bot: the sending of a document and of a message, and the check of the token and of the chat |
| [`rclone.py`](../../painel/rclone.py) | rclone remote: the closed list of types and of fields, the remote file and its check at each read, the call of the binary only to write a file and to encrypt the password, the key of the SFTP server and the reason of the failure in one word |
| [`aba_destinos.py`](../../painel/aba_destinos.py) | Destinations tab: one card per destination, the forms, the choice of the type of the rclone remote, the choice of the destination, the test, the request of a run, the removal and the send of a file with the button of the Files tab |
| [`recursos.py`](../../painel/recursos.py) | Resources of the server and of each container of the stack: reading of the processor, of the memory and of the FTP network, of the control group of the panel and of what the ftp and the nginx publish, and the history of the last 10 minutes, kept in memory |
| [`aba_servidor.py`](../../painel/aba_servidor.py) | Server tab: the containers of the stack, with the use against the allocated, the cards of CPU, memory, disk and network of the server, and the summary band of the Overview |
| [`aba_servico.py`](../../painel/aba_servico.py) | Service tab: what the service holds, the folder sizes and, per destination, the sent, the not sent and the queue, and the band of sending to the destinations of the Overview |
| [`aba_administradores.py`](../../painel/aba_administradores.py) | Panel administrators: creation through the New user form, change of password, change of name and removal; the list is that of the Users tab |
| [`aba_fator.py`](../../painel/aba_fator.py) | Second factor: the steps of the QR code and of the key, the turn-on screen and the ones to turn off, of the administrator and of the FTP user |
| [`aba_seguranca.py`](../../painel/aba_seguranca.py) | Security tab |
| [`enderecos.py`](../../painel/enderecos.py) | Blocking by address: the single spelling of the address, IPv4 or IPv6, the reading of the blocks of address and of prefix in force, the count of the user and password errors of each address, reset at the right sign-in, and the request for a block to `allsafe-ftp-user` |
| [`aba_bloqueios.py`](../../painel/aba_bloqueios.py) | Blocks tab: list of the addresses and of the prefixes blocked, search, block by hand of an address or of a prefix, change of period and unblock (`GET /bloqueios`, `GET` and `POST /bloqueios/novo`, `GET /bloqueios/endereco?ip=<endereço>`, `POST /bloqueios/prazo` and `POST /bloqueios/liberar`) |
| [`aba_atividade.py`](../../painel/aba_atividade.py) | Log tab |

The modules write nothing in the image: the root of the container is read-only and Python runs without generating `.pyc`. `./scripts/validate.sh` checks the syntax of all of them, that none uses a name it did not define or import and that each text of the screens has a translation in the English and Spanish catalogues.

</details>

---

⬅️ [Backup and restore](backup.md) · 🏠 [Documentation](README.md) · ➡️ [Application screenshots](application/README.md)
