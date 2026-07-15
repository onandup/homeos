# ADR-001: HomeOS Knowledge Architecture

**Status:** Accepted
**Date:** 2026-07-14

---

# Context

HomeOS is an AI Chief of Staff for families.

Most AI assistants today are conversation-centric. They remember chat history, answer questions, and react to user prompts. While this model works well for conversational assistance, it has significant limitations for managing the long-term coordination of a household.

Specifically:

* Knowledge is buried inside conversations.
* Long-term planning is difficult.
* Relationships between information are implicit.
* Recommendations are difficult to explain.
* Hallucinations are difficult to detect.
* Conversations become the system of record.

HomeOS requires a persistent understanding of a household that exists independently of conversations.

The system should understand the family's people, goals, commitments, projects, assets, routines, and history regardless of how or when a user interacts with it.

---

# Decision

HomeOS will use a **Household Knowledge Model** as its primary source of truth.

The knowledge model-not the language model-represents reality.

The LLM is responsible for reasoning, planning, prioritization, and communication, but it does not own facts or persistent memory.

The overall architecture is:

```text
Reality
    ↓
Knowledge Model
    ↓
Deterministic Reasoning
    ↓
LLM Reasoning
    ↓
Recommendations
    ↓
Human Approval
    ↓
Actions
```

This architecture separates objective facts from subjective reasoning.

---

# Philosophy

HomeOS is **not** an AI chatbot.

It is software that helps families make better decisions.

The system should optimize for:

* Trust
* Explainability
* Long-term memory
* Coordination
* Planning
* Reliability

Conversation is simply one interface to the system.

---

# First-Class Entities

## Household

The top-level boundary of the system.

A household owns:

* Members
* Goals
* Projects
* Assets
* Shared routines
* Permissions
* Household preferences

---

## Person

Represents a member of the household.

Example attributes:

* Name
* Birthday
* Relationships
* Contact methods
* Preferences
* Home location
* Employer or school
* Interests
* Travel preferences

A person is not simply a contact-they are an active participant in household planning.

---

## Goal

Represents a desired future outcome.

Examples:

* Find a new job
* Family trip to Japan
* Help Ethan learn piano
* Buy a house
* Eat healthier

Goals often span months or years.

They represent **why** work exists.

---

## Project

A coordinated body of work.

Examples:

* Kitchen remodel
* Disney vacation
* Move houses
* Birthday party
* Job search

Projects organize tasks, events, documents, assets, and milestones toward a common objective.

---

## Task

A single actionable item.

Examples:

* Renew passport
* Buy birthday gift
* Schedule dentist appointment

Tasks are execution units.

Whenever possible, they belong to a project or support a goal.

---

## Event

Represents something occurring at a specific point or interval in time.

Examples:

* School pickup
* Soccer practice
* Doctor appointment
* Vacation
* Conference

Events are primarily used for scheduling and coordination.

---

## Commitment

Represents a promise or obligation.

Examples:

* Call Mom every Sunday
* Attend recital
* Help a friend move
* Volunteer at school

Commitments differ from tasks because they represent social obligations and should carry higher planning priority.

---

## Asset

Represents important household resources.

Examples:

* House
* Car
* Passport
* Laptop
* Insurance policy
* Robot
* Appliances

Assets may require maintenance, renewal, warranties, or monitoring.

---

## Document

Represents important household documents.

Examples:

* Birth certificate
* Passport
* Insurance card
* Medical records
* School forms
* Receipts

Documents are linked to people, projects, or assets.

---

## Place

Represents meaningful locations.

Examples:

* Home
* School
* Costco
* Airport
* Soccer field
* Grandma's house

Places are shared across events, routines, and recommendations.

---

## Routine

Represents recurring activities.

Examples:

* Trash every Monday
* Water plants
* Soccer every Tuesday
* Grocery shopping every Sunday
* Weekly allowance

Routines help HomeOS understand normal household behavior.

---

## Memory

Represents small, durable facts that improve personalization.

Examples:

* Emma dislikes mushrooms.
* Dad prefers aisle seats.
* Grandma loves lilies.
* Costco trips usually happen on Sundays.

Memory is persistent knowledge-not conversation history.

---

# Relationships

The value of the knowledge model comes from relationships rather than individual entities.

Instead of storing isolated objects, HomeOS models how they connect.

For example:

```text
Goal
    ↓
Project
    ↓
Tasks
    ↓
Events
    ↓
Places
    ↓
People
```

A task may:

* Be assigned to a person
* Support a goal
* Belong to a project
* Depend on another task
* Require an asset
* Be scheduled at a place

These relationships allow richer planning and reasoning than flat tables.

---

# Deterministic Layer

Objective facts belong in deterministic code.

Examples include:

* Event overlap detection
* Date and time calculations
* Time zone conversion
* Travel duration
* Overdue task detection
* Budget totals
* Subscription renewals
* Priority scoring
* Dependency resolution

These calculations should be reproducible and independently testable.

---

# LLM Layer

The LLM receives structured facts produced by the deterministic layer.

Example input:

```text
Friday contains:

- Four appointments
- Two overdue tasks
- Soccer practice
- High temperatures
- Passport expires in sixteen days

Recommend a better plan.
```

The LLM is responsible for:

* Prioritization
* Summarization
* Tradeoff analysis
* Alternative plans
* Natural language generation

The LLM should never invent or modify household facts.

---

# Trust Boundary

The runtime-not the LLM-controls execution.

The runtime is responsible for:

* Tool permissions
* Timeouts
* Retries
* Human approval
* Audit trails
* State persistence
* Safety checks

The LLM proposes actions.

The runtime validates and executes them.

---

# Long-Term Memory

Memory is durable household knowledge.

It is independent of conversations.

Examples:

* Emma enjoys sushi.
* Dad avoids redeye flights.
* The family prefers hiking over beaches.
* Hima sketches on Saturday mornings.

These memories influence future planning without requiring users to repeat themselves.

---

# Why the Knowledge Model Is the Source of Truth

Making the knowledge model authoritative provides several advantages:

* Facts are verifiable.
* Recommendations are explainable.
* Hallucinations are isolated.
* Planning is reproducible.
* Behavior can be evaluated objectively.
* Deterministic logic remains testable.

Every recommendation should be traceable back to structured household knowledge.

---

# Consequences

This architecture enables HomeOS to evolve beyond a chatbot into a true household operating system.

Future capabilities-including Travel, Finance, Shopping, Health, School, Robotics, and Home Maintenance-can all reason over the same shared household model.

AgentLab remains domain-agnostic.

HomeOS becomes one product built on top of that runtime.

This separation allows both projects to evolve independently while sharing the same execution, planning, memory, tracing, and orchestration infrastructure.

---

# Guiding Principle

> **The knowledge model represents reality. The deterministic layer understands reality. The LLM reasons about reality. The runtime safely acts on reality.**
