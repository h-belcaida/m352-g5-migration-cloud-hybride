# Audit Lynis après durcissement : Edge-VM

| Indicateur | Avant | Après |
|---|---|---|
| Hardening index | 59 | **61** |
| Tests effectués | 263 | 245 |
| Avertissements | 2 | 1 |
| Suggestions | 50 | 42 |
| Pare-feu détecté | Oui | Oui (UFW) |

Captures : avertissements et suggestions à partir de `capture-20.png`, score final dans `capture-25.png`. Audit "avant" : [../../avant/edge-vm/](../../avant/edge-vm/).

## Avertissement restant

- `KRNL-5830` : redémarrage du système nécessaire après la mise à jour du noyau. Il disparaît après redémarrage.

## Pistes d'amélioration (suggestions Lynis)

- Installer `fail2ban` pour bloquer les tentatives d'authentification répétées.
- Protéger le chargeur de démarrage GRUB par un mot de passe.
- Installer `libpam-tmpdir`, `apt-listbugs` et `apt-listchanges`.
- Installer un antimalware (aucun détecté).
