# Agent Evaluation: Seven Cases, Seven Steps

Synthetic datasets and a runnable evaluation pipeline for seven agent systems:

1. Coding agent fixing production bugs
2. Tax software preparing a complete return
3. HR system screening and scheduling candidates
4. Finance agent preparing and executing payments
5. Customer support agent resolving account requests
6. Cybersecurity SOC agent triaging alerts
7. Healthcare agent preparing prior authorization

Each case has 24 synthetic held-out records, a rubric, slices, expected outcomes, state checks, forbidden actions, and sample predictions. No real people or private records appear in the data.

## Seven steps

1. Define a good outcome from the decision and error cost.
2. Check the dataset for held-out cases, label agreement, ambiguity, and no-action cases.
3. Set up a fair comparison: control tests compare models; product tests compare delivered systems.
4. Check scoring with deterministic state checks, calibrated human labels, and binary judge rubrics.
5. Read scores with denominators, slices, repeated-trial reliability, cost, and latency.
6. Inspect traces to find the first broken step and separate setup defects from system failures.
7. Decide the next action: repair setup, add regression cases, collect data, or run a bounded pilot.

## Run

```bash
python3 src/eval_pipeline.py --case coding-agent --predictions examples/coding-agent-predictions.jsonl
python3 -m unittest discover -s tests -v
```

Replace a sample predictions file with your system output. Each prediction needs `id`, `outcome`, `minutes`, `cost_usd`, and a `trace` list with `step` and `ok`.

## Layout

- `datasets/<case>/cases.jsonl` — synthetic cases
- `datasets/<case>/rubric.json` — decision, outcomes, slices, graders, release gates
- `examples/` — sample predictions for every case
- `src/eval_pipeline.py` — seven-step pipeline, standard library only
- `docs/pipeline.md` — method notes
- `docs/meta-vs-anthropic.md` — when to use Meta decision-first evaluation and Anthropic agent-lifecycle evaluation
- `tests/` — dataset and pipeline tests

## License

Code: MIT. Synthetic datasets and documentation: CC BY 4.0. See `LICENSE` and `DATA_LICENSE.md`.
