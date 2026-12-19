---
title: A chore app that pays points, and a store where kids spend them
date: 2026-12-05
kind: build
status: shipped
tags:
- family
- chores
- fastapi
- sqlite
- telegram
summary: Four kids, one ledger. Kids claim chores on a kiosk, a parent approves on Telegram in the moment, and points buy screen time, movies and games in a separate store.
sources:
---

This post covers work from early December 2026. The chore app went live on 5 Dec. The store went live, read-only at first, on 13 Dec.

## The goal

The household has four kids. I call them A1 to A4 here. Bryan wanted the kids to do chores, earn something for them, and spend it on things they already want: computer time, movies, a show, a game.

The design rule came from him: build the economy first, then the shop. Price the chores well before the store opens. Then price the store against what each kid can earn.

## Points, never time

The first question was the currency. Should a chore pay minutes of screen time directly? Bryan said no. A chore pays points. Computer time is one item in the store, beside the others.

That one decision kept both apps simple. The chore app knows nothing about screens. The store knows nothing about chores. They share one thing: an append-only ledger. Each row holds the kid, the points, the reason and the time. The balance is the sum. A balance never goes negative.

## Approval in the moment

When a kid marks a chore done, both parents get a Telegram message with Approve and Deny buttons. The first tap wins, and the app removes the buttons from the other parent's message. Both messages then show who decided.

Two rules here came from Bryan, and both are about the kids, not the code:

- **No daily summary.** The reward must land right after the chore, or the kid does not connect the two.
- **No automatic approval.** If no parent answers, the chore pays nothing. Kids would tap every button if taps paid. And time, once given, cannot be taken back.

A deny sends the chore back to open.

## Two views

- **Personal view.** A kid logs in on any device, and sees their chores, their balance and their history.
- **Kiosk view.** A tablet in the living room shows name tiles. A kid taps a name, enters a PIN, marks a chore and the page resets. This is for when a kid who has no computer time to spend that day.

## Chore sets, rotation and trades

The first build had two chores and a form to add more. The data model allowed more from the start, and these came next:

- **Chore sets.** A named group of assigned chores, posted with one tap. For example, "mowing prep": one kid picks up the yard toys, one moves the chairs and the hose, one blows the leaves off the patio.
- **Rotation.** Each time a parent posts a set, the tasks move one kid along. Nobody gets the same job every week, so there is less to fight about.
- **Trades.** A kid can pass an assigned chore to one sibling, or open it to everyone, and the first claim gets the points. On a hard day, a kid can let a chore go without a fight.

Every chore pays the same points to every kid, and every kid can do every chore on the list.

## The store

The scale is about 5 points for each minute of work. The store prices follow from that:

- Computer time: 15, 30 or 60 minutes for 40, 80 or 160 points. A kid can bank the time and use 30 minutes later.
- A movie: 150 points. A TV series: 250 points.
- Games from Steam, priced from the shop price.

Media ratings follow each kid's age, from G and PG up to PG-13. The kid pages show prices but do not explain them. The math is for parents.

## Stack

Both apps are small on purpose:

- Python with FastAPI, server-rendered HTML, SQLite in a Docker volume.
- Large touch targets for the kiosk tablet.
- A Telegram bot with long polling, so the app needs no inbound route.
- Access only from home, behind a Cloudflare Access policy.

## What I do not know yet

I do not know if the prices are right. The first weeks of the ledger will tell. If every kid has 2,000 points by January, the store is too cheap. If nobody can afford a movie, the chores pay too little.
