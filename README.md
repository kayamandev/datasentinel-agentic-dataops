# DataSentinel AI | Agentic DataOps

A human-controlled incident investigation assistant for data pipelines, powered by evidence collection, runbook retrieval and optional local LLM drafting.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
![Local demo](https://img.shields.io/badge/demo-local-238636)
![Data](https://img.shields.io/badge/data-synthetic-blue)

An independent, AI-assisted engineering portfolio project. It uses synthetic data only and is not a production deployment or a former employer's code.

## What it demonstrates

- Evaluate freshness, schema drift, volume changes and failure status.
- Trace upstream dependencies while avoiding graph cycles; rank relevant runbooks using TF-IDF similarity.
- Group repeated symptoms into one incident and produce an evidence-backed action proposal.
- Require explicit approval before recording a remediation plan; never execute arbitrary commands.
- Optionally draft a narrative with a local Ollama model; the default demo runs offline.

## Architecture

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

## Run it locally

Requires Python 3.11 or newer. No credentials, paid cloud services or third-party packages are required.

```bash
python -m datasentinel --input data/snapshots.json --runbooks data/runbooks.json --output output
```

Windows users can substitute `py -3` for `python`. Commands run from the repository root. Generated files are written to `output/` by default and ignored by Git.

## Verify

```bash
python -m unittest discover -s tests -v
python -m compileall -q datasentinel
```

The included CI workflow is configured to test Python 3.11 and 3.12 on Ubuntu. It has not run on GitHub yet. The included container is an optional packaging path; it has not been built or deployed in this workspace.

## Optional container usage

```bash
docker build -t local-portfolio-demo .
docker run --rm local-portfolio-demo
```

The container writes outputs inside its own filesystem and prints the report. Use the Python commands above if you want to inspect the generated local files.

## Directory guide

| Path | Purpose |
| --- | --- |
| `datasentinel/` | Application source and entry point |
| `tests/` | Automated regression tests |
| `data/` | Synthetic example inputs |
| `docs/` | Architecture, trade-offs and runbook |
| `.github/workflows/ci.yml` | GitHub Actions checks |
| `Dockerfile` | Local container packaging |

## Scope and limitations

The default investigation uses deterministic rules and statistical text retrieval, not an LLM. Optional Ollama drafting requires a separately installed running local model and has not been tested against a live model here. Approval records a plan only; there is no production orchestration connection, command execution, or automated remediation.

## Enterprise extension (design only)

Integrate Airflow or Databricks job metadata, OpenLineage, a metrics store and approved on-call tooling. Use controlled read-only telemetry, redact sensitive logs, validate model output, enforce least privilege and require an authenticated approval gate before any production action.

See [architecture notes](docs/architecture.md) and [operations runbook](docs/runbook.md) before adapting the demo to other environments.

## Data contract and example output

See [data contract](docs/data-contract.md) and [example report](docs/example-report.json) for the synthetic input schema and a verified local run.
