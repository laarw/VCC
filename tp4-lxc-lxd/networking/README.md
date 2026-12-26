# Exercice 4 : réseau

## Schéma
ct01 eth0 (10.10.10.75/24)
  -> paire veth (vethbd6e9dd2 côté hôte)
  -> bridge lxdbr0 (10.10.10.1 : passerelle, DHCP, DNS)
  -> NAT sur l'hôte
  -> ens33 (192.168.184.143)
  -> NAT VMware -> Internet

## Tests
| Test depuis ct01 | Résultat |
|---|---|
| IP / préfixe | 10.10.10.75/24 |
| Passerelle | 10.10.10.1 |
| ping ct02 (10.10.10.7) | 3/3, environ 0,08 ms |
| ping 8.8.8.8 | 3/3, environ 40 ms |
| getent hosts ubuntu.com | résolu (adresses IPv6) |

## Réponses
4.2 Si le ping vers une IP réussit mais que la résolution du nom échoue, c'est
un problème DNS. Si le ping vers l'IP échoue aussi, c'est un problème réseau.

4.3 Le NAT remplace l'adresse privée 10.10.10.x par celle de l'hôte pour que
les réponses puissent revenir.
