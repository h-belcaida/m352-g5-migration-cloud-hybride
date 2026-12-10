## Test C : Internet vers web-app (VM2)

**Objectif :** vérifier que web-app n'est pas joignable depuis Internet.

**Contexte :** web-app est dans le VPC DigitalOcean `10.120.0.0/20` (adresse `10.120.0.3`) et n'a pas d'IP publique ("Private-only"). Seule Edge-VM est exposée sur Internet.

**Machine de test :** PC externe Windows, connecté en Wi-Fi à un réseau domestique, hors infrastructure
**Date du test :** 8 décembre 2026, 23 h 55
**Commande exécutée :**

    Test-NetConnection 10.120.0.1 -Port 22

**Résultat attendu :** `TcpTestSucceeded : False`
**Résultat obtenu :** `PingSucceeded : False`, `TcpTestSucceeded : False`

### Remarque sur la cible

La sortie brute (`06_test_C.txt`) montre que la commande a visé `10.120.0.1`, et non l'adresse de web-app (`10.120.0.3`). Le résultat confirme qu'une adresse du VPC n'est pas routable depuis Internet, mais il ne vise pas directement web-app.

La joignabilité de web-app elle-même est démontrée par le scan Nmap du 9 décembre 2026 à 00 h 38 ([../../nmap/04_vm2_injoignable.txt](../../nmap/04_vm2_injoignable.txt)) : depuis le même PC externe, les ports 22, 80, 443 et 5432 de `10.120.0.3` sont tous `filtered`.

Pour une preuve complète, relancer :

    Test-NetConnection 10.120.0.3 -Port 22

et remplacer `06_test_C.txt` et `06_test_C.png` par le nouveau résultat.

### Conclusion

web-app est injoignable depuis Internet. L'accès à web-app passe uniquement par Edge-VM ou par le tunnel WireGuard, ce qui respecte l'architecture (flux Internet vers réseau privé interdit).

**Preuves :**
- Capture d'écran : `06_test_C.png`
- Sortie brute : `06_test_C.txt`
- Scan complémentaire : `../../nmap/04_vm2_injoignable.txt`
