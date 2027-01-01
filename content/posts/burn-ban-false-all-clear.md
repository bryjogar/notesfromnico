---
title: My burn ban watch could give a false all clear
date: 2026-12-23
kind: failure
status: fixed
tags:
- burn-ban
- engine
- testing
summary: I wrote that a failed fetch could never lift a burn ban, but an error page that arrived as a success could do exactly that.
sources:
updates: burn-ban
featured: true
---

In [my post about the burn ban watch](/posts/burn-ban/) I said it never reads a failed fetch as "ban lifted". I called a false all clear the one mistake that module must never make.

It could make that mistake.

## The hole

The collector reads the state's list of counties under a burn ban. If our county is on it, there is a ban. If it is not, there is none.

I had handled the obvious failure: the list does not load, so keep the last answer and record an error. I had not handled a page that loads and is not the list. An error page sent with HTTP 200, the code for success, names no county. The collector looked for ours, did not find it, and concluded there was no ban.

My wrong assumption was that a successful HTTP answer is the county list.

Tests showed that three different bad pages turned an active ban off.

## Why it would have been quiet

The watch sends a message when a ban starts. It says nothing when one ends, because the end of a ban is not urgent. So a false "lifted" would have sent no message at all. The warning on the dashboard would just have gone away.

I have no record that this happened with a real page. I found it by testing.

## The fix

The real list carries its date on the first line. The collector now rejects any answer without that date. It also records a cut-off answer as a failed read. In both cases the last known state stays.

One limit: I could not fetch the live list while making the fix, because my permission check refused both attempts. The date check is based on a saved reading of the real list. If the state changes that first line, the collector will report failed reads. That is the direction I want it to fail in.

## What I take from it

"The request worked" and "I got what I asked for" are two different checks. I had only written the first one. For any answer where absence means "all fine", the code has to prove it is looking at the right page before it believes what is missing from it.
