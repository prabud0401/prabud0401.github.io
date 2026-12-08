---
title: "Automating sales operations with Power Automate and LLM document extraction"
slug: automating-sales-operations-with-power-automate-and-llm-document-extraction
date: 2026-12-08
description: "How I approach a sales-operations automation built on Power Automate and Python: LLM document extraction, vendor portal automation, one tracked record for tickets, invoices, proposals and contracts, Power BI KPI dashboards and automated notifications."
tags: [powerautomate, automation, ai, python]
---

At BlueOceanSP, where I worked as an AI Automation, Support and Experience Engineer from April 2025 to October 2026, I fully owned a sales-operations automation project for an elevator, escalator and lift services business. The work covered LLM document extraction, automating logins to vendor portals, tracking tickets, invoices, proposals and contracts, KPI dashboards, pattern and compliance analysis, and automated notifications. It was built mainly with Microsoft Power Automate plus Python.

This post is not a tour of that client's system. It is how I think about a build like this: the architecture, the decisions behind it, the places this kind of automation tends to break, and what I take from it.

## The job behind the automation

Sales operations in a services business is mostly documents and follow-ups. A ticket comes in, a proposal goes out, a contract is signed, an invoice follows. Each step leaves a file or a record somewhere, often in a different place, and someone has to read it, retype it and remember to chase it.

My earlier post on the Azure pieces of my BlueOceanSP work made one point I keep coming back to: extraction is only one step. Reading a document well does not help much if the result then sits in a file that someone has to move by hand. A sales-operations project is that idea applied to a whole process, from the incoming document to the dashboard and the reminder.

## Architecture

Here is the shape I use for this kind of build. It is a pattern, not a diagram of the client's system.

1. **Intake.** Documents and records arrive: tickets, invoices, proposals and contracts.
2. **Extraction.** An LLM reads each document and returns structured fields. Python handles parsing, cleaning and validating what comes back.
3. **Orchestration.** Power Automate runs the workflow: it decides what happens next, calls the Python steps, updates trackers and sends notifications.
4. **Portal steps.** Vendor portal automation carries out the steps a person used to do by logging in and clicking through a website.
5. **Tracking.** Tickets, invoices, proposals and contracts are tracked as records with a status, so nobody has to search inboxes to find out where something stands.
6. **Reporting and alerts.** Power BI KPI dashboards show the numbers. Pattern and compliance analysis looks across the records. Automated notifications tell the right person when something needs attention.

Power Automate suits the glue role: it connects the services a business already uses. Python suits the parts where you want real code: text processing, validation and logic that would turn into an unreadable chain of flow steps. Business workflow automation with Python and Power Automate is one of the services I offer through DPautomationSolution, and that pairing is why.

## Decisions

**Low-code for the flow, code for the logic.** I use Power Automate for triggers, routing and notifications, and Python for anything that needs parsing, matching or rules. The flow stays readable for the people who will maintain it.

**One record per item, not one file per step.** If a proposal, its contract and its invoice are tracked separately, nobody can answer "where is this job?" Tracking them as linked records with a status makes the KPI dashboard possible.

**Extraction output is a draft until it is checked.** An LLM can misread a field, especially on scans and unusual layouts. So in a design like this, it makes sense to let a person review low-confidence or unusual results before they update a tracked record.

**Use connectors where they exist, portal automation only where they don't.** Portal automation is the most fragile part of any build like this, so I treat it as a last resort, not a default.

## What tends to break

I won't list a specific incident from a client system. These are the failure points I design for in this kind of automation.

- **Document variety.** The same invoice type arrives in different layouts. An extraction step that works on one format can return blanks or wrong fields on another. The fix is validation: check that required fields are present and look like what they should be, and flag the rest for review.
- **Portal changes.** A vendor changes a login page or a form, and a portal automation stops. Flows need clear failure handling, so a broken step raises a notification instead of failing quietly.
- **Duplicates.** A retry or a repeated email can create the same record twice. Each item needs a stable key, so a second run updates the record instead of adding a new one.
- **Silent gaps.** The worst failure is the one nobody sees: a document that was never processed. A simple check that compares what arrived with what was tracked catches this.

## Power BI, patterns and notifications

The KPI dashboard is where the business sees the value. Once tickets, invoices, proposals and contracts are tracked as records, Power BI can show counts, statuses and how long items sit in each stage. I built Power BI reports as part of my BlueOceanSP work.

The project also included pattern and compliance analysis. I think of it as one level further than a dashboard: instead of only "how many", it looks at "what keeps happening" and "does this follow the agreed rules". Automated notifications then close the loop: the right person hears about the item that needs them, without checking a report first.

## What I take from it

- **Start from the process, not the tool.** Map how a ticket, proposal, contract and invoice move before choosing where to automate.
- **Extraction must lead somewhere.** Connect it to tracking, a dashboard or a notification.
- **Keep flows readable and put heavy logic in code.**
- **Design for the quiet failures.** Duplicates, missed documents and broken portal steps should raise a flag.
- **Keep client details private.** I can talk about the approach and the tools. I don't share a client's internal systems.

I now do this kind of end-to-end automation through DPautomationSolution, my own practice.

Written by Prabudeva Udayasooriyan, AI Solutions Engineer in Dubai. More of my work is on [prabud0401.github.io](https://prabud0401.github.io/).
