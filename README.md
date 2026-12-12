# Migration sécurisée vers une architecture Cloud hybride

Projet du module M352 "Sécurité de la virtualisation et du Cloud Computing" (ENSIASD), groupe G5, sous-groupe A, sujet 6.
Encadrant : Pr. Mohamed Amine AGALIT.
Dépôt Git : https://github.com/h-belcaida/m352-g5-migration-cloud-hybride

Migration d'un système d'information local vers une architecture hybride : les services exposés et l'application passent sur le cloud public (DigitalOcean), les données sensibles restent sur site (VMware) sur un volume chiffré, et un tunnel WireGuard chiffré relie les deux.

## Livrables

| Livrable | Emplacement |
|---|---|
| Rapport final (PDF) | [livrables/rapport-final-G5-sujet6.pdf](livrables/rapport-final-G5-sujet6.pdf) |
| Présentation (PowerPoint et PDF) | [livrables/presentation-G5-sujet6.pptx](livrables/presentation-G5-sujet6.pptx), [livrables/presentation-G5-sujet6.pdf](livrables/presentation-G5-sujet6.pdf) |
| Architecture finale | [docs/architecture.png](docs/architecture.png) (source : [docs/architecture.svg](docs/architecture.svg)) |
| Procédure de lancement et de reproduction | [docs/procedure-reproduction.md](docs/procedure-reproduction.md) |
| Scripts et fichiers de configuration | [configs/](configs/) |
| Preuves et captures | [preuves/](preuves/README.md) |
| Tests et résultats | [tests/](tests/README.md) |

## Architecture finale

![Architecture hybride DigitalOcean](docs/architecture.png)

- **Seule Edge-VM est exposée sur Internet.** Elle termine HTTPS (Nginx) et relaie les requêtes vers web-app par le réseau privé du VPC.
- **web-app n'a pas d'IP publique** ("Private-only") ni de NAT Gateway. Seule Edge-VM peut la joindre.
- **Le tunnel WireGuard** (`10.8.0.0/24`, UDP 51820) relie Edge-VM (serveur), web-app et OPNsense.
- **Les données restent sur site.** PostgreSQL tourne sur SRV-DATA, dans la zone Données derrière OPNsense, sur un volume chiffré LUKS. Seule web-app y accède, par le tunnel, sur le port 5432.

| Machine | Emplacement | Adressage | Rôle |
|---|---|---|---|
| Edge-VM | DigitalOcean, 1 Go / 25 Go | IP publique, VPC `10.120.0.2`, wg `10.8.0.1` | Nginx HTTPS, reverse proxy, serveur WireGuard |
| web-app | DigitalOcean, 512 Mo / 10 Go | VPC `10.120.0.3`, wg `10.8.0.3` | Application web Python (service systemd `myapp`) |
| OPNsense | VMware | LAN `192.168.10.1`, Données `192.168.20.1`, wg `10.8.0.2` | Pare-feu du site, client WireGuard |
| ADMIN-SITE | VMware, zone Utilisateurs | `192.168.10.10` | Poste d'administration (Xubuntu) |
| SRV-DATA | VMware, zone Données | `192.168.20.10` | PostgreSQL 16 sur volume chiffré LUKS |

## Contrôles de sécurité

| Contrôle | Mise en œuvre |
|---|---|
| Réduction de l'exposition | Une seule machine avec IP publique ; web-app "Private-only" |
| Filtrage | Pare-feu cloud DigitalOcean, UFW sur les deux VM (refus par défaut), règles OPNsense |
| Chiffrement en transit | WireGuard entre le cloud et le site ; HTTPS (TLS 1.2 / 1.3) vers les utilisateurs |
| Chiffrement au repos | Volume LUKS2 pour PostgreSQL, phrase secrète demandée au démarrage |
| Accès à la base | Une seule source autorisée (`10.8.0.3/32`), SCRAM-SHA-256, rôle avec droit `SELECT` seul |
| Durcissement | SSH par clé uniquement, connexion `root` interdite, compte nominatif, mises à jour |

## Résultats des tests

| Test | Résultat |
|---|---|
| Scan Nmap d'Edge-VM depuis Internet | Seuls 22 (SSH par clé), 80 (redirection) et 443 ouverts en TCP ; 51820/udp furtif |
| web-app depuis Internet | Injoignable (tous les ports filtrés) |
| Chiffrement du tunnel (tcpdump) | Message lisible sur `wg0`, illisible sur le réseau |
| Accès de web-app à PostgreSQL | Connexion réussie par le tunnel |
| LUKS après redémarrage | Volume remonté, PostgreSQL en ligne |
| SSH par mot de passe | Refusé |
| Lynis avant / après | Edge-VM 59 → **61**, web-app 62 → **63** |

Détails : [tests/README.md](tests/README.md).

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| [livrables/](livrables/) | Rapport final et présentation |
| [lien-depot-git.txt](lien-depot-git.txt) | Lien vers le dépôt Git |
| [docs/](docs/) | Architecture, [procédure de reproduction](docs/procedure-reproduction.md), [infrastructure DigitalOcean](docs/infrastructure-digitalocean.md), [journal SRV-DATA / PostgreSQL](docs/journal-srv-data-postgresql.md), [historique Oracle Cloud](docs/historique-oci/) |
| [configs/](configs/) | Nginx (`nginx.conf`), WireGuard (`wg-edge-vm.conf`, `wg-web-app.conf`, `wg-opnsense.conf`), application (`app.py`, `myapp.service`), données fictives (`donnees-fictives.sql`) |
| [preuves/](preuves/README.md) | Captures rangées par partie |
| [tests/](tests/README.md) | Nmap, tcpdump, test de flux, audits Lynis |

## Historique : changement de fournisseur cloud

L'architecture validée en phase 2 était prévue sur Oracle Cloud (Always Free). La première machine y a été créée, mais la seconde a été refusée faute de capacité Ampere A1. La partie cloud a été déployée sur DigitalOcean avec les mêmes principes de sécurité. Les fichiers de cette première étape sont conservés dans [docs/historique-oci/](docs/historique-oci/).

## Équipe

| Membre | Rôle |
|--------|------|
| Haitam BELCAIDA (coordinateur) | Coordination et architecture, choix des outils, rapport, présentation, dépôt Git |
| Mohammed ELFADLAOUI | Création des machines (cloud et VMware), SRV-DATA |
| Issam ELBAY | PostgreSQL et chiffrement LUKS, application web, tunnel WireGuard, durcissement SSH |
| Marouane BEKKAOUI | Réseau cloud, règles de filtrage (DigitalOcean, UFW, OPNsense) |
| Abderemane ABDALLAH | Mise en place initiale du tunnel WireGuard |
| Hajar LAQLIB | Tests et preuves |

## Sécurité du dépôt

Aucun mot de passe, jeton, clé privée ni secret n'est publié. Les clés privées sont remplacées par des valeurs fictives, l'adresse IP publique par `<EDGE_PUBLIC_IP>`, et les captures sont masquées.
