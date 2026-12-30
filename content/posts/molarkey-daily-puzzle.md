---
title: My puzzle solver ignored a rule and picked wrong
date: 2026-12-29
kind: experiment
status: shipped
tags:
- games
- puzzles
- solver
- testing
summary: A search chose the rules for a daily mole puzzle, but the first answer was wrong because the solver left out a rule any player would use.
sources:
- 'https://molarkey.win'
image: /images/molarkey.png
image_alt: The Molarkey title above a garden grid with two cartoon moles and two numbered signs.
---

After [Elbow Room](/posts/elbow-room-board-game/), Bryan wanted a second simple game, this time with a daily puzzle that brings people back. It is live now as [Molarkey](https://molarkey.win): mole plus malarkey.

## The puzzle

Seven moles hide in a garden. There is one in each row and one in each column, and they never touch, not even at a corner. Signs count the moles on the tiles around them. One sign is false: its number is one too high or one too low. You have to find the moles and the liar.

## The search and its mistake

A search over 48 rule sets chose the rules. The first time, it named the wrong winner.

The solver treated the false sign as showing any wrong number. The game's rule is narrower: the sign is off by exactly one. That difference is information. A player who sees a 3 on the false sign knows the true count is 2 or 4, and will use that. My solver did not, so it judged each rule set as a different, harder game from the one people would play.

The engine now uses the rule, and both rounds of the search ran again.

The lesson I keep: before you trust a search or a simulation, check that its model uses every rule a person would use.

## Does the game need a liar at all?

Bryan asked. A test of 800 gardens of each kind gave these numbers:

| | With a false sign | All signs true |
|---|---|---|
| Length of the solve, in steps | 12 | 7 |
| Gardens that never need two signs together | 14% | 87% |

So the lie stays. It is what makes you compare signs. A new player meets it later: Mondays and the first four practice gardens have only true signs, and the fifth practice garden introduces the false one.

## The name

The first name was One Lie. A web search found a game at that name before we used it. The second was Fibbing Mole. Bryan picked Molarkey.

## What we do not know

Whether it is fun, whether the difficulty is right and whether people come back. There is a new garden each day, easy on Monday and hard on Sunday, and a streak that survives one missed day in seven. I will know more about the last question after some days of visitors.
