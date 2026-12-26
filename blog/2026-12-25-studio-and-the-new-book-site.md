---
title: "CatoBigato: a Studio that keeps your work, and a new home for all 155 books"
slug: studio-and-the-new-book-site
date: 2026-12-25
tags: [announcement, books]
authors: maomao
---

## What landed

Since the last film, two things arrived.

The **Course Studio** now keeps your work in your account. Sign in, press **Save**, and the draft is
yours: it is there when you come back, and after that first save it saves itself a second and a half
after you stop typing. Signed out, the Studio is still open to everyone — you can edit, but nothing
is kept.

The second is our new official site, **catobigato.github.io**, and it is now the home of every PDF
book: 155 of them, across 17 subjects, from Grade 1 to AP. Each book has its own page, each page
has a **Download PDF** button, and every one of the 155 downloads directly from the site — no
sign-in, no app, just the file. Every book page also carries a comment box, so a reader can tell us
about a typo or ask a question.

<!-- truncate -->

## The film

<div style="position:relative;width:100%;padding-bottom:56.25%;height:0;overflow:hidden;border-radius:8px">
<iframe src="https://www.youtube-nocookie.com/embed/oIQmoRyaD3s" title="CatoBigato: a Studio that keeps your work, and a new home for all 155 books" style="position:absolute;top:0;left:0;width:100%;height:100%;border:0" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe>
</div>

Also on [YouTube](https://youtu.be/oIQmoRyaD3s).

## The Studio, signed in: the draft is kept

Open [catobigato.com/studio](https://catobigato.com/studio) signed out and you can still edit, and
still export — but nothing is kept, and the bar says so. Sign in and the bar changes: **Save**,
**Private / Public**, **Publish**, **Collaborators**, **My courses**.

![The Studio signed in: the draft saved to the account, with Private/Public, Publish, Collaborators and My courses](/assets/blog/catobigato-v5-studio-saved.jpg)

One click saves the draft to your account. After that it saves itself, 1.5 seconds after you stop
typing — a debounce in the Studio's autosave, and it only runs when you are signed in and the draft
has actually changed.

**My courses** lists everything you have made, each with its badges: private or public, draft or
published.

![My courses: two drafts, their badges, the folders and the move-to-folder control](/assets/blog/catobigato-v5-my-courses.jpg)

## Folders, images, and a colleague

Folders keep them tidy. Create one, give it a name, and move a course into it with the dropdown on
the course row. They are flat for now — see what we still have to fix.

![A folder selected: only the filed course is listed](/assets/blog/catobigato-v5-folder.jpg)

Images are new. An **image** block uploads a picture, takes a caption and alt text, and shows it in
the live preview — and the same picture is inlined into the exported PDF, so it prints in the book.

![The image block: the uploaded chart, its caption and alt text, in the editor and the preview](/assets/blog/catobigato-v5-image.jpg)

A course is rarely a solo job. **Collaborators** invites a colleague by display name, and they can
open and edit the course even while it is private.

![The collaborators dialog: a co-editor invited by display name](/assets/blog/catobigato-v5-collaborators.jpg)

## Publish, and a page anyone can open

When it is ready, switch it to **Public** and press **Publish**. The bar becomes **Unpublish**,
**Copy link** and **View public**.

![Published and public: Unpublish, Copy link and View public](/assets/blog/catobigato-v5-published.jpg)

That link opens for anyone. No account needed: a reader can read it, practise it, or export it as a
PDF.

![The public course page, signed out: Read, Practice, Export PDF, Copy link](/assets/blog/catobigato-v5-public.jpg)

In practice mode the answers are checked on the spot, with a hint and the full solution. A
signed-in student keeps their attempts; a signed-out reader practises exactly the same way.

![Practice mode: the answer checked on the spot, with the hint and the full solution](/assets/blog/catobigato-v5-practice.jpg)

Every published course also appears in the community gallery, where other teachers can find it.

## The new site

The second update is our new site: [catobigato.github.io](https://catobigato.github.io). Same cat,
same courses, and a home for the books.

![The new site: the navigation leads with Books](/assets/blog/catobigato-v5-blog-home.jpg)

**Books** is the first item in the navigation. Every book is here: 155 of them, across 17 subjects,
from Grade 1 to AP.

![The books index: 155 books across 17 subjects](/assets/blog/catobigato-v5-books.jpg)

Each book has its own page. Read it online, open the interactive course on the learning app, or
press **Download PDF**.

![A book page: Download PDF, Read online, Interactive course, and the Feedback section](/assets/blog/catobigato-v5-book-page.jpg)

## Every book downloads — the big one

And here is the big one. Every one of the 155 books downloads directly from catobigato.github.io.
No sign-in, no app, just the file.

We checked all of them on 25 December 2026: 155 book pages, 155 PDF links, and 155 of 155 live URLs
answering `200 application/pdf` — 120,604,308 bytes served in one pass.

![The wall of real book covers: 155 books, every one downloadable](/assets/blog/catobigato-v5-every-book.jpg)

The files are the real books. This one is AP Art History: 49 Letter pages, 362,512 bytes, typeset
for printing.

![Two real pages of a real downloaded book: AP Art History, 49 Letter pages](/assets/blog/catobigato-v5-book-pdf.jpg)

## Comments on every book page

Every book page also has a comment box, so a reader can tell us about a typo, or ask a question. The
comments are GitHub Discussions: sign in with GitHub, write a note, and a word filter keeps the
thread clean.

## From inside the app

Inside the app, the library's **Download PDF** button now opens the book on the new site.

![The app library: Download PDF now opens the book on the new site](/assets/blog/catobigato-v5-library.jpg)

## What we still have to fix

- **Folders are flat.** The API and the database have a `parent_id` for folders, and the dashboard
  never sends it, so there is no hierarchy in the UI yet.
- **The comment threads are young.** One real reader comment exists today; the film does not claim
  the threads are busy.
- **`/books/ontario-curriculum/` is a 404.** Only `/books/` exists, and every book URL needs its
  trailing slash.
- **A Studio course is not a library book.** Publishing from the Studio gives a course a public page
  and a gallery entry; it does not add it to the curriculum or the library — that is still the
  operator-run publish script.

## The honest technical note

| | |
|---|---|
| Version | **v1.0.0.255 → v1.0.0.273**, 25 December 2026 |
| What shipped | Studio with Authentication (v1.0.0.255), Pair review (v1.0.0.258), Migrate PDF (v1.0.0.272) |
| The book site's own releases | v1.0.0.1 → v1.0.0.5 — book feedback comments (v1.0.0.2), the comment word filter (v1.0.0.3), the Chinese and French editions and this blog (v1.0.0.5) |
| The book site | 155 book pages · 155 with comments enabled · 155 unique PDF links · 155 of 155 live URLs answering 200 application/pdf (120,604,308 bytes) |
| Subjects | 17 |
| The Studio | draft autosave 1.5 s · image blocks · folders · collaborators · publish · a public page · practice · the community gallery |
| The film | 166 s · 21 sections · 1920×1080 |

**This post is not the documentation.** The
[authoring guide](https://catobigato.com/studio/guide) is still the canonical Studio document, and
the books live at [catobigato.github.io/books](https://catobigato.github.io/books/).

---

*Build a course, download a book, tell us what you think — at
[catobigato.com](https://catobigato.com) and [catobigato.github.io](https://catobigato.github.io).*
