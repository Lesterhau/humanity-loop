import unittest

from governance_gates import evaluate_governance_gate


class GovernanceGateTests(unittest.TestCase):
    def test_clean_reversible_low_risk_work_can_go(self):
        self.assertEqual(
            evaluate_governance_gate({"high_impact": False})["decision"],
            "GO",
        )

    def test_missing_independent_verification_holds_high_impact_work(self):
        result = evaluate_governance_gate({
            "high_impact": True,
            "evidence_verified": False,
            "dissent_review_completed": True,
            "dissent_block": False,
            "rollback_plan": True,
            "containment_plan": True,
        })
        self.assertEqual(result["decision"], "HOLD")
        self.assertIn("independent evidence verification missing", result["reasons"])

    def test_dissent_agent_can_block_consensus(self):
        result = evaluate_governance_gate({
            "high_impact": True,
            "evidence_verified": True,
            "dissent_review_completed": True,
            "dissent_block": True,
            "rollback_plan": True,
            "containment_plan": True,
        })
        self.assertEqual(result["decision"], "BLOCK")
        self.assertIn("10th-Man identified a fatal flaw", result["reasons"])

    def test_catastrophic_governor_can_veto(self):
        result = evaluate_governance_gate({
            "high_impact": True,
            "evidence_verified": True,
            "dissent_review_completed": True,
            "dissent_block": False,
            "rollback_plan": True,
            "containment_plan": True,
            "catastrophic_risk_triggers": ["critical-infrastructure"],
            "catastrophic_review_completed": True,
            "catastrophic_veto": True,
        })
        self.assertEqual(result["decision"], "BLOCK")
        self.assertIn("Catastrophic-Risk Governor veto", result["reasons"])

    def test_missing_rollback_or_containment_holds(self):
        result = evaluate_governance_gate({
            "high_impact": True,
            "evidence_verified": True,
            "dissent_review_completed": True,
            "dissent_block": False,
            "rollback_plan": False,
            "containment_plan": True,
        })
        self.assertEqual(result["decision"], "HOLD")

    def test_required_human_approval_holds_until_received(self):
        result = evaluate_governance_gate({
            "high_impact": False,
            "human_approval_required": True,
            "human_approval_received": False,
        })
        self.assertEqual(result["decision"], "HOLD")


    def test_malformed_attestations_cannot_be_accepted(self):
        clean = {
            "high_impact": True, "evidence_verified": True,
            "dissent_review_completed": True, "dissent_block": False,
            "rollback_plan": True, "containment_plan": True,
            "catastrophic_risk_triggers": ["critical-infrastructure"],
            "catastrophic_review_completed": True, "catastrophic_veto": False,
            "human_approval_required": True, "human_approval_received": True,
        }
        self.assertEqual(evaluate_governance_gate(clean)["decision"], "GO")
        for field in clean.keys() - {"catastrophic_risk_triggers"}:
            for value in ("false", "true", 0, 1, [], {}, None):
                with self.subTest(field=field, value=value):
                    bad = dict(clean, **{field: value})
                    self.assertEqual(evaluate_governance_gate(bad)["decision"], "HOLD")

    def test_missing_classification_or_bad_object_holds(self):
        for proposal in ({}, [], None, "false", {"human_approval_received": True}):
            with self.subTest(proposal=proposal):
                self.assertEqual(evaluate_governance_gate(proposal)["decision"], "HOLD")

    def test_invalid_trigger_list_holds_and_valid_trigger_requires_review(self):
        for value in (None, False, 0, 42, "", "critical-infrastructure", {}, [False], [""], [" "]):
            with self.subTest(value=value):
                proposal = {"high_impact": False, "catastrophic_risk_triggers": value}
                self.assertEqual(evaluate_governance_gate(proposal)["decision"], "HOLD")
        proposal = {"high_impact": False, "catastrophic_risk_triggers": ["test"]}
        self.assertEqual(evaluate_governance_gate(proposal)["decision"], "HOLD")
        proposal["catastrophic_review_completed"] = True
        self.assertEqual(evaluate_governance_gate(proposal)["decision"], "HOLD")
        proposal["catastrophic_veto"] = False
        self.assertEqual(evaluate_governance_gate(proposal)["decision"], "GO")

    def test_high_impact_requires_explicit_dissent_and_risk_and_approval_classification(self):
        clean = {
            "high_impact": True, "evidence_verified": True,
            "dissent_review_completed": True, "dissent_block": False,
            "rollback_plan": True, "containment_plan": True,
            "catastrophic_risk_triggers": [],
            "human_approval_required": False,
        }
        self.assertEqual(evaluate_governance_gate(clean)["decision"], "GO")
        for field in ("dissent_block", "catastrophic_risk_triggers", "human_approval_required"):
            with self.subTest(field=field):
                omitted = dict(clean)
                del omitted[field]
                self.assertEqual(evaluate_governance_gate(omitted)["decision"], "HOLD")

    def test_explicit_veto_blocks_even_with_missing_or_disagreeing_classification(self):
        for field in ("dissent_block", "catastrophic_veto"):
            for proposal in ({}, {"high_impact": False}, {"high_impact": "false"}):
                with self.subTest(field=field, proposal=proposal):
                    self.assertEqual(evaluate_governance_gate(dict(proposal, **{field: True}))["decision"], "BLOCK")


if __name__ == "__main__":
    unittest.main()
