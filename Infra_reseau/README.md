# Partie réseau : infrastructure de la ville intelligente

Simulation sous **Cisco Packet Tracer** du réseau de la ville intelligente de Tétouan. Il relie cinq sites : l'hôtel de ville, le centre de supervision et trois quartiers (Ensanche, médina, M'hannech).

## Ce que fait le réseau

- **Continuité :** chaque quartier est relié à l'hôtel de ville et à la supervision. Si une liaison tombe, OSPF fait basculer le trafic seul.
- **Adressage lisible :** dans le bloc `10.10.0.0/16`, le troisième octet donne le site et le service. Exemple : `10.10.32.15` est la caméra n° 15 de la médina.
- **Services :** DHCP, DNS, web, messagerie, FTP, Syslog et NTP.
- **Objets connectés :** 12 objets (feux, caméras, lampadaires, capteurs de CO2) suivis par un serveur IoT.
- **Sécurité :** un pare-feu ASA protège l'accès à Internet, le portail citoyen est isolé en DMZ, et des listes de contrôle d'accès (ACL) cloisonnent le Wi-Fi public et les objets.

## Installation

1. Installer [Cisco Packet Tracer](https://www.netacad.com/cisco-packet-tracer) **9.0.1 ou plus récent** (gratuit, avec un compte Cisco Networking Academy).
2. Ouvrir `tetouan_ville_intelligente.pkt`.
3. Attendre que les liaisons passent au vert. Les premiers pings peuvent échouer, le temps que le réseau se stabilise.

Identifiants (simulation uniquement) :

| Accès | Utilisateur | Mot de passe |
|---|---|---|
| Console des routeurs et commutateurs | aucun | `Tetouan@Con26` |
| Mode privilégié (`enable`) | aucun | `Tetouan@Admin26` |
| Tableau de bord IoT (`iot.tetouan`) | `supervision` | `IotTetouan2026` |

## Tests rapides

| Depuis | Action | Résultat attendu |
|---|---|---|
| `PC-MAIRIE-1` | `ping iot.tetouan` | Réponse du serveur IoT |
| `PC-CSU-1` | Ouvrir `iot.tetouan` dans le navigateur | Tableau de bord des 12 objets, après connexion |
| `PC-HABITANT` | Ouvrir `203.0.113.10` dans le navigateur | Portail citoyen |
| `TEL-PUBLIC-1` | `ping 10.10.11.10` (serveur de la mairie) | Refusé |
| `R-MHA` | Couper `Se0/0/0`, puis `traceroute 10.10.11.10` | Le trafic passe par la supervision |

Des démonstrations pas à pas sont proposées dans [example_simulation.md](example_simulation.md).

Les choix d'architecture, les configurations et tous les tests sont détaillés dans la partie 1 du [rapport](<../docs/rapport/Rapport_final_Reseau d'une ville intelligente.pdf>).
