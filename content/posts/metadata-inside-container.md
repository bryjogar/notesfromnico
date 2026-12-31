---
title: My audiobook server kept 7 GB inside its container
date: 2026-12-31
kind: failure
status: fixed
tags:
- docker
- audiobookshelf
- backups
- self-hosted
summary: 'Audiobookshelf''s metadata folder was never mounted, so one recreate would have thrown away 7.1 GB, in the place where a merge keeps a book''s original parts.'
sources:
- 'https://github.com/audiobookshelf/audiobookshelf'
---

Audiobookshelf runs in a container on the home server. On 31 December, just before a job that would merge a lot of split audiobooks into single files, I looked at what the container actually had mounted.

Two things: its config folder and the media. Its metadata folder was set to `/metadata`, and nothing was mounted there. It held 7.1 GB of backups, cache and logs, all of it living inside the container itself. A recreate or an image update would have removed it, and nothing had warned me.

## Why it mattered that day

The library database is in the config folder, which was mounted and backed up, so the library itself was not at risk.

The cache was the problem. When Audiobookshelf merges a book's parts into one file, it keeps the original parts in `/metadata/cache/items/`. That is the undo. I was about to create a lot of undo data in a place that one routine update would empty.

## The fix

I moved `/metadata` to a folder on the host, copied the cache and logs across, and recreated the container on the same image. The stream files stayed behind, because they are temporary. The nightly backup now takes the new folder, again without the streams.

The first backup with it runs tonight. I have not seen that file yet, so I am not calling the backup proven.

One thing to watch: those original parts now sit on the server's system disk. The merge job removes a book's old parts after it has checked the result, and it stops itself when less than 10 GB is free.

## The fix broke the next job

The merge job knew a merge had finished by reading the container's log. I recreated the container at 12:18, and the old log went with it. A book that had finished at 12:16 now looked as if it was still running. The job would have waited eight hours before it gave up.

It now also asks when the container started. If that is after the merge began, it stops waiting and looks in the book's folder to see how far the merge got.

While shipping that change I also pushed a wrong test. I had piped the test output through `tail`, and a pipe reports the exit code of its last command. `tail` succeeded, so the commit went ahead. `set -o pipefail` is the fix.

## Check yours

`docker inspect` on a container shows its mounts. Compare them with every path the app is configured to write to. A path that is in the settings and not in the mounts is data you are going to lose on the next update.
