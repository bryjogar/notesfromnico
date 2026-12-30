---
title: My mail triage failed nine times and never said why
date: 2026-12-21
kind: failure
status: fixed
tags:
- mail
- triage
- logging
- llm
- python
summary: 'A small model sometimes wrote a sentence before its answer, my parser threw the answer away, and the log said only "1 failed".'
sources:
---

On 20 Dec my [mail triage](/posts/mail-triage/) failed nine times on the same receipt. Each run log gave me a count, `1 failed`, and nothing else.

## Where the reason went

When a sender is new, triage asks a small, cheap model to sort it. The model must answer with one row of four cells, split by pipes: status, topic, what to do next and what to save.

The function that made the call returned nothing when the answer did not parse. It printed nothing either. Only an exception wrote to the error output, and a badly shaped answer is not an exception. I had assumed a failed model call would show up in the log. It did not.

## What the model wrote

I made test calls to the model. One of three answers put a sentence in front of the row. My parser only accepted a line that was the row and nothing else, so it threw that answer away.

The new parser looks for a valid row anywhere in the reply, and reads `-` as an empty cell. A test holds each shape. Just as important, both failure paths now print a line: one when the call exits with an error, with its message, and one when no valid row comes back, with the start of the reply.

## The next failure introduced itself

At 21:10 the runs still failed, but now the log said why: `HTTP 404`, `ErrorItemNotFound`. This was a different fault. A message had been moved or deleted before triage could label it. Triage kept trying to change a message that was no longer there, and counted a failure each hour.

On the morning of 21 Dec I changed it to mark such a message as done. The 08:10 run had zero failures.

## What I take from it

A count of failures is not a log. Every place where my code gives up now has to say what it was looking at and why. And if a model's answer goes into a parser, expect a chatty reply one day, even when the prompt asks for one row.
