# Tests et résultats

Chaque contrôle de sécurité est vérifié par un test reproductible. Les sorties brutes et les captures sont rangées dans les sous-dossiers.

| # | Test | Résultat | Détail |
|---|---|---|---|
| T1 | Ports TCP d'Edge-VM depuis Internet (Nmap, 65 535 ports) | 22 (SSH par clé), 80 (redirection), 443 ouverts ; reste filtré | [nmap/](nmap/) |
| T2 | Port WireGuard depuis Internet | 51820/udp `open\|filtered` (WireGuard ignore les paquets non authentifiés) | [nmap/](nmap/) |
| T3 | web-app depuis Internet | Tous les ports filtrés | [flux/](flux/), [nmap/](nmap/) |
| T4 | Chiffrement du tunnel (tcpdump) | Message lisible sur `wg0`, illisible sur `eth1` | [tcpdump/](tcpdump/) |
| T5 | web-app vers PostgreSQL par le tunnel | Connexion réussie, client vu comme `10.8.0.3` | [../preuves/4-donnees/](../preuves/4-donnees/) |
| T6 | LUKS et PostgreSQL après redémarrage | Volume remonté, cluster en ligne | [../preuves/4-donnees/](../preuves/4-donnees/) |
| T7 | SSH par mot de passe | Refusé (`Permission denied (publickey)`) | [../preuves/7-durcissement/](../preuves/7-durcissement/) |
| T8 | Audit Lynis avant / après | Edge-VM 59 → 61, web-app 62 → 63 | [lynis/](lynis/) |

La procédure pour rejouer ces tests est décrite dans [docs/procedure-reproduction.md](../docs/procedure-reproduction.md).
