# My personnal file to take my notes
    
## Dataset: 
- We have to take a sample of the dataset because it's too big and some kind of element are more represented that others.
- we can include in the report a graph that show the evolution of the learning of the model based on the trainning data (when we increase it, is the model better?)
- To selecet the good sample, we can just select some CSV randomly but that can create bayes especially if the sample that we select contain a lot of example of overrepresented element. **The good method:** Select a part of many Csv, we can also select more underrepresented elkement to make it faire.

- We have to select the good feautures

## modeles
- We use DL on unstructured data. On structured like tabulated data ML beat DL on most of the cases. 
- We sometimes use simple MLP (multiple layer perceptron on that kind of task) 

- Advance DL model for tabuled data: FT-Transformer (2021)	chaque feature devient un « token », puis on applique un Transformer	souvent le meilleur DL tabulaire, mais plus lourd

## dataset: 

- Nombre de fichier
- verifier si les colones sont identiques
- nombre d'élement + Histograme de representation des colones par nombre d'élement
- nombre d'élement par type t'attque + Histogram de type d'ataque  par nombre d'élement ( DDos, Brute force, bening...) 
- Consitition de notre dataset (le dataset qu'on va utiliser pour l'entraînement de notre modèle), la moitier de ce daset doit être begin


## Erreur resultat! 

Pourquoi le modèle multi-classe n'est pas excellent
Ce n'est pas un problème de modèle ni d'hyperparamètres. Les variables du dataset ne permettent pas de distinguer certaines attaques entre elles. Les tableaux le montrent : presque toutes les erreurs se concentrent dans deux groupes.

1. DDoS et DoS : 22 % des DDoS sont classés DoS.

Type	Bien classé	Confondu avec
DDOS-TCP_FLOOD	20 %	DoS
DDOS-SYN_FLOOD	38 %	DoS
DDOS-UDP_FLOOD	44 %	DoS

DDOS-TCP_FLOOD et DOS-TCP_FLOOD sont la même attaque. La seule différence est que la première vient de plusieurs machines et la seconde d'une seule. Or les 39 variables décrivent une fenêtre de paquets (tailles, flags, débit, protocoles), et rien ne compte le nombre de machines sources. Pour le modèle, les deux attaques sont identiques.

L'erreur va surtout dans un sens (DDoS vers DoS) à cause de notre échantillonnage. DoS ne compte que 4 types, donc environ 3 125 lignes par type, alors que DDoS en compte 12, soit environ 1 042 par type. Le modèle a vu 3 fois plus de « TCP flood » étiquetés DoS, et c'est donc la réponse qu'il choisit le plus souvent.

2. Web, Recon et BruteForce se confondent entre eux : entre 10 et 16 % d'échange dans chaque sens.

Type	Bien classé	Confondu avec
SQLINJECTION	37 %	Recon
RECON-PINGSWEEP	61 %	BruteForce
VULNERABILITYSCAN	65 %	Web
Ces trois familles produisent un trafic léger : quelques connexions TCP vers un service web. Ce qui les distingue se trouve dans le contenu des paquets : une requête SQL, un script XSS, un mot de passe. Le dataset ne contient que des statistiques réseau, pas le contenu. Une injection SQL et une tentative de mot de passe ont donc presque la même signature.

À l'inverse, les attaques qui ont une signature réseau marquée sont presque parfaitement classées : Mirai à 99 à 100 %, ICMP/RSTFIN/fragmentation à 99 à 100 %, Spoofing à 86 à 88 %.

Ce qu'on peut dire au jury : le modèle atteint le maximum de ce que les variables permettent. Il y a deux pistes pour aller plus loin :

Fusionner DDoS et DoS en une catégorie « Flood ». La distinction n'est pas observable dans les données, et le modèle passerait probablement au-dessus de 90 % de bonne classification.
Ajouter des variables liées au nombre d'adresses IP sources ou au contenu applicatif des paquets. Cela demande de revenir aux fichiers PCAP d'origine, ce qui sort du cadre du projet.

Optimiser les hyperparamètres ferait gagner quelques points au mieux. Ça ne réglera pas ces confusions, qui viennent des données elles-mêmes.

## Rapport
- figure 2.9 and 2.10, 2.12, 2.13 for presentation

## Plan de la présentation (partie IA)

1. Introduction : problématique et objectif
2. Le dataset CICIoT2023 : présentation et déséquilibre
3. Démarche
   - Constitution du dataset
   - Exploration et prétraitement
   - Choix des modèles
   - Architecture en 2 étapes
4. Résultats
   - Détection binaire (XGBoost face à Random Forest)
   - Optimisation des hyperparamètres
   - Classification multiclasse
5. Analyse critique : erreurs, limites et pistes
6. Démonstration
7. Conclusion

# Informations to Know for presentation: 
Les fichiers PCAP
PCAP veut dire Packet Capture. C'est l'enregistrement brut du trafic réseau : chaque paquet y est gardé, avec ses adresses IP, ses ports, l'heure et son contenu (illisible s'il est chiffré). On les crée et on les ouvre avec Wireshark, par exemple.

Image : le PCAP est la vidéo complète d'une caméra de surveillance. Ton dataset CSV n'en est que le résumé : « 10 personnes sont passées, taille moyenne 1,75 m ».

Le lien avec ton projet : les auteurs de CICIoT2023 ont capturé le trafic en PCAP, puis l'ont résumé en 39 variables. Ce résumé a perdu deux informations utiles :

le nombre de machines sources, qui aiderait à séparer DDoS et DoS ;
le contenu des paquets, qui aiderait à séparer Web, Recon et BruteForce.
Revenir aux PCAP permettrait de les récupérer, mais ces fichiers sont très volumineux.

SHAP
SHAP est une méthode qui explique pourquoi le modèle a pris une décision. Elle ne fait pas de prédiction : pour chaque ligne, elle mesure combien chaque variable a poussé vers « attaque » ou vers « normal ».

- « Sans les attaques discrètes, notre modèle serait presque parfait sur ce dataset, mais il laisserait passer environ 9 attaques Web, Recon et BruteForce sur 10. Nous préférons un score plus bas sur un problème réaliste. »

- Randomizedsearch de scikit-learn:  Pour optimiser XGBoost, nous avons utilisé une recherche aléatoire. Nous avons tiré 30 combinaisons de réglages au hasard. Pour noter chacune, nous avons coupé les données d'entraînement en 3 parts : on entraîne sur deux, on évalue sur la troisième, et on tourne. La note est la moyenne des trois. La meilleure combinaison atteint 0,888. Sur le test final, le F1 reste à 0,890, comme avant : nos réglages de départ étaient déjà bons. 
**analogie**:  tu as 3 chapitres à réviser. Tu en étudies 2 et tu te testes sur le 3e, puis tu changes de chapitre. À la fin, tu fais la moyenne de tes 3 notes.

## Comprehension réseau: 
- La phrase correcte serait : « Tout réseau informatique qui utilise le protocole IP a besoin d'adresses IP. » C'est le cas d'Internet, des réseaux d'entreprise, de ta box et du réseau de Tétouan.

