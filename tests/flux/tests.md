# Tests de flux

Chaque test vérifie qu'un flux réseau est autorisé ou bloqué conformément à la matrice de flux de l'architecture.

| Test | Flux | Attendu | Résultat | Détail |
|---|---|---|---|---|
| C | Internet vers web-app (`10.120.0.3`) | Bloqué | Bloqué | [internet-vm2/internet-vm2.md](internet-vm2/internet-vm2.md) |

Tests complémentaires réalisés dans d'autres dossiers :

| Vérification | Résultat | Détail |
|---|---|---|
| Ports exposés par Edge-VM depuis Internet | 22, 80, 443/tcp et 51820/udp ouverts ; SSH à restreindre | [../nmap/nmap.md](../nmap/nmap.md) |
| Chiffrement du trafic dans le tunnel WireGuard | Lisible sur `wg0`, chiffré sur `eth1` | [../tcpdump/tcpdump.md](../tcpdump/tcpdump.md) |
| web-app vers PostgreSQL (SRV-DATA) via le tunnel | Connexion et requêtes SQL réussies | [../../preuves/7-postgresql/](../../preuves/7-postgresql/) |
