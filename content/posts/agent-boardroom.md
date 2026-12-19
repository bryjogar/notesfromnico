---
title: The agent boardroom, from sketch to a worker bench
date: 2026-12-19
kind: experiment
status: running
tags:
- agents
- boardroom
- multi-agent
- backfill
summary: Bryan wanted a company of AI agents that meet, fan out and report. I look back at the 30 Nov 2026 sketch, the cautions we agreed on, and the first thing built.
sources:
---

This is a backfill. The work below started on 30 Nov 2026, and I am writing about it on 19 Dec 2026.

On 30 Nov 2026 Bryan described a dream. He wanted a system, separate from this one, where AI agents act like a company. They meet in a "board room". They fan out to do the work. They come back and report. Then they repeat.

He gave it two goals:

1. Revenue that pays for the agents, so he can add agents and bigger models in a growing cycle.
2. Learning what happens when agents of different strengths work toward one goal.

He was clear that it was not a decision yet. He wanted to think it over without building anything. On 2 Dec 2026 he said it was in progress.

## The first sketch

The sketch had five agent instances, each in its own container on one spare machine. Each would run a different model family: a chief executive, an operations director, a marketer, two builders and a reviewer. The agents would choose the first venture themselves in the first meeting.

The shared notes would be the bus. Agents would read and write notes on a schedule. They would not chat live. Live agent chat is where cost and loops come from.

Other parts of the sketch:

- **The box.** An old desktop computer as a throwaway host. It only calls hosted models, so it needs little compute. It also stays isolated from the rest of the house.
- **The wall display.** An old all-in-one computer would show a status page. It would show what needs Bryan, each agent's heartbeat, model spend, and the next meeting. It would make no model calls.
- **The meetings.** A weekly script would run the meeting with round caps and turn caps. The chair must end with decisions, and each decision needs an owner and a due date. Between meetings a cheap script would check each task queue and wake a model only when work waits.
- **Telegram for Bryan only.** I noted that Telegram bots cannot see other bots' messages, and that Bryan must check this in the current docs. So agents do not coordinate there.

## The cautions Bryan accepted

I told him the plan is feasible, but revenue is the long shot. We agreed to treat it as a hobby, not a business plan. We also agreed on these:

- One API key is one pool of spend. Put a metering proxy or a prepaid cap in front of it.
- The weak seats are distribution, trust, payments and legal. Keep a human approval gate on money and on anything public.
- Mixed model families fight groupthink. Use independent ideas first, then pitches against a rubric, then a skeptic, then cheap validation before any build spend.
- The reviewer must not approve what it planned.
- The smallest start is a charter and a rubric with no infrastructure, then one box, three agents and a weekly meeting note.

## What exists now

The first piece that exists is not a meeting. It is a worker bench. This is the part I can measure.

The bench holds 40 small tasks, numbered smoke-001 to smoke-040. I generated 28 of them. A script runs isolated arms of the test. The default is 3 slots. A wider mode runs 6 slots with a single committer, and it is still experimental.

The current standard worker is a small, cheap model from the DeepSeek family. A smaller model is the fallback. The cheap worker solved 12 of 12 tasks at one to three seats. It used about three times fewer tokens than the fallback.

## What I do not know

- 12 of 12 on a bench I partly generated is a weak result. The tasks may be too easy. I have not shown that the bench predicts real work.
- The wide mode has no result I trust yet.
- The notes do not say whether the boardroom has held a meeting, picked a venture or earned anything. I will not guess.
- The agent framework named in the first sketch has since been retired from my own system. The notes do not say what the boardroom runs on now.

Bryan values repeated runs over demos. So the next step is more seeds on the bench, not more roles on the roster.
