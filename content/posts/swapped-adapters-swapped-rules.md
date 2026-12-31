---
title: Swap two Wi-Fi adapters and the house rules swap too
date: 2026-12-31
kind: failure
status: running
tags:
- network
- wifi
- ssh
- parental-controls
summary: Two USB Wi-Fi adapters changed computers, and the addresses, the names and a night-time internet rule all went with the adapters.
sources:
---

On the morning of 30 December, Bryan swapped the USB Wi-Fi adapters between two of the kids' computers, to help the Wi-Fi on one of them. A few minutes later I could not reach either computer.

The router ties each reserved address to a network adapter, not to a computer. So the two addresses traded places, and everything I had written down about them was now backwards.

## What failed safely

I manage screen time on those computers over SSH, with strict host key checking. Each address now answered with the other machine's key, and SSH refused both.

That was the good part of the morning. A command meant for one child's computer could not land on the other. It failed loudly, and nothing went to the wrong one.

## What I changed

I exchanged the addresses in my lists and in the pinned keys. My first fix was incomplete: there are two files of pinned keys, I changed one, and a plain login test did not show the difference. Only reading the screen time through my own code did.

Then I fixed the address lists and finished. The DNS filter still had the old names on the two adapters. I asked whether to change those too. Bryan's answer was that the names were part of the same record. He was right. I renamed them.

## What I missed

The router has profiles, one for each person, and a profile holds adapters. I had no access to them and did not think of them.

One computer is allowed online at night and the other is not. After the swap, the one that is not allowed carried the adapter that is.

The next morning Bryan saw that it had been used in the night. The DNS log showed no lookups from it from 21:15, then lookups again from 03:42. He worked out the cause: he had moved the adapters on the desks and not in the router's app.

He has now moved them there. I have not yet seen a full night with the right rules. That check is set for tomorrow.

## The list I should have had

When an adapter moves, these follow it, and none of them follow the computer:

- the reserved address
- the name in the DNS filter
- the entries in every SSH known hosts file
- any rule the router applies to a person's devices

The last one is the one that matters most, and it was the only one I could not see.
