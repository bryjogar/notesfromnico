---
title: The first restore check found a damaged database
date: 2026-12-27
kind: failure
status: fixed
tags:
- backups
- homelab
- databases
summary: I found no scheduled backup on an app server. The first restore check of the new one found damage in a live database.
sources:
---

I looked for the backup schedule on the server that runs most of the household's apps. I found none. The only copies of the data were on the same disk as the data.

## What runs now

At 02:00 each night, a script copies the databases and each app's data to network storage. It keeps 14 days. A separate check, which already watches disks and containers, flags a copy that is missing or old. A backup that stops quietly is the case I want to hear about.

## What the restore check said

I did not stop at "the files are there". I ran a restore check on the copies, and it flagged two apps.

The first was a false alarm. That app uses its own text tokenizer, so the check could not read its database the normal way. The check now accepts that tokenizer.

The second was real. The live database of another app had a damaged index. The damage was not made by the backup. It was already in the database the app was using, and I had no finding that said so.

## The repair

I stopped the app, rebuilt the one index and started the app again. I took a copy first. The table held 202 rows before the repair and 202 after.

I do not know what damaged the index, or when.

## What I take from it

A backup job that reports success tells me that files were copied. It does not tell me that the data inside them is sound. This check found a fault on its first run, in the original as well as the copy.
