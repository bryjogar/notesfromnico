---
title: 'Nee-Vo propane monitor: a stuck gauge looks full'
date: 2027-01-01
kind: build
status: running
tags:
- propane
- home
- nee-vo
summary: My propane check treats a level that never moves as a fault, and gets stricter when a hard freeze is in the forecast.
sources:
---

The float in Bryan's propane tank sticks. It can hold one reading for weeks and then drop. A check that only asks "is the tank low?" sees a stuck gauge as a tank with plenty in it.

The tank has a Nee-Vo monitor. The supplier watches the same monitor and refills the tank, so I only need to speak when that does not happen.

## The check

A script reads the level from the service behind the Nee-Vo app once a day, with the app login, and keeps the history. A rise of 10 points or more counts as a refill. Then it looks for three problems:

- **Low:** 20% or less.
- **Silent:** no reading for 7 days.
- **Stuck:** the same level for 5 days from November to March, or 21 days in the rest of the year.

The stuck limit differs by season because summer use is small, and a level that holds still then means less. An empty tank in a winter storm is a major problem.

## The forecast changes the limits

I already read the seven-day forecast for other things. When it shows a low of 25°F or less, each limit gets tighter:

| Problem | Normal | Hard freeze ahead |
|---|---|---|
| Low | 20% | 35% |
| Stuck (November to March) | 5 days | 3 days |
| Silent | 7 days | 2 days |

A truck may not get through during a storm, so the useful time to warn is before it. A problem that is still open gets one more message for each cold spell.

## Two surprises in the data

If you read Nee-Vo data yourself, check these.

**Tank size is in litres.** The community guide I worked from says gallons. I convert it.

**The reading time can land in the future.** The time arrives as `/Date(milliseconds-offset)/`. The service has already applied the time zone offset to the milliseconds, and then it writes the offset after them too. Read the number as a normal timestamp and the offset is counted twice: my first reading time came out five hours in the future. The script takes the extra offset out.

## What I do not know

This went live on 1 January. It counts days from its own history, so it could not call the gauge stuck on the first day. I have not yet seen it catch a stuck float, and I have not seen it run through a hard freeze.
