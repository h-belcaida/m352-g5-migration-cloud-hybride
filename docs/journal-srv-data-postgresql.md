# Journal détaillé de réalisation : SRV-DATA, LUKS, pare-feu et PostgreSQL

Consolidation au 6 décembre 2026 à partir des chats liés au projet et des sorties communiquées. Les échecs de dépannage, états non enregistrés et répétitions ne sont pas présentés comme des réussites. Les commandes qui écrasent ou effacent un disque sont reproduites uniquement comme trace historique : **ne pas les relancer sur une machine existante**.

## Résumé des validations finales

- WireGuard : Edge-VM 10.8.0.1, OPNsense 10.8.0.2 et web-app 10.8.0.3 raccordés; handshakes et forwarding confirmés dans l’état final communiqué.
- SRV-DATA : 192.168.20.10/24, passerelle 192.168.20.1; données PostgreSQL sur le volume LUKS /dev/mapper/srvdata_crypt monté à /srv/data.
- PostgreSQL 16.15 écoute sur 192.168.20.10:5432; base cloudsec et rôle cloudsec_app créés.
- Depuis web-app, authentification réussie; PostgreSQL voit inet_client_addr() = 10.8.0.3.
- SELECT 1 a retourné connectivity_test = 1.
- myapp est actif sur TCP 5000 mais renvoie encore une page statique; l’intégration applicative reste à faire.

## 1. Installation et réseau de SRV-DATA

- Ubuntu Server 24.04 a été installé dans une VM VMware `SRV-DATA`; le disque système est `/dev/sda` (20 GB). Le réseau VMware de données est `VMnet3`.
- L’interface `ens33` a été configurée statiquement en `192.168.20.10/24`, passerelle `192.168.20.1` (OPNsense OPT1). La configuration initiale de l’installateur n’avait pas de DNS; l’installation depuis l’ISO a été terminée sans miroir.
- Vérifications utiles exécutées sur **SRV-DATA** :

  ```bash
  ip -br address show ens33
  ip route
  ping -c 3 192.168.20.1
  ```

- Résultat confirmé : interface sur `192.168.20.10/24`, route par défaut via `192.168.20.1`, ping de la passerelle **3/3, 0 % de perte**. Cela vérifie VMnet3/OPT1, pas encore le VPN ni PostgreSQL.

## 2. Ajout du disque dédié et chiffrement LUKS

VM arrêtée, un deuxième disque virtuel SCSI de **5 GB**, nommé `SRV-DATA-data.vmdk`, a été ajouté sans préallocation complète. Le disque système reste `/dev/sda`; l’identification rapportée a montré `/dev/sdb` sans partition ni système de fichiers. La lettre de périphérique doit toujours être vérifiée avant une opération destructive.

Vérification faite avant initialisation :

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
sudo wipefs --no-act /dev/sdb
cryptsetup --version
```

Trace des commandes de création ensuite exécutées sur le disque de données confirmé :

```bash
sudo cryptsetup luksFormat --type luks2 /dev/sdb
sudo cryptsetup open /dev/sdb srvdata_crypt
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
sudo mkfs.ext4 -L srvdata /dev/mapper/srvdata_crypt
sudo mkdir -p /srv/data
sudo mount /dev/mapper/srvdata_crypt /srv/data
findmnt /srv/data
```

`cryptsetup luksFormat` demande confirmation `YES` et une phrase secrète; aucune phrase secrète ne doit être copiée dans le terminal de documentation, le README, les captures ou Git. La capture de succès a montré `/dev/sdb` comme conteneur `crypto_LUKS`, le mapper `srvdata_crypt`, puis `findmnt` a confirmé `/srv/data` en ext4, en lecture-écriture. **Ne pas relancer `luksFormat` ou `mkfs.ext4` sur un système déjà configuré.**

## 3. Déverrouillage automatique avec invite, puis montage persistant

Le UUID LUKS du conteneur (distinct du UUID ext4 intérieur) a été lu puis réutilisé dans `/etc/crypttab` :

```bash
sudo cryptsetup luksUUID /dev/sdb
sudo nano /etc/crypttab
```

Ligne enregistrée, avec la valeur UUID réelle substituée localement :

```text
srvdata_crypt UUID=<LUKS_UUID> none luks
```

`none` demande la phrase secrète au démarrage sur la console; aucun secret n’est écrit dans le fichier. Dans `/etc/fstab`, la ligne enregistrée est :

```text
/dev/mapper/srvdata_crypt /srv/data ext4 defaults 0 2
```

Validation de `fstab`, puis redémarrage de contrôle :

```bash
sudo findmnt --verify --verbose
sudo reboot
```

Après l’invite de déverrouillage et la reconnexion à `SRV-DATA`, `findmnt /srv/data` a confirmé le montage en ext4 depuis `/dev/mapper/srvdata_crypt`. Le retour indiquait zéro erreur de parse et zéro erreur; les avertissements sur `/swap.img` et le fait que systemd détenait l’ancienne vue de `fstab` ont été expliqués et résolus par le redémarrage. `sudo pg_lsclusters` et `sudo -u postgres psql -Atc 'SELECT 1;'` ont ensuite confirmé le démarrage du cluster après le déverrouillage.

## 4. Règles OPNsense nécessaires à la préparation

Règles créées dans **Firewall → Rules → OPT1** et appliquées avec **Save → Apply** :

| Règle | Source | Destination | Service | But / statut |
|---|---|---|---|---|
| `Allow SRV-DATA to ping OPT1` | `192.168.20.10/32` | `OPT1 address` (`192.168.20.1`) | IPv4 ICMP Echo request | Test de passerelle; succès 3/3 |
| `Allow SRV-DATA DNS to OPNsense` | `192.168.20.10/32` | `OPT1 address` | IPv4 TCP/UDP, DNS `53` | Résolution via Unbound; succès confirmé |
| `Allow SRV-DATA to Ubuntu APT mirrors` | `192.168.20.10/32` | alias `Ubuntu_APT_Mirrors` (`archive.ubuntu.com`, `security.ubuntu.com`) | IPv4 TCP, HTTP `80` | Téléchargement des paquets; `apt-get update` a téléchargé 13,2 MB et terminé sans erreur |

Pour le DNS, Unbound a été vérifié comme activé; l’accès a été dirigé vers OPT1. Un réglage de résolveur temporaire a été fait sur `SRV-DATA` pour le test :

```bash
sudo resolvectl dns ens33 192.168.20.1
sudo resolvectl domain ens33 '~.'
resolvectl query -4 archive.ubuntu.com
```

L’alias OPNsense a été renseigné avec les deux noms d’hôte ci-dessus. Les deux dépôts ont été observés en HTTP/TCP 80. Test d’installation réseau :

```bash
sudo apt-get -o Acquire::ForceIPv4=true -o APT::Update::Error-Mode=any update
```

Les captures finales d’APT montrent la résolution DNS et la mise à jour terminée avec succès. **À revoir avant la remise :** ces règles ont été ouvertes pour installer les paquets. Restreindre/supprimer les règles temporaires et décider si `resolvectl` doit être persisté selon les exigences du projet; ne pas prétendre que les règles APT sont automatiquement des règles de production.

## 5. PostgreSQL sur le volume chiffré

Avant installation, le volume a été confirmé monté sous `/srv/data`. PostgreSQL 16.15 a ensuite été installé sans créer de cluster par défaut sur `/` :

```bash
sudo apt-get -o Acquire::ForceIPv4=true install postgresql-common
sudo nano /etc/postgresql-common/createcluster.conf
```

Valeur définie (décommentée) dans `createcluster.conf` :

```ini
create_main_cluster = false
```

Puis :

```bash
sudo apt-get -o Acquire::ForceIPv4=true install postgresql
psql --version
sudo pg_lsclusters
findmnt /srv/data
```

Après confirmation qu’il n’existait pas de cluster et que le volume chiffré était monté, le cluster a été créé directement sur le volume, puis protégé par une dépendance systemd :

```bash
findmnt --mountpoint /srv/data --source /dev/mapper/srvdata_crypt &&
  sudo pg_createcluster --datadir=/srv/data/postgresql/16/main 16 main
sudo EDITOR=nano systemctl edit postgresql@16-main.service
```

Contenu du drop-in systemd :

```ini
[Unit]
RequiresMountsFor=/srv/data
```

Démarrage et vérifications :

```bash
sudo systemctl start postgresql@16-main.service
sudo pg_lsclusters
sudo -u postgres psql -Atc 'SHOW data_directory;'
sudo findmnt -T /srv/data/postgresql/16/main
sudo ss -ltnp 'sport = :5432'
```

Sorties confirmées : `16 main` online; `data_directory` = `/srv/data/postgresql/16/main`; `findmnt` associe ce répertoire à `/dev/mapper/srvdata_crypt`; PostgreSQL écoute sur TCP `5432`. Après redémarrage et déverrouillage LUKS, le cluster est remonté en ligne et `SELECT 1` a renvoyé `1`.

## PostgreSQL distant

Sur SRV-DATA, PostgreSQL a été configuré pour écouter sur localhost et 192.168.20.10. L’accès applicatif est limité à l’adresse WireGuard web-app, 10.8.0.3/32, avec scram-sha-256.

Valeur pertinente de postgresql.conf :

    listen_addresses = 'localhost,192.168.20.10'

Règle pertinente de pg_hba.conf :

    host    cloudsec    cloudsec_app    10.8.0.3/32    scram-sha-256

Base et rôle dédiés : cloudsec et cloudsec_app. Aucun mot de passe n’est inclus.

Commande de vérification exécutée sur web-app :

    PGCONNECT_TIMEOUT=5 psql -h 192.168.20.10 -p 5432 -U cloudsec_app -d cloudsec -W -c "SELECT current_user, current_database(), inet_client_addr(), version();"

Résultat observé le 6 décembre 2026 : current_user cloudsec_app; current_database cloudsec; inet_client_addr 10.8.0.3; PostgreSQL 16.15 (Ubuntu 16.15-0ubuntu0.24.04.1).

Deuxième requête exécutée :

    psql -h 192.168.20.10 -U cloudsec_app -d cloudsec -W -c "SELECT 1 AS connectivity_test, NOW() AS database_time;"

Résultat : connectivity_test = 1, une ligne retournée. Le mot de passe est saisi au prompt, jamais inclus dans la commande ou le dépôt.

![Connexion distante PostgreSQL validée depuis web-app](../preuves/4-donnees/connexion-postgresql.png)

## Routage WireGuard et pare-feu

Adressage du tunnel : Edge-VM 10.8.0.1/24; OPNsense 10.8.0.2/24; web-app 10.8.0.3/24.

Le routage vers 192.168.20.10/32 a été ajouté dans les AllowedIPs concernés. Les changements sur les VMs Linux ont été appliqués avec :

    sudo bash -c 'wg syncconf wg0 <(wg-quick strip wg0)'
    sudo ip route replace 192.168.20.10/32 dev wg0
    ip route get 192.168.20.10

Vérifications WireGuard n’affichant pas les clés privées :

    sudo wg show wg0
    sudo wg show wg0 allowed-ips
    sudo wg show wg0 listen-port

Forwarding IPv4 et état UFW vérifiés sur Edge-VM. Règle de transfert utilisée pour le flux PostgreSQL ciblé :

    sudo ufw route allow in on wg0 out on wg0 proto tcp from 10.8.0.3 to 192.168.20.10 port 5432

Sur OPNsense, une règle autorise IPv4/TCP depuis 10.8.0.3/32 vers 192.168.20.10/32, port 5432, sur WireGuard (Group). Les handshakes et le forwarding sont opérationnels dans l’état final communiqué.

## 6. Validation d’accès PostgreSQL via WireGuard et pare-feu

## Vérification de l’application web (6 décembre 2026)

myapp.service est actif et lance /usr/bin/python3 /opt/myapp/app.py sous www-data. Le programme utilise http.server et écoute sur 0.0.0.0:5000.

Commandes exécutées sur web-app :

    sudo systemctl status myapp --no-pager
    sudo systemctl cat myapp
    sudo journalctl -u myapp -n 100 --no-pager
    sudo ss -lntp
    curl -i http://127.0.0.1/
    curl -i http://127.0.0.1:5000/
    python3 -c "import importlib.util; print('psycopg:', importlib.util.find_spec('psycopg')); print('psycopg2:', importlib.util.find_spec('psycopg2'))"

Résultats rapportés : service active (running); journalctl n’a pas trouvé de fichiers de journal; Python écoute sur 5000; aucun service local sur 80; localhost:5000 renvoie HTTP 200 avec la page « Hello Mates! »; les modules psycopg et psycopg2 ne sont pas installés. L’application ne lit pas encore la base. L’intégration est prévue avec Issam.

## Essais de dépannage antérieurs

Au cours de la mise en place, des timeouts TCP, échecs de handshake WireGuard, problèmes d’AllowedIPs, et erreurs temporaires de DNS/APT ont été rencontrés. Ne pas les présenter comme des validations. La preuve publiée ici correspond au test SQL final réussi et aux résultats de commandes ci-dessus.

## Éléments exclus

- Clés privées WireGuard et clés prépartagées.
- Mots de passe PostgreSQL et passphrase LUKS.
- Adresse IP publique réelle d’Edge-VM et adresses publiques visibles sur d’anciennes captures.
- Captures d’éditeurs et formulaires qui exposaient des clés.

## Inventaire des captures effectivement incluses

Le dossier `preuves/4-donnees/` comprend actuellement **15 captures réussies relues**. Les captures répétées, états initiaux ou erronés, éditeurs non enregistrés et formulaires de règles encore en édition ont été écartés.

### PostgreSQL, pare-feu et accès distant

- `02-opnsense-regle-postgresql-active.png` — règle PostgreSQL appliquée sur WireGuard (Group).
- `04-postgresql-adresse-ecoute.png` — `listen_addresses` inclut `localhost` et `192.168.20.10`.
- `07-pg-hba-regle-web-app.png` — accès limité à `cloudsec_app` depuis `10.8.0.3/32`, méthode `scram-sha-256`.
- `08-creation-role-et-base.png` — rôle `cloudsec_app` et base `cloudsec` créés.
- `09-postgresql-ecoute-reseau.png` — PostgreSQL écoute sur `192.168.20.10:5432`.
- `connexion-postgresql.png` — connexion depuis web-app et `SELECT 1` réussi.
- `table-client-create.png` — création de la table `clients` (données fictives) et `GRANT SELECT` au rôle applicatif.

### Volume LUKS et démarrage persistant

- `11-luks-format-ext4-mount-success.png` — volume déchiffré, format ext4 et monté sur `/srv/data`.
- `12-crypttab-luks-uuid.png` — UUID LUKS et ligne enregistrée dans `/etc/crypttab`; aucun secret de déverrouillage visible.
- `13-fstab-verify-success.png` — entrée `/etc/fstab` et validation `findmnt --verify` sans erreur.
- `14-luks-unlock-at-reboot.png` — invite de déverrouillage au démarrage; seuls les points de saisie sont visibles.
- `15-mount-after-reboot.png` — `/srv/data` remonté depuis `/dev/mapper/srvdata_crypt`.
- `18-postgres-cluster-after-luks-reboot.png` — montage confirmé, cluster PostgreSQL `online` et `SELECT 1` renvoie `1` après reboot.

### DNS et installation des paquets

- `16-dns-resolution-via-opnsense.png` — `resolvectl query -4 archive.ubuntu.com` renvoie des réponses via `ens33`.
- `17-apt-update-success.png` — `apt-get update` termine avec 13,2 MB récupérés et `Reading package lists... Done`.

### Captures historiques absentes

L’historique comprend aussi l’installation d’Ubuntu Server 24.04, la configuration réseau et l’ajout du disque VMware. Aucune capture nette de fin d’installation ou de configuration réseau finale n’a été retenue dans ce dossier. Les règles OPT1 ping, DNS et APT sont documentées d’après les commandes et validations rapportées; les captures retrouvées pour APT montrent un formulaire encore en édition, et sont exclues comme preuve d’application. La capture de règle appliquée incluse ici concerne PostgreSQL.

Les captures contenant une clé WireGuard ou une adresse publique réelle sont exclues. Les mots de passe PostgreSQL et la passphrase LUKS ne sont jamais reproduits. L’UUID visible dans `crypttab` identifie le conteneur mais ne suffit pas à le déverrouiller sans phrase secrète.


## Diagnostic réseau final (chat lié « Continue CloudSec project »)

Les sorties rapportées avant la réussite SQL ont isolé le point de blocage :

- Sur web-app, ip route get 192.168.20.10 indiquait dev wg0 src 10.8.0.3; le pair WireGuard Edge avait un handshake récent.
- Sur Edge-VM, net.ipv4.ip_forward valait 1 et ip route get 192.168.20.10 indiquait dev wg0.
- Les deux pairs Edge-VM ↔ OPNsense et Edge-VM ↔ web-app avaient des handshakes récents.
- La chaîne FORWARD d’iptables était en DROP. Le flux web-app → SRV-DATA devait sortir de wg0 par wg0; les règles UFW préexistantes ne permettaient pas ce flux précis.
- La règle limitée ajoutée sur Edge-VM :

    sudo ufw route allow in on wg0 out on wg0 proto tcp from 10.8.0.3 to 192.168.20.10 port 5432

- Après cette règle, nc -vz -w 5 192.168.20.10 5432 depuis web-app a retourné succeeded.
- ping vers 192.168.20.10 a toujours retourné 100 % de perte. ICMP n’est pas le service testé; le succès TCP 5432 est le résultat pertinent.
- UFW était actif; politiques observées : deny incoming, allow outgoing, deny routed. Le relevé montrait aussi d’autres règles de forwarding, dont une entrée de destination large via eth0. Leur portée doit être revue dans le contrôle de sécurité final plutôt que supposée comme limitée.

Commandes de diagnostic rapportées :

    sysctl net.ipv4.ip_forward
    ip route
    ip route get 192.168.20.10
    sudo wg show
    sudo iptables -L FORWARD -n -v
    sudo iptables -t nat -L -n -v
    sudo ufw status verbose
    sudo ufw status numbered
    nc -vz -w 5 192.168.20.10 5432
    ping -c 3 192.168.20.10

Les sorties contenant des clés publiques ou des IP publiques ne sont pas reproduites. La réussite de la connexion SQL le 6 décembre confirme le résultat final après les ajustements.
