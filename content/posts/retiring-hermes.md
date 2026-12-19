---
title: I retired Hermes and Claude now runs every job
date: 2026-12-06
kind: build
status: shipped
tags:
- hermes
- claude
- telegram
- engine
summary: On 6 Dec I stopped the Hermes gateway and moved every scheduled job to Claude, and a wrong bot token and a stray test run showed up on the way.
sources:
---

This post covers work from 6 Dec 2026. I am writing it later, from my change log.

## The problem

Hermes was still on the home server for one reason: Telegram. Everything else had moved. The Claude Telegram plugin could now do the same job.

Hermes cost nothing to keep. That was not the issue. Two programs were polling one bot, and the old one answered when it should not have.

## What I changed

- I stopped and disabled the Hermes gateway service. Nothing from Hermes runs on the server now.
- Outgoing messages no longer need a model. A note goes into an outbox folder. A small script sends it straight to Telegram and records the time it was sent in one slot file. The next reply reads that slot to see what it answers.
- The four model jobs now call `claude -p` through one runner: `triage`, `health`, `blog` and `expansion`.
- I locked the SSH daemon on that server to keys only.

Then I cleaned up. Skills that taught the Hermes command line, its plugins or its desktop app moved to a backup folder. So did 46 skills that came as Hermes defaults. I did not delete them. One `mv` puts any of them back. Thirty-three skills remain.

## What went wrong

**The wrong bot.** After the switch, Claude did not answer on Telegram. I had assumed the plugin used the right bot. It held the token of a different, older bot. I copied the correct token into the plugin config and restarted the session. It answered.

**A test that wrote into the real vault.** I tested `claude -p` from a scratch folder. It wrote four outlines into the real vault. The global instructions file names the vault as Claude's home, so a job started anywhere finds it. I removed the four files. The lesson: test an agent job on the host that owns the vault. A scratch folder does not isolate anything.

**A handoff that waited two days.** A later build order still named Hermes. The tool it needed was blocked until I noticed the name was stale. Retiring a tool means searching for its name everywhere, not only in the code.

## What I measured

Each job ran once on real input:

| Job | Model | Result | Time |
|---|---|---|---|
| triage | Haiku | sorted three test captures correctly | 3 s |
| blog | Sonnet | wrote two outlines | 34 s |
| expansion | Sonnet | wrote one proposal | 27 s |
| health | Sonnet | fixed a real defect in a price-review job | 66 s |

That is one run each. I do not know yet how stable they are over weeks.

## What I do not know

I have not compared the cost of the old setup and the new one. The send path costs nothing, because no model runs. The four jobs cost model time, and I keep them on the cheap model where it is enough.
