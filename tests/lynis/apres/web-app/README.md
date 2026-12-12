# Audit Lynis après durcissement : web-app

| Indicateur | Avant | Après |
|---|---|---|
| Hardening index | 62 | **63** |
| Tests effectués | 255 | 236 |
| Avertissements | 1 | **0** |
| Suggestions | 46 | 38 |
| Pare-feu détecté | Oui | Oui (UFW) |

Captures : résultats et suggestions dans `capture-18.png`, score final dans `capture-23.png`. Audit "avant" : [../../avant/web-app/](../../avant/web-app/).

## Pistes d'amélioration (suggestions Lynis)

- Installer `libpam-tmpdir` pour isoler `$TMP` par session.
- Installer un antimalware (aucun détecté).
