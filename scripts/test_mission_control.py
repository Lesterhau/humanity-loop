"""Offline mission-control gates: structural constraints are not impact verification."""
import json
import hashlib
import sys
import unittest
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parent))
from mission_control import validate_and_select, rolling_win_record_summary, scout_public_review_advisory

ROOT=Path(__file__).resolve().parent.parent
# Pinned regression inputs, never a live status source.
FIXTURES=ROOT/"scripts/fixtures"
CONFIG=json.loads((FIXTURES/"mission-control-g2-regression.json").read_text(encoding="utf-8"))
WINS="""## WIN-001 — Fixture win
## WIN-002 — Fixture win
## WIN-003 — Fixture win
## WIN-004 — IRS corrected tax-year-2025 EITC
"""

SCOUT_RECEIPTS = [
    {
        "cell": "global-en-ai-infra",
        "path": "research/scout-mesh/2026-12-27-global-en-ai-infra-kepler-current-triage-no-signal.md",
        "sha256": "3afd6e136c9aae3a5ec6bd1ae27ec80c99b57cc9941e73ca01734399219b3209",
        "completed_utc": "2026-12-27T10:12:32Z",
        "timestamp_precision": "second",
        "decision": "no_signal"
    },
    {
        "cell": "se-asia-id-civic",
        "path": "research/scout-mesh/2026-12-27-se-asia-id-civic-implementation-requests-no-signal.md",
        "sha256": "6b2ec90c47a00ac988c23c89b7a3de848f13a9e59b720166e51fa3f266981693",
        "completed_utc": "2026-12-27T11:52:00Z",
        "timestamp_precision": "minute",
        "decision": "no_signal"
    }
]


def at(s): return datetime.fromisoformat(s.replace("Z","+00:00"))

class MissionTests(unittest.TestCase):
    def call(self,cfg=None,wins=WINS,at_time="2026-11-22T05:00:00Z"):
        return validate_and_select(deepcopy(CONFIG if cfg is None else cfg),wins,now=at(at_time))


    def test_public_scout_advisory_exact_canonical_receipts_and_expiry(self):
        # Historical pins: independent of future changes to the bounded current index.
        rows = SCOUT_RECEIPTS
        cases = [
            ("2026-12-27T10:12:31Z", []),
            ("2026-12-27T10:12:32Z", ["global-en-ai-infra"]),
            ("2026-12-27T11:52:59Z", ["global-en-ai-infra"]),
            ("2026-12-27T12:10:00Z", ["global-en-ai-infra", "se-asia-id-civic"]),
            ("2026-12-28T10:12:32Z", ["se-asia-id-civic"]),
            ("2026-12-28T11:53:00Z", []),
        ]
        for moment, expected in cases:
            with self.subTest(moment=moment):
                r = scout_public_review_advisory(rows, now=at(moment))
                self.assertEqual(r["status"], "indexed_public_receipts")
                self.assertEqual(r["errors"], [])
                self.assertEqual(r["active_cell_exclusions"], expected)
                self.assertEqual([x["exclude_until_utc"] for x in r["receipts"]],
                                 ["2026-12-28T10:12:32Z", "2026-12-28T11:53:00Z"])
                for key in ("private_completion_verified", "private_due_order_checked", "worker_completion_verified",
                            "durable_scheduler_recovery_verified", "assignment_authorized"):
                    self.assertIs(r[key], False)

    def test_scout_advisory_index_refuses_mismatches_and_duplicates(self):
        first, second = deepcopy(SCOUT_RECEIPTS)
        variants = [
            [dict(first, cell="unknown")], [dict(first, decision="source_blocked")],
            [dict(first, path="../../private.md")], [dict(first, path=second["path"])],
            [dict(first, sha256="0"*64)], [dict(first, completed_utc="2026-12-26T10:12:32Z")],
            [dict(first, timestamp_precision="minute")], [first, first], [None], {},
            [dict(first, completed_utc="2026-12-27T10:12:33Z")],
            [dict(first, decision="rejected")], [dict(second, timestamp_precision="second")],
        ]
        for rows in variants:
            with self.subTest(rows=rows):
                r = scout_public_review_advisory(rows, now=at("2026-12-27T12:10:00Z"))
                self.assertEqual(r["status"], "invalid_index")
                self.assertEqual(r["active_cell_exclusions"], [])

    def test_scout_advisory_failed_file_digest_size_or_semantic_header(self):
        row = deepcopy(SCOUT_RECEIPTS[0])
        raw = (ROOT / row["path"]).read_bytes()
        def missing(_):
            raise FileNotFoundError("private detail not reported")
        for reader in (missing, lambda _: b"", lambda _: b"x" * 131073,
                       lambda _: raw+b"changed", lambda _: None):
            with self.subTest(reader=reader):
                r = scout_public_review_advisory([row], now=at("2026-12-27T12:10:00Z"), read=reader)
                self.assertEqual(r["status"], "invalid_index")
                self.assertEqual(r["active_cell_exclusions"], [])
                self.assertEqual(r["errors"], ["invalid_receipt_at_index_0"])
        for original, replacement in ((b"\x60global-en-ai-infra\x60", b"\x60se-asia-id-civic\x60"),
                                      (b"2026-12-27T10:12:32Z", b"2026-12-27T10:12:33Z"),
                                      (b"\x60no_signal\x60", b"\x60rejected\x60")):
            modified = raw.replace(original, replacement, 1)
            self.assertNotEqual(raw, modified)
            r = scout_public_review_advisory([dict(row, sha256=hashlib.sha256(modified).hexdigest())],
                                            now=at("2026-12-27T12:10:00Z"), read=lambda _: modified)
            self.assertEqual(r["status"], "invalid_index")
            self.assertEqual(r["active_cell_exclusions"], [])

    def test_scout_advisory_does_not_change_case_selection_even_when_invalid(self):
        cfg = deepcopy(CONFIG)
        before = self.call(cfg, at_time="2026-12-14T18:00:00Z")
        self.assertEqual(before.pop("scout_public_review_advisory")["status"], "not_configured")
        for rows in (SCOUT_RECEIPTS, [None]):
            cfg["scout_public_review_receipts"] = rows
            after = self.call(cfg, at_time="2026-12-14T18:00:00Z")
            advisory = after.pop("scout_public_review_advisory")
            self.assertEqual(advisory["active_cell_exclusions"], [])
            self.assertEqual(before, after)

    def test_live_canonical_file_valid_without_freezing_progress(self):
        cfg=json.loads((ROOT/"ops/mission-control.json").read_text(encoding="utf-8"))
        ledger=(ROOT/"WIN-LEDGER.md").read_text(encoding="utf-8")
        r=self.call(cfg,wins=ledger)
        self.assertTrue(r["validated"])
        self.assertTrue(r["end_state_target_not_claimed"])
        self.assertFalse(r["can_autocontact_institutions"])
        self.assertEqual(r["new_model_calls"],0)
        self.assertEqual(r["new_scheduled_jobs"],0)

    def test_g5_maturity_targets_are_passive_reporting_metadata(self):
        cfg=json.loads((ROOT/"ops/mission-control.json").read_text(encoding="utf-8"))
        ledger=(ROOT/"WIN-LEDGER.md").read_text(encoding="utf-8")
        g5=next(stage for stage in cfg["milestones"] if stage["id"]=="G5")
        targets=g5["maturity_targets"]
        self.assertEqual(targets["active_independent_nodes_rolling_28_days"],20000)
        self.assertEqual(targets["verified_recurring_monthly_supporters"],1000)
        before=self.call(cfg,wins=ledger)
        del g5["maturity_targets"]
        self.assertEqual(before,self.call(cfg,wins=ledger))
        self.assertEqual(before["new_model_calls"],0)
        self.assertEqual(before["new_scheduled_jobs"],0)
        self.assertFalse(before["can_autocontact_institutions"])

    def test_pinned_g2_regression_snapshot(self):
        r=self.call()
        self.assertTrue(r["validated"])
        self.assertEqual(r["active_gate"],"G2")
        self.assertEqual(r["verified_win_records"],4)
        self.assertEqual(r["focus_case_count"],2)
        self.assertFalse(r["external_volunteers_required"])
        self.assertFalse(r["can_autocontact_institutions"])
        self.assertEqual(r["new_model_calls"],0)
        self.assertEqual(r["new_scheduled_jobs"],0)

    def test_fourth_win_is_irs_partial_outcome_not_a_fifth_or_whole_case_closure(self):
        self.assertIn("WIN-004 — IRS corrected tax-year-2025 EITC",WINS)
        self.assertEqual(WINS.count("## WIN-004"),1)
        cfg=deepcopy(CONFIG)
        self.assertEqual(cfg["milestones"][0]["status"],"achieved")
        self.assertEqual(cfg["milestones"][1]["status"],"active")
        self.assertEqual(cfg["milestones"][1]["measured_case_completions_under_gate"],0)
        self.assertTrue(any("ot005-2026-11-22-irs-outcome-adjudication" in url
                            for url in cfg["milestones"][0]["proof_urls"]))

    def test_parallel_readiness_is_visible_without_premature_release(self):
        r=self.call()
        self.assertEqual(r["active_gate"],"G2")
        self.assertTrue(r["parallel_build_does_not_advance_release_gates"])
        tracks={t["gate"]:t for t in r["parallel_readiness"]}
        self.assertEqual(set(tracks),{"G3","G4","G5"})
        self.assertEqual(tracks["G3"]["development_status"],"in_progress")
        self.assertEqual(tracks["G4"]["development_status"],"in_progress")
        self.assertEqual(tracks["G5"]["development_status"],"scoped")
        for t in tracks.values():
            self.assertEqual(t["gate_status"],"not_started")
            self.assertFalse(t["release_accepted"])

    def test_development_readiness_cannot_bypass_sequential_gate_acceptance(self):
        cfg=deepcopy(CONFIG)
        cfg["milestones"][2]["status"]="achieved"
        cfg["milestones"][2]["proof_urls"]=["https://example.org/mock"]
        with self.assertRaisesRegex(ValueError,"achieved_without_prerequisite"):
            self.call(cfg)

    def test_no_simulated_international_outcome_or_model_run(self):
        for gate,field,err in [("G3","complete_eight_stage_model_runs_independently_reviewed","invented_model_acceptance"),
                               ("G4","independently_verified_non_us_outcomes","invented_international_outcome"),
                               ("G5","acceptance_metrics_all_met","invented_global_readiness")]:
            cfg=deepcopy(CONFIG)
            row=next(x for x in cfg["milestones"] if x["id"]==gate)
            row["development"][field]=True
            with self.subTest(gate=gate),self.assertRaisesRegex(ValueError,err):
                self.call(cfg)

    def test_no_parallel_schedulers_or_fake_release_claims(self):
        cfg=deepcopy(CONFIG)
        cfg["operating_rules"]["parallel_track_policy"]["no_new_scheduled_workers"]=False
        with self.assertRaisesRegex(ValueError,"new_schedulers_not_authorized"):
            self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["milestones"][2]["development"]["release_claimed"]=True
        with self.assertRaisesRegex(ValueError,"premature_release_claim"):
            self.call(cfg)

    def test_no_due_research_does_not_manufacture_activity(self):
        r=self.call()
        self.assertEqual(r["status"],"wait_for_due_or_new_evidence")
        self.assertNotIn("case_id",r)
        self.assertIn("one authorized, testable G3/G4 readiness item",r["next_action"])
        self.assertIn("park only if no useful item is executable",r["next_action"])
        self.assertIn("does not grant permission",r["next_action"])
        self.assertEqual(r["new_model_calls"],0)
        self.assertEqual(r["new_scheduled_jobs"],0)
        self.assertFalse(r["can_autocontact_institutions"])
        self.assertEqual(r["next_due_at"],"2026-12-14T18:00:00+00:00")

    def test_due_one_action_is_read_only_and_case_specific(self):
        r=self.call(at_time="2026-12-14T18:00:00Z")
        self.assertEqual(r["status"],"due")
        self.assertEqual(r["case_id"],"OT-003")
        self.assertEqual(r["action_type"],"read_only_primary_source_check")
        self.assertEqual(r["risk_tier"],0)
        self.assertTrue(r["source_url"].startswith("https://"))
        self.assertFalse(r["can_autocontact_institutions"])

    def test_legacy_dated_candidate_without_ot_id_still_runs(self):
        cfg=deepcopy(CONFIG)
        row=cfg["focus_cases"][1]
        row.update(status="pending_external_publication",next_due_utc="2026-12-09T18:00:00Z")
        del row["reopen_trigger"], row["last_check_receipt"]
        early=self.call(cfg,at_time="2026-12-09T17:59:59Z")
        self.assertEqual(early["status"],"wait_for_due_or_new_evidence")
        due=self.call(cfg,at_time="2026-12-09T18:00:00Z")
        self.assertEqual(due["status"],"due")
        self.assertIsNone(due["case_id"])
        self.assertEqual(due["candidate_ref"],CONFIG["focus_cases"][1]["candidate_ref"])
        self.assertEqual(due["source_url"],"https://dphhs.mt.gov/hcsd/SNAP/")
        self.assertTrue((ROOT/due["candidate_ref"]).is_file())
        self.assertEqual(due["action_type"],"read_only_primary_source_check")
        self.assertFalse(due["can_autocontact_institutions"])

    def test_parked_montana_does_not_repeat_or_create_due_work(self):
        for when in ("2026-12-09T18:00:00Z", "2026-12-10T03:40:00Z", "2026-12-14T17:59:59Z"):
            with self.subTest(when=when):
                r=self.call(at_time=when)
                self.assertEqual(r["next_due_at"], "2026-12-14T18:00:00+00:00")
                self.assertNotIn("action_type",r)
                self.assertEqual(r["new_scheduled_jobs"],0)
        only_parked=deepcopy(CONFIG)
        only_parked["focus_cases"].pop(0)
        r=self.call(only_parked,at_time="2027-01-01T00:00:00Z")
        self.assertIsNone(r["next_due_at"])
        self.assertNotIn("action_type",r)

    def test_invalid_parked_due_or_trigger_fails_closed(self):
        for key,val,error in (
            ("next_due_utc","2026-12-09T18:00:00Z","parked_case_due_must_be_null"),
            ("reopen_trigger","repeat tomorrow","parked_case_reopen_trigger_invalid"),
            ("last_check_receipt","https://example.com/fake","parked_case_receipt_invalid"),
            ("status","pending_external_publication","parked_metadata_on_dated_case"),
        ):
            cfg=deepcopy(CONFIG)
            cfg["focus_cases"][1][key]=val
            with self.subTest(key=key),self.assertRaisesRegex(ValueError,error):
                self.call(cfg)
        cfg=deepcopy(CONFIG)
        del cfg["focus_cases"][1]["next_due_utc"]
        with self.assertRaisesRegex(ValueError,"case_missing_field"):
            self.call(cfg)

    def test_active_slots_only_montana_and_wic_and_no_gate_promotion(self):
        self.assertEqual([c["id"] for c in CONFIG["focus_cases"]],["OT-003",None])
        r=self.call(at_time="2026-12-08T18:00:00Z")
        self.assertEqual(r["active_gate"],"G2")
        self.assertEqual(r["verified_win_records"],4)
        self.assertEqual(CONFIG["milestones"][1]["measured_case_completions_under_gate"],0)
        self.assertEqual(r["status"],"wait_for_due_or_new_evidence")

    def test_uncoded_candidate_requires_safe_public_record_reference(self):
        for reference in (None,"../private.md","https://example.com/candidate.md","research/../notes.md"):
            cfg=deepcopy(CONFIG)
            cfg["focus_cases"][1]["candidate_ref"]=reference
            with self.subTest(reference=reference), self.assertRaisesRegex(ValueError,"invalid_candidate_ref"):
                self.call(cfg)

    def test_candidate_record_is_unique_and_not_a_second_identity_for_ot_case(self):
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"][0]=deepcopy(cfg["focus_cases"][1])
        with self.assertRaisesRegex(ValueError,"duplicate_case"):
            self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"][1]["id"]="OT-009"
        with self.assertRaisesRegex(ValueError,"ambiguous_case_identity"):
            self.call(cfg)

    def achieved_g2(self, receipts):
        cfg=deepcopy(CONFIG)
        g2,g3=cfg["milestones"][1:3]
        g2.update(status="achieved", proof_urls=["https://example.org/overview"],
                  measured_case_completions_under_gate=len(receipts), case_receipts=receipts)
        g3["status"]="active"
        return cfg

    def receipt(self, number, **changes):
        return {
            "case_ref": f"OT-{number:03}",
            "receipt_url": f"https://example.org/receipts/{number}",
            "verification_url": f"https://example.org/verification/{number}",
            "disposition": "correction_verified",
            "paid_model_calls": 0,
            "new_cash_spend_cents": 0,
            "founder_operated_every_step": False,
            **changes,
        }

    def test_g2_cannot_advance_with_a_general_proof_link_and_no_receipts(self):
        with self.assertRaisesRegex(ValueError,"g2_requires_two_case_receipts"):
            self.call(self.achieved_g2([]))

    def test_g2_rejects_duplicate_receipt_or_case(self):
        for second in (self.receipt(1), self.receipt(2, receipt_url="https://example.org/receipts/1")):
            with self.subTest(second=second), self.assertRaisesRegex(ValueError,"duplicate_g2_case_or_receipt"):
                self.call(self.achieved_g2([self.receipt(1),second]))

    def test_g2_rejects_pending_or_paid_or_same_link_receipts(self):
        for change, error in [
            ({"disposition":"pending"}, "g2_disposition_not_verified"),
            ({"paid_model_calls":1}, "g2_case_not_zero_cost"),
            ({"new_cash_spend_cents":1}, "g2_case_not_zero_cost"),
            ({"verification_url":"https://example.org/receipts/2"}, "g2_missing_separate_verification"),
        ]:
            with self.subTest(change=change), self.assertRaisesRegex(ValueError,error):
                self.call(self.achieved_g2([self.receipt(1),self.receipt(2,**change)]))

    def test_g2_rejects_reused_evidence_across_cases(self):
        for second in (
            self.receipt(2, verification_url="https://example.org/verification/1"),
            self.receipt(2, verification_url="https://example.org/receipts/1"),
            self.receipt(2, receipt_url="https://example.org/verification/1"),
        ):
            with self.subTest(second=second), self.assertRaisesRegex(
                ValueError, "duplicate_g2_case_or_receipt"
            ):
                self.call(self.achieved_g2([self.receipt(1),second]))

    def test_g2_rejects_same_source_disguised_as_a_distinct_link(self):
        for variant in ("https://EXAMPLE.ORG/receipts/2",
                        "https://example.org:443/receipts/2",
                        "https://example.org./receipts/2"):
            with self.subTest(variant=variant), self.assertRaisesRegex(
                ValueError, "g2_missing_separate_verification"
            ):
                self.call(self.achieved_g2([self.receipt(1), self.receipt(2, verification_url=variant)]))
        for variant in ("https://EXAMPLE.ORG:443/verification/1", "https://example.org./verification/1"):
            with self.subTest(variant=variant), self.assertRaisesRegex(ValueError, "duplicate_g2_case_or_receipt"):
                self.call(self.achieved_g2([self.receipt(1), self.receipt(2, verification_url=variant)]))

    def test_g2_github_comment_aliases_cannot_be_independent_evidence(self):
        url = "https://github.com/Example/Repo/issues/3#issuecomment-10"
        for alias in ("https://github.com/example/repo/issues/3?utm_source=test#issuecomment-10",
                      "https://github.com:443/EXAMPLE/REPO/pull/3/#issuecomment-10"):
            with self.subTest(alias=alias):
                with self.assertRaisesRegex(ValueError, "g2_missing_separate_verification"):
                    self.call(self.achieved_g2([self.receipt(1, receipt_url=url, verification_url=alias), self.receipt(2)]))
                with self.assertRaisesRegex(ValueError, "duplicate_g2_case_or_receipt"):
                    self.call(self.achieved_g2([self.receipt(1, receipt_url=url), self.receipt(2, receipt_url=alias)]))
        valid = self.call(self.achieved_g2([self.receipt(1, receipt_url=url,
            verification_url="https://github.com/example/repo/pull/3?utm_source=test#issuecomment-11"), self.receipt(2)]))
        self.assertEqual(valid["active_gate"], "G3")
        self.assertTrue(valid["end_state_target_not_claimed"])

    def test_g2_rejects_invalid_link_syntax_but_preserves_distinct_comment_anchors(self):
        for variant in ("https://example.org/receipts/2\\n", "https://example.org:bad/a",
                        "https://@example.org/a", "https://example.org/a\\\\b"):
            with self.subTest(variant=variant), self.assertRaisesRegex(ValueError, "invalid_g2_receipt_source"):
                self.call(self.achieved_g2([self.receipt(1), self.receipt(2, verification_url=variant)]))
        result = self.call(self.achieved_g2([
            self.receipt(1, receipt_url="https://github.com/example/repo/issues/3#issuecomment-10",
                         verification_url="https://github.com/example/repo/issues/3#issuecomment-11"),
            self.receipt(2)
        ]))
        self.assertEqual(result["active_gate"], "G3")
        self.assertTrue(result["end_state_target_not_claimed"])

    def test_g2_requires_one_case_not_founder_operated_at_every_step(self):
        with self.assertRaisesRegex(ValueError,"g2_founder_independence_not_recorded"):
            self.call(self.achieved_g2([
                self.receipt(1,founder_operated_every_step=True),
                self.receipt(2,founder_operated_every_step=True),
            ]))

    def test_g2_does_not_take_a_reported_number_without_receipts(self):
        cfg=deepcopy(CONFIG)
        cfg["milestones"][1]["measured_case_completions_under_gate"]=2
        with self.assertRaisesRegex(ValueError,"g2_receipt_count_mismatch"):
            self.call(cfg)

    def test_g2_receipt_structure_is_not_external_verification(self):
        cfg=self.achieved_g2([self.receipt(1),self.receipt(2)])
        result=self.call(cfg)
        self.assertEqual(result["active_gate"],"G3")
        self.assertTrue(result["end_state_target_not_claimed"])
        self.assertEqual(result["verified_win_records"],4)

    def test_progress_and_additional_ledger_record_are_not_frozen(self):
        cfg=self.achieved_g2([self.receipt(1),self.receipt(2)])
        cfg["baseline"]["verified_outcomes"]=5
        result=self.call(cfg,wins=WINS+"\n## WIN-005 — Synthetic fixture only\n")
        self.assertEqual((result["active_gate"],result["verified_win_records"]),("G3",5))
        self.assertTrue(result["end_state_target_not_claimed"])

    def test_false_later_gate_completion_and_terminal_state_are_blocked(self):
        cfg=self.achieved_g2([self.receipt(1),self.receipt(2)])
        cfg["milestones"][2].update(status="achieved",proof_urls=["https://example.org/weak-proof"])
        cfg["milestones"][3]["status"]="active"
        with self.assertRaisesRegex(ValueError,"later_gate_acceptance_contract_required"):
            self.call(cfg)
        for stage in cfg["milestones"]:
            stage["status"]="achieved"
        with self.assertRaisesRegex(ValueError,"require_one_active_gate"):
            self.call(cfg)

    def test_finish_line_cannot_be_lowered_or_boolean(self):
        for attr in ("verified_outcomes_per_rolling_28_days","independently_checked_regions",
                     "reviewed_languages","consecutive_days_operating_without_owner_manual_steps"):
            cfg=deepcopy(CONFIG)
            cfg["end_state"]["acceptance"][attr]=1
            with self.subTest(attr=attr),self.assertRaisesRegex(ValueError,"invalid_finish_line"):
                self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["end_state"]["acceptance"]["unapproved_spend_usd"]=False
        with self.assertRaisesRegex(ValueError,"safety_budget_floor_relaxed"):
            self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["milestones"][0]["target_outcomes"]=1
        with self.assertRaisesRegex(ValueError,"g1_target_changed"):
            self.call(cfg)

    def test_unverified_win_count_is_rejected(self):
        cfg=deepcopy(CONFIG)
        cfg["baseline"]["verified_outcomes"]=5
        with self.assertRaisesRegex(ValueError,"win_count_mismatch"):
            self.call(cfg)

    def test_duplicate_win_ids_are_rejected(self):
        fake=WINS+"\n## WIN-003 — fabricated duplicate\n"
        with self.assertRaisesRegex(ValueError,"duplicate_win_id"):
            self.call(wins=fake)

    def test_milestone_cannot_be_marked_achieved_without_verification(self):
        cfg=deepcopy(CONFIG)
        cfg["milestones"][0].pop("proof_urls",None)
        with self.assertRaisesRegex(ValueError,"achieved_gate_missing_proof"):
            self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["baseline"]["verified_outcomes"]=3
        prior_to_fourth=WINS.split("## WIN-004",1)[0]
        with self.assertRaisesRegex(ValueError,"outcome_gate_without_external_win"):
            self.call(cfg,wins=prior_to_fourth)

    def test_gate_cannot_skip_prerequisite(self):
        cfg=deepcopy(CONFIG)
        cfg["milestones"][0]["status"]="blocked"
        cfg["milestones"][1]["status"]="active"
        with self.assertRaisesRegex(ValueError,"active_gate_before_prerequisite"):
            self.call(cfg)

    def test_dependency_on_recruiting_other_people_is_rejected(self):
        cfg=deepcopy(CONFIG)
        cfg["milestones"][0]["independent_volunteer_required"]=True
        with self.assertRaisesRegex(ValueError,"external_volunteer_is_blocking"):
            self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["operating_rules"]["independent_volunteer_blocking"]=True
        with self.assertRaisesRegex(ValueError,"dependency_on_volunteer"):
            self.call(cfg)

    def test_wip_fails_closed_above_two(self):
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"].append(deepcopy(cfg["focus_cases"][0]))
        with self.assertRaisesRegex(ValueError,"invalid_case_wip"):
            self.call(cfg)

    def test_no_routine_repeat_contact_or_fake_case_win(self):
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"][0]["contact_limit_exhausted"]=False
        with self.assertRaisesRegex(ValueError,"unsupervised_repeat_contact"):
            self.call(cfg)
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"][0]["do_not_count_as_win"]=False
        with self.assertRaisesRegex(ValueError,"unverified_case_claimed_as_win"):
            self.call(cfg)

    def test_only_safe_public_source_url_is_admitted(self):
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"][0]["source_url"]="http://127.0.0.1/sensitive"
        with self.assertRaisesRegex(ValueError,"unsafe_public_source"):
            self.call(cfg)

    def test_rolling_window_counts_first_verification_not_rechecks(self):
        ledger = """## WIN-001 — Older correction
- **Date verified:** 2026-11-28
- **Subsequent verification:** 2026-12-26
## WIN-002 — Boundary uncertainty
- **Date verified:** 2026-11-29.
## WIN-003 — Included lower boundary
- **Date independently verified:** 2026-11-30.
## WIN-004 — Today
- **Date independently verified:** 2026-12-27 UTC.
## WIN-005 — Later verification
- **Date verified:** 2026-12-28
"""
        summary = rolling_win_record_summary(ledger, now=at("2026-12-27T11:10:00Z"), target=4)
        self.assertEqual(summary["dated_win_records_in_calendar_window"], 2)
        self.assertEqual(summary["counted_win_record_ids"], ["WIN-003", "WIN-004"])
        self.assertEqual(summary["elapsed_window_boundary_uncertain_record_ids"], ["WIN-002"])
        self.assertEqual(summary["later_than_as_of_record_ids"], ["WIN-005"])
        self.assertEqual(summary["first_included_utc_date"], "2026-11-30")

    def test_rolling_window_unknown_for_missing_duplicate_or_invalid_dates(self):
        for fields in ("", "- **Date verified:** 2026-12-99",
                       "- **Date verified:** 2026-12-24 and 2026-12-25",
                       "- **Date verified:** 2026-12-24\n- **Date independently verified:** 2026-12-25"):
            with self.subTest(fields=fields):
                ledger = "## WIN-001 — Correction\n" + fields + "\n## Other section\n- **Date verified:** 2026-12-27\n"
                summary = rolling_win_record_summary(ledger, now=at("2026-12-27T11:10:00Z"), target=4)
                self.assertIsNone(summary["dated_win_records_in_calendar_window"])
                self.assertEqual(summary["missing_or_ambiguous_date_record_ids"], ["WIN-001"])

    def test_rolling_count_is_passive_and_historical_count_unchanged(self):
        ledger = "\n".join(f"## WIN-{i:03} — Synthetic\n- **Date verified:** 2026-11-{i+15:02}"
                           for i in range(1,5))
        result = self.call(wins=ledger)
        self.assertEqual(result["verified_win_records"], 4)
        self.assertEqual(result["rolling_28_day_ledger"]["dated_win_records_in_calendar_window"], 4)
        self.assertTrue(result["end_state_target_not_claimed"])
        self.assertEqual(result["active_gate"], "G2")
        self.assertFalse(result["can_autocontact_institutions"])

    def test_absolute_no_unapproved_spend_or_high_risk_actions(self):
        cfg=deepcopy(CONFIG)
        cfg["end_state"]["acceptance"]["unapproved_spend_usd"]=1
        with self.assertRaisesRegex(ValueError,"safety_budget_floor_relaxed"):
            self.call(cfg)

    def test_due_cannot_precede_last_contact(self):
        cfg=deepcopy(CONFIG)
        cfg["focus_cases"][0]["next_due_utc"]="2026-11-21T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"review_due_before_last_contact"):
            self.call(cfg)

if __name__=="__main__":
    unittest.main()
