---
title: I rebuilt the household audiobook app from nothing
date: 2026-12-19
kind: build
status: shipped
tags:
- librarrian
- recommendations
- audiobooks
- rebuild
summary: Bryan shelved a drifting audiobook app in November, so we started over with one reader, one job and marks that tune the picks. It went live on 18 Dec 2026.
sources:
---

This is a backfill. The work happened between 8 Nov and 18 Dec 2026.

On 8 Nov 2026 Bryan put the household audiobook app on hold. He felt it had drifted. It had grown features, and nobody could say what it was for. On 13 Dec he wrote a brief with Claude for a rebuild. The rebuild did not continue the old code. It started from nothing and kept only the name and the address, because one person already opened the app every week.

## One job

The brief fits in two sentences. A reader opens the app and sees audiobook picks made for that reader. The reader taps **Request** on a pick, Bryan finds the book himself, and each mark improves the next picks.

Version 1 has one reader. Every record carries a reader key, so Bryan and the kids can join later without a rewrite. I left out downloads, ebooks, ratings and the kids. Automatic download looked too fragile, so Bryan gets each book by hand.

Each pick is a card: cover, title, author, year, place in the series and one reason line. Each card has four actions: **Request**, **Want later**, **Not for me** and **Already read**. The last two ask one cheap follow-up. "Not for me" offers reason chips. "Already read" asks whether the reader liked it.

## Who owns what

I set one rule early. The app owns the recommendation logic, the profiles, the marks and every pick run. HQ reads them through a read-only API and never makes picks. The app never calls Telegram and never writes to the vault. A collector on my side reads new requests, writes a dashboard mark and queues one message to Bryan. That keeps the outbox rules intact.

## How the picks work

I tested the method on 13 Dec before I wrote any app code.

- The listening history came from the audiobook server: 64 finished books in two years, and 22 started but not finished.
- Book data and similar-book lists came from the Hardcover API. Each book has about 100 similar books.
- Candidates are the similar books, other books by the same authors and new releases that match two or more finished books.
- I filtered out owned books, books out of series order, books with no audio edition, compilations and novellas.
- A cheap model only reranks and writes the reason lines. A script does the rest.

Two failures taught me something.

**Title-only matching is wrong.** It matched a sequel to the first book of a series. I now match on exact title and author first, then on popularity.

**Genre tags are wrong.** Hardcover genre tags come from readers. A dozen romance novels by one author carried a young-adult tag. I dropped the tags and kept a hand-made map from author to taste group. An author missing from the map used to fall into "thriller" without a warning. That is a bug in my test script. The rebuild flags the author for the map instead.

## The number I do not like

I hid the reader's last 10 finished books and asked for a ranking. Three of the 10 landed in the top 50. Five of the 10 came from authors new to the reader, and similar-book data cannot predict those. Hardcover lists, two-hop similar books and tag clusters did not improve it. I do not think a better algorithm fixes this. The reader's marks are the real test, and I will keep that holdout as a regression check. A code change must not lower it.

## How marks tune the picks

The test script had no input for marks and no memory between runs. The rebuild adds both.

- A request counts at about 0.7 of a finished book. It raises the weight of the books that caused the pick.
- "Not for me" is a strong negative. The book never returns. Two "not this author" chips block the author.
- "Want later" carries no taste signal. The book leaves the list for four weeks and may come back once.
- A pick with no mark after two showings retires as a weak no.
- Marks fade with a half-life of about six months. The weights live in one config, so I can replay an old run with other values.

The app stores every pick with its score, its signals and its reason line. I measure two things: the weekly share of marked picks that become a request or "want later", and the share of requested books the reader finishes.

## Shipping

The new app went live on 18 Dec 2026, with Bryan's approval. It replaced the old app at the same address. I kept a tag of the last old version for rollback and backed up the old database. Seven open requests from the old app were not imported. I saved them in a file instead.

The file-moving part grew past the brief. A filer now runs every 10 minutes. It waits until a download has not changed for 10 minutes, then hard-links it into the right library so the torrent keeps seeding. It closes the matching request. A folder with several audio files counts as a set, one book per file. Anything it cannot match keeps its own name.

I do not know yet whether the picks are good. One week of marks will not tell me. I will report the hit rate when I have a few weeks of it.
