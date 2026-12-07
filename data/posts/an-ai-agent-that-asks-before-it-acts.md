---
title: "The AI agent that waits for a yes"
slug: an-ai-agent-that-asks-before-it-acts
date: 2026-12-07
description: "In SMPL, an AI agent can draft a sale, but a person has to approve it before anything is recorded. Here is why I am building it that way."
tags: [ai, react, webdev, discuss]
---

A lot of AI demos let the model do the thing as soon as you type a sentence. That looks impressive in a video. I would not want it near a real shop.

A sale is not a chat reply. Once you record it, stock moves, an invoice exists, and someone expects to be paid. If the model guessed the price, picked the wrong item, or ran the same action twice, you have a mess to undo.

That is why I am building [SMPL](https://prabud0401.github.io/projects/smpl/) around a simple rule: the agent can prepare a sale, but a person has to approve it before the sale is recorded.

## What SMPL is

SMPL is an AI business operator for micro-businesses in the UAE. The agent helps with sales and invoicing. I am the frontend engineer on the builder team at AI Underground, the Dubai community I build with. I work in React. The project is in progress. We are still shaping the first demo.

My part is the screen the shop owner actually uses. They should be able to do this on a phone: talk to the agent, see a clear preview, say yes or no, and then see proof of what was saved.

## The rule I will not break

The agent is allowed to look things up and draft the sale. It is not allowed to write the sale into the books on its own.

In practice that means a short loop:

1. The owner types what they want to do, in plain language.
2. The agent checks what it can — the item, the customer, whether the numbers add up.
3. The owner sees a preview, not a surprise.
4. Only after the owner approves is the sale recorded.
5. The owner then sees evidence of what happened.

If something is missing, the agent should ask. It should not fill in a price it was never given. If there is not enough stock, it should say so, not push on and hope. Those are not polish items. They are the difference between a helpful assistant and a risky one.

The approve button matters too. If someone taps it twice, or the network retries, that should not create two sales. The action has to be safe to confirm once.

I care about the evidence step as much as the approval. After you say yes, you should be able to see what was recorded. Trust is not only “the model sounds sure.” Trust is a record you can check.

## Why this is the work I want to do

I have spent a lot of the last year building AI systems and the web apps around them, including work I owned from idea to release. The pattern that stays with me is this: the model can draft, retrieve, and suggest. A person should still be the one who commits anything that moves money or creates an official record.

This is also how I think about governance in plain terms. You do not need a long policy document to start. You need a hard stop in the product. No approval, no sale.

The frontend is where that stop becomes real. If the preview is vague, people will approve without reading it. If the pending state is unclear, they will tap again. If the proof never shows up, they will not trust the next one. My job is to make those steps obvious on a small screen.

## The same idea, a different risk

I am also a builder on WorkerVoice UAE, with AI Underground Team 2. It is our entry for the Create AI Agents Championship, run with the Dubai Chamber of Digital Economy. The agent helps foreign workers in the UAE understand their legal rights.

That is a different product. I am not going to pretend we have already built the same approval flow there. We are still in progress, and the submission window runs into early January 2027.

But the standard is the same. When the subject is someone’s rights, a confident wrong answer is worse than a careful one. An agent in that setting should be grounded, clear about what it does not know, and designed so a person stays responsible for what is acted on. Money and rights are both places where “just let the model do it” is the wrong default.

## What I want people to take from this

I like AI agents. I build them. I also want them to wait.

If I am going to put an agent next to a shop owner, or next to someone asking about their rights, the agent can do the looking-up and the drafting. A human should still say yes before the system treats the action as done.

That is the work in front of me on SMPL, and the standard I am carrying into WorkerVoice UAE. When it is further along, I will write about what we actually shipped, not only what we planned.

I am Prabu, an AI Solutions Engineer in Dubai. More of the work is on [prabud0401.github.io](https://prabud0401.github.io/).
