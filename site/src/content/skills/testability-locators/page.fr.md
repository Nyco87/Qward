---
activity: automation
type: skill
version: 0.2.0
audience: Pour le dev · maintenu par l'équipe qualité
platforms: [Android, iOS, React Native, Flutter, Web]
tagline: Des identifiants de test stables et harmonisés, posés au moment où l'écran est codé
templates:
  - file: selectors-convention.yml
    summary: la convention de nommage
    who: Écrit une fois par l'équipe qualité, à la racine du repo de l'app
  - file: report.md
    summary: le rapport rendu après chaque passage
    who: Produit par le skill à chaque passage, à joindre à la PR
  - file: claude-md-snippet.md
    summary: le bloc à coller dans le CLAUDE.md
    who: À coller une fois dans le CLAUDE.md du repo de l'app
---

## Le problème

Aucun plan de sélecteurs n'est fait en amont. Quand les devs pensent à en mettre, ils ne sont harmonisés ni avec le reste de l'app ni avec l'existant, et l'équipe qualité découvre le résultat au moment d'automatiser : des XPath fragiles, des identifiants copiés du texte affiché, et des tests qui cassent au premier changement de libellé.

## Quand l'utiliser

### Il se déclenche sur

- « Ajoute les testTags sur l'écran Notifications en suivant notre convention »
- « Rends l'écran Profil testable pour Appium, il n'y a aucun resource-id »
- « Voici le plan des sélecteurs de l'écran Player, applique-le dans le code »
- « Vérifie les identifiants de test du repo et liste ceux qui ne suivent pas notre convention »
- « Génère notre fichier de convention à partir des identifiants déjà présents dans l'app »
- « Quel identifiant je mets sur le switch « lecture automatique » de l'écran Queue ? »
- Un simple « ajoute les sélecteurs » en fin de session, sur l'écran qu'on vient de coder

### Pas pour

- Écrire les tests automatisés eux-mêmes
- Réparer un sélecteur cassé dans le code de test : le skill modifie l'app, pas les tests
- Les libellés d'accessibilité (`contentDescription`, `accessibilityLabel`, `aria-label`) ou un audit d'accessibilité : il ne s'en sert jamais comme identifiants

## Ce qu'il fait

- **Il pose les identifiants dans le code** : à partir de la convention, et du plan de sélecteurs s'il existe, il retrouve les éléments utiles aux tests, pose les identifiants (états compris, via un helper `testId`), vérifie le build et rend un rapport. Les noms absents du plan sont signalés pour validation par l'équipe qualité.
- **Il vérifie un plan ou du code** : sur une branche, un repo ou une capture de plan Figma, il liste chaque identifiant qui s'écarte de la convention, avec la règle enfreinte et le nom proposé, sans rien modifier.
- **Il déduit votre convention** : pas encore de convention écrite ? Il la reconstitue depuis les identifiants existants, en propose le fichier et liste les incohérences, sans rien renommer.
- **Il répond aux questions de nommage** : « Comment je nomme ce bouton ? » donne le nom, ses états, l'appel du helper et les numéros de règle, en dix lignes au plus.

## Exemple

Le dev vient de coder l'écran Notifications d'une app Android en Compose et demande « ajoute les sélecteurs ». Le skill charge `selectors-convention.yml` et le plan Figma de l'écran, annonce les fichiers concernés, réutilise le helper `testId` du projet et pose les identifiants sur la forme `écran_contexte_type[_état]` : jamais d'index, jamais le texte affiché.

| Élément | Identifiant |
| --- | --- |
| Groupe radio de fréquence | `notifications_frequency_radio_group` |
| Option « Quotidien », cochée | `notifications_frequency_daily_radio_checked` |
| Case « E-mail » | `notifications_email_checkbox` |
| Case de consentement, cochée et en erreur | `notifications_consent_checkbox_checked_error` |
| Message d'erreur du consentement | `notifications_consent_error` |

Deux anciens identifiants sont renommés (`notif_freq_2` portait un index) et listés en ancien → nouveau pour mettre à jour les page objects. La carte d'aperçu, absente du plan, reçoit un nom proposé que l'équipe qualité valide. Le rapport complet est dans l'onglet `report.md` des templates, plus haut.
