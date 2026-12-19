
import json, pathlib, sys, unittest
sys.path.insert(0,str(pathlib.Path(__file__).parents[1]/"src"))
from eval_pipeline import run, load_jsonl
ROOT=pathlib.Path(__file__).parents[1]
CASES=["coding-agent","tax-software","hr-system","finance-payments","customer-support","soc-triage","healthcare-prior-auth"]
class TestRepo(unittest.TestCase):
 def test_all_cases(self):
  for c in CASES:
   rows=load_jsonl(ROOT/"datasets"/c/"cases.jsonl"); self.assertEqual(len(rows),24)
   r=run(c,ROOT/"examples"/f"{c}-predictions.jsonl")
   self.assertEqual(len(r["steps"]),7); self.assertIn("/",r["steps"]["5_scores_with_denominators"]["display"])
 def test_no_secret_markers(self):
  text="\n".join(p.read_text(errors="ignore") for p in ROOT.rglob("*") if p.is_file() and "tests" not in p.parts)
  for bad in ["BEGIN PRIVATE KEY","api_key=","password=","substack.sid"]:
   self.assertNotIn(bad,text)
if __name__=="__main__": unittest.main()
