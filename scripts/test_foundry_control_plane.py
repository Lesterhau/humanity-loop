import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from foundry_control_plane import FoundryControlPlane, STAGES


class FoundryControlPlaneTests(unittest.TestCase):
    def setUp(self):
        self.cp = FoundryControlPlane()
        self.root = self.cp.register_root(
            role="project-manager",
            mission="Coordinate bounded work",
            tools={"repo-read", "repo-write", "web-read"},
            permissions={"tier0", "tier1"},
            max_depth=2,
            max_children=8,
            compute_budget=100.0,
            agent_id="agt_root",
        )

    def test_child_cannot_escalate_permissions_or_tools(self):
        with self.assertRaises(ValueError):
            self.cp.spawn_child(
                "agt_root",
                role="builder",
                mission="Build",
                tools={"repo-read", "shell-root"},
                permissions={"tier0", "tier2"},
                compute_budget=10,
            )

    def test_child_count_and_depth_are_bounded(self):
        parent = self.cp.spawn_child(
            "agt_root",
            role="builder",
            mission="Build",
            tools={"repo-read"},
            permissions={"tier0"},
            max_children=1,
            compute_budget=20,
            agent_id="agt_parent",
        )
        child = self.cp.spawn_child(
            parent.agent_id,
            role="specialist",
            mission="Narrow task",
            tools={"repo-read"},
            permissions={"tier0"},
            max_children=0,
            compute_budget=5,
            agent_id="agt_child",
        )
        self.assertEqual(child.depth, 2)
        with self.assertRaises(ValueError):
            self.cp.spawn_child(
                child.agent_id,
                role="too-deep",
                mission="Should fail",
                tools={"repo-read"},
                permissions={"tier0"},
                compute_budget=1,
            )

    def test_lease_prevents_duplicate_claim_and_expired_lease_can_recover(self):
        a2 = self.cp.spawn_child(
            "agt_root",
            role="verifier",
            mission="Verify",
            tools={"repo-read"},
            permissions={"tier0"},
            compute_budget=10,
            agent_id="agt_verify",
        )
        task = self.cp.submit_task(project_id="p1", stages=["verify"], task_id="tsk_1")
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=10, now=now)
        with self.assertRaises(ValueError):
            self.cp.claim_task(task.task_id, a2.agent_id, lease_seconds=10, now=now + timedelta(seconds=5))
        self.cp.claim_task(task.task_id, a2.agent_id, lease_seconds=10, now=now + timedelta(seconds=11))
        self.assertEqual(task.lease_owner, a2.agent_id)

    def test_failures_go_to_dead_letter_after_retry_limit(self):
        task = self.cp.submit_task(project_id="p2", stages=["build"], max_attempts=2, task_id="tsk_fail")
        grant = self.cp.claim_task(task.task_id, self.root.agent_id)
        self.cp.fail_task(task.task_id, self.root.agent_id, "boom-1", lease_generation=grant.lease_generation)
        grant = self.cp.claim_task(task.task_id, self.root.agent_id)
        self.cp.fail_task(task.task_id, self.root.agent_id, "boom-2", lease_generation=grant.lease_generation)
        self.assertEqual(task.status, "dead_letter")
        self.assertEqual(self.cp.snapshot()["failures"][0]["task_id"], task.task_id)

    def test_expired_lease_consumes_retry_and_dead_letters_once(self):
        task = self.cp.submit_task(project_id="p", stages=["verify"], max_attempts=2)
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        first = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=1, now=now)
        second = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=1,
                                   now=first.lease_expires_at)
        self.assertEqual(task.attempts, 1)
        self.assertEqual(second.lease_generation, 2)
        with self.assertRaises(ValueError):
            self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=1,
                               now=second.lease_expires_at)
        self.assertEqual(task.attempts, 2)
        self.assertEqual(task.status, "dead_letter")
        self.assertIsNone(task.lease_owner)
        self.assertIsNone(task.lease_expires_at)
        self.assertEqual(self.cp.snapshot()["failures"], [
            {"task_id": task.task_id, "project_id": "p", "reason": "lease_expired"}])
        before = self.cp.snapshot()
        with self.assertRaises(ValueError):
            self.cp.claim_task(task.task_id, self.root.agent_id,
                               now=second.lease_expires_at + timedelta(seconds=1))
        self.assertEqual(self.cp.snapshot(), before)

    def test_expiry_and_explicit_failure_share_same_retry_budget(self):
        task = self.cp.submit_task(project_id="p", stages=["verify"], max_attempts=2)
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        first = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=1, now=now)
        second = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=1,
                                   now=first.lease_expires_at)
        self.cp.fail_task(task.task_id, self.root.agent_id, "explicit",
                          lease_generation=second.lease_generation, now=first.lease_expires_at)
        self.assertEqual(task.attempts, 2)
        self.assertEqual(task.status, "dead_letter")

    def test_first_expiry_exhausts_single_attempt(self):
        task = self.cp.submit_task(project_id="p", stages=["verify"], max_attempts=1)
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        first = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=1, now=now)
        with self.assertRaises(ValueError):
            self.cp.claim_task(task.task_id, self.root.agent_id,
                               now=first.lease_expires_at)
        self.assertEqual(task.status, "dead_letter")
        self.assertEqual(task.attempts, 1)
        self.assertEqual(task.lease_generation, 1)

    def test_invalid_max_attempts_rejected_without_mutation(self):
        before = self.cp.snapshot()
        for invalid in (True, False, None, 0, -1, 1.0, "1"):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.cp.submit_task(project_id="p", max_attempts=invalid)
                self.assertEqual(self.cp.snapshot(), before)

    def test_same_owner_reclaim_fences_out_prior_generation(self):
        task = self.cp.submit_task(project_id="p", stages=["verify"], task_id="tsk_fenced")
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        first = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=10, now=now)
        renewed = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=10,
                                     now=now + timedelta(seconds=10))
        self.assertEqual(first.lease_generation, 1)
        self.assertEqual(renewed.lease_generation, 2)
        before = self.cp.snapshot()
        for invalid in (first.lease_generation, True, 2.0, "2", None):
            with self.subTest(invalid=invalid):
                with self.assertRaises(ValueError):
                    self.cp.advance_task(task.task_id, self.root.agent_id, {"stale": True},
                                         lease_generation=invalid, now=now + timedelta(seconds=11))
                with self.assertRaises(ValueError):
                    self.cp.fail_task(task.task_id, self.root.agent_id, "stale",
                                      lease_generation=invalid, now=now + timedelta(seconds=11))
                self.assertEqual(self.cp.snapshot(), before)
        self.cp.advance_task(task.task_id, self.root.agent_id, {"valid": True},
                             lease_generation=renewed.lease_generation, now=now + timedelta(seconds=11))
        self.assertEqual(task.status, "completed")
        self.assertEqual(task.stage_results, {"verify": {"valid": True}})
        with self.assertRaises(ValueError):
            self.cp.fail_task(task.task_id, self.root.agent_id, "replay",
                              lease_generation=renewed.lease_generation, now=now + timedelta(seconds=12))

    def test_expiry_equality_and_wrong_owner_cannot_write(self):
        task = self.cp.submit_task(project_id="p", stages=["verify"], task_id="tsk_expiry")
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        grant = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=10, now=now)
        before = self.cp.snapshot()
        for when, owner in ((grant.lease_expires_at, self.root.agent_id),
                            (grant.lease_expires_at + timedelta(seconds=1), self.root.agent_id),
                            (now, "another_agent")):
            with self.subTest(when=when, owner=owner):
                with self.assertRaises(ValueError):
                    self.cp.advance_task(task.task_id, owner, {}, lease_generation=grant.lease_generation, now=when)
                with self.assertRaises(ValueError):
                    self.cp.fail_task(task.task_id, owner, "expired", lease_generation=grant.lease_generation, now=when)
                self.assertEqual(self.cp.snapshot(), before)

    def test_invalid_durations_and_duplicate_task_id_leave_state_unchanged(self):
        task = self.cp.submit_task(project_id="p", stages=["verify"], task_id="tsk_duration")
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        before = self.cp.snapshot()
        for duration in (0, -1, 301, 1.5, True, "1", None):
            with self.subTest(duration=duration):
                with self.assertRaises(ValueError):
                    self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=duration, now=now)
                self.assertEqual(self.cp.snapshot(), before)
        with self.assertRaises(ValueError):
            self.cp.submit_task(project_id="p2", task_id=task.task_id)
        self.assertEqual(self.cp.snapshot(), before)
        grant = self.cp.claim_task(task.task_id, self.root.agent_id, lease_seconds=300, now=now)
        self.cp.set_agent_status(self.root.agent_id, "quarantined")
        before = self.cp.snapshot()
        with self.assertRaises(ValueError):
            self.cp.advance_task(task.task_id, self.root.agent_id, {},
                                 lease_generation=grant.lease_generation, now=now)
        with self.assertRaises(ValueError):
            self.cp.fail_task(task.task_id, self.root.agent_id, "revoked",
                              lease_generation=grant.lease_generation, now=now)
        self.assertEqual(self.cp.snapshot(), before)

    def test_heartbeat_and_usage_are_visible(self):
        self.cp.heartbeat(self.root.agent_id)
        self.cp.record_usage(
            agent_id=self.root.agent_id,
            project_id="p3",
            compute_units=2.5,
            cost_usd=0.02,
            energy_kwh=0.01,
            water_liters=0.02,
            carbon_kg_co2e=0.004,
        )
        snap = self.cp.snapshot()
        self.assertIsNotNone(self.root.last_heartbeat)
        self.assertEqual(snap["usage"][0]["project_id"], "p3")

    def test_complete_bounded_pipeline(self):
        agents = {}
        for stage in STAGES:
            agents[stage] = self.cp.spawn_child(
                "agt_root",
                role=stage,
                mission=f"Perform {stage}",
                tools={"repo-read"},
                permissions={"tier0"},
                compute_budget=5,
                agent_id=f"agt_{stage}",
            )

        task = self.cp.submit_task(project_id="integration", task_id="tsk_pipeline")
        for stage in STAGES:
            self.assertEqual(task.current_stage, stage)
            agent = agents[stage]
            grant = self.cp.claim_task(task.task_id, agent.agent_id)
            self.cp.advance_task(task.task_id, agent.agent_id, {"stage": stage, "ok": True},
                                 lease_generation=grant.lease_generation)

        self.assertEqual(task.status, "completed")
        self.assertEqual(list(task.stage_results), STAGES)
        self.assertEqual(len(self.cp.snapshot()["recent_outcomes"]), 1)



    def test_agent_ids_cannot_be_reused(self):
        def register(agent_id):
            return self.cp.register_root(
                role="replacement", mission="No identity reuse",
                tools={"repo-read"}, permissions={"tier0"},
                max_depth=2, max_children=1, compute_budget=10,
                agent_id=agent_id,
            )

        def spawn(agent_id):
            return self.cp.spawn_child(
                "agt_root", role="replacement", mission="No identity reuse",
                tools={"repo-read"}, permissions={"tier0"},
                compute_budget=1, agent_id=agent_id,
            )

        child = spawn("agt_child")
        for original in (self.root, child):
            for status in ("active", "quarantined", "retired"):
                self.cp.set_agent_status(original.agent_id, status)
                # Use an active parent for child registration attempts.
                if original is self.root and status != "active":
                    creators = (register,)
                else:
                    creators = (register, spawn)
                before = self.cp.snapshot()
                counter = self.root.child_count
                for creator in creators:
                    with self.subTest(agent=original.agent_id, status=status,
                                      creator=creator.__name__):
                        with self.assertRaisesRegex(ValueError, "agent ID already exists"):
                            creator(original.agent_id)
                        self.assertIs(self.cp.agents[original.agent_id], original)
                        self.assertEqual(original.status, status)
                        self.assertEqual(self.root.child_count, counter)
                        self.assertEqual(self.cp.snapshot(), before)
                # Restore root for the subsequent child subcases.
                if original is self.root:
                    self.cp.set_agent_status(original.agent_id, "active")

    def test_duplicate_agent_id_cannot_reactivate_quarantined_lease_holder(self):
        child = self.cp.spawn_child(
            "agt_root", role="verifier", mission="Verify",
            tools={"repo-read"}, permissions={"tier0"},
            compute_budget=1, agent_id="agt_lease_holder",
        )
        task = self.cp.submit_task(project_id="p", stages=["verify"], task_id="tsk_identity")
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        grant = self.cp.claim_task(task.task_id, child.agent_id, now=now)
        self.cp.set_agent_status(child.agent_id, "quarantined")
        before = self.cp.snapshot()
        with self.assertRaisesRegex(ValueError, "agent ID already exists"):
            self.cp.register_root(
                role="replacement", mission="No identity reuse",
                tools={"repo-read"}, permissions={"tier0"},
                max_depth=1, max_children=0, compute_budget=1,
                agent_id=child.agent_id,
            )
        with self.assertRaisesRegex(ValueError, "agent is not active"):
            self.cp.advance_task(task.task_id, child.agent_id, {},
                                 lease_generation=grant.lease_generation, now=now)
        self.assertEqual(self.cp.snapshot(), before)
        self.assertIs(self.cp.agents[child.agent_id], child)



    def test_child_expiry_cannot_exceed_parent_authority(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = now + timedelta(seconds=30)
        with patch("foundry_control_plane.utcnow", return_value=now):
            parent = self.cp.spawn_child(
                "agt_root", role="bounded", mission="Test expiry",
                tools={"repo-read"}, permissions={"tier0"},
                max_children=3, compute_budget=5, expires_at=end,
                agent_id="agt_expiring",
            )
            before = self.cp.snapshot()
            for expiry in (end + timedelta(seconds=1), now, now.replace(tzinfo=None)):
                with self.subTest(expiry=expiry):
                    with self.assertRaises(ValueError):
                        self.cp.spawn_child(
                            parent.agent_id, role="child", mission="Test expiry",
                            tools={"repo-read"}, permissions={"tier0"},
                            compute_budget=1, expires_at=expiry,
                        )
                    self.assertEqual(self.cp.snapshot(), before)
            inherited = self.cp.spawn_child(
                parent.agent_id, role="child", mission="Inherit expiry",
                tools={"repo-read"}, permissions={"tier0"}, compute_budget=1,
            )
            explicit = self.cp.spawn_child(
                parent.agent_id, role="child", mission="Shorter expiry",
                tools={"repo-read"}, permissions={"tier0"}, compute_budget=1,
                expires_at=end - timedelta(seconds=10),
            )
            self.assertEqual(inherited.expires_at, end)
            self.assertEqual(explicit.expires_at, end - timedelta(seconds=10))
        task = self.cp.submit_task(project_id="p", stages=["verify"])
        grant = self.cp.claim_task(task.task_id, inherited.agent_id, now=now)
        with self.assertRaises(ValueError):
            self.cp.advance_task(task.task_id, inherited.agent_id, {},
                                 lease_generation=grant.lease_generation, now=end)

    def test_expired_parent_cannot_spawn_even_without_child_expiry(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        end = now + timedelta(seconds=10)
        with patch("foundry_control_plane.utcnow", return_value=now):
            parent = self.cp.spawn_child(
                "agt_root", role="bounded", mission="Test expiry",
                tools={"repo-read"}, permissions={"tier0"}, max_children=1,
                compute_budget=5, expires_at=end,
            )
        before = self.cp.snapshot()
        with patch("foundry_control_plane.utcnow", return_value=end):
            with self.assertRaises(ValueError):
                self.cp.spawn_child(
                    parent.agent_id, role="child", mission="No expired parent",
                    tools={"repo-read"}, permissions={"tier0"}, compute_budget=1,
                )
        self.assertEqual(self.cp.snapshot(), before)


    def test_root_compute_budget_rejects_invalid_values_without_mutation(self):
        for invalid in (-1, -0.5, float("nan"), float("inf"),
                        float("-inf"), True, False, "10", None, 10 ** 400):
            with self.subTest(invalid=invalid):
                cp = FoundryControlPlane()
                before = cp.snapshot()
                with self.assertRaisesRegex(ValueError, "finite nonnegative"):
                    cp.register_root(
                        role="root", mission="Budget bound", tools=set(),
                        permissions=set(), max_depth=2, max_children=1,
                        compute_budget=invalid,
                    )
                self.assertEqual(cp.snapshot(), before)

    def test_child_compute_budget_rejects_invalid_values_without_mutation(self):
        for invalid in (-1, -0.5, float("nan"), float("inf"),
                        float("-inf"), True, False, "10", None, 10 ** 400):
            with self.subTest(invalid=invalid):
                self.setUp()
                before = self.cp.snapshot()
                with self.assertRaisesRegex(ValueError, "finite nonnegative"):
                    self.cp.spawn_child(
                        self.root.agent_id, role="child", mission="Budget bound",
                        tools=set(), permissions=set(), compute_budget=invalid,
                    )
                self.assertEqual(self.cp.snapshot(), before)

    def test_compute_budget_preserves_per_child_bound_and_zero(self):
        zero = self.cp.register_root(
            role="root", mission="Budget bound", tools=set(), permissions=set(),
            max_depth=1, max_children=1, compute_budget=0,
        )
        child = self.cp.spawn_child(
            zero.agent_id, role="child", mission="Budget bound",
            tools=set(), permissions=set(), compute_budget=0.0,
        )
        self.assertEqual(child.compute_budget, 0)
        for valid in (0, 0.25, 100, 100.0):
            with self.subTest(valid=valid):
                child = self.cp.spawn_child(
                    self.root.agent_id, role="child", mission="Budget bound",
                    tools=set(), permissions=set(), compute_budget=valid,
                )
                self.assertEqual(child.compute_budget, valid)
        before = self.cp.snapshot()
        with self.assertRaisesRegex(ValueError, "exceeds parent"):
            self.cp.spawn_child(
                self.root.agent_id, role="child", mission="Budget bound",
                tools=set(), permissions=set(), compute_budget=100.01,
            )
        self.assertEqual(self.cp.snapshot(), before)


    def test_inactive_ancestor_blocks_descendant_lease_and_spawn(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for revoked_index in (0, 1):
            for status in ("reserve", "quarantined", "retired"):
                with self.subTest(revoked_index=revoked_index, status=status):
                    self.setUp()
                    parent = self.cp.spawn_child(
                        self.root.agent_id, role="parent", mission="Delegate",
                        tools=set(), permissions=set(), max_children=2, compute_budget=10,
                    )
                    child = self.cp.spawn_child(
                        parent.agent_id, role="child", mission="Work",
                        tools=set(), permissions=set(), compute_budget=1,
                    )
                    task = self.cp.submit_task(project_id="p", stages=["verify"])
                    fresh = self.cp.submit_task(project_id="p", stages=["verify"])
                    grant = self.cp.claim_task(task.task_id, child.agent_id, now=now)
                    ancestor = (self.root, parent)[revoked_index]
                    self.cp.set_agent_status(ancestor.agent_id, status)
                    before = self.cp.snapshot()
                    self.assertNotIn(child.agent_id, [
                        agent["agent_id"] for agent in before["active_agents"]])
                    with self.assertRaises(ValueError):
                        self.cp.advance_task(task.task_id, child.agent_id, {},
                                             lease_generation=grant.lease_generation, now=now)
                    with self.assertRaises(ValueError):
                        self.cp.fail_task(task.task_id, child.agent_id, "revoked",
                                          lease_generation=grant.lease_generation, now=now)
                    with self.assertRaises(ValueError):
                        self.cp.claim_task(fresh.task_id, child.agent_id, now=now)
                    with self.assertRaises(ValueError):
                        self.cp.heartbeat(child.agent_id, now=now)
                    with self.assertRaises(ValueError):
                        self.cp.spawn_child(
                            parent.agent_id, role="another", mission="Refuse",
                            tools=set(), permissions=set(), compute_budget=1,
                        )
                    self.assertEqual(self.cp.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
