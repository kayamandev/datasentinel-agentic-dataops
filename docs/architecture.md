# Architecture and design decisions

## Data flow

```mermaid
flowchart LR
    A[Pipeline snapshots] --> B[Signal evaluator]
    C[Lineage graph] --> D[Investigation agent]
    B --> D
    E[Runbook index] --> D
    D --> F[Incident proposal]
    F --> G{Human approval}
    G -->|approved| H[Audited plan]
    G -->|pending| I[No action]
```

## Core capabilities

- Evaluate freshness, schema drift, volume changes and failure status.
- Trace upstream dependencies while avoiding graph cycles; rank relevant runbooks using TF-IDF similarity.
- Group repeated symptoms into one incident and produce an evidence-backed action proposal.
- Require explicit approval before recording a remediation plan; never execute arbitrary commands.
- Optionally draft a narrative with a local Ollama model; the default demo runs offline.

## Decisions

- Keep the executable demo deterministic and local to simplify review and testing.
- Separate input validation, transformation and serving logic. Use explicit state where replay or deduplication matters.
- Use synthetic examples, never sensitive or employer-owned data.
- Store outputs in a separate generated directory so the original inputs remain unchanged.

## Scaling path (not implemented or tested)

Integrate Airflow or Databricks job metadata, OpenLineage, a metrics store and approved on-call tooling. Use controlled read-only telemetry, redact sensitive logs, validate model output, enforce least privilege and require an authenticated approval gate before any production action.

## Constraints

The default investigation uses deterministic rules and statistical text retrieval, not an LLM. Optional Ollama drafting requires a separately installed running local model and has not been tested against a live model here. Approval records a plan only; there is no production orchestration connection, command execution, or automated remediation.
