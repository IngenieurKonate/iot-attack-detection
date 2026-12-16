# Exemples de simulations

Huit démonstrations à réaliser dans `tetouan_ville_intelligente.pkt`. L'installation et les mots de passe sont dans le [README](README.md).

**Avant de commencer :**
- Travailler sur une copie du fichier, ou fermer sans enregistrer à la fin.
- Attendre que les liaisons soient vertes. Si un premier ping échoue, le relancer.
- Sur un PC ou un téléphone, le navigateur est dans **Desktop > Web Browser** et le terminal dans **Desktop > Command Prompt**.

## 1. Superviser la ville

**But :** voir l'état des 12 objets connectés et commander une caméra à distance, comme l'opérateur.

1. Sur `PC-CSU-1`, ouvrir `iot.tetouan` dans le navigateur.
2. Se connecter avec le compte `supervision`.
3. Déplier `FEU-ENS-1` et observer sa couleur changer.
4. Déplier `CAM-ENS-1` et allumer la caméra.

**Résultat attendu :** les 12 objets sont en ligne et la caméra s'allume sur le plan. Seules les caméras se commandent ; les feux, les lampadaires et les capteurs envoient seulement leur état.

## 2. Automatiser une caméra

**But :** faire réagir un objet à un autre, sans intervention humaine.

1. Sur la page du serveur IoT (simulation 1), ouvrir **Conditions**, puis **Add**.
2. Créer une règle : si la couleur de `FEU-ENS-1` est rouge, allumer `CAM-ENS-1`.
3. Créer la règle inverse : si la couleur est verte, éteindre `CAM-ENS-1`.

**Résultat attendu :** la caméra s'allume au rouge et s'éteint au vert.

## 3. Consulter le portail citoyen depuis chez soi

**But :** montrer que le portail est accessible depuis Internet, mais pas le reste de la ville.

1. Sur `PC-HABITANT`, ouvrir `203.0.113.10` dans le navigateur.
2. Dans le terminal, lancer `ping 10.10.11.10` (un serveur de la mairie).

**Résultat attendu :** la page « Portail citoyen de Tétouan » s'affiche, le ping échoue.

## 4. Utiliser le Wi-Fi public

**But :** vérifier que le Wi-Fi public donne accès au portail et à Internet, et à rien d'autre.

1. Sur `TEL-PUBLIC-1`, ouvrir `portail.tetouan` dans le navigateur.
2. Ouvrir ensuite `iot.tetouan`.

**Résultat attendu :** le portail s'affiche. Le tableau de bord IoT reste inaccessible, bloqué par la liste de contrôle d'accès de `R-ENS`.

## 5. Obtenir une adresse et traduire un nom (DHCP et DNS)

**But :** voir un poste recevoir son adresse automatiquement et joindre un serveur par son nom.

1. Sur `PC-CSU-1`, lancer `ipconfig /renew` dans le terminal.
2. Lancer `nslookup intranet.tetouan`.
3. Lancer `ping intranet.tetouan`.

**Résultat attendu :** le poste reçoit une adresse en `10.10.50.x` du serveur de l'hôtel de ville, et le nom est traduit en `10.10.11.11`.

## 6. Couper une liaison (OSPF)

**But :** montrer que le quartier reste connecté quand sa liaison principale tombe.

1. Sur `R-MHA`, ouvrir l'onglet **CLI**, entrer le mot de passe de la console, puis `enable` et le second mot de passe.
2. Noter le chemin normal :

   ```
   traceroute 10.10.11.10
   ```

3. Couper la liaison vers l'hôtel de ville, puis relancer la mesure :

   ```
   configure terminal
   interface Serial0/0/0
   shutdown
   end
   traceroute 10.10.11.10
   ```

4. Rétablir la liaison :

   ```
   configure terminal
   interface Serial0/0/0
   no shutdown
   end
   ```

**Résultat attendu :** le chemin passe d'abord par `10.10.255.21` (hôtel de ville), puis, après la coupure, par `10.10.255.33` (supervision).

## 7. Lire le journal des événements (Syslog)

**But :** retrouver la panne précédente dans le journal central de la ville.

1. Réaliser la simulation 6.
2. Sur `SRV-SYSLOG`, ouvrir **Services > SYSLOG**.

**Résultat attendu :** la coupure et le retour de la liaison sont enregistrés, avec leur heure et l'adresse du routeur.

## 8. Simuler un objet et un portail compromis

**But :** montrer qu'un pirate ne peut pas rebondir vers la mairie.

1. Sur `FEU-ENS-1`, dans le terminal, lancer `ping 10.10.50.10` (serveur IoT), puis `ping 10.10.11.10` (mairie).
2. Sur `SRV-PORTAIL`, dans le terminal, lancer `ping 10.10.11.10`.

**Résultat attendu :** le feu joint le serveur IoT, mais pas la mairie. Le portail, isolé dans la DMZ, ne joint pas la mairie non plus.
