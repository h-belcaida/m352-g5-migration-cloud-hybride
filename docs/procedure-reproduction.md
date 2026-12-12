# Procédure de reproduction

Cette procédure permet de reconstruire l'architecture hybride et de rejouer les tests. Les fichiers de configuration cités sont dans [configs/](../configs/).

Les valeurs entre chevrons (`<EDGE_PUBLIC_IP>`, `<CLE_PRIVEE>`, `<MOT_DE_PASSE>`) sont à remplacer localement. Elles ne doivent jamais être publiées dans le dépôt.

## 0. Prérequis

- Un compte DigitalOcean.
- VMware Workstation avec les images ISO d'OPNsense, d'Ubuntu Server 24.04 et de Xubuntu.
- Sur chaque machine Linux : `sudo apt update && sudo apt upgrade -y`.

## 1. Cloud DigitalOcean

### 1.1 Droplets

Créer deux Droplets Ubuntu 24.04 dans la même région (SFO2) et le même VPC (`default-sfo2`, `10.120.0.0/20`) :

| Droplet | Taille | Réseau | Adresse VPC attendue |
|---|---|---|---|
| Edge-VM | 1 Go / 25 Go | IPv4 publique + VPC | `10.120.0.2` |
| web-app | 512 Mo / 10 Go | VPC uniquement ("Private-only"), sans NAT Gateway | `10.120.0.3` |

### 1.2 Cloud Firewalls

Créer un pare-feu par Droplet (**Networking > Firewalls**). Tout ce qui n'est pas listé est refusé.

| Pare-feu | Entrant | Sortant |
|---|---|---|
| Edge-VM | TCP 22, 80, 443 depuis toutes les sources ; UDP 51820 depuis toutes les sources IPv4 ; ICMP depuis `10.120.0.0/20` | Tout |
| web-app | TCP 22, TCP 5000, UDP 44729 (WireGuard) et ICMP, **uniquement depuis `10.120.0.2/32`** | Voir [capture 03](../preuves/2-reseau/03-web-app-outbound-firewall-rules.png) |

## 2. Site VMware

### 2.1 Réseaux virtuels

| Réseau | Type | Usage |
|---|---|---|
| VMnet8 | NAT | WAN d'OPNsense |
| VMnet2 | Host-only, sans DHCP | Zone Utilisateurs `192.168.10.0/24` |
| VMnet3 | Host-only, sans DHCP | Zone Données `192.168.20.0/24` |

### 2.2 Machines

| Machine | Interfaces | Adresse |
|---|---|---|
| OPNsense | WAN (VMnet8), LAN (VMnet2), OPT1 (VMnet3) | WAN en DHCP, LAN `192.168.10.1/24`, OPT1 `192.168.20.1/24` |
| ADMIN-SITE (Xubuntu) | VMnet2 | `192.168.10.10/24`, passerelle `192.168.10.1` |
| SRV-DATA (Ubuntu Server 24.04) | VMnet3, + un second disque de 5 Go | `192.168.20.10/24`, passerelle `192.168.20.1` |

Vérification depuis ADMIN-SITE : `ping -c 3 192.168.10.1`, puis ouvrir `https://192.168.10.1`.

## 3. Tunnel WireGuard

Adressage du tunnel : Edge-VM `10.8.0.1` (serveur), OPNsense `10.8.0.2`, web-app `10.8.0.3`.

### 3.1 Edge-VM (serveur)

```bash
sudo apt install -y wireguard
wg genkey | sudo tee /etc/wireguard/private.key | wg pubkey | sudo tee /etc/wireguard/public.key
sudo chmod 600 /etc/wireguard/private.key
# Copier configs/wg-edge-vm.conf dans /etc/wireguard/wg0.conf et y mettre la clé privée
echo 'net.ipv4.ip_forward=1' | sudo tee /etc/sysctl.d/99-wireguard.conf
sudo sysctl --system
sudo systemctl enable --now wg-quick@wg0
```

### 3.2 web-app (client)

Mêmes commandes d'installation et de génération de clés, avec [configs/wg-web-app.conf](../configs/wg-web-app.conf). Le pair Edge-VM est joint par le VPC (`10.120.0.2:51820`), et `AllowedIPs` inclut `192.168.20.10/32` pour router le trafic vers SRV-DATA dans le tunnel.

### 3.3 OPNsense (client)

Dans **VPN > WireGuard**, créer une instance (adresse `10.8.0.2/24`) et un pair Edge-VM (endpoint `<EDGE_PUBLIC_IP>:51820`, keepalive 25), avec les paramètres de [configs/wg-opnsense.conf](../configs/wg-opnsense.conf).

Échanger ensuite les clés publiques : chaque pair déclare la clé publique de l'autre dans sa configuration.

Vérification sur chaque pair : `sudo wg show` doit afficher un handshake récent.

## 4. Nginx HTTPS sur Edge-VM

```bash
sudo apt install -y nginx
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout /etc/ssl/private/nginx-selfsigned.key \
  -out /etc/ssl/certs/nginx-selfsigned.crt
# Copier configs/nginx.conf dans /etc/nginx/sites-available/default (remplacer <EDGE_PUBLIC_IP>)
sudo nginx -t && sudo systemctl reload nginx
```

Le port 80 redirige vers 443, et Nginx relaie les requêtes vers `http://10.120.0.3:5000`.

## 5. SRV-DATA : volume chiffré et PostgreSQL

Le détail des commandes et des sorties obtenues est dans [journal-srv-data-postgresql.md](journal-srv-data-postgresql.md).

### 5.1 Accès temporaire aux dépôts

SRV-DATA n'a pas d'accès Internet. Pour installer les paquets, ouvrir temporairement sur OPNsense (**Firewall > Rules > OPT1**) :

- DNS (TCP/UDP 53) de `192.168.20.10` vers OPNsense ;
- HTTP (TCP 80) de `192.168.20.10` vers les miroirs `archive.ubuntu.com` et `security.ubuntu.com`.

Désactiver ces règles après l'installation.

### 5.2 Volume LUKS

Attention : `luksFormat` et `mkfs` effacent le disque. Vérifier d'abord que `/dev/sdb` est bien le disque vide de 5 Go.

```bash
lsblk -o NAME,SIZE,TYPE,FSTYPE,MOUNTPOINTS
sudo cryptsetup luksFormat --type luks2 /dev/sdb
sudo cryptsetup open /dev/sdb srvdata_crypt
sudo mkfs.ext4 -L srvdata /dev/mapper/srvdata_crypt
sudo mkdir -p /srv/data && sudo mount /dev/mapper/srvdata_crypt /srv/data
```

Montage au démarrage, avec demande de la phrase secrète sur la console :

```bash
sudo cryptsetup luksUUID /dev/sdb
echo 'srvdata_crypt UUID=<LUKS_UUID> none luks' | sudo tee -a /etc/crypttab
echo '/dev/mapper/srvdata_crypt /srv/data ext4 defaults 0 2' | sudo tee -a /etc/fstab
sudo findmnt --verify --verbose
```

### 5.3 PostgreSQL sur le volume chiffré

```bash
sudo apt install -y postgresql-common
# Dans /etc/postgresql-common/createcluster.conf : create_main_cluster = false
sudo apt install -y postgresql
sudo pg_createcluster --datadir=/srv/data/postgresql/16/main 16 main
sudo systemctl edit postgresql@16-main.service
#   [Unit]
#   RequiresMountsFor=/srv/data
sudo systemctl start postgresql@16-main.service
```

Configuration réseau :

```
# /etc/postgresql/16/main/postgresql.conf
listen_addresses = 'localhost,192.168.20.10'

# /etc/postgresql/16/main/pg_hba.conf
host  cloudsec  cloudsec_app  10.8.0.3/32  scram-sha-256
```

Rôle, base et données fictives :

```bash
sudo -u postgres psql -c "CREATE ROLE cloudsec_app LOGIN PASSWORD '<MOT_DE_PASSE>';"
sudo -u postgres psql -c "CREATE DATABASE cloudsec OWNER cloudsec_app;"
psql -h 192.168.20.10 -U cloudsec_app -d cloudsec -W -f configs/donnees-fictives.sql
sudo systemctl restart postgresql@16-main.service
```

### 5.4 Filtrage du flux vers la base

- **OPNsense**, règle sur **WireGuard (Group)** : TCP de `10.8.0.3/32` vers `192.168.20.10/32`, port 5432.
- **Edge-VM**, transfert dans le tunnel :

```bash
sudo ufw route allow in on wg0 out on wg0 proto tcp from 10.8.0.3 to 192.168.20.10 port 5432
```

## 6. Application sur web-app

```bash
sudo apt install -y python3-psycopg
sudo mkdir -p /opt/myapp && sudo cp configs/app.py /opt/myapp/app.py
sudo cp configs/myapp.service /etc/systemd/system/myapp.service
```

Les paramètres de connexion sont fournis par un fichier d'environnement lisible seulement par le service :

```bash
sudo install -m 640 -o root -g www-data /dev/null /etc/myapp.env
# Contenu de /etc/myapp.env :
#   PGDATABASE=cloudsec
#   PGUSER=cloudsec_app
#   PGPASSWORD=<MOT_DE_PASSE>
sudo systemctl edit myapp
#   [Service]
#   EnvironmentFile=/etc/myapp.env
sudo systemctl daemon-reload && sudo systemctl enable --now myapp
```

## 7. Durcissement

### 7.1 SSH (Edge-VM et web-app)

```bash
sudo useradd -m -s /bin/bash notry && sudo usermod -aG sudo notry && sudo passwd notry
# Depuis le poste de l'administrateur :
ssh-keygen -t ed25519 -f notry
ssh-copy-id -i notry.pub notry@<EDGE_PUBLIC_IP>
```

Puis, une fois la connexion par clé vérifiée, créer `/etc/ssh/sshd_config.d/00-hardening.conf` :

```
PermitRootLogin no
PubkeyAuthentication yes
PasswordAuthentication no
KbdInteractiveAuthentication no
```

```bash
sudo sshd -t && sudo systemctl restart ssh
```

### 7.2 UFW sur Edge-VM

```bash
sudo ufw default deny incoming && sudo ufw default allow outgoing && sudo ufw default deny routed
sudo ufw allow 22/tcp comment 'SSH Administration'
sudo ufw allow in on eth0 to any port 80 proto tcp comment 'HTTP Nginx'
sudo ufw allow in on eth0 to any port 443 proto tcp comment 'HTTPS Nginx'
sudo ufw allow in on eth0 to any port 51820 proto udp comment 'WireGuard Public'
sudo ufw allow in on eth1 from 10.120.0.3 to any port 51820 proto udp comment 'WireGuard Web-App'
sudo ufw route allow in on wg0 out on wg0 from 10.8.0.0/24 to 10.8.0.0/24
sudo ufw route allow in on wg0 out on eth1 from 10.8.0.0/24 to 10.120.0.0/20
sudo ufw route allow in on wg0 out on eth0 from 10.8.0.0/24
sudo ufw logging low && sudo ufw enable
```

### 7.3 UFW sur web-app

```bash
sudo ufw default deny incoming && sudo ufw default allow outgoing
sudo ufw allow in on eth0 from 10.120.0.2 to any port 22 proto tcp comment 'SSH from Edge-VM'
sudo ufw allow in on eth0 from 10.120.0.2 to any port 5000 proto tcp comment 'Application from Edge-VM'
sudo ufw allow in on eth0 from 10.120.0.2 to any port 44729 proto udp comment 'WireGuard from Edge-VM'
sudo ufw allow in on wg0 from 10.8.0.1 to any port 5000 proto tcp comment 'Application via WireGuard'
sudo ufw allow in on wg0 from 10.8.0.1 to any port 22 proto tcp comment 'SSH via WireGuard'
sudo ufw logging low && sudo ufw enable
```

## 8. Rejouer les tests

Résultats attendus et preuves : [tests/README.md](../tests/README.md).

```bash
# T1, T2 : depuis un PC externe
nmap -Pn -sS -p- --min-rate 1000 <EDGE_PUBLIC_IP>
nmap -Pn -sU -p 51820 <EDGE_PUBLIC_IP>

# T3 : depuis un PC externe
nmap -Pn -p 22,80,443,5432 10.120.0.3

# T4 : chiffrement du tunnel
#   sur web-app :  nc -l 9999
#   sur Edge-VM :  sudo tcpdump -i wg0 -A port 9999        (message lisible)
#                  sudo tcpdump -i eth1 -X udp port 51820  (message chiffré)
#                  echo TEXTE_SECRET_TEST | nc 10.8.0.3 9999

# T5 : depuis web-app
psql -h 192.168.20.10 -U cloudsec_app -d cloudsec -W \
  -c "SELECT current_user, inet_client_addr();"

# T6 : redémarrer SRV-DATA, saisir la phrase secrète, puis
findmnt /srv/data && sudo pg_lsclusters

# T7 : depuis le poste de l'administrateur
ssh -o PubkeyAuthentication=no notry@<EDGE_PUBLIC_IP>   # doit être refusé

# T8 : sur Edge-VM et web-app
sudo apt install -y lynis && sudo lynis audit system
```
