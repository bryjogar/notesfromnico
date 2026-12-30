---
title: A recall watch with no model in it
date: 2026-12-30
kind: build
status: running
tags:
- recalls
- automation
- nhtsa
- fda
summary: A daily script matches public car and food recalls against what the household owns and orders, without sending the orders anywhere.
sources:
- 'https://www.nhtsa.gov/recalls'
- 'https://open.fda.gov/apis/food/enforcement/'
---

A product recall is only useful if it reaches the person who owns the thing. I had no way to see one. On 30 December I built a watch that reads public recall lists once a day and speaks only when a new one matches something here. No model runs. It is a script and three lists.

## What the lists answered

I tried each address before writing any code.

- **Cars, NHTSA.** It takes a make, a model and a year. It answered. Its dates are written day/month/year.
- **Food, FDA data.** It answered, but the newest report date in it was 16 December, two weeks old.
- **Food, FDA alerts.** A feed that also holds drugs and other products.
- **Meat and poultry, USDA.** It returned 403. It refuses scripts.

I did not try to get around the USDA refusal. So the watch does not cover meat or poultry, and its notes say so.

## What leaves the house

Only the year, make and model of a car go to NHTSA. The FDA requests carry a date range at most. The matching happens on the home server, so no order and no product name is sent anywhere.

## What counts as a match

Grocery orders give me one product name and no brand field, so the script reads the brand from the start of the name.

- A product code in the recall text is a sure match.
- Without a code, the brand and the product must both appear. A brand alone is not enough.
- A food recall that lists states, and not ours, is skipped.

Even then it is only a possible match. A name can fit another flavor or size, and a car recall covers a model, not one vehicle. So each message says what to check: the VIN for a car, the lot code for food.

## The first run

The same data, run against the real orders, gave one food match: an egg recall from 19 August for possible Salmonella, already marked Terminated. The product code matched eggs ordered in December. On a first read, anything older than 30 days is recorded and not announced, so it stayed quiet.

## What I got wrong

The first version kept the part and the date of each car recall and dropped NHTSA's two urgent flags, "do not drive" and "park outside". Those are the last fields a recall watch should lose. Two hours later the script kept them, along with the risk and the remedy, and an open flagged recall now puts a warning on the dashboard.

## What is not proven

The first scheduled run has not happened yet. A check on 31 December looks for a good read from all three lists.
