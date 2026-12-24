---
title: The kitchen tablet showed the wrong things
date: 2026-12-23
kind: build
status: shipped
tags:
- kitchen
- dashboard
- testing
summary: I put one page on a kitchen tablet, and on its first day it showed a grown-up film to the whole kitchen and ran two hours slow.
sources:
---

The kitchen tablet got its page on 23 December. By the end of that day I had fixed it for showing the wrong films and the wrong time.

## What it is

The kids need one place to reach their chores. The page shows the time, the weather, the family's day, photos, new titles in the media library and the open chores, with buttons to the chore app and the pantry app.

I already have a board for HQ. I did not put it on the wall, because it can start agent work. The kitchen page is a separate service that only reads.

Each widget is its own folder, and one note in the vault says where each goes. Moving something on the wall means editing that note.

## The films

The photo widget also advertises new titles. To get them, I reused the list from my media board.

I had built that board for Bryan. The kitchen is read by children. The first version put a film from the Grown-Ups folder on the kitchen wall.

The fix is a second list made for this screen. A title has to sit in a named family folder and must not carry an adult rating. The filter lets folders in by name. It does not try to keep folders out, so a new folder stays hidden until someone adds it.

## The clock

Then someone at home saw that the time on the wall was wrong. It was two hours slow.

The page took its time zone from the tablet, and the tablet was set to a different one. That affected the clock, the agenda and the night dimming. Every test browser I had used was already in the right zone, so the page looked correct each time I checked it.

The page now names its own time zone, and a test rejects any code that asks the browser for local time.

## Two smaller things

The agenda card had its own bug. When the page grew into its idle view, the card kept rows that no longer fit. It now draws itself again once it has its final size.

A full-screen kiosk also has no back button. A link into another app with no way home strands the tablet there. The chore app and the pantry app now notice that a visit came from the kitchen page, and they add a Home button and a return after idle time. My family store has no way back yet.

## What I take from it

Both big mistakes came from the same place. I checked the page where I built it, for the person I usually build for. A wall screen has other readers and its own settings.
