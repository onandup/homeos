# Architecture Overview

## System Summary

This milestone implements a monorepo with a Python backend as the primary product surface. The backend owns domain storage, deterministic brief generation, and the public API. The web app is intentionally minimal and exists only to reserve the future frontend surface.

## Monorepo Layout

```text
homeos/
├── apps/api
├── apps/web
├── docs
└── packages/agentlab
```

## Backend Components

- FastAPI application for CRUD and brief-generation endpoints
- SQLAlchemy ORM models for household planning entities
- SQLite persistence for local development and deterministic milestone testing
- briefing service that computes local-day windows, ordering, conflicts, urgency, and source references
- startup seed routine for demo data

## Request Flow

```mermaid
sequenceDiagram
    participant Client
    participant API as FastAPI
    participant DB as SQLite
    participant Brief as Briefing Service

    Client->>API: POST /households/{id}/morning-briefs/generate
    API->>DB: Load household, members, events, tasks
    API->>Brief: Generate deterministic brief for local date
    Brief-->>API: Structured content with source refs
    API->>DB: Persist MorningBrief and AgentRun
    API-->>Client: MorningBrief response
```

## Data Model

```mermaid
erDiagram
    Household ||--o{ Member : has
    Household ||--o{ CalendarEvent : has
    Household ||--o{ Task : has
    Household ||--o{ MorningBrief : has
    Household ||--o{ AgentRun : has
    Member ||--o{ CalendarEvent : attends
    Member ||--o{ Task : assigned
```

## Design Notes

- Datetimes are stored as timezone-aware UTC values and converted to the household timezone during generation.
- Source references are first-class in the brief schema so downstream UI and future LLM layers can trace every factual statement.
- Business logic is centralized in Python code instead of spread across prompts, which makes evaluation straightforward.

## Future Evolution

- replace SQLite with Postgres and introduce migrations
- schedule daily brief generation jobs by household timezone
- add ingestion adapters for calendars, school systems, and task sources
- add an LLM synthesis layer that consumes deterministic findings rather than raw data
