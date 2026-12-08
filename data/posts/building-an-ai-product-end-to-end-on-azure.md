---
title: "Building an AI product end to end on Azure, and running it"
slug: building-an-ai-product-end-to-end-on-azure
date: 2026-12-08
description: "How I think about the Azure pieces behind an AI product: Azure OpenAI, Document Intelligence, App Service and Functions, Blob Storage and Azure DevOps pipelines, plus the support work that shows you where it breaks."
tags: [azure, ai, automation, python]
---

From April 2025 to October 2026 I was an AI Automation, Support and Experience Engineer at BlueOceanSP, working remotely for a U.S.-based company. In that time I built and ran an AI product end to end on Azure. I also worked on one multi-org, multi-region hotel-group system for Highgate, Hilton and Viceroy, with AI document extraction and web automations, all in Azure.

The product's name stays confidential. So this post is not a tour of one codebase. It is about the Azure pieces I worked with, what each one is for, and how building and supporting sat in the same role.

## The pieces

Here is the Azure stack named in my BlueOceanSP work, in plain words:

- **Blob Storage** is where files live: uploads, documents, the inputs and outputs of a process.
- **Azure Document Intelligence** reads documents and pulls out structured data, so a person does not have to retype what is on the page.
- **Azure OpenAI** is the language-model side: understanding, summarising or turning text into something the next step can use.
- **Azure App Service and Azure Functions** run the application and the smaller pieces of code that connect everything.
- **Azure DevOps pipelines** build and deploy changes, so a release is a repeatable step, not a manual one.

Next to that, I did Python automations and integrations and built Power BI reports. Python is how I connect systems and automate the steps between them. Power BI is how numbers get in front of the people who need them.

## A simple picture

This is a generic picture of how these services fit together for document-heavy AI work. It is not a map of any client's system.

1. A document arrives and is stored in Blob Storage.
2. Document Intelligence reads it and returns structured fields.
3. Where the task needs language understanding, Azure OpenAI works on the text.
4. Code on App Service or Azure Functions ties the steps together, and Python automations handle integrations with other systems.
5. Results can feed a Power BI report.
6. Changes to any of this go out through an Azure DevOps pipeline.

Read it as a checklist of roles, not as a fixed order. The useful habit is to know which piece does which job, so that when something breaks you know where to look.

## Document extraction is only one step

The hotel-group work included AI document extraction and web automations. Those two often belong together. Extraction gets data out of a document. A web automation carries out a step that a person used to do by clicking through a website.

The mistake I watch for is treating extraction as the finish line. Reading a document well does not help much if the result then sits in a file that someone has to move by hand. The value comes when the extracted data flows into the next step: an integration, a report, or an automation. That is why I list Python automations and Power BI next to the AI services, not as separate side jobs.

## Building it and running it

The second half of "built and ran" matters as much as the first.

I also handled L2 support with L3 escalation under ITIL: 15+ tickets and around 100 calls a day. That is support volume, not a number about the AI product, but it shaped how I think about building. When you are close to the tickets and the calls, you learn quickly which problems come back, which steps confuse people, and which changes are hard to explain when something goes wrong.

My role also covered Microsoft 365, Entra ID and Intune administration. AI work does not sit alone. People still need to sign in, and their devices still need to be managed. Identity and access are part of keeping any cloud system usable and safe. My certifications are in the same areas of Azure and security: AZ-900, SC-900, AI-901, AZ-104 and SC-300, with SC-200 and AZ-700 in progress.

## What I took from it

- **Own the whole path.** Building is half of end to end. Running it, deploying it and supporting it is the other half.
- **Know each service's job.** Storage, extraction, language models, app hosting and pipelines each do one thing. Keep them clear.
- **Connect the output.** Extraction or AI output should lead to a next step, such as an integration, an automation or a report.
- **Let support teach you.** Tickets and calls show where a system is hard to use or hard to fix. Build with that in mind.
- **Keep client details private.** I can talk about the tools and how I work. I don't share a client's internal systems.

I now do this kind of end-to-end work through DPautomationSolution, my own practice, for AI agents, automations and web platforms, built on Azure with security built in.

More of my work is on [prabud0401.github.io](https://prabud0401.github.io/).
