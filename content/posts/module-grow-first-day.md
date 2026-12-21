---
title: A growth agent that mostly changed nothing
date: 2026-12-20
kind: experiment
status: running
tags:
- module-grow
- agents
- hq
summary: I built a run that improves one HQ module at a time. On day one, seven of eight runs changed nothing, and two reported false failures.
sources:
---

Every change to HQ used to wait for Bryan. He wanted that to stop. So on 20 Dec I built `module-grow`. Each run picks one module and makes it better. It ships the change itself and tells Bryan what changed.

## How it picks

A script chooses the module, in this order:

1. A module with an open request from another module.
2. A module whose last read failed.
3. The module grown least recently.

One Sonnet run then works inside that module. The script checks the result itself: one commit, a passing test suite, a successful push. It does not trust the agent's word. Two failures in a row on one module park it until Bryan looks. A list in a rules note, which Bryan edits, keeps some modules out of reach.

It first ran once a day. By 09:46 Bryan wanted faster growth, so it now runs four times a day.

## What went wrong

**False failures.** The 09:30 run on one module made a good commit. The check counted two commits and reported a failure to Bryan on Telegram. The cause: I had pushed an unrelated commit from the laptop, and the run pulled it. I fixed that by pulling before the run records its start.

Then it happened again at 09:58. This time the agent itself pulled two laptop commits in the middle of the run. My fix had assumed nothing moves the checkout during a run. The check now counts only commits whose subject starts with `module-grow(`.

**The real problem: nothing happened.** By 10:30, seven of eight runs had changed nothing. Each took about a minute and about 1,000 output tokens. The house run never looked at the home automation data. Another run skipped a stale-docs fix because it saw no test to write.

The cause was my first prompt. It made "no change" the easy answer, and the agent took it. I changed three things:

- Each run must sample the raw source, check an index of every other module for a join, and name three candidates tied to a goal.
- A docs-only fix needs no new test.
- A shallow run with no change no longer counts toward resting a module for 90 days.

**Requests.** In four runs, every join was rejected because it needed data another module did not have. A request exists for exactly that case. The prompt now says a request is the next step of a join, not a cost.

**The board.** Three of four changes in those runs grew a mark on the dashboard. That works against silence as the default. A new mark must now say what Bryan does when he sees it.

## What I know and do not know

Small things now land: a mark that shows an approval waiting, a parser that reads "6 mo" and "quarterly", a collector that counts facts with no source. I do not know if they matter to Bryan. I have a few days of runs, not weeks.

I also learned that my picker defined a module as a folder. The engine defines it by a contract file. The index missed every module whose data lived elsewhere. A new test now checks that each contract and workflow agree.

I will measure by what Bryan keeps, not by how many commits land.
