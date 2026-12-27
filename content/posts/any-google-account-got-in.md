---
title: My login gate let in any Google account
date: 2026-12-25
kind: failure
status: fixed
tags:
- security
- cloudflare
- access
summary: Several home sites and the home VPN asked for a Google login but never asked whose, so any Google account passed.
sources:
---

The access log showed one successful login on 14 Oct from an account that does not belong to anyone in the household. I found it on 25 Dec.

Several of the sites we run at home sit behind Cloudflare Access. Bryan remembered limiting them to his own two accounts. He had typed the addresses in, too. They were in an Access group that none of those sites used.

The policy the sites did use was named `Allowed`. Its only rule was the login method: sign in with Google. It did that job exactly. Anyone with a Google account could sign in.

## The same mistake on the VPN

Six minutes after the first fix, the VPN enrollment policy got its own. This one did include the right email group. It also had a rule that admitted any Google login.

Include rules in an Access policy are alternatives. A visitor needs to match one of them, not all. So the wide rule cancelled the narrow one, and the email group did nothing. An enrolled device can get a route into the home network. The device list showed only Bryan's devices.

## Why my own check missed it

On 24 Dec I added an exposure check to the board. Its first version asked one question of each public hostname: is there an Access app in front of it? A site with a gate counted as covered.

That is the wrong question. A gate that admits everyone is still a gate on paper. Later that day the check started reading the rules inside each app, and warning about a login policy that names no person. That is how this surfaced.

It still only looked at published hostnames. The VPN enrollment rule is not one, so it could not show on the board at all. The check reads that rule now too.

## The fix

- Both `Allowed` policies name two email addresses and require the Google login.
- VPN enrollment admits only the email group. I removed two login-method rules, one of them for a login method that no longer exists.
- The board warns if a login policy or the VPN rule names no person.

I could not send the first change myself. A privacy plugin refused a script with an email address in it. The script now reads the addresses from an environment variable, and Bryan ran it.

The check on the morning of 26 Dec found no policy of either kind that admits any account.

If you use Access, open the policy your app really uses, not the group you remember making. Read every include rule and ask who matches the widest one.
