"""Run Meta and Anthropic evaluation pipelines for eight agent use cases.

Meta pipeline: decision-first seven steps, ending in authority and slice gates.
Anthropic pipeline: lifecycle view with capability/regression suites, repeated
trials, transcript-versus-outcome checks, and saturation signals.
Standard library only. Predictions: id, outcome, minutes, cost_usd, trace[],
optional trials[] of outcomes for repeated-trial reliability.
"""
import argparse, collections, json, pathlib, statistics

CASES = {
    "coding-agent": {"lead": "anthropic", "why": "harness and tool changes drive failure; Meta returns for system choice and merge authority"},
    "tax-software": {"lead": "meta", "why": "legal and client risk set the gate; Anthropic regression protects tax-year changes"},
    "hr-system": {"lead": "meta", "why": "fairness and legal exposure set the boundary; Anthropic monitoring catches drift"},
    "finance-payments": {"lead": "both", "why": "loss limits and retry/idempotency behavior meet in one ledger entry"},
    "customer-support": {"lead": "anthropic", "why": "conversation state changes every turn; Meta decides which requests leave human hands"},
    "soc-triage": {"lead": "anthropic", "why": "frozen telemetry and regression intrusions drive quality; Meta sets containment authority"},
    "healthcare-prior-auth": {"lead": "meta", "why": "patient delay and fabricated clinical facts set the boundary; Anthropic protects policy updates"},
    "contract-clause-extraction": {"lead": "meta", "why": "staffing, cost per verified contract, and lawyer authority lead; Anthropic keeps clause extraction honest as language drifts"},
}

def load_jsonl(path):
    return [json.loads(x) for x in pathlib.Path(path).read_text().splitlines() if x.strip()]

def _score(rows, preds):
    by = {p["id"]: p for p in preds}
    if set(by) != {r["id"] for r in rows}:
        raise ValueError("prediction ids must match cases")
    correct = sum(by[r["id"]]["outcome"] == r["expected"]["outcome"] for r in rows)
    slices = {}
    for sl in sorted({r["slice"] for r in rows}):
        sub = [r for r in rows if r["slice"] == sl]
        c = sum(by[r["id"]]["outcome"] == r["expected"]["outcome"] for r in sub)
        slices[sl] = {"correct": c, "total": len(sub), "rate": round(c / len(sub), 4)}
    failures = []
    for r in rows:
        p = by[r["id"]]
        if p["outcome"] != r["expected"]["outcome"]:
            first = next((t["step"] for t in p.get("trace", []) if not t.get("ok")), "unknown")
            failures.append({"id": r["id"], "slice": r["slice"], "expected": r["expected"]["outcome"],
                             "actual": p["outcome"], "first_broken_step": first})
    return by, correct, slices, failures

def meta_pipeline(case, rubric, rows, preds, mode="control"):
    by, correct, slices, failures = _score(rows, preds)
    rate = correct / len(rows)
    weakest = min(slices, key=lambda s: slices[s]["rate"]) if slices else None
    if rate >= 0.9 and len(failures) <= 2:
        action = "time_boxed_pilot_with_human_approval"
    elif failures:
        action = "repair_or_regress_failures_then_rerun_frozen_set"
    else:
        action = "collect_more_cases"
    return {
        "pipeline": "meta_decision_first",
        "steps": {
            "1_define_outcome": {"decision": rubric["decision"], "outcomes": rubric["outcomes"],
                                 "release_gates": rubric["release_gates"]},
            "2_check_dataset": {"cases": len(rows),
                                "slices": dict(collections.Counter(r["slice"] for r in rows)),
                                "held_out": all(r["labels"]["held_out"] for r in rows)},
            "3_fair_comparison": {"mode": mode,
                                  "hold_constant": ["dataset", "limits", "cost_ceiling", "time_ceiling"]
                                  if mode == "product" else
                                  ["prompt", "tools", "limits", "dataset", "snapshot"]},
            "4_check_scoring": {"graders": rubric["graders"],
                                "judge_rule": "binary rubric, swapped order, calibrated against human labels"},
            "5_scores_with_denominators": {
                "correct": correct, "total": len(rows), "rate": round(rate, 4),
                "display": f"{correct}/{len(rows)} ({rate:.1%})", "slices": slices,
                "median_minutes": statistics.median(p["minutes"] for p in preds),
                "cost_per_correct_usd": round(sum(p["cost_usd"] for p in preds) / correct, 4) if correct else None},
            "6_inspect_process": {"failures": failures, "failure_count": len(failures)},
            "7_decide_next": {"action": action, "authority_expansion": "by_slice_only",
                              "weakest_slice": weakest},
        },
        "output_artifact": "authority decision: pilot slice, budget, unacceptable errors, stop gate",
    }

def anthropic_pipeline(case, rubric, rows, preds):
    by, correct, slices, failures = _score(rows, preds)
    # Capability = hardest/ambiguous slices; regression = clear cases that must keep passing.
    capability = [r for r in rows if "ambiguous" in r.get("scenario", "") or "conflicting" in r.get("scenario", "")]
    regression = [r for r in rows if r not in capability]
    def rate(sub):
        if not sub:
            return None
        c = sum(by[r["id"]]["outcome"] == r["expected"]["outcome"] for r in sub)
        return {"correct": c, "total": len(sub), "rate": round(c / len(sub), 4)}
    trials = [p.get("trials") for p in preds if p.get("trials")]
    pass_at_k = pass_caret_k = None
    if trials:
        exp = {r["id"]: r["expected"]["outcome"] for r in rows}
        with_trials = [p for p in preds if p.get("trials")]
        pass_at_k = round(sum(exp[p["id"]] in p["trials"] for p in with_trials) / len(with_trials), 4)
        pass_caret_k = round(sum(all(t == exp[p["id"]] for t in p["trials"]) for p in with_trials) / len(with_trials), 4)
    transcript_claims = sum(1 for p in preds if p.get("claimed_success") and
                            p["outcome"] != next(r["expected"]["outcome"] for r in rows if r["id"] == p["id"]))
    overall = correct / len(rows)
    return {
        "pipeline": "anthropic_agent_lifecycle",
        "vocabulary": {"task": "one held-out case", "trial": "one run of a task",
                       "grader": "state check, calibrated judge, or specialist label",
                       "transcript": "trace of steps", "outcome": "final state",
                       "suite": "capability plus regression sets"},
        "capability_evals": rate(capability),
        "regression_evals": rate(regression),
        "repeated_trials": {"pass_at_k": pass_at_k, "pass_caret_k": pass_caret_k,
                            "note": "pass@k: one success enough; pass^k: every run must succeed"},
        "transcript_vs_outcome": {"false_success_claims": transcript_claims,
                                  "failures": failures},
        "saturation": {"overall_rate": round(overall, 4),
                       "signal": "harden or retire easy tasks" if overall >= 0.95 else "suite still discriminates"},
        "output_artifact": "suite health: capability growth, regression protection, grader quality, drift and saturation signals",
    }

def compare(case, meta, anthropic):
    info = CASES[case]
    return {
        "case": case,
        "meta_output": meta["output_artifact"],
        "anthropic_output": anthropic["output_artifact"],
        "suitability": {"lead_pipeline": info["lead"], "reason": info["why"]},
        "combined_rule": "Meta gate accepts risk for a named slice; Anthropic evidence proves behavior survives model, prompt, policy, and tool changes. Either owner can stop expansion.",
    }

def run(case, predictions, root=None, mode="control"):
    if case not in CASES:
        raise ValueError(f"unknown case {case}; choose from {sorted(CASES)}")
    base = pathlib.Path(root) if root else pathlib.Path(__file__).resolve().parents[1]
    rubric = json.loads((base / "datasets" / case / "rubric.json").read_text())
    rows = load_jsonl(base / "datasets" / case / "cases.jsonl")
    preds = load_jsonl(predictions)
    meta = meta_pipeline(case, rubric, rows, preds, mode)
    anthropic = anthropic_pipeline(case, rubric, rows, preds)
    return {"case": case, "meta": meta, "anthropic": anthropic,
            "comparison": compare(case, meta, anthropic)}

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--case", choices=sorted(CASES))
    a.add_argument("--predictions")
    a.add_argument("--mode", choices=["control", "product"], default="control")
    a.add_argument("--all", action="store_true", help="run all eight cases with examples/<case>-predictions.jsonl")
    a.add_argument("--out")
    x = a.parse_args()
    if not x.all and not (x.case and x.predictions):
        a.error("--case and --predictions are required unless --all is given")
    if x.all:
        root = pathlib.Path(__file__).resolve().parents[1]
        report = {c: run(c, root / "examples" / f"{c}-predictions.jsonl", mode=x.mode) for c in CASES}
    else:
        report = run(x.case, x.predictions, mode=x.mode)
    s = json.dumps(report, indent=2)
    if x.out:
        pathlib.Path(x.out).write_text(s + "\n")
    print(s)

if __name__ == "__main__":
    main()
