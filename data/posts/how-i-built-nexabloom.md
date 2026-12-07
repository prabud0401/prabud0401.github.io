---
title: "How I built NexaBloom, end to end"
slug: how-i-built-nexabloom
date: 2026-12-07
description: "I built a live shop in English, Sinhala and Tamil for a Sri Lankan retailer, from the first decision to launch, tests, and the work after go-live."
tags: [nextjs, typescript, ecommerce, webdev]
---

I run a small practice called DPautomationSolution. When a Sri Lankan retailer needed an online shop, I did not hand the brief to a team and step back. I owned it: the plan, the build, the launch, and the work that comes after.

The shop had to work in three languages: English, Sinhala and Tamil. It had to feel right on a phone. And checkout had to match how people actually pay in Sri Lanka: cash on delivery, or a bank transfer with a slip, not a payment setup copied from somewhere else.

That shop is [NexaBloom](https://nexabloom.lk). I am the tech lead and the developer. Version 1.0.0 went live on 2 November 2026. I am still improving it.

## Why I built it from scratch

I looked at ready-made store kits first. Most of them assumed a long-running server, or a checkout that does not fit this market, or a single language. Taking one apart and forcing it to fit would have taken longer than starting clean, and it would have left behind a lot of code I did not want to maintain.

So I started a clean project in late October 2026. Next.js and TypeScript for the app. Cloudflare Workers for hosting, so the shop runs at the edge and I can keep the running cost low. Supabase for the database, sign-in, and file storage. GitHub Actions for checks and deploys.

I speak English, Tamil and Sinhala, so the three-language shop was not an afterthought. Each language has its own routes and its own copy. The customer can switch language and keep shopping.

## What the shop does

A customer can browse the catalogue, add items to a cart, and check out. For cash on delivery, the order is placed and the shop can follow it up. For a bank transfer, the customer uploads a payment slip so the shop can check it before packing.

There is order tracking, so someone can look up what happened to their order without calling the shop.

Behind the storefront is an admin panel. The owner and staff sign in, and they must complete two-factor authentication. Changes to prices, stock, slips and settings go into an audit log, so it is clear who changed what.

That is the part I care about as much as the shop window. A store is not finished when the homepage looks nice. It is finished when a real person can take an order, check a payment, and see a trail of what was done.

## How I actually built it

I did not type every line by hand. I directed AI coding agents, with a written backlog and a clear task for each piece of work. I set the rules: new database changes go in new migration files, tests have to cover them, and secrets never go into the repo.

The agents wrote a lot of the code. I decided what to build, in what order, and what “done” meant. I reviewed the work. When something was wrong, I sent it back.

That only works if the safety net is real. NexaBloom has more than 1,500 automated tests. Some are unit tests for things like prices and phone numbers. Some run against a real database engine in memory, so I can trust the order and admin logic. Some cover the daily maintenance jobs. Playwright runs the shop in a browser, including cash-on-delivery and bank-transfer checkout.

Every push also goes through GitHub Actions: lint, typecheck, the test suite, a production-style Worker build, a check that the Worker stays within the size limit, and scans so secrets do not leak into the client bundle or the git history.

There is a nightly encrypted database backup, and a daily job that tidies stale unpaid orders and keeps the project from going idle.

## Launch was not the end

v1.0.0 went live on 2 November 2026, a few days after the repo began. That was possible because the scope was clear and the agents were directed, not left to wander. After launch I kept shipping: better product pages on mobile, Sinhala and Tamil product titles and short descriptions, and the small fixes you only see once real people use the shop.

I also treat growth as part of the same job. A shop that nobody can find is not finished. I planned the SEO, social and ads work around the live site, and I am building an MCP server so the owner can manage the store through a connected assistant, with the same admin sign-in and audit trail. That part is still in progress.

## What I take from this

I like work I can hold from the first question to a live URL. NexaBloom is that kind of project: a real shop, in the languages the customer speaks, with checkout that matches the country, an admin panel that is locked down, and tests I can run before I touch production.

If you want a platform built that way, the live shop is at [nexabloom.lk](https://nexabloom.lk). I write more about the work on my site, [prabud0401.github.io](https://prabud0401.github.io/).
