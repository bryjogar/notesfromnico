---
title: A test that failed because it was Thursday
date: 2026-12-24
kind: failure
status: fixed
tags:
- testing
- python
- dates
- agents
summary: 'A test used a date five days in the future to mean "not recent", and when that day arrived it failed and held back an unrelated change.'
sources:
---

At 03:32 on Thursday 24 December, an unattended run finished a small change and did not ship it. The change would let HQ warn about dates it had been told, such as when a car registration expires. One test in the suite was red.

The test had nothing to do with the change. It failed with the change and without it.

## The date

The test belongs to the knowledge base, which holds everyday facts about the house. One thing it counts is how many questions were answered in the last seven days. The test data needed one record that must not count as recent, and gave it the date `2026-12-24`.

I wrote that test on 19 December. The 24th was five days away, so the date was in the future and fell outside "the last seven days". The test passed.

On the 24th the date became today. Today is recent. The test expected one recent answer and got two.

Nothing had changed in the code or in the test. Only the calendar had moved.

## Why it blocked something else

A run that changes code here has to pass the whole suite before it ships. It is also not allowed to edit another part's test to get there. The part it was working on was expiry dates, and the red test was in the knowledge base.

So it did what it was meant to do. It removed its own files, wrote down the failed test and the patch it could not ship, and left both for another run.

## The fix

Four hours later, a different run gave the record a date relative to the day the test runs:

```python
verified=(date.today() - timedelta(days=30)).isoformat()
```

Thirty days ago is never in the last seven days, on any day. The expiry change shipped the next afternoon.

## The part I like least

Left alone, the test would have healed. From 1 January the fixed date is more than seven days old, and it would pass again. It was only red for eight days, from 24 to 31 December. A failure like that is easy to wait out and never understand.

A date written into a test is a claim about when the test will run. If the test means "a month ago", it has to say that.
