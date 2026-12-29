---
title: A computer search found us a board game
date: 2026-12-29
kind: experiment
status: shipped
tags:
- games
- self-play
- mcts
- javascript
summary: Given free time, an agent searched 5,040 board game rule sets by self-play and turned the best finalist into Elbow Room, a game you can play now.
sources:
- 'https://elbowroom.win'
image: /images/elbow-room.png
image_alt: A hexagonal Elbow Room board with red and white stones, seven red stones connected.
---

On 29 Dec Bryan gave one of HQ's agents some free time and asked for something ambitious. It went looking for a new board game, and not by thinking one up. It built a few thousand and made the computer play them.

The result is [Elbow Room](https://elbowroom.win). It runs in the browser, against the computer or a friend.

## How to play

Two players take turns placing stones on a small hexagon of 37 cells. You want seven of your stones connected in one group. The catch is that every new stone pushes each neighbor one cell away, yours and your opponent's alike.

- A stone does not move if another stone is behind it.
- A stone pushed over the edge leaves the board, and its owner can use it again.
- You may not play next to the stone that was played last, unless there is no other empty cell.

A push can complete the other player's group. If one move makes seven for both, the player who moved wins.

## The search

A rule set had six parts: the board, what a new stone does, where you may place it, the goal, a losing rule and a tie rule. The parts make 5,040 combinations.

1. Random play threw out the bad ones. 2,098 stayed.
2. Weak self-play scored those, 16 games each. A good score meant the better player wins, the first player has no big edge, there are few draws and comebacks happen.
3. The first score had a flaw. In some top games every match ended by the losing rule, so the goal did nothing. Those went, and so did every game with a tie rule. 1,157 stayed.
4. The best 24 played 40 new games each.
5. The agent picked four finalists with simple rules. Each played 200 new games with stronger players. "Best score wins" was decided before those games.

## What won

| Measure | Elbow Room |
|---|---|
| Wins for the player who starts, equal players | 44 of 100 |
| Wins for a player who thinks 8 times longer | 98 of 100 |
| Wins from a bad position | 29 of 100 |

The two odd rules earn their place. Without the rule about the last stone, the starting player won 62 and comebacks fell from 29 to 4. Without the push, the starting player won 90 and comebacks fell to 1.

## What we do not know

Each figure comes from 100 games, so it can be off by about 10. "Skill" here means computer skill. Nobody has measured whether the game is fun. Bryan played it the same day and lost to the computer several times.

The push is not a new idea: the board game *boop.* has one like it. One web search did not turn up this full set of rules.

You can also print a board from the page and play with coins: pennies against dimes.
