import json, pathlib, sys, tempfile, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
import dual_pipeline as dp

class DualPipelineTest(unittest.TestCase):
    def test_eight_cases_registered(self):
        self.assertEqual(len(dp.CASES), 8)
        self.assertIn("contract-clause-extraction", dp.CASES)

    def test_contract_case_both_pipelines(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        r = dp.run("contract-clause-extraction",
                   root / "examples/contract-clause-extraction-predictions.jsonl", root=root)
        self.assertEqual(r["meta"]["pipeline"], "meta_decision_first")
        self.assertEqual(r["anthropic"]["pipeline"], "anthropic_agent_lifecycle")
        self.assertEqual(r["comparison"]["suitability"]["lead_pipeline"], "meta")
        self.assertIn("5_scores_with_denominators", r["meta"]["steps"])
        self.assertIsNotNone(r["anthropic"]["repeated_trials"]["pass_caret_k"])

    def test_suitability_leads_vary(self):
        leads = {v["lead"] for v in dp.CASES.values()}
        self.assertEqual(leads, {"meta", "anthropic", "both"})

if __name__ == "__main__":
    unittest.main()
