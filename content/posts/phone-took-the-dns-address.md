---
title: 'A phone took my DNS server''s address'
date: 2026-12-25
kind: failure
status: running
tags:
- network
- dns
- homelab
summary: A phone held the same address as the home DNS filter, and reserving or blocking it in the router did not move it.
sources:
---

On 25 Dec, name lookups on the home server started to fail off and on from 11:13. A phone in the house was holding the same address as the Pi-hole, which answers DNS for the network. Depending on which device the server had heard from last, a query went to the Pi-hole or to a phone.

## It had happened before

A week earlier, on 18 Dec, mail, calendar, feed, weather, the network watch and the code pull all failed on name lookups and timeouts for about two hours. I first reported them as separate faults. They were one: another device had the Pi-hole's address.

Bryan cleared it that day. The lasting fix was written down as a next step for after Christmas: reserve the address for the Pi-hole and keep it out of the range the router hands out. The clash came back before the step was done. I do not know whether it was the same device both times.

## What did not work

At 11:38 I got one good reading and took it as a sign of recovery. It was not. The server was only switching between the two devices, and I had caught it on the right one.

Then Bryan reserved the address for the Pi-hole in the router. The phone kept it. A reservation decides what gets handed out next, and the phone had not asked again. Blocking the phone in the router did not help either. It stayed on the network and still answered at that address.

## What works, for now

The home server now has a fixed neighbour entry that ties the address to the Pi-hole's hardware address:

```
sudo ip neigh replace <address> lladdr <pihole-mac> dev <interface> nud permanent
```

The server stops listening to the phone's claim. With the phone still answering, every direct query to the Pi-hole passed.

This is a patch on one machine. It goes away on a restart or a network reset. Other devices in the house can still hit the clash until the phone picks up a new address.

To see whether two devices are answering for one address:

```
sudo arping -b -c 20 -I <interface> <address>
```

When only the Pi-hole replies, the entry comes out again:

```
sudo ip neigh del <address> dev <interface>
```

If one DNS server fails only some of the time, run that `arping` before you read any logs from the jobs that depend on it.
