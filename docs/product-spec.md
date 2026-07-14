# Product Spec: Morning Brief Vertical Slice

## Overview

HomeOS is an AI chief of staff for families. The first product capability is a Morning Brief that gives a household a reliable summary of today’s schedule, conflicts, urgent work, and concrete actions that are justified by underlying facts.

This milestone focuses on the backend slice required to model family operations and produce a deterministic brief without an LLM.

## Goals

- model core household, member, schedule, task, brief, and agent-run entities
- expose a simple API for creating and reading household data
- generate a structured morning brief for a requested local household date
- guarantee every factual brief item is backed by explicit event or task IDs
- seed a realistic sample household for product demos and testing

## Non-Goals

- authentication and authorization
- external calendar or task sync
- LLM-generated prose or prioritization
- polished web experience
- background scheduling infrastructure

## User Story

As a parent in a busy household, I want a morning brief that tells me what is happening today, where conflicts exist, what is overdue or urgent, and what actions should happen first, so I can coordinate the family without manually checking several systems.

## Inputs

- household profile with timezone
- household members
- calendar events associated with members
- tasks associated with household members or the household

## Output Contract

The generated brief must contain:

- `date`
- `schedule`
- `conflicts`
- `needs_attention`
- `suggested_actions`
- `source_references`

Each item in `schedule`, `conflicts`, `needs_attention`, and `suggested_actions` includes `source_refs` pointing to event or task IDs.

## Deterministic Rules

- day boundaries are computed from the household timezone
- events are included when they overlap the requested local day
- events are sorted chronologically by local start time
- member conflicts are detected when one event overlaps the next event for that same member
- tasks are surfaced when overdue, due on the requested date, or marked high priority
- recommendations are limited to actions directly supported by those findings

## Seed Scenario

The seeded sample household includes:

- two adults and two children
- work meetings
- school activities
- one medical appointment
- one evening activity
- several tasks
- one scheduling conflict
- one overdue task

## Success Criteria

- API can create and retrieve households and related records
- API can generate and store a morning brief
- latest morning brief can be fetched
- automated tests cover timezone handling, ordering, conflicts, task urgency, references, empty days, and multiple time zones
