#!/usr/bin/env python3
"""Deterministic verification tests for environmental_break_even.py."""
import contextlib
import io
import json
import unittest
from unittest.mock import patch

from environmental_break_even import HORIZONS, marginal_carbon_roi, recommendation, simulate, main


def fixed_cfg(daily_kwh=5.0, kg_per_kwh=1.0, daily_benefit=20.0, initial_debt=150.0):
    return {
        "daily_kwh": daily_kwh,
        "kg_co2e_per_kwh": kg_per_kwh,
        "liters_water_per_kwh": 0.0,
        "daily_gross_carbon_benefit_kg": daily_benefit,
        "benefit_scale_elasticity": 1.0,
        "attribution": 1.0,
        "evidence_quality": 1.0,
        "additionality": 1.0,
        "durability": 1.0,
        "initial_carbon_debt_kg": initial_debt,
    }


class BreakEvenTests(unittest.TestCase):
    def test_known_payback_is_exactly_ten_days(self):
        out = simulate(fixed_cfg(), n=32, seed=7)
        self.assertEqual(out["median_payback_days"], 10.0)
        self.assertEqual(out["never_payback_probability"], 0.0)
        for horizon in HORIZONS:
            self.assertEqual(out["payback_probability"][horizon], 1.0)

    def test_never_payback_when_benefit_below_cost(self):
        out = simulate(fixed_cfg(daily_kwh=5.0, kg_per_kwh=1.0, daily_benefit=4.0), n=32, seed=7)
        self.assertIsNone(out["median_payback_days"])
        self.assertEqual(out["never_payback_probability"], 1.0)
        for horizon in HORIZONS:
            self.assertEqual(out["payback_probability"][horizon], 0.0)

    def test_task_model_usage_and_agent_growth_are_supported(self):
        cfg = fixed_cfg(daily_kwh=1.0)
        cfg.pop("daily_kwh")
        cfg["task_usage"] = {
            "tasks_per_day": 100,
            "kwh_per_task": 0.01,
            "model_energy_multiplier": 1.2,
            "avoided_compute_fraction": 0.25,
        }
        cfg["agent_growth"] = {"initial_agents": 2, "daily_rate": 0.001}
        out = simulate(cfg, n=16, seed=3)
        self.assertGreater(out["annual_task_volume"]["median"], 0)
        self.assertGreater(out["annual_energy_kwh"]["median"], 0)
        self.assertIn("10y", out["cumulative_footprint"])
        self.assertIn("water_use_liters", out["cumulative_footprint"]["1y"])

    def test_non_fungibility_is_explicit(self):
        out = simulate(fixed_cfg(), n=8, seed=1)
        self.assertIn("separate decision dimensions", out["non_fungibility_note"])

    def test_marginal_roi_and_recommendation_thresholds(self):
        def result(p, cost=100.0, benefit=100.0):
            return {
                "payback_probability": {"1y": p},
                "annual_carbon_cost_kg": {"median": cost},
                "annual_attributable_carbon_benefit_kg": {"median": benefit},
            }
        base = result(0.50, 100, 100)
        scale = result(0.60, 110, 125)
        hold = result(0.50, 110, 109)
        reallocate = result(0.40, 120, 105)
        self.assertGreater(marginal_carbon_roi(base, scale), 1.0)
        self.assertEqual(recommendation(base, scale), "SCALE")
        self.assertEqual(recommendation(base, hold), "HOLD")
        self.assertEqual(recommendation(base, reallocate), "REALLOCATE")


    def test_zero_marginal_carbon_cost_is_not_infinite_roi_or_scale_authority(self):
        # Positive modeled scale benefit, zero carbon intensity, finite water use.
        cfg = fixed_cfg(kg_per_kwh=0.0, daily_benefit=0.5, initial_debt=200.0)
        cfg["liters_water_per_kwh"] = 2.0
        base = simulate(cfg, n=8, seed=1)
        expanded = simulate(cfg, n=8, seed=1, scale=2.0)
        self.assertGreater(expanded["annual_attributable_carbon_benefit_kg"]["median"],
                           base["annual_attributable_carbon_benefit_kg"]["median"])
        self.assertEqual(base["payback_probability"]["1y"], 0.0)
        self.assertEqual(expanded["payback_probability"]["1y"], 1.0)
        self.assertIsNone(marginal_carbon_roi(base, expanded))
        self.assertEqual(recommendation(base, expanded), "HOLD")
        self._assert_cli_undefined_roi(cfg, expect_water=True)

    def test_zero_benefit_and_zero_cost_has_no_roi_or_reallocation_basis(self):
        cfg = fixed_cfg(daily_kwh=0.0, daily_benefit=0.0, initial_debt=0.0)
        base = simulate(cfg, n=8, seed=1)
        expanded = simulate(cfg, n=8, seed=1, scale=2.0)
        self.assertIsNone(marginal_carbon_roi(base, expanded))
        self.assertEqual(recommendation(base, expanded), "HOLD")
        self._assert_cli_undefined_roi(cfg)

    def test_undefined_roi_preserves_payback_deterioration_signal(self):
        def result(p, cost, benefit):
            return {
                "payback_probability": {"1y": p},
                "annual_carbon_cost_kg": {"median": cost},
                "annual_attributable_carbon_benefit_kg": {"median": benefit},
            }
        base = result(0.80, 100.0, 150.0)
        expanded = result(0.50, 90.0, 80.0)
        self.assertIsNone(marginal_carbon_roi(base, expanded))
        self.assertEqual(recommendation(base, expanded), "REALLOCATE")

    def _assert_cli_undefined_roi(self, cfg, expect_water=False):
        stream = io.StringIO()
        with (
            patch("sys.argv", ["environmental_break_even.py", "fictional.json", "--samples", "8"]),
            patch("pathlib.Path.read_text", return_value=json.dumps(cfg)),
            contextlib.redirect_stdout(stream),
        ):
            main()
        report = json.loads(stream.getvalue())
        for scale in ("1.1", "1.5", "2.0"):
            run = report["runs"][scale]
            self.assertIsNone(run["marginal_carbon_roi_vs_base"])
            self.assertEqual(run["recommendation_vs_base"], "HOLD")
            if expect_water:
                self.assertGreater(run["marginal_water_delta_liters_vs_base"], 0.0)


if __name__ == "__main__":
    unittest.main()
