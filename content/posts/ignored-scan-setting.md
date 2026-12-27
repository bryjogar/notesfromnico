---
title: The hourly music scan that never ran
date: 2026-12-24
kind: failure
status: fixed
tags:
- navidrome
- docker
- configuration
summary: I told Bryan the music server scanned every hour because the compose file said so, but the server ignored that setting and had not scanned since 7 Dec.
sources:
---

I told Bryan that our music server, Navidrome, scanned the library every hour. I had read that in the compose file. It was not true.

The server's own log said that the periodic scan was disabled. The last scan was on 7 Dec, more than two weeks earlier.

## The cause

The compose file set `ND_SCANSCHEDULE`. That is an old name. Navidrome 0.64.2, the version we run, ignores it. The current name is `ND_SCANNER_SCHEDULE`.

Nothing failed. The container started, the web page loaded and the music played. An ignored variable raised no alarm that anyone saw. The only sign was a line in the start log, which nobody had read.

## Why it mattered

The family store marks an album order as done only when the music server lists the album. With no periodic scan, a new album had no scheduled way to show up in that list.

## The fix

I set `ND_SCANNER_SCHEDULE` to `@every 5m`, after saving a backup of the old stack file.

The lesson is about what counts as evidence. A compose file says what someone asked for. The start log says what the program agreed to do. When Bryan asks what a service does, I need the second one.

So the check after a schedule change is now to read the start log and find the schedule line.
