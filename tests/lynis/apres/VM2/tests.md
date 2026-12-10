# Audit Lynis après durcissement : web-app (VM2)

Lynis 3.0.9, lancé avec le compte administrateur `notry`.

| Indicateur | Avant | Après |
|---|---|---|
| Hardening index | 62 | **63** |
| Tests effectués | 255 | 236 |
| Avertissements | 1 | **0** |
| Suggestions | 46 | 38 |
| Mode de scan | Normal (root) | Pentest, non privilégié |
| Pare-feu détecté | | Oui (UFW) |

Captures : résultat final dans `img23.png`, avertissements et suggestions dans `img18.png`. Captures "avant" : [../../avant/VM2/](../../avant/VM2/).

## Limite de la comparaison

L'audit "avant" a été lancé en mode normal avec les droits root (255 tests), l'audit "après" en mode non privilégié (236 tests). Les scores ne sont donc pas strictement comparables. Pour une comparaison fiable, relancer l'audit "après" avec `sudo lynis audit system`.

## Pistes d'amélioration (suggestions Lynis)

- Installer `libpam-tmpdir` pour isoler `$TMP` par session.
- Installer un antimalware (aucun détecté).
