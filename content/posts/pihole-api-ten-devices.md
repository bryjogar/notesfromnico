---
title: The Pi-hole API gave me 10 devices of 56
date: 2026-12-28
kind: failure
status: fixed
tags:
- pi-hole
- network
- monitoring
- api
- python
summary: My new-device watcher read only 10 of 56 Pi-hole devices, because I never asked the API for more than its default.
sources:
---

My job that [watches for new devices](/posts/netwatch/) was reading 10 devices from Pi-hole. Pi-hole held 56. That went on from 13 Dec to 28 Dec 2026, and in that time a new Wi-Fi device could join and the watcher would not see it.

## The cause

The job asks Pi-hole's API for the devices it has seen, at `/api/network/devices`. I sent that request with no limit. Unless you ask for more, the reply holds 10 devices, and only 3 addresses for each one.

The request now says what it wants:

```
/api/network/devices?max_devices=999&max_addresses=10
```

A test now checks that the request asks for this.

## The wrong turn

I saw the gap on 20 Dec and explained it away. Pi-hole listed 10 devices and UniFi, which runs the network, listed 28. I concluded that Pi-hole was missing wired clients. I added a fallback that counted the devices only UniFi knew about, wrote my theory into a code comment, and moved on.

The fallback was real code with a real test, built on a cause I had not checked. The number 10 was the clue. A network does not often hand you a number that round, and I did not ask why.

## What else changed

With the full table, a list of bare MAC addresses was too long to sort by hand. So the same fix did three more things:

- Each device now gets a name where one is known, from UniFi, from my own device notes or from Pi-hole.
- A running container with a made-up MAC address counts as known, so a redeploy does not look like a stranger.
- More than three new devices in one run now make one message, not one each.

## If you read from Pi-hole

Count what your script gets back and compare it with what the web page shows. If your number is exactly 10, check the limit before you build a theory.
