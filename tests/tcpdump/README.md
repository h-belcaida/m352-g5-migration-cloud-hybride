## Preuves de chiffrement WireGuard (Edge-VM ↔ web-app)

Ce dossier contient les captures réseau qui démontrent que le trafic envoyé
à travers le tunnel WireGuard est **chiffré sur le réseau** et **lisible
uniquement à l'intérieur du tunnel**.

### Contexte du test
- Tunnel WireGuard entre **Edge-VM** (10.8.0.1) et **web-app** (10.8.0.3).
- Le transport chiffré passe par le réseau privé `10.120.0.0/20`
  (interface `eth1` sur Edge-VM, UDP 51820).
- Un message de test (`TEXTE_SECRET_TEST`) est envoyé avec `netcat`
  de Edge-VM vers web-app (port TCP 9999) à travers le tunnel.

### Fichiers

| Fichier | Description |
|---|---|
| `wg0_clair.txt` | Capture texte (`tcpdump -A`) sur l'interface du tunnel `wg0`. Le trafic est **en clair** : la chaîne `TEXTE_SECRET_TEST` est lisible. |
| `wg0.pcap` | Même capture au format pcap, ouvrable dans Wireshark. |
| `eth1_chiffre.txt` | Capture texte (`tcpdump -X`) sur l'interface physique `eth1`, UDP 51820. Le trafic est **chiffré** : hexadécimal illisible, la chaîne de test est introuvable. |
| `eth1.pcap` | Même capture au format pcap, ouvrable dans Wireshark. |

### Conclusion
- **wg0** (avant chiffrement) : le contenu est lisible.
- **eth1** (après chiffrement, sur le réseau) : le contenu est illisible

Cela confirme que WireGuard protège la confidentialité des données
en transit.
