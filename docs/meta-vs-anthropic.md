# Meta and Anthropic evaluation approaches

Meta's seven-step method starts with a business decision. A team defines a good outcome for its own workload, checks a held-out dataset, separates control tests from product tests, validates scoring, reads counts with denominators, inspects failures, and chooses the next action. Its strongest use is model or system selection: procurement, build-versus-buy, deployment authority, and budget decisions where cost, latency, and error direction matter.

Anthropic's agent-evaluation method starts with the agent lifecycle. It separates task, trial, grader, transcript, outcome, evaluation harness, agent harness, and suite. Capability evals measure what an agent can newly do; regression evals protect behavior that already works. Its strongest use is product development: CI gates, model upgrades, harness changes, transcript review, saturation checks, and long-term suite maintenance.

## When to use each

| Question | Better starting point | Reason |
|---|---|---|
| Which model or product should we choose for this workload? | Meta | Decision, budget, denominators, and error cost lead |
| Can this agent act reliably across tools and state changes? | Anthropic | Outcome, transcript, harness, and repeated trials lead |
| Should autonomy expand to a new slice? | Both | Meta supplies the business gate; Anthropic supplies regression and reliability evidence |
| Why did scores move after a model or prompt change? | Anthropic | Capability/regression split and transcript inspection isolate the change |
| Is a public benchmark enough for purchase? | Meta | Workload data and operating limits decide value |

## Combined sequence

1. Use Meta's decision frame to name the authority, outcome, budget, and unacceptable errors.
2. Use Anthropic's task and harness discipline to build isolated trials with reference solutions and balanced should/should-not cases.
3. Grade final state first, then use transcripts to locate the first broken step.
4. Report denominators and slices, plus pass@k where one success is enough and pass^k where every run must succeed.
5. Graduate stable capability tasks into regression suites; retire or harden saturated tasks.
6. Feed production failures back into held-out and regression sets without leaking them into prompts or training data.

The practical insight is ownership. Meta's approach assigns the decision to the business owner. Anthropic's approach assigns the measurement system to the product and engineering owners. A mature team needs both owners in the same review: one can stop deployment for business risk, the other can stop a release for measurement or regression risk.
