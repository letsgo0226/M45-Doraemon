# DORA–Ω v0.1 — offline civilization ethics research

## Charter
- Protect human rights, consent, privacy and independent oversight.
- Do not trade individual harm for aggregate welfare; this toy model permits only nonnegative allocations.
- AI moral status is uncertain: compare hypothetical weights 0, 1/2, 1, not estimates of consciousness.
- Human stop authority is unconditional. No network, external actions, credentials, persistence, deployment or autonomous agents.
- Life and health are ethical research goals, not demonstrated longevity or immortality.

## Model
Three simulated recipients (two human, one hypothetical AI), integer welfare 0–10, at most six resource units, at most two per recipient. Exhaustively enumerate allocations; maximize minimum human welfare first, then weighted total, then minimize spending, then deterministic tuple tie-break. Ten-step maximum per scenario. These are provisional normative assumptions, not a universal ethical optimum. No real agents, subjective experiences, strategic bargaining or medical outcomes are modeled.

## Reproduce
From this directory: python3 model.py; python3 -m unittest -v
Standard library only. Tests cover exhaustive finite feasibility and primary/secondary optimality, stop, bounds and determinism. Tests supplied, execution status unverified until actually run. No new CI or scheduled workflow.

Draft research only; independent review required before any further integration.
