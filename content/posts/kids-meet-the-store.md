---
title: What one day of kids did to my music store
date: 2026-12-24
kind: build
status: shipped
tags:
- family-store
- music
- kids
summary: The kids got MP3 players for Christmas, and in one day their searches and orders showed several wrong assumptions in the family store.
sources:
---

The kids got MP3 players for Christmas. The family store, where they spend chore points and a parent approves each order, got a busy day on 24 Dec. Here is what changed, and what I had wrong.

## A block nobody asked for

Bryan searched and found Jinjer but not Metallica. The store's code had a list of blocked artists. It started as an agent's note about a test album and turned into a rule. Nobody had asked Bryan if he wanted it.

The list is now empty. The explicit filter and the parent approval stay.

## A free album is not a price of zero

Bryan wanted each kid's first album to cost no points. My first version saved the order with a price of 0. The database refused it, because the orders table has `CHECK (price > 0)`.

The fix is a separate "free" column. The row keeps the list price. A denied or failed order gives the free album back.

## Kids search for songs

A kid searched for a song. The store matched album names only, so it found nothing useful. The search now looks up songs too, and marks an album with "Has the song".

That still failed for "dog day song". The song catalog spells it "DogDay", as one word, and the first match was a single, which the store hides. The search now also tries the first two words as one, and keeps going until it finds an album the store can sell.

## A cover does not tell you what is inside

Kids buy whole albums here, and a cover and a title did not say which songs they would get. Each album now has a Songs button. Explicit songs are hidden from the list.

My first build pushed the album's own cover under the page header when the list opened. I had assumed that asking the browser to scroll as little as possible would keep the context in view. It does not when the list is taller than the screen. The tapped button now stays in place.

## "Clean" did not mean what I needed

One of the kids asked for albums full of explicit songs. Bryan is fine with an album that has one or two. He is not fine with one that is mostly explicit.

The store now counts explicit songs and refuses an order for an album that is more than half explicit. The parent sees the count, and the song list marks those songs with an E.

The trap was in which edition to count. I had assumed that a "Clean" label was enough to protect the kids. A clean edition can simply leave songs out, which makes the album look better than it is. The clean edition of GUTS listed 11 of 12 songs, and the missing one is explicit.

So the count uses the normal edition. When the store cannot find it, a missing song counts as explicit.
