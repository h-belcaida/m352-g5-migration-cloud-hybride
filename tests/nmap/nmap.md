## Mission 1 : Scan Nmap depuis Internet

**Objectif :** vérifier qu'un attaquant sur Internet ne voit que les services prévus sur Edge-VM (seule machine avec IP publique) et ne peut pas atteindre web-app (VM2).

**Machine de test :** PC externe Windows, hors infrastructure
**Cible :** Edge-VM, IP publique `<EDGE_PUBLIC_IP>` (masquée dans le dépôt)
**Date des tests :** 8 décembre 2026, 23 h 13, au 9 décembre 2026, 00 h 38
**Outil :** Nmap 7.80

### Fichiers de preuves

| Fichier | Contenu |
|---|---|
| `01_tcp_vm1.txt` | Scan TCP complet (65535 ports) d'Edge-VM |
| `02_udp_wireguard.txt` | Scan du port UDP 51820 (WireGuard) |
| `03_detail_443.txt` | Détection de service sur le port 443 |
| `04_vm2_injoignable.txt` | Test de joignabilité de web-app (VM2) |

### Commandes exécutées

    nmap -Pn -sS -p- --min-rate 1000 -oN 01_tcp_vm1.txt <EDGE_PUBLIC_IP>
    nmap -Pn -sU -p 51820 -oN 02_udp_wireguard.txt <EDGE_PUBLIC_IP>
    nmap -Pn -sV -p 443 -oN 03_detail_443.txt <EDGE_PUBLIC_IP>
    nmap -Pn -p 22,80,443,5432 -oN 04_vm2_injoignable.txt 10.120.0.3

### Résultats obtenus

| Test | Attendu | Obtenu | Verdict |
|---|---|---|---|
| 22/tcp (SSH) | filtré, ou limité à l'IP de l'administrateur | **open** | Écart |
| 80/tcp (HTTP) | open, redirection vers 443 | open | Conforme |
| 443/tcp (HTTPS) | open | open (`tcpwrapped` avec `-sV`) | Conforme |
| Autres ports TCP (65532) | filtrés | filtrés | Conforme |
| 51820/udp (WireGuard) | open\|filtered | open\|filtered | Conforme |
| web-app `10.120.0.3` (22, 80, 443, 5432) | injoignable | tous `filtered` | Conforme |

### Interprétation

- **80/tcp** est ouvert volontairement : Nginx y répond uniquement par une redirection vers HTTPS. Aucun contenu n'est servi en clair.
- **443/tcp** est le service web exposé, tenu par le reverse proxy Nginx. Nmap affiche `tcpwrapped` car la détection de version n'a pas abouti (poignée de main TLS avec certificat autosigné) ; le port est bien ouvert.
- **51820/udp** en `open|filtered` est normal : WireGuard ne répond pas aux paquets non authentifiés, ce qui rend le port furtif.
- **22/tcp** est joignable depuis tout Internet. Le pare-feu cloud DigitalOcean et UFW autorisent SSH depuis n'importe quelle source (voir `preuves/2-reseau/`). Le risque est réduit par le durcissement SSH (authentification par clé uniquement, mot de passe refusé : voir `preuves/hardening/`), mais la règle prévue « SSH seulement depuis l'IP de l'administrateur » n'est pas encore appliquée.
- **web-app** n'a pas d'IP publique et son réseau privé n'est pas routable depuis Internet : les quatre ports testés sont filtrés.

### Conclusion

Depuis Internet, Edge-VM n'expose que **22/tcp, 80/tcp, 443/tcp et 51820/udp** ; tous les autres ports TCP sont filtrés. web-app est injoignable, conformément à la règle « Internet vers subnet privé et vers le site : interdit ».

**Action corrective :** restreindre le port 22 d'Edge-VM à l'IP de l'administrateur (ou au tunnel WireGuard) dans le pare-feu cloud DigitalOcean et dans UFW, puis relancer `01_tcp_vm1.txt` : seuls 80/tcp et 443/tcp doivent alors apparaître ouverts.
