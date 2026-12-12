# Preuves

Captures d'écran rangées par partie. Les adresses IP publiques, les clés privées et les mots de passe sont masqués ou absents.

| Dossier | Partie |
|---|---|
| [1-machines/](1-machines/) | Création des machines (DigitalOcean, VMware, première étape Oracle Cloud) |
| [2-reseau/](2-reseau/) | VPC, pare-feu cloud DigitalOcean, UFW, réseaux VMware et OPNsense |
| [3-wireguard/](3-wireguard/) | Tunnel WireGuard |
| [4-donnees/](4-donnees/) | SRV-DATA : volume chiffré LUKS et PostgreSQL |
| [5-tests/](5-tests/) | Tests du site VMware (les tests de sécurité sont dans [tests/](../tests/)) |
| [6-services/](6-services/) | Nginx HTTPS et application web |
| [7-durcissement/](7-durcissement/) | Durcissement SSH et mises à jour |

## 1. Machines

| Vérification | Captures |
|---|---|
| Droplets DigitalOcean | [Edge-VM et web-app actifs, web-app "Private-only"](1-machines/digitalocean-creation-droplets.png), [nom et adresses d'Edge-VM](1-machines/digitalocean-edge-vm-hostname-ip.png), [nom et adresse de web-app](1-machines/digitalocean-web-app-hostname-ip.png) |
| Machines VMware | [paramètres OPNsense](1-machines/opnsense-vmware.png), [démarrage depuis le disque](1-machines/opnsense-demarrage-disque.png), [bureau ADMIN-SITE](1-machines/admin-site-xubuntu.png) |
| Première étape Oracle Cloud (historique) | [VM1 avant](1-machines/oci-vm1-avant.png) et [après redimensionnement](1-machines/oci-vm1-apres.png), [contrôle sous Ubuntu](1-machines/oci-vm1-controle-ubuntu.png), [VM2 refusée faute de capacité](1-machines/oci-vm2-capacite.png), [SSH depuis Windows](1-machines/oci-ssh-windows.png), [comptes de l'équipe](1-machines/oci-comptes-equipe.png) |

## 2. Réseau et filtrage

| Vérification | Captures |
|---|---|
| VPC DigitalOcean | [réseau d'Edge-VM](2-reseau/digitalocean-edge-vm-reseau.png), [web-app sans IP publique ni NAT](2-reseau/digitalocean-web-app-private-only.png), [ping d'Edge-VM vers web-app](2-reseau/vpc-ping-edge-vm-vers-web-app.png) |
| Pare-feu cloud : vue d'ensemble | [01](2-reseau/01-digitalocean-cloud-firewalls-overview.png) |
| Pare-feu cloud : web-app | [entrant](2-reseau/02-web-app-inbound-firewall-rules.png), [sortant](2-reseau/03-web-app-outbound-firewall-rules.png), [ICMP](2-reseau/04-web-app-icmp-access-rule.png), [UDP 44729](2-reseau/05-web-app-udp-port-44729-rule.png), [SSH limité à Edge-VM](2-reseau/06-web-app-restricted-ssh-access-rule.png), [TCP 5000](2-reseau/07-web-app-tcp-port-5000-rule.png) |
| Pare-feu cloud : Edge-VM | [sortant](2-reseau/08-edge-vm-outbound-firewall-rules.png), [HTTPS](2-reseau/09-edge-vm-https-access-rule.png), [entrant](2-reseau/10-edge-vm-inbound-firewall-rules.png), [ICMP depuis le VPC](2-reseau/11-edge-vm-private-network-icmp-rule.png), [UDP 51820](2-reseau/12-edge-vm-udp-port-51820-rule.png), [HTTP](2-reseau/13-edge-vm-http-access-rule.png) |
| UFW sur web-app | [iptables](2-reseau/15-web-app-iptables-rules-verification.png), [activation et état](2-reseau/16-web-app-ufw-activation-and-status-verification.png), [règles et WireGuard](2-reseau/17-web-app-ufw-rules-and-wireguard-verification.png), [règles entrantes](2-reseau/18-web-app-ufw-inbound-rules-configuration.png), [politiques par défaut](2-reseau/19-web-app-ufw-default-security-policies.png) |
| UFW sur Edge-VM | [politiques par défaut](2-reseau/14-edge-vm-ufw-default-security-policies.png), [règles actives](2-reseau/20-edge-vm-active-ufw-rules-verification.png), [règles de transfert](2-reseau/21-edge-vm-ufw-routing-and-forwarding-rules.png), [règles et WireGuard](2-reseau/22-edge-vm-ufw-rules-and-wireguard-configuration-verification.png), [règles entrantes](2-reseau/23-edge-vm-ufw-inbound-rules-configuration.png) |
| Site VMware | [réseaux virtuels](2-reseau/vmware-vmnet.png), [affectation des interfaces OPNsense](2-reseau/opnsense-affectation.png), [adresses OPNsense](2-reseau/opnsense-adressage.png), [adresse ADMIN-SITE](2-reseau/admin-site-ipv4.png) |
| Oracle Cloud (historique) | [sous-réseaux du VCN](2-reseau/oci-sous-reseaux.png) |

## 3. Tunnel WireGuard

| Vérification | Captures |
|---|---|
| Activation sur web-app | [service `wg-quick@wg0` activé](3-wireguard/enabling-wireguard-on-web-vm.png) |
| Handshake web-app / Edge-VM | [`wg show` sur web-app](2-reseau/17-web-app-ufw-rules-and-wireguard-verification.png) |
| Configuration du serveur | [adresses et pairs sur Edge-VM](2-reseau/22-edge-vm-ufw-rules-and-wireguard-configuration-verification.png) |

## 4. Données sensibles (SRV-DATA)

| Vérification | Captures |
|---|---|
| Volume chiffré LUKS | [création, formatage et montage](4-donnees/11-luks-format-ext4-mount-success.png), [`crypttab`](4-donnees/12-crypttab-luks-uuid.png), [`fstab` vérifié](4-donnees/13-fstab-verify-success.png) |
| Redémarrage | [phrase secrète demandée](4-donnees/14-luks-unlock-at-reboot.png), [volume remonté](4-donnees/15-mount-after-reboot.png), [cluster PostgreSQL en ligne](4-donnees/18-postgres-cluster-after-luks-reboot.png) |
| PostgreSQL | [adresse d'écoute](4-donnees/04-postgresql-adresse-ecoute.png), [`pg_hba.conf`](4-donnees/07-pg-hba-regle-web-app.png), [rôle et base](4-donnees/08-creation-role-et-base.png), [écoute réseau](4-donnees/09-postgresql-ecoute-reseau.png), [table `clients`](4-donnees/table-client-create.png) |
| Filtrage | [règle OPNsense PostgreSQL](4-donnees/02-opnsense-regle-postgresql-active.png) |
| Accès depuis web-app | [connexion par le tunnel](4-donnees/connexion-postgresql.png) |
| Installation | [résolution DNS via OPNsense](4-donnees/16-dns-resolution-via-opnsense.png), [mise à jour APT](4-donnees/17-apt-update-success.png) |

Journal détaillé : [docs/journal-srv-data-postgresql.md](../docs/journal-srv-data-postgresql.md).

## 5. Tests du site

| Vérification | Captures |
|---|---|
| Accès à OPNsense depuis ADMIN-SITE | [ping](5-tests/admin-site-ping-opnsense.png), [page de connexion HTTPS](5-tests/admin-site-https-opnsense.png) |

## 6. Services exposés

| Vérification | Captures |
|---|---|
| Nginx | [installation](6-services/nginx-install.png), [écoute sur le port 80](6-services/nginx-port-80.png), [page d'accueil](6-services/nginx-welcome.png) |
| HTTPS | [certificat autosigné](6-services/nginx-certificat-autosigne.png) |
| Application | [service systemd `myapp` actif](6-services/myapp-service.png) |

## 7. Durcissement

| Vérification | Captures |
|---|---|
| Compte d'administration | [création de `notry`](7-durcissement/creation-compte-notry.png), [répertoire](7-durcissement/creation-repertoire-admin.png) |
| Clés SSH | [génération (Edge-VM)](7-durcissement/generation-cle-ssh-notry.png), [copie de la clé](7-durcissement/copie-cle-ssh-vers-edge-vm.png), [génération (web-app)](7-durcissement/generation-cle-ssh-web-app.png) |
| Configuration SSH | [`00-hardening.conf`](7-durcissement/config-ssh-durcie-web-app.png) |
| Vérifications | [mot de passe refusé](7-durcissement/authentification-mot-de-passe-refusee.png), [connexion par clé](7-durcissement/connexion-par-cle-edge-vm.png), [connexion réussie](7-durcissement/connexion-ssh-reussie.png) |
| Mises à jour | [`apt update && apt upgrade`](7-durcissement/mise-a-jour-paquets.png) |
