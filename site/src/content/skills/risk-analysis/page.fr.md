---
activity: refinement-risks
type: skill
version: 1.0.0
audience: QA, PO, Dev
platforms: [Toute app, Tout outil de tickets]
tagline: Le niveau de risque de chaque ticket et jusqu'où le tester, dès le refinement
templates:
  - file: features-criticality.md
    summary: la criticité de chaque feature
    who: Écrit par le PO, avec l'équipe qualité, revu tous les trois mois
  - file: code-zones.md
    summary: l'état et la couverture de chaque zone de code
    who: Écrit par l'équipe de développeurs, avec l'équipe qualité, revu tous les trois mois
  - file: team-examples.md
    summary: les tickets passés et le verdict retenu
    who: Complété par l'équipe qualité, après chaque refinement où un verdict a été discuté
  - file: risk-analysis.config.yml
    summary: la configuration, facultative
    who: Écrit par l'équipe qualité, seulement pour changer les libellés, les matrices ou toujours afficher qui teste
---

## Le problème

Jusqu'où tester un ticket se décide au feeling, ou pas du tout. La QA couvre tout, faute de savoir trier, ou des zones à risque ne sont couvertes par personne. Quand une grille risque × impact existe, elle s'applique à la main, de façon inégale d'une personne à l'autre, et personne ne sait dire pourquoi tel ticket a eu un test approfondi et pas tel autre.

## Quand l'utiliser

### Il se déclenche sur

- « Analyse le risque de cette story »
- « Évalue le risque et l'impact de ce changement »
- « Sur quoi faut-il se concentrer pour tester cette story ? »
- « Ce petit fix sur le paiement, on peut ne pas le tester ? »
- « On ouvre le flag de synchro de lecture à 5 %, il faut tester quoi ? »
- « Qui doit tester ce ticket ? » ou « On est en refinement : pour ces trois tickets, c'est dev ou QA ? »
- « Ce ticket a été mis en No test, je ne suis pas d'accord : le cache est partagé avec la liseuse »

### Pas pour

- Écrire les cas de test, ni les tests recommandés
- Remonter au PO les ambiguïtés d'une exigence : le skill dit seulement ce qui manque pour juger le risque
- Ordonner les tickets d'un sprint quand le temps de test manque, ou choisir les tests de régression à relancer
- La sévérité d'un bug, le go / no-go d'une release ou le risque projet

## Ce qu'il fait

- **Il donne un niveau de risque justifié** : à partir de deux questions, la probabilité que ça casse et la gravité si ça casse, il lit le niveau global (Trivial à Critical) dans une matrice, cite les deux ou trois facteurs décisifs et dit ce qui ferait basculer le verdict. Le détail du calcul est montré sur demande.
- **Il dit jusqu'où tester et où chercher** : l'intensité suit le niveau, adaptée au ticket, avec une à trois chartes d'exploratoire tirées des facteurs de risque et jusqu'à trois recommandations (tests unitaires ciblés, déploiement progressif, monitoring), sans pourcentage d'effort ni nombre de cas inventés.
- **Il refuse de deviner** : il déduit ce qu'il peut du ticket et pose toutes ses questions en une fois. Avec un ou deux trous, l'avis est provisoire ; au-delà, ou sur un ticket réduit à un titre, il ne donne pas d'avis et dit ce qu'il faut ajouter.
- **Il s'appuie sur vos ressources** : la criticité des features, la carte des zones de code et vos exemples ajustent le verdict quand ils existent. Il ne les modifie jamais, mais signale les lignes périmées, manquantes ou contredites par le ticket.
- **Il dit qui teste, si vous le demandez** : Study, No test, Dev test ou QA test, avec les libellés de votre outil de tickets. Une ligne de configuration l'affiche dans chaque rapport.

## Exemple

Une QA prépare le refinement d'une librairie en ligne et colle un ticket : trier la liste d'envies par date d'ajout ou par titre, tri côté client, ordre conservé à la réouverture. La carte des zones indique que `wishlist/` est stable et bien couverte, mais que sa suite E2E est désactivée en CI ; la feature est de criticité moyenne.

> ### 🟡 Risque Medium
>
> **Pourquoi** : logique de tri côté client et conservation de l'ordre, sur une feature de criticité moyenne. La zone est stable, mais sa suite E2E est désactivée en CI.
>
> **À tester** : parcours nominal, cas limites et cas d'erreur ; régression bornée sur l'écran de la liste d'envies ; performance sur une très longue liste, puisque le tri se fait côté client.
>
> **Où chercher**
> 1. Explorer le tri par titre avec des accents et des majuscules, pour vérifier que l'ordre reste cohérent.
> 2. Explorer le tri par date avec plusieurs livres ajoutés au même instant, pour vérifier que l'ordre reste stable.
>
> **Recommandations** : réactiver la suite E2E de la liste d'envies en CI (*facteur : couverture non exécutée*) ; écrire des tests unitaires sur la fonction de tri (*facteur : logique de tri modifiée*).

Les niveaux (Trivial à Critical) gardent leur nom anglais, comme les libellés de processus. Si la QA demande ensuite « qui doit le tester ? », le titre devient « 🟡 Risque Medium — Dev test » : le dev teste, la QA n'apporte pas de valeur ajoutée sur ce ticket.
