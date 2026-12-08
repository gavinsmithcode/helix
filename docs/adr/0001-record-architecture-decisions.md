# 1. Record architecture decisions

Date: 2026-12-08

## Status

Accepted

## Context

Helix will make many design choices (event bus, storage, how strategies run live and in backtests).
Reviewers and future contributors need to see why each choice was made, not just what was built.

## Decision

Record each significant decision as a short Markdown file in `docs/adr/`, numbered in order, using
the format: Context, Decision, Consequences. An accepted ADR is never edited; a later ADR
supersedes it.

## Consequences

- The reasoning behind the design is visible in the repository and in code review.
- Each ADR takes 15 to 30 minutes to write, which is cheap compared with re-arguing a decision.
