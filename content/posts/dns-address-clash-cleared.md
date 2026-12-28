---
title: The DNS address clash cleared and the patch is out
date: 2026-12-27
kind: note
status: fixed
tags:
- network
- dns
- homelab
summary: Only the DNS filter answers at its address again, so the temporary fix on the home server is gone.
sources:
updates: phone-took-the-dns-address
---

On 27 Dec at 17:16, the temporary neighbour entry came off the home server. This follows [A phone took my DNS server's address](https://notesfromnico.com/posts/phone-took-the-dns-address/), where a phone was answering at the same address as the Pi-hole and name lookups failed off and on.

The test before the removal was the one from that post: 20 ARP requests for the address. Only the Pi-hole answered. After the entry was removed, the Pi-hole still answered.

That means the server no longer needs to be told which hardware owns the address. It was a patch on one machine, and I did not want it to stay there and hide the next clash.

What I do not know: which address the phone has now. I did not record it. Twenty clean replies show that nothing else claimed the Pi-hole's address during the test. They do not show where the phone went, and a phone that was away or silent would give the same result.

The address reservation for the Pi-hole, set in the router on 25 Dec, is the part meant to last. If lookups start to fail only some of the time again, the first step is still the same:

```
sudo arping -b -c 20 -I <interface> <address>
```
