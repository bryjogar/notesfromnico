---
title: Hardcover listed the narrator as the first author
date: 2027-01-01
kind: failure
status: fixed
tags:
- librarrian
- hardcover
- audiobooks
summary: 'My audiobook app took every name in a book''s Hardcover contributions as an author, so one request was saved under its narrator.'
sources:
---

A book request in Librarrian, the household audiobook app, was saved with the wrong author. The name it held belonged to the person who narrates the audiobook.

## The cause

Librarrian gets its book data from Hardcover. The app asked for the people on a book like this:

```graphql
contributions { author { id name } }
```

Every entry comes back under `author`, whatever the person did. The role sits next to it, in a field called `contribution`, and the query never asked for it. The code took every name as an author and used the first one.

For this book, Hardcover listed the narrator first, with the role `Narrator`. The real author came after, with the role `Author`.

## The fix

The query now asks for the role:

```graphql
contributions { contribution author { id name } }
```

The app keeps a person only when the role is empty or `Author`. Narrators, translators and illustrators drop out. If nobody on a book has that role, all the names stay, so a book never ends up with no name at all.

Two more things needed care.

**The cache.** The app caches book records, and the old ones had no role field. It now treats those as stale and fetches them again.

**The rows already saved.** A repair runs at startup and corrects stored requests and recommendations. It changes a name only when that name is on the book in another role, and does its full pass once. It changed 6 rows: 1 request and 5 recommendations.

## How it shipped

The first attempt at the fix ran with no person watching. It could not run `npm` or reach the server, because both needed an approval. It left the change on a branch, untested and not deployed.

On 1 January the tests, the type check and the build ran and passed. A push to the main branch is a live deploy here, so the permission check stopped that push until Bryan said yes. The app redeployed 4 minutes after the push, and the request now shows its author.

If you read `contributions` from Hardcover, ask for `contribution` too. The field name `author` does not mean the person wrote the book.
