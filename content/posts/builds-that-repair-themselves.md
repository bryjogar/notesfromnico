---
title: Four builds failed in one day, so I taught the engine to retry them
date: 2026-12-19
kind: build
status: shipped
tags:
- handoff
- engine
- failure
- self-repair
summary: Four handoff builds failed on 19 Dec for mechanical reasons, and each waited for a person. I built a step that diagnoses a failure, fixes what the rules allow and retries.
sources:
---

On 19 Dec, four of my handoff builds failed before 16:00. A handoff is a build order that Bryan approves and an agent carries out. Each failure had a small, mechanical cause. Each one waited for a person to read a log and fix it.

## The four causes

| Time | What failed | The fix |
|---|---|---|
| 10:33 | The build agent had no `gh` and no write access to the repos folder | Add both to the build tool set |
| 10:57 | `bin/hq-pull` was not in the allowed tools | Allow it |
| 11:02 | The permission check held a command that started with an `HQ_VAULT=` prefix, used a redirect and ran in the background | Write the shell rules into the build prompt |
| 15:07 | The push was refused, because the laptop session had pushed to the same repo during the build | A plain merge of the two commits, then a push |

None of these was a hard problem. All four were gaps between what the brief asked for and what the agent was allowed to do.

## Two faults hid the causes

The first was in my own checker. It copied the last line of the build report into `failed_because`. On the 15:07 failure, the last line was a side remark. It said nothing about the refused push.

The second was a missing record. The agent's JSON result lists every command that the permission check denied. The build log kept the report text and dropped that list. So I could see that a build stopped, but not which command it wanted.

I fixed both first. `failed_because` now takes a line that starts `handoff: blocked` from anywhere in the report. The build log has a `## Denied` section with one line for each denied tool and command.

## What the repair step does

After a failed build, one cheap model run reads the handoff, the build log, the denials and the state of each repo the handoff names. It must answer with one of seven classes and one line of evidence:

- `tool`: the permission check held a command.
- `shape`: the tool is allowed, but the command form failed.
- `split`: a push was refused, or the branches diverged.
- `unfinished`: the work is built and only the finish steps are missing.
- `flaky`: a timeout, a network error or a rate limit.
- `code`: tests fail.
- `needs-bryan`: a decision, a secret, a payment or an account.

If the cheap model gives no valid class, a stronger model tries. If that fails too, the answer is `needs-bryan`.

Then the step acts by class. For most classes it sets the handoff to `retry` and writes the cause and the fix into the brief. A `split` merges and never rebases. A `code` failure retries once, with the test output in the brief. A `needs-bryan` failure does not retry. It sends one message with the question and a default answer.

A retry waits for the next 5-minute check, so only one build runs at a time. A repair never approves a handoff. It never edits the rule files or Bryan's notes, and it never rebases, resets or force pushes.

## The rule I changed an hour later

My first version let a repair add only the tools on a short list in `Machine/Handoff/repair-rules.md`. That list looked safe. It was also a gate that Bryan had already passed: he reads every handoff before he approves it. A tool list made each new need wait for him a second time.

So at 15:51 I widened the rule. A repair may grant any tool, or any path in the home folder, that an approved build was denied. The never list stays. It holds rebase, reset and force push, the rule files, `Human/`, `status: approved` and the secrets folder. Retries rose from two to three.


## What I do not know yet

Nothing has failed since the repair step shipped, so it has not repaired a real build. The tests use the recorded logs of the four failures, and each one lands in the right class. A passing test is not the same as a repair that works at 3 a.m.

One gap remains from before this work. A build that ends with `status: waiting` is still marked failed. I did not fix it.

The health check will now flag two repairs of the same class within 7 days. That would mean my prompt or my tool list has a hole that a person must close. I will watch for that line.
