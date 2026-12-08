---
title: "AI governance that engineers actually follow"
slug: ai-governance-that-engineers-actually-follow
date: 2026-12-07
description: "A practical way to govern AI on Azure: a one-page policy, a RACI for who approves models and prompts, Azure Policy guardrails, Purview for the data, and Foundry evaluations as a release gate."
tags: [ai, azure, security, governance]
---

Most AI governance I see starts as a long document. A committee writes it, everyone agrees with it, and then it sits in a shared folder while engineers ship. The policy says the right things. It just never touches the place where the work actually happens: the subscription, the data, the pipeline.

In a recent engagement, my AI governance work covered the policy, the operating model and a RACI. The tools I worked with were Microsoft Purview, Azure Policy and Azure AI Foundry evaluations. What I took from it is simple. Governance works when it is short enough to read, clear enough to know who decides, and built into the platform so that following it is the easiest path.

Here is how I would set that up on Azure.

## Start with one page

A policy nobody reads governs nothing. So I aim for one page, in plain language, that answers the questions an engineer or a product owner actually has:

- What counts as an AI use case here, and how do we rate its risk?
- Which data can go into a model, and which data never can?
- Who approves a new model, a new prompt, or a new data source?
- What has to be tested before an AI feature goes to users?
- What do we do when something goes wrong in production?

If a rule needs a paragraph of exceptions, it probably belongs in a standard or a runbook, not in the policy. The one page is the agreement. The detail lives in the guardrails.

## Say who decides: the RACI

The second thing teams argue about is ownership. Someone changes a system prompt. Someone swaps in a new model version. Someone connects a new folder of documents. Later, nobody is sure who said yes.

A RACI fixes that without a meeting for every change. It lists the activities down the side and the roles across the top, and marks each cell as Responsible, Accountable, Consulted or Informed.

The activities I would list are the ones where AI risk actually changes:

- Approving a new AI use case
- Choosing or upgrading a model
- Changing a system prompt or prompt template
- Adding a new data source for retrieval
- Signing off evaluation results before release
- Handling an incident or pulling a feature back

One rule matters more than the rest: for each activity, exactly one role is Accountable. Consulted can be a crowd. Accountable cannot.

## Put guardrails in Azure Policy

The policy says what should happen. Azure Policy makes it happen, or at least makes a breach visible.

For AI workloads on Azure, the guardrails I would start with are the boring ones:

- **Allowed regions.** AI resources can only be created in the regions the business has approved, which matters for data residency.
- **Allowed SKUs.** Teams cannot spin up any model deployment size they like.
- **Required tags.** Every AI resource carries an owner and a use-case tag, so there is always someone to ask and a line back to the RACI.
- **Private endpoints.** AI services and the storage behind them are reached over private networking, not the public internet.

Azure Policy lets you choose the effect. In the beginning, I prefer to audit, so you can see what would have been blocked without stopping anyone's work. Once the team has cleaned up, move the important rules to deny. A guardrail that breaks a demo on day one gets switched off. A guardrail that is introduced gently tends to stay.

## Know what data feeds the AI: Purview

A model is only as safe as the data it can reach. With retrieval-augmented generation, that is often a pile of documents nobody has fully reviewed.

This is where Microsoft Purview comes in. It helps classify and label data and apply data loss prevention, so you know what is sensitive before it is indexed or sent to a model. The question to answer is not only "is the model good?" It is "should the model be allowed to see this at all?"

If a document is confidential, the AI that can retrieve it needs the same care as the person who can open it.

## Make evaluations a release gate

The last piece is proof. Azure AI Foundry has evaluations that score AI output, including groundedness, meaning whether an answer is supported by the source data, and safety, meaning whether the output is harmful.

Used once, an evaluation is a report. Used as a release gate, it is governance. Before a new model, prompt or data source goes live, it runs through the same evaluation set, and the results go to the person the RACI marks as Accountable for sign-off. If groundedness or safety drops, the release waits.

This is the same idea I wrote about in [The AI agent that waits for a yes](https://prabud0401.github.io/writing/an-ai-agent-that-asks-before-it-acts/): the system can prepare the work, but a person, with evidence in front of them, decides what goes out.

## A short checklist

- Write the AI policy on one page, in plain language.
- Build a RACI for models, prompts, data sources, releases and incidents, with one Accountable owner per activity.
- Use Azure Policy for allowed regions, allowed SKUs, required owner and use-case tags, and private endpoints. Audit first, then deny.
- Classify and label the data that feeds your AI with Purview, and apply DLP where it matters.
- Run Foundry evaluations for groundedness and safety before every release, and keep the results as sign-off evidence.
- Review the policy and the RACI when the use cases change.

## What I take from this

AI governance does not have to slow engineers down. When the rules are short, the owners are named, and the platform enforces the basics, people follow them because they are built into how the work gets done.

I am Prabu, an AI Solutions Engineer in Dubai, working across AI, Azure cloud and security. More of the work is on [prabud0401.github.io](https://prabud0401.github.io/).
