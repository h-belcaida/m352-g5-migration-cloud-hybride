## Mission 1 : Scan Nmap depuis Internet

**Objectif :** vérifier qu'un attaquant sur Internet ne voit que les services prévus sur Edge-VM (seule machine avec IP publique) et ne peut atteindre web-app (VM2).

**Machine de test :** PC externe Windows, hors infrastructure
**Cible :** Edge-VM, IP publique <EDGE_PUBLIC_IP>
**Date des tests :** JJ/12/2026 HH:MM
**Outil :** Nmap 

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

### Résultats

| Test | Attendu | Obtenu |
|---|---|---|
| 443/tcp | open (Nginx) 
| 51820/udp | open\|filtered
| Autres ports TCP | filtered / closed
| web-app (VM2) | injoignable 

### Interprétation

- **443/tcp** : seul service web exposé, tenu par le reverse proxy Nginx.
- **51820/udp** en `open|filtered` est normal : WireGuard ne répond pas aux paquets non authentifiés, ce qui rend le port furtif.
- **Autres ports** : filtrés, donc aucune surface d'attaque supplémentaire (SSH, base de données, etc.).
- **web-app** : pas d'IP publique et réseau privé non routable depuis Internet.

### Conclusion

Depuis Internet, seuls **443/tcp** et **51820/udp** sont atteignables sur Edge-VM. web-app est injoignable, conformément à la règle « Internet vers subnet privé et vers le site : interdit ».
