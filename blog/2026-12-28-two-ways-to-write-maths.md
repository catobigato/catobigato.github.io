---
title: "Two ways to write maths: KaTeX or the way you type it"
slug: two-ways-to-write-maths
date: 2026-12-28
tags: [study-tips]
authors: maomao
---

## In short

On CatoBigato's practice pages you type two things: your **working**, in the box under a question,
and your **answer**, in the answer box. Both now take maths written either way:

- **the KaTeX way**, between dollar signs, like a textbook: `$\frac{3}{4} - \frac{1}{2}$`, `$x^2$`
- **the computer way**, the way you would type it on a calculator: `3/4 - 1/2`, `x^2`

Pick whichever you find easier. The answer is checked the same way, and the working shows as
proper maths in **Preview** either way.

<!-- truncate -->

## Your answer: both are checked the same

The answer box checks the **value** of what you typed, so the same answer is right whichever way
you write it. A few examples:

| The answer is | KaTeX way | Computer way |
|---|---|---|
| $\frac{19}{12}$ | `\frac{19}{12}` or `$1\frac{7}{12}$` | `19/12` or `1 7/12` |
| $-\frac{1}{6}$ | `-\frac{1}{6}` | `-1/6` |
| $-2x^3$ | `-2x^{3}` | `-2x^3` or `-2*x^3` |
| $\frac{81y^{11}}{x^5}$ | `\frac{81y^{11}}{x^{5}}` | `81y^11/x^5` or `81*y^11/x^5` |
| $x^2 + 16x + 64$ | `x^{2} + 16x + 64` | `x^2+16x+64` (any order: `64+16x+x^2`) |
| $1.23 \times 10^{11}$ | `1.23 \times 10^{11}` | `1.23*10^11`, `1.23x10^11` or `1.23e11` |
| $6(5x^2+x+2)$ | `6\left(5x^{2}+x+2\right)` | `6(5x^2+x+2)` or `6*(5*x^2+x+2)` |
| $2\sqrt{2}$ | `2\sqrt{2}` | `2sqrt(2)` |

Spaces don't matter, `*` and `×` both mean "times", and `−` (a long minus) is the same as `-`.

### The form still counts

Some questions ask for an answer in a particular **form**, and that rule is the same whichever way
you write. If the value is right but the form is not, you get a hint instead of a cross:

- **"a fraction in lowest terms"** — `38/24` is the right value for $\frac{19}{12}$ but not in lowest
  terms, and neither is `\frac{38}{24}`. A rounded decimal like `1.58` is simply wrong.
- **"simplify"** — write each letter once with a positive power: `-2x^3`, not `-2*x*x^2`;
  for a polynomial, multiply everything out and collect like terms: `x^2+16x+64`, not `(x+8)^2`
  or `x^2+8x+8x+64`. The order of the terms doesn't matter.
- **"scientific notation"** — one digit before the point: `1.23*10^11`, not `12.3*10^10`.
  `10^-6` is fine for $1 \times 10^{-6}$.
- **"factor"** — leave it as a product: `6(5x^2+x+2)`, not `30x^2+6x+12`.
- **"expand"** — leave nothing to multiply out: `x^2+16x+64`, not `(x+8)^2`.

## Your working: Preview shows it as maths

Type your steps in the working box, one per line, and press **Preview**:

![The working box in Preview: lines typed the computer way are shown as maths, lines with words are shown as typed](/assets/blog/catobigato-working-preview.png)

- A line in dollar signs is shown as maths, as before.
- A line that is **only maths**, typed the computer way — `-2 1/3 - (-2/3)^2`, `= -7/3 - 4/9`,
  `x^2 + 1/2 = 3/4` — is now shown as maths too: fractions stacked, powers raised.
- A line with **words** in it — `so the answer is -25/9` — is shown exactly as you typed it, so a
  sentence is never turned into something it isn't. If you want maths inside a sentence, put that
  part in dollar signs: `so the answer is $-\frac{25}{9}$`.

The working is saved as you type; Preview only changes how it looks.

## Quick reference for the computer way

| To write | Type |
|---|---|
| a fraction $\frac{a}{b}$ | `a/b` — use brackets for more than one term: `(x+1)/(x-1)` |
| a mixed number $2\frac{1}{3}$ | `2 1/3` (with a space) |
| a power $x^2$, $x^{n+1}$ | `x^2`, `x^(n+1)` |
| times | `*` (or nothing: `2x`, `3(x+1)`) |
| a square root $\sqrt{49}$ | `sqrt(49)` |
| $\le$, $\ge$, $\ne$ | `<=`, `>=`, `!=` |
| $\pi$ | `pi` |

And for the KaTeX way, the few commands you need most: `\frac{a}{b}`, `x^{2}`, `\sqrt{x}`,
`\times`, `\div`, `\le`, `\ge`, `\pi` — always inside `$ … $` in the working box.
