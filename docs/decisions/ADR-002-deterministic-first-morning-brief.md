# ADR-002: Deterministic-First Morning Brief

**Status:** Accepted
**Date:** 2026-07-14

---

# Context

The first Morning Brief slice needs to summarize schedules, conflicts, overdue work, and urgency without inventing facts.

These responsibilities depend on exact date arithmetic, stable filtering, and auditable rule evaluation.

Within the broader HomeOS architecture, the Morning Brief is an early example of where the product needs grounded facts before it needs fluent language.

---

# Decision

Implement the first Morning Brief generator as deterministic application code.

Facts, date arithmetic, conflict detection, and urgency calculations stay in Python instead of being delegated to an LLM.

The LLM can later consume the structured output of this layer for prioritization, synthesis, and communication, but it does not own the underlying household facts.

---

# Rationale

Why facts and scheduling logic belong in code:

* calendar inclusion depends on exact local-day window calculations
* conflict detection is a concrete overlap algorithm
* overdue and due-today classification are deterministic comparisons
* source traceability requires explicit links from outputs back to event and task records

Why an LLM can come later:

* prioritization across competing family constraints is subjective
* concise synthesis and tone personalization benefit from language generation
* explanation quality and adaptive phrasing are good LLM use cases once the factual substrate is fixed

How this reduces hallucinations and improves evaluation:

* the system can test every rule directly with unit tests
* every factual brief item can be tied to event or task IDs
* recommendations are constrained to validated findings instead of model intuition
* later LLM evaluation can focus on synthesis quality because facts are already grounded

---

# Consequences

* first-release briefs may feel rigid compared with natural-language summaries
* the codebase gains a reliable core reasoning layer that future LLM features can safely consume
* regression testing becomes simpler because the main logic is stable and reproducible
