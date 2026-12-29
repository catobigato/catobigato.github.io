---
title: "Deux façons d'écrire les maths : KaTeX ou comme tu les tapes"
slug: two-ways-to-write-maths
date: 2026-12-28
tags: [study-tips]
authors: maomao
---

## En bref

Sur les pages d'exercices de CatoBigato, tu tapes deux choses : ta **démarche**, dans la case sous la
question, et ta **réponse**, dans la case réponse. Les deux acceptent maintenant les maths écrites de
deux façons :

- **à la manière KaTeX**, entre signes de dollar, comme dans un manuel : `$\frac{3}{4} - \frac{1}{2}$`, `$x^2$`
- **à la manière calculatrice** : `3/4 - 1/2`, `x^2`

Choisis celle qui te convient. La réponse est corrigée de la même façon, et la démarche s'affiche
en vraies maths dans l'**Aperçu** dans les deux cas.

<!-- truncate -->

## Ta réponse : les deux sont corrigées pareil

La case réponse vérifie la **valeur** de ce que tu tapes : la même réponse est juste, quelle que soit
la façon de l'écrire. Quelques exemples :

| La réponse est | Manière KaTeX | Manière calculatrice |
|---|---|---|
| $\frac{19}{12}$ | `\frac{19}{12}` ou `$1\frac{7}{12}$` | `19/12` ou `1 7/12` |
| $-\frac{1}{6}$ | `-\frac{1}{6}` | `-1/6` |
| $-2x^3$ | `-2x^{3}` | `-2x^3` ou `-2*x^3` |
| $\frac{81y^{11}}{x^5}$ | `\frac{81y^{11}}{x^{5}}` | `81y^11/x^5` ou `81*y^11/x^5` |
| $x^2 + 16x + 64$ | `x^{2} + 16x + 64` | `x^2+16x+64` (dans n'importe quel ordre : `64+16x+x^2`) |
| $1.23 \times 10^{11}$ | `1.23 \times 10^{11}` | `1.23*10^11`, `1.23x10^11` ou `1.23e11` |
| $6(5x^2+x+2)$ | `6\left(5x^{2}+x+2\right)` | `6(5x^2+x+2)` ou `6*(5*x^2+x+2)` |
| $2\sqrt{2}$ | `2\sqrt{2}` | `2sqrt(2)` |

Les espaces ne comptent pas, `*` et `×` veulent tous deux dire « fois », et le long moins `−` est
identique à `-`. Écris les nombres décimaux avec un point : `1.5`.

### La forme compte toujours

Certaines questions demandent une réponse sous une **forme** précise, et cette règle est la même
dans les deux manières. Si la valeur est juste mais pas la forme, tu reçois un indice au lieu d'une croix :

- **« fraction irréductible »** — `38/24` a la bonne valeur pour $\frac{19}{12}$ mais n'est pas
  irréductible, pas plus que `\frac{38}{24}`. Un décimal arrondi comme `1.58` est simplement faux.
- **« simplifie »** — chaque lettre une seule fois, avec un exposant positif : `-2x^3`, pas
  `-2*x*x^2` ; pour un polynôme, développe tout et regroupe les termes semblables : `x^2+16x+64`,
  pas `(x+8)^2` ni `x^2+8x+8x+64`. L'ordre des termes n'a pas d'importance.
- **« notation scientifique »** — un seul chiffre avant le point : `1.23*10^11`, pas `12.3*10^10`.
  `10^-6` convient pour $1 \times 10^{-6}$.
- **« factorise »** — laisse un produit : `6(5x^2+x+2)`, pas `30x^2+6x+12`.
- **« développe »** — plus rien à multiplier : `x^2+16x+64`, pas `(x+8)^2`.

## Ta démarche : l'Aperçu l'affiche en maths

Tape tes étapes dans la case démarche, une par ligne, puis appuie sur **Aperçu** :

![La case démarche en Aperçu : les lignes tapées à la manière calculatrice s'affichent en maths, les lignes avec des mots telles quelles](/assets/blog/catobigato-working-preview.png)

- Une ligne entre signes de dollar s'affiche en maths, comme avant.
- Une ligne qui ne contient **que des maths**, tapée à la manière calculatrice — `-2 1/3 - (-2/3)^2`,
  `= -7/3 - 4/9`, `x^2 + 1/2 = 3/4` — s'affiche maintenant en maths aussi : fractions empilées,
  exposants surélevés.
- Une ligne avec des **mots** — `so the answer is -25/9` — s'affiche exactement comme tu l'as tapée :
  une phrase n'est jamais transformée. Pour mettre des maths dans une phrase, mets ce morceau entre
  signes de dollar : `donc la réponse est $-\frac{25}{9}$`.

La démarche est enregistrée pendant que tu tapes ; l'Aperçu ne change que l'affichage.

## Aide-mémoire de la manière calculatrice

| Pour écrire | Tape |
|---|---|
| une fraction $\frac{a}{b}$ | `a/b` — avec des parenthèses s'il y a plusieurs termes : `(x+1)/(x-1)` |
| un nombre fractionnaire $2\frac{1}{3}$ | `2 1/3` (avec une espace) |
| une puissance $x^2$, $x^{n+1}$ | `x^2`, `x^(n+1)` |
| fois | `*` (ou rien : `2x`, `3(x+1)`) |
| une racine carrée $\sqrt{49}$ | `sqrt(49)` |
| $\le$, $\ge$, $\ne$ | `<=`, `>=`, `!=` |
| $\pi$ | `pi` |

Et pour la manière KaTeX, les commandes les plus utiles : `\frac{a}{b}`, `x^{2}`, `\sqrt{x}`,
`\times`, `\div`, `\le`, `\ge`, `\pi` — toujours entre `$ … $` dans la case démarche.
