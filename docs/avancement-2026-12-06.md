# Migration sécurisée vers une architecture Cloud hybride

Projet M352 « Sécurité de la virtualisation et du Cloud Computing », ENSIASD, groupe G5, sous-groupe A, sujet 6.

Migration progressive d’un système local vers DigitalOcean. L’application est hébergée dans le cloud; les données PostgreSQL restent sur site, derrière OPNsense. WireGuard relie les deux environnements.

État documentaire : 6 décembre 2026. Aucune adresse publique réelle, clé privée ou mot de passe n’est publié.

## Architecture et adressage

![Architecture hybride DigitalOcean](docs/architecture.png)

Source modifiable : [docs/architecture_hybride_digitalocean.svg](docs/architecture_hybride_digitalocean.svg). L’ancien schéma OCI reste conservé pour l’historique dans docs/architecture-v1-oci.png.

- Edge-VM est la seule machine cloud exposée. Elle fournit Nginx HTTPS, reverse proxy et serveur WireGuard.
- web-app est privée dans le VPC, sans adresse IP publique; elle exécute le service Python myapp sur TCP 5000.
- OPNsense assure le filtrage et relie les zones VMware au tunnel.
- SRV-DATA héberge PostgreSQL sur un volume chiffré LUKS.
- Le flux de données attendu est limité à web-app → Edge-VM → OPNsense → SRV-DATA, TCP 5432.

| Machine / interface | Adresse | Rôle |
|---|---|---|
| Edge-VM, VPC | 10.120.0.2 | Passerelle cloud privée |
| Edge-VM, WireGuard | 10.8.0.1 | Serveur du tunnel |
| web-app, VPC | 10.120.0.3 | Application privée |
| web-app, WireGuard | 10.8.0.3 | Pair applicatif |
| OPNsense, LAN | 192.168.10.1 | Passerelle Utilisateurs |
| OPNsense, Données | 192.168.20.1 | Passerelle Données |
| OPNsense, WireGuard | 10.8.0.2 | Pair du site |
| SRV-DATA | 192.168.20.10 | PostgreSQL, TCP 5432 |

L’adresse publique d’Edge-VM est remplacée par <EDGE_PUBLIC_IP> dans les documents; flouter les captures avant publication.

## Machines et état

| Machine | Environnement | Rôle et état confirmé |
|---|---|---|
| Edge-VM | DigitalOcean | Nginx HTTPS, reverse proxy, WireGuard; forwarding opérationnel |
| web-app | DigitalOcean | Service systemd myapp actif sur TCP 5000; accès PostgreSQL validé depuis le terminal |
| OPNsense | VMware | Pare-feu du site et pair WireGuard; tunnel opérationnel |
| ADMIN-SITE | VMware | Poste d’administration, réseau Utilisateurs |
| SRV-DATA | VMware | Ubuntu, volume LUKS, PostgreSQL 16.15 |

## État d’avancement vérifié au 6 décembre 2026

| Partie | État |
|---|---|
| Machines cloud et VMware | Déployées |
| Réseau, pare-feu et routage | Configurés |
| WireGuard et forwarding Edge-VM | Pairs et transfert opérationnels |
| PostgreSQL sur SRV-DATA | PostgreSQL 16.15; base cloudsec; rôle cloudsec_app |
| Stockage PostgreSQL | Volume LUKS monté sous /srv/data; démarrage après déverrouillage vérifié |
| Accès web-app → PostgreSQL | Authentification et requêtes SQL réussies; adresse cliente vue par PostgreSQL : 10.8.0.3 |
| Application Python → PostgreSQL | À faire : l’application répond encore une page HTML statique |
| Test Hajar | À faire après l’intégration applicative |
| Rapport, présentation et vidéo | À préparer après la validation complète |

Preuve SQL : [preuves/7-postgresql/connexion-postgresql.png](preuves/7-postgresql/connexion-postgresql.png). Détails des étapes, commandes et règles OPNsense : [docs/realisation-postgresql-wireguard.md](docs/realisation-postgresql-wireguard.md).

Le dossier `preuves/7-postgresql/` comprend 14 captures finales relues : configuration OPNsense PostgreSQL appliquée, écoute PostgreSQL, règle `pg_hba`, rôle/base, chiffrement et montage LUKS, `crypttab`, vérification `fstab`, déverrouillage et remontage après reboot, résolution DNS et mise à jour APT réussie, plus la connexion distante. Les captures d’installation initiale d’Ubuntu et d’application effective des règles OPT1 DNS/APT ne sont pas présentes; les étapes documentées viennent des commandes et messages confirmés dans le chat. Les captures d’échec, d’éditeur non enregistré, d’état initial et de règles encore en édition ont été écartées.

## Vérification distante de PostgreSQL

Commande exécutée sur web-app :

    PGCONNECT_TIMEOUT=5 psql -h 192.168.20.10 -p 5432 -U cloudsec_app -d cloudsec -W -c "SELECT current_user, current_database(), inet_client_addr(), version();"

Résultat : current_user = cloudsec_app; current_database = cloudsec; inet_client_addr = 10.8.0.3; version PostgreSQL 16.15.

Une deuxième commande SELECT 1 AS connectivity_test, NOW() AS database_time; a retourné connectivity_test = 1. Le mot de passe est saisi à l’invite et ne doit apparaître ni dans une commande ni dans Git.


### Résultat réseau observé pendant le diagnostic

Depuis web-app, le routage de 192.168.20.10 passe par wg0 avec l’adresse source 10.8.0.3. Edge-VM avait le forwarding IPv4 actif et une route vers le serveur de données via wg0. Le pare-feu UFW avait une politique de transfert par défaut DROP; une règle ciblée a été ajoutée pour TCP 5432 de web-app vers SRV-DATA. Après son ajout, nc a confirmé que le port était accessible. Le ping ICMP vers SRV-DATA ne répondait toujours pas; ce résultat n’annule pas la validation TCP.
## Application web : état et prochaine étape

Sur web-app, l’unité systemd myapp lance /usr/bin/python3 /opt/myapp/app.py. Le programme utilise le module standard http.server et écoute sur 0.0.0.0:5000.

- curl sur 127.0.0.1 port 80 échoue car l’application n’écoute pas sur ce port.
- curl sur 127.0.0.1 port 5000 retourne HTTP 200 et la page « Hello Mates! ».
- L’application est statique : le test psql valide la connectivité depuis le shell, pas encore l’intégration applicative.
- Les modules Python psycopg et psycopg2 n’étaient pas installés lors de la vérification.
- L’intégration PostgreSQL dans myapp est prévue avec Issam. Le secret devra rester dans une configuration locale protégée, jamais dans Git.

Après l’intégration, valider la page locale sur web-app:5000, puis le même résultat via le proxy HTTPS d’Edge-VM.

## Tests et preuves

Les preuves existantes sont rangées dans preuves/. Les six captures PostgreSQL retenues et le journal technique sont dans preuves/7-postgresql/ et docs/realisation-postgresql-wireguard.md. Pour l’audit des preuves historiques manquantes, lire la section « Inventaire des captures effectivement incluses » du journal.

Le fichier tests/tests.md contient encore des valeurs historiques, notamment l’ancien réseau WireGuard 10.99.0.0/24. Le mettre à jour vers l’adressage courant 10.8.0.0/24 avant le test Hajar.

Parcours d’acceptation à terminer :

1. Vérifier les ports exposés sur Edge-VM depuis l’extérieur.
2. Vérifier la page via Nginx/HTTPS.
3. Vérifier les handshakes WireGuard et les routes actuelles.
4. Vérifier que web-app s’authentifie à PostgreSQL et exécute une requête.
5. Vérifier que les autres sources ne peuvent pas joindre TCP 5432.
6. Vérifier le résultat DB-backed via HTTPS.
7. Faire exécuter le parcours par Hajar et consigner les résultats.

## Contenu du dépôt

- configs/ : Nginx, WireGuard, service systemd exemple et données de démonstration.
- docs/ : architecture, procédures et journal de réalisation.
- preuves/ : captures classées par sujet.
- tests/ : liste des tests et rapports Lynis.

## Équipe

| Membre | Responsabilité |
|---|---|
| Haitam BELCAIDA | Coordination, architecture, rapport, présentation, dépôt Git |
| Mohammed ELFADLAOUI | Création des machines cloud et VMware |
| Issam ELBAY | PostgreSQL et chiffrement LUKS sur SRV-DATA |
| Marouane BEKKAOUI | Réseau cloud, filtrage et règles OPNsense |
| Abderemane ABDALLAH | Tunnel WireGuard |
| Hajar LAQLIB | Tests et preuves |

## Sécurité avant publication

- Ne jamais publier de clés privées WireGuard, clés prépartagées, mots de passe, passphrase LUKS, fichiers .env, dumps réels ou journaux contenant des secrets.
- Des captures de configuration pendant le dépannage ont exposé des éléments de clés privées. Elles sont exclues de cette contribution. Le masquage ne révoque pas une clé déjà divulguée; renouveler toute clé encore active qui a été exposée avant un usage réel.
- Remplacer ou flouter les adresses IP publiques.
- Vérifier chaque image et chaque diff avant le push. Cette contribution ne contient ni clé ni mot de passe.

## Finalisation

1. Intégrer PostgreSQL dans myapp et valider localement.
2. Vérifier le reverse proxy HTTPS de bout en bout.
3. Actualiser le README, les procédures et les tests.
4. Faire tester le projet par Hajar.
5. Vérifier les changements et pousser les fichiers retenus sur GitHub.
6. Enregistrer la démonstration vidéo complète.
7. Préparer le rapport et la présentation du groupe.
