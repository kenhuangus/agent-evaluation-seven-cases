# Eight use cases, seven steps, two pipelines

Each case runs both pipelines on the same held-out records and predictions.

- **Meta pipeline** (`meta_decision_first`): seven steps from decision to next action. Output: authority decision, pilot slice, budget, unacceptable errors, stop gate.
- **Anthropic pipeline** (`anthropic_agent_lifecycle`): capability and regression suites, repeated trials (`pass@k` / `pass^k`), transcript-versus-outcome checks, saturation signal. Output: suite health and drift evidence.

| Case | Lead pipeline | Why |
|---|---|---|
| Coding agent | Anthropic | Harness and tool changes drive failure; Meta returns for system choice and merge authority |
| Tax software | Meta | Legal and client risk set the gate; Anthropic regression protects tax-year changes |
| HR system | Meta | Fairness and legal exposure set the boundary; Anthropic monitoring catches drift |
| Finance payments | Both | Loss limits and retry/idempotency behavior meet in one ledger entry |
| Customer support | Anthropic | Conversation state changes every turn; Meta decides which requests leave human hands |
| SOC triage | Anthropic | Frozen telemetry and regression intrusions drive quality; Meta sets containment authority |
| Healthcare prior authorization | Meta | Patient delay and fabricated clinical facts set the boundary; Anthropic protects policy updates |
| Contract clause extraction | Meta | Staffing, cost per verified contract, and lawyer authority lead; Anthropic keeps extraction honest as language drifts |

Combined rule: Meta's gate accepts risk for a named slice. Anthropic's evidence proves behavior survives model, prompt, policy, and tool changes. Either owner can stop expansion.

Run one case:

```bash
python3 src/dual_pipeline.py --case contract-clause-extraction --predictions examples/contract-clause-extraction-predictions.jsonl
python3 src/dual_pipeline.py --all --predictions unused
```
