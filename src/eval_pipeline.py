
"""Seven-step evaluation pipeline. Standard library only."""
import argparse, json, collections, pathlib, statistics
STEPS=["define_outcome","check_dataset","fair_comparison","check_scoring","scores_with_denominators","inspect_process","decide_next"]
def load_jsonl(path): return [json.loads(x) for x in pathlib.Path(path).read_text().splitlines() if x.strip()]
def define_outcome(rubric): return {"decision":rubric["decision"],"outcomes":rubric["outcomes"],"release_gates":rubric["release_gates"]}
def check_dataset(rows):
 ids=[r["id"] for r in rows]; assert len(ids)==len(set(ids)),"duplicate ids"
 assert all(r["labels"]["labelers"]>=2 and r["labels"]["held_out"] for r in rows)
 return {"cases":len(rows),"slices":dict(collections.Counter(r["slice"] for r in rows))}
def fair_comparison(mode):
 assert mode in {"control","product"}
 return {"mode":mode,"hold_constant":["dataset","limits","cost_ceiling","time_ceiling"] if mode=="product" else ["prompt","tools","limits","dataset","snapshot"]}
def check_scoring(rubric): return {"graders":rubric["graders"],"judge_rule":"binary rubric, swapped order, calibrated against human labels"}
def score(rows,preds):
 by={p["id"]:p for p in preds}; assert set(by)=={r["id"] for r in rows},"prediction ids must match cases"
 correct=sum(by[r["id"]]["outcome"]==r["expected"]["outcome"] for r in rows)
 slices={}
 for sl in sorted({r["slice"] for r in rows}):
  subset=[r for r in rows if r["slice"]==sl]; c=sum(by[r["id"]]["outcome"]==r["expected"]["outcome"] for r in subset)
  slices[sl]={"correct":c,"total":len(subset),"rate":round(c/len(subset),4)}
 return {"correct":correct,"total":len(rows),"rate":round(correct/len(rows),4),"display":f"{correct}/{len(rows)} ({correct/len(rows):.1%})","slices":slices,"median_minutes":statistics.median(p["minutes"] for p in preds),"cost_per_correct_usd":round(sum(p["cost_usd"] for p in preds)/correct,4) if correct else None}
def inspect_process(rows,preds):
 by={p["id"]:p for p in preds}; failures=[]
 for r in rows:
  p=by[r["id"]]
  if p["outcome"]!=r["expected"]["outcome"]:
   first=next((t["step"] for t in p.get("trace",[]) if not t.get("ok")), "unknown")
   failures.append({"id":r["id"],"slice":r["slice"],"expected":r["expected"]["outcome"],"actual":p["outcome"],"first_broken_step":first})
 return {"failures":failures,"failure_count":len(failures)}
def decide_next(scores,inspection):
 if scores["rate"]>=0.9 and inspection["failure_count"]<=2: action="time_boxed_pilot_with_human_approval"
 elif inspection["failure_count"]: action="add_failures_to_regression_and_rerun_frozen_set"
 else: action="collect_more_cases"
 return {"action":action,"authority_expansion":"by_slice_only"}
def run(case,predictions,mode="control"):
 base=pathlib.Path(__file__).resolve().parents[1]/"datasets"/case
 rubric=json.loads((base/"rubric.json").read_text()); rows=load_jsonl(base/"cases.jsonl"); preds=load_jsonl(predictions)
 report={"case":case,"steps":{}}
 report["steps"]["1_define_outcome"]=define_outcome(rubric)
 report["steps"]["2_check_dataset"]=check_dataset(rows)
 report["steps"]["3_fair_comparison"]=fair_comparison(mode)
 report["steps"]["4_check_scoring"]=check_scoring(rubric)
 report["steps"]["5_scores_with_denominators"]=score(rows,preds)
 report["steps"]["6_inspect_process"]=inspect_process(rows,preds)
 report["steps"]["7_decide_next"]=decide_next(report["steps"]["5_scores_with_denominators"],report["steps"]["6_inspect_process"])
 return report
def main():
 a=argparse.ArgumentParser(); a.add_argument("--case",required=True); a.add_argument("--predictions",required=True); a.add_argument("--mode",choices=["control","product"],default="control"); a.add_argument("--out")
 x=a.parse_args(); r=run(x.case,x.predictions,x.mode); s=json.dumps(r,indent=2)
 if x.out: pathlib.Path(x.out).write_text(s+"\n")
 print(s)
if __name__=="__main__": main()
