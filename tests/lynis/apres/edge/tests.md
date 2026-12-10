# Audit Lynis après durcissement : Edge-VM

Lynis 3.0.9, lancé avec le compte administrateur `notry`.

| Indicateur | Avant | Après |
|---|---|---|
| Hardening index | 59 | **61** |
| Tests effectués | 263 | 245 |
| Avertissements | 2 | 1 |
| Suggestions | 50 | 42 |
| Mode de scan | Normal (root) | Pentest, non privilégié |
| Pare-feu détecté | | Oui (UFW) |

Captures : résultat final dans `img_25.png`, avertissements et suggestions à partir de `img_20.png`. Captures "avant" : [../../avant/edge/](../../avant/edge/).

## Avertissement restant

- `KRNL-5830` : redémarrage du système probablement nécessaire (noyau mis à jour). Solution : redémarrer Edge-VM.

## Limite de la comparaison

L'audit "avant" a été lancé en mode normal avec les droits root (263 tests), l'audit "après" en mode non privilégié (245 tests). Les scores ne sont donc pas strictement comparables. Pour une comparaison fiable, relancer l'audit "après" avec `sudo lynis audit system`, après le redémarrage demandé par `KRNL-5830`.

## Pistes d'amélioration (suggestions Lynis)

- Installer `fail2ban` pour bloquer les tentatives d'authentification répétées.
- Protéger le chargeur de démarrage GRUB par un mot de passe.
- Installer `libpam-tmpdir`, `apt-listbugs` et `apt-listchanges`.
- Installer un antimalware (aucun détecté).
