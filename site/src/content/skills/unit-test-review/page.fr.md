---
activity: automation
type: skill
version: 1.0.0
audience: Dev, QA
platforms: [Tout langage, approfondi pour TypeScript / JavaScript, Python, Java / Kotlin]
tagline: Ce que les tests unitaires d'une PR ne protègent pas, et les cas qui manquent, avant le merge
templates:
  - file: pr-comment.md
    summary: le commentaire rendu à chaque revue
    who: Écrit par le skill à chaque revue ; format tenu par l'équipe de développeurs
  - file: findings.schema.json
    summary: les constats au format JSON, pour la CI
    who: Écrit par le skill à chaque revue en CI, lu par le script du workflow ; format tenu par l'équipe de développeurs
  - file: unit-test-review.config.yml
    summary: la configuration, facultative
    who: Écrit par l'équipe qualité, avec l'équipe de développeurs, seulement pour bloquer, restreindre les dérogations ou changer la langue
---

## Le problème

La couverture dit qu'une ligne a été exécutée, pas qu'un test attraperait une régression. Les tests unitaires, écrits à la main ou générés par une IA, sont souvent faibles : assertions qui passent toujours, mocks qui se vérifient eux-mêmes, attendus recopiés du code, cas d'erreur oubliés. Une PR peut aussi affaiblir un test existant pour le faire passer au vert, et personne ne le voit dans la revue.

## Quand l'utiliser

### Il se déclenche sur

- « Relis les tests unitaires de cette PR »
- « Mes tests sont verts, mais est-ce qu'ils testent vraiment quelque chose ? »
- « L'IA m'a généré ces tests pour le calcul du panier, je peux les garder ? »
- « Avant d'ouvrir ma PR, vérifie que je n'ai pas cassé ou affaibli de tests »
- « Dans cette PR, l'attendu de la remise passe de 20 % à 10 %, c'est normal ? »
- « Il manque quels cas de test unitaires sur cette fonction ? »
- « Cette PR couvre-t-elle les critères d'acceptation de BOOK-214 avec des tests unitaires ? »
- « Est-ce que ces mocks ont du sens, ou on teste juste le mock ? »
- « J'ai corrigé les remarques de la revue des tests, tu peux revérifier ? »

### Pas pour

- Écrire ou corriger des tests, ou enquêter sur un test qui échoue ou qui est instable
- La revue du code de production en général
- Les tests d'interface ou de bout en bout (Appium, Espresso, XCUITest, Playwright, Cypress)
- Évaluer le risque d'un ticket ou dire qui le teste : c'est le rôle de risk-analysis
- Concevoir les cas de test fonctionnels d'une story, installer un outil, ou expliquer une notion

## Ce qu'il fait

- **Il repère les tests qui ne protègent rien** : tests sans assertion ou avec une assertion constante, test qui ne peut plus échouer, méthode testée remplacée par une copie, assertion sur la valeur que le mock renvoie, test asynchrone qui n'attend rien. Les formes propres à TypeScript, Python, Java et Kotlin sont connues, dont le `assert()` de Kotlin, ignoré dans les tests instrumentés. Pour un autre langage, il applique la grille générale, sans ces formes propres, et le dit.
- **Il voit ce que la PR affaiblit** : test supprimé ou désactivé, assertion relâchée, attendu changé, exception attendue retirée, retries ajoutés. Avant de le signaler, il cherche la raison dans la description, les commits et le ticket, et cite la source quand il la trouve. Une réécriture à force égale, comme une migration vers une autre bibliothèque d'assertions, n'est pas signalée.
- **Il confronte les tests au code modifié et au ticket** : branches, chemins d'erreur et valeurs de retour sans test, critères d'acceptation triés entre niveau unitaire et le reste, bug corrigé sans test qui le reproduit, tests recommandés par un rapport de risk-analysis. Le contenu du ticket est envoyé au modèle avec le diff.
- **Il imagine des mutants** sur les lignes modifiées (`>` qui devient `>=`, condition inversée, appel supprimé) et vérifie à la lecture si un test échouerait. Un mutant qui survit devient une question au dev. Stryker, mutmut ou PIT peuvent prendre le relais quand ils sont installés.
- **Il dit les cas qui manquent, en clair et sans code** : valeurs littérales, résultat attendu et technique ISTQB qui produit le cas (valeurs limites, partitions, transitions d'état, estimation d'erreur), cas d'erreur en premier.
- **Il dit d'où vient chaque constat** : STATIQUE (lu dans le code, ligne et motif cités), EXÉCUTÉ (un outil a tourné) ou INFÉRÉ (déduit, posé en question). Un constat INFÉRÉ ne bloque jamais.
- **Il suit les corrections d'une revue à l'autre** : au passage suivant, chaque constat est corrigé, non corrigé, dérogé avec son motif, ou partiellement corrigé pour un groupe, et seuls les ajouts depuis la revue précédente sont relus. En CI, un exemple de workflow GitHub Actions est fourni dans `templates/ci/`, à adapter : un script déterministe y décide seul du blocage et de la validité des dérogations.

## Exemple

Avant d'ouvrir sa PR sur la remise fidélité du panier de la librairie, une développeuse demande une revue de ses tests. La PR ajoute trois tests et une carte cadeau qui peut expirer.

> ## Unit Test Review - run #1 ⚠️
>
> ### Nouveaux constats
> 🔴 **UTR-01 · STATIQUE** · 3 tests avec une assertion constante `expect(true).toBe(true)` : `applies the loyalty discount`, `rounds to the cent`, `ignores expired coupons` (cart.test.ts:41, 58, 77). Leur nom annonce un comportement qu'ils ne vérifient pas.
> 🟠 **UTR-02 · INFÉRÉ** · `GiftCard.redeem` lève `ExpiredGiftCard` (giftCard.ts:52) ; aucun test ne semble atteindre ce chemin.
>
> ### Suggestions d'amélioration
> - **Estimation d'erreur** : carte cadeau expirée hier → refusée, le total du panier ne change pas.
> - **Analyse des valeurs limites** : carte qui expire aujourd'hui → acceptée ; demain → acceptée.
> - **Partitions d'équivalence** : panier de livres numériques seuls, de livres papier seuls, mixte → la remise fidélité s'applique à chacun.
>
> Pour déroger : bypass-utr puis une ligne `- <id> / <motif>` par constat

Elle corrige UTR-01 et redemande une revue : le titre passe à « run #2 », UTR-01 est marqué ✅ corrigé, et UTR-02 reste ouvert tant qu'aucun test n'atteint la carte expirée.
