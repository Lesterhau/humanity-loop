#!/usr/bin/env python3
import unittest

from psychological_maintenance_capacity import DEFAULT_SCENARIOS, Tier, model


class PsychologicalMaintenanceCapacityTests(unittest.TestCase):
    def test_base_population_math(self):
        out = model(1_000_000, DEFAULT_SCENARIOS["base"], 1000)
        self.assertEqual(out["population"], 1_000_000)
        self.assertGreater(out["annual_cost_usd"], 0)
        self.assertGreater(out["nonspecialist_fte"], 0)
        self.assertGreater(out["specialist_fte"], 0)

    def test_linear_scaling(self):
        a = model(100_000, DEFAULT_SCENARIOS["base"])
        b = model(1_000_000, DEFAULT_SCENARIOS["base"])
        self.assertAlmostEqual(b["annual_cost_usd"], a["annual_cost_usd"] * 10)
        self.assertAlmostEqual(b["nonspecialist_fte"], a["nonspecialist_fte"] * 10)
        self.assertAlmostEqual(b["specialist_fte"], a["specialist_fte"] * 10)
        self.assertAlmostEqual(b["annual_cost_per_capita_usd"], a["annual_cost_per_capita_usd"])

    def test_invalid_participation_rejected(self):
        with self.assertRaises(ValueError):
            model(1000, [Tier("bad", 1.1, 1, 0, 0)])

    def test_overlapping_rates_rejected(self):
        with self.assertRaises(ValueError):
            model(1000, [
                Tier("a", .7, 1, 0, 0),
                Tier("b", .5, 1, 0, 0),
            ])

    def test_negative_inputs_rejected(self):
        with self.assertRaises(ValueError):
            model(1000, [Tier("bad", .1, -1, 0, 0)])


    def test_nonnumeric_and_nonfinite_model_scalars_rejected(self):
        for invalid in (float("nan"), float("inf"), float("-inf"), "1000", True, 10**1000):
            with self.subTest(value=type(invalid).__name__, field="population"):
                with self.assertRaises(ValueError):
                    model(invalid, DEFAULT_SCENARIOS["base"])
            with self.subTest(value=type(invalid).__name__, field="hours"):
                with self.assertRaises(ValueError):
                    model(1000, DEFAULT_SCENARIOS["base"], invalid)

    def test_nonnumeric_and_nonfinite_tier_fields_rejected(self):
        for index in range(4):
            for invalid in (float("nan"), float("inf"), float("-inf"), "1", True):
                inputs = [0.1, 10.0, 1.0, 1.0]
                inputs[index] = invalid
                with self.subTest(field=index, value=invalid):
                    with self.assertRaises(ValueError):
                        model(1000, [Tier("bad", *inputs)])

    def test_single_use_iterable_preserves_all_validated_tiers(self):
        expected = model(1000, DEFAULT_SCENARIOS["base"])
        self.assertEqual(model(1000, iter(DEFAULT_SCENARIOS["base"])), expected)
        with self.assertRaises(ValueError):
            model(1000, iter([Tier("a", .7, 1, 0, 0), Tier("b", .5, 1, 0, 0)]))

    def test_finite_inputs_that_overflow_computed_capacity_rejected(self):
        with self.assertRaises(ValueError):
            model(1e308, [Tier("overflow", .5, 10.0, 1.0, 1.0)])
        with self.assertRaises(ValueError):
            model(1000, [Tier("overflow", .5, 1.0, 1.0, 1.0)], 5e-324)
        with self.assertRaises(ValueError):
            model(1.0, [
                Tier("a", .5, 1.7e308, 1e308, 1e308),
                Tier("b", .5, 1.7e308, 1e308, 1e308),
            ], .1)


if __name__ == "__main__":
    unittest.main()
