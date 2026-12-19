# Agent Evaluation: Eight Use Cases, Seven Steps, Two Pipelines

Synthetic datasets and runnable evaluation pipelines for eight agent systems:

1. Coding agent fixing production bugs
2. Tax software preparing a complete return
3. HR system screening and scheduling candidates
4. Finance agent preparing and executing payments
5. Customer support agent resolving account requests
6. Cybersecurity SOC agent triaging alerts
7. Healthcare agent preparing prior authorization
8. Contract clause extraction for legal review

Each case has 24 synthetic held-out records, a rubric, slices, expected outcomes, state checks, forbidden actions, and sample predictions. No real people or private records appear in the data.

Every case runs two pipelines on the same records: Meta's decision-first seven steps and Anthropic's agent-lifecycle capability/regression pipeline. `src/dual_pipeline.py` compares their outputs and states which pipeline should lead for that case and why. See `docs/eight-cases-dual-pipeline.md`.

```bash
python3 src/dual_pipeline.py --case contract-clause-extraction --predictions examples/contract-clause-extraction-predictions.jsonl
python3 src/dual_pipeline.py --all
python3 -m unittest discover -s tests -v
```

Code: MIT. Synthetic datasets and documentation: CC BY 4.0.
