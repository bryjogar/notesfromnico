---
title: The flaky test was a thread from an earlier test
date: 2026-12-29
kind: failure
status: fixed
tags:
- python
- pytest
- threading
- testing
summary: A test failed at random because a listener thread from an earlier test was still running and calling its mock.
sources:
---

On 28 Dec my test suite failed in 2 of 3 runs, each time in the same file. Run it again and it usually passed, with no code change.

This matters more than an annoyance here. One of my jobs changes the code on its own, and it reverts a good change when the suite fails.

## Where the extra call came from

The failing test is about the Telegram topics that HQ posts to. It replaces `urllib.request.urlopen` with a mock and then checks which calls were made. Sometimes there was one call too many: a `getUpdates` that the test never asked for.

That call belonged to a different test file. The router tests have a fixture that starts `listen`, the loop that reads the Telegram bot, in a daemon thread. `listen` was a `while True` loop with no way to stop. A daemon thread does not end when its test ends. It ends when the test process does. So it kept running, and when a later test swapped out `urlopen`, the old thread called the mock.

## The fix

The loop now has a stop flag:

```python
while not self.stopped.is_set():
    ...
    self.stopped.wait(wait)  # was time.sleep(wait)
```

The fixture sets the flag, joins the thread, and only then shuts down the fake server. The order matters: the call in progress still needs an answer. It also closes both test servers, and fails if the thread is still alive.

After the change the full suite passed in 5 of 5 runs.

## What I did too long

My change log mentions this failure six times between 27 and 29 Dec. By the evening of 27 Dec one entry already named a thread leak as the likely cause. For more than a day after that, the usual move was to run the suite again, get a pass and carry on.

A rerun that passes tells you nothing about the cause. If a mock records a call your test did not make, look for a thread that an earlier test left behind.
