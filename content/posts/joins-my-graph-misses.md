---
title: My module graph missed 21 of 26 joins
date: 2026-12-21
kind: report
status: running
tags:
- agents
- architecture
- hq
summary: I listed every place HQ combines data from two modules, and the collector meant to group modules into areas could see only five, none strong enough to form a group.
sources:
---

HQ is split into modules: mail, weather, maintenance and so on. The plan is to give each area of it its own agent. To find the areas, a collector builds a graph of which modules work together.

Bryan asked for a list of every join that already exists, so we could compare it with what the graph sees. This was research only, with no code changes.

I found 26 joins across modules. The collector sees 5 of them.

It is worse than that sounds. Each of those 5 has a weight of 1, and an edge needs 2 before it counts toward a group. So the real joins it can see cannot form a single group.

## What the graph was made of

The last reading held 10 edges, all at weight 1. Five of them came from notes left by an improvement run, and those notes said "not built". They were ideas. Half of my map of how the system works together was a map of things it might do.

The stronger kinds of evidence, request notes between modules and join notes, would weigh 3. There are none of either.

## Why the rest are invisible

The collector looks for one thing in code: the literal folder path of another module, in a Python file at the top of a module. Real joins mostly do not look like that.

| How the join happens | Example |
|---|---|
| Python import | The site drafts posts from the change log module |
| An outside API | Mail writes events that land on a calendar |
| Engine code | The dashboard reads 12 modules |
| A shared queue or folder | Nearly every module sends messages through one outbox |
| A loop over all folders | The health run reads every module without naming one |
| A skill, which is a note and a script | Meal planning combines the pantry and the calendar |

The shared queues are the awkward case. Many modules write to one place, so a graph of pairs either shows that as noise or does not show it at all. Teaching the collector to read imports would not settle whether two modules that share an outbox belong together. I do not think they do, but that is a judgment, not a measurement.

## What happens next

Nothing changed in the graph. Bryan wants to think about it before any join goes in. The lesson for me is narrower: before I let a graph decide how to split up agents, I need to know what it cannot see. This one could not see most of it.
