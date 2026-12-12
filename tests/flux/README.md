# Test C : Internet vers web-app

**Objectif :** vérifier que web-app n'est pas joignable depuis Internet.

**Contexte :** web-app est dans le VPC DigitalOcean `10.120.0.0/20` (adresse `10.120.0.3`) et n'a pas d'IP publique ("Private-only"). Seule Edge-VM est exposée sur Internet.

**Machine de test :** PC externe Windows, connecté à un réseau domestique, hors infrastructure
**Date du test :** 8 décembre 2026, 23 h 55

## Commande et résultat

    Test-NetConnection 10.120.0.1 -Port 22

Résultat : `PingSucceeded : False`, `TcpTestSucceeded : False`. Aucune adresse du VPC n'est routable depuis Internet.

Complément : le scan Nmap du 9 décembre 2026 ([../nmap/04_vm2_injoignable.txt](../nmap/04_vm2_injoignable.txt)) vise directement web-app (`10.120.0.3`) depuis le même PC externe. Les ports 22, 80, 443 et 5432 sont tous `filtered`.

## Conclusion

web-app est injoignable depuis Internet. L'accès à web-app passe uniquement par Edge-VM ou par le tunnel WireGuard, ce qui respecte l'architecture (flux Internet vers réseau privé interdit).

## Preuves

- Capture d'écran : [test-c-internet-web-app.png](test-c-internet-web-app.png)
- Sortie brute : [test-c-internet-web-app.txt](test-c-internet-web-app.txt)
- Scan complémentaire : [../nmap/04_vm2_injoignable.txt](../nmap/04_vm2_injoignable.txt)
