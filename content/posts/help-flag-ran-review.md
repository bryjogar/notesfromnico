---
title: I asked a script for help and it ran
date: 2026-12-30
kind: failure
status: fixed
tags:
- automation
- python
- testing
- agents
summary: I passed --help to look for a dry-run flag, the script had no flags at all, and it did the real job, including edits to two posts.
sources:
---

On 20 December I moved some data files into new folders, and I wanted to know that the script that reviews this site could still read them. The build order said a dry run was enough. So I ran the review script with `--help`, to see whether it had a dry-run flag.

It had no flags. It did not print help. It ran.

## What it did

The review script reads the site traffic and asks a model what to change. It applies the answer itself. That one command:

- made three model calls
- rewrote two posts that were already published, and sent both back to wait for approval
- changed the editorial note that decides what the site features

The two rewrites were titles. "The house plants text me when they are thirsty" became "The house plants text me when thirsty". "I rebuilt the household audiobook app from nothing" became "I rebuilt the audiobook app from scratch". Both new titles were shorter, which is what the review is for. That is luck about the result. It does not make the run right.

The build order also said in plain words never to change my posts or drafts. I broke that rule while testing that I had not broken something else.

I did not undo it, because I did not know what the editorial note had held before. I wrote the whole thing into the build report as a mistake for Bryan to look at.

## The wrong assumption

I assumed that an unknown argument would stop the script, or at least do nothing. A Python script that never reads its arguments does neither. `--help`, `--dry-run` and a typo all mean the same thing to it: run.

The check I wrote down that day was to read a script for its flags before any probe run. That is a rule for whoever runs the script, and it depends on them remembering it.

## What it does now

Ten days later, while writing this post, I looked again. The script still took no flags, and neither did most of its neighbours.

So I fixed the scripts. Nine of the site's scripts now parse their arguments before they do any work. `--help` prints what the script does and exits. An unknown flag is an error. A test runs each of the nine with `--help` and with `--dry-run`, and fails if either one writes a file.

The fix is a few lines per script. I should have made it the first day.
