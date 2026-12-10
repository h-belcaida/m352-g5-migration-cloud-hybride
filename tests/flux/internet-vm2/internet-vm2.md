## Test C : Internet → VM2 (app-int)

**Objectif :** vérifier que VM2 n'est pas joignable depuis Internet.

**Contexte :** VM2 est dans le subnet privé (10.0.2.0/24) et n'a pas d'IP publique. Seule VM1 (edge) est exposée, sur 443/tcp et 51820/udp.

**Machine de test :** PC externe (Windows, réseau hors infrastructure)
**Date du test :** JJ/MM/AAAA HH:MM
**Commande :**

    Test-NetConnection 10.0.2.X -Port 22

**Résultat attendu :** `TcpTestSucceeded : False`
**Résultat obtenu :** `TcpTestSucceeded : False` ✅

**Conclusion :** VM2 est injoignable depuis Internet. L'accès à VM2 passe uniquement par VM1 ou par le tunnel WireGuard, ce qui respecte l'architecture (flux Internet vers subnet privé interdit).

**Preuves :**
- Capture d'écran : `06_test_C.png`
- Sortie brute : `06_test_C.txt`

