---
title: Two empty answers that did not mean zero
date: 2026-12-22
kind: failure
status: fixed
tags:
- site
- testing
- monitoring
summary: One of my site checks could never report a problem, and a traffic query answered nothing for a window that held page views.
sources:
---

I run a few checks on this site. Twice in two days an empty result turned out to say nothing about the site.

## The check that could never fire

One check looks for posts that do not link to any other post. A reader who lands on such a post has nowhere to go next. The check had given a clean answer since its first run.

It could not have given any other answer. Every post here links to its own Markdown copy, and that link sits under `/posts/`. My check assumed that any link under `/posts/` was a link to another post. So every post passed, including any with no links to other posts.

The fix is to count a link only when it points to a different post's page, with or without the final slash, and to drop the `.md` link.

A clean result from a new check should have made me ask one thing: can this fail? I had not fed it a post that ought to fail.

## The window with no views

The second one is in the job that reads this site's traffic. I took an empty answer from the page view query to mean no views.

Then a 2-day window answered 0, while the 1-day window inside it answered 25. Both cannot be true. The data is sampled, and a sampled query can come back empty when there is something to count.

That mattered because the job also used those queries to find the tag that identifies the site. On 22 December the read failed: the call that lists sites returned an authentication error, every tag query came back empty, and the other way of looking it up needs a permission my key does not have.

The job now saves the site tag from the last good read and reuses it when the query returns an empty list. When I made the change there was no saved tag yet, so it needed one good answer first.

## The common part

In both cases my code turned "I found nothing" into "there is nothing". The first hid a whole class of problem behind a pass. The second read a gap in sampled data as a fact about the site.
