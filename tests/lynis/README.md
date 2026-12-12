# Audits Lynis

Audit de sécurité des deux machines cloud avec Lynis 3.0.9, avant et après durcissement.

| Machine | Avant | Après | Avertissements | Suggestions |
|---|---|---|---|---|
| Edge-VM | 59 | **61** | 2 → 1 | 50 → 42 |
| web-app | 62 | **63** | 1 → **0** | 46 → 38 |

| Dossier | Contenu |
|---|---|
| [avant/edge-vm/](avant/edge-vm/) | Audit d'Edge-VM avant durcissement |
| [avant/web-app/](avant/web-app/) | Audit de web-app avant durcissement |
| [apres/edge-vm/](apres/edge-vm/) | Audit d'Edge-VM après durcissement |
| [apres/web-app/](apres/web-app/) | Audit de web-app après durcissement |

Les captures `capture-NN.png` suivent l'ordre d'affichage de l'audit dans le terminal.
