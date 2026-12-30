# Input and output contract

- Snapshot JSON contains lineage (map from pipeline to upstream dependencies) and snapshots (pipeline, status, freshness_minutes, sla_minutes, required_columns, columns, baseline_rows, row_count).
- Runbooks are local JSON objects with id, title, keywords and action. TF-IDF retrieval provides a ranking, not evidence that an action is correct.
- Reports contain incident_id, root_hypothesis, evidence, retrieval score, proposal and state. The root is a hypothesis, not a proven cause.
- To approve a saved plan, use the incident ID printed by the demo:

```bash
python -m datasentinel --output output --approve INCIDENT_ID --approver demo-reviewer
```

- The optional `--ollama-model MODEL_NAME` flag requests an unverified narrative from an already running local Ollama instance at 127.0.0.1. Use synthetic data only. It never executes output or changes approval state.
