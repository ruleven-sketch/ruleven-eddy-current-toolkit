import math
import unittest

from ruleven_ec_tools import (
    convert_conductivity,
    evaluate_block_check,
    normalize_to_20c,
    skin_depth_mm,
)


class TestRulevenEcTools(unittest.TestCase):
    def test_unit_conversion_100_iacs(self):
        res = convert_conductivity(100.0, "%IACS")
        self.assertAlmostEqual(res["ms_m"], 58.0, places=6)
        self.assertAlmostEqual(res["percent_iacs"], 100.0, places=6)
        self.assertAlmostEqual(res["ohm_mm2_m"], 1.0 / 58.0, places=8)
        self.assertAlmostEqual(res["uohm_cm"], 100.0 / 58.0, places=6)

    def test_unit_conversion_reverse_resistivity(self):
        res = convert_conductivity(0.02, "ohm-mm2/m")
        self.assertAlmostEqual(res["ms_m"], 50.0, places=6)
        self.assertAlmostEqual(res["percent_iacs"], 50.0 / 0.58, places=4)

    def test_skin_depth_reference_points(self):
        # 19.2 MS/m at 60 kHz -> ~0.469 mm (3*delta ~1.41 mm)
        r60 = skin_depth_mm(60.0, 19.2)
        self.assertAlmostEqual(r60["delta_1_mm"], 0.47, places=2)
        self.assertAlmostEqual(r60["delta_3_mm"], 1.41, places=2)
        # 19.2 MS/m at 480 kHz -> ~0.166 mm (3*delta ~0.50 mm)
        r480 = skin_depth_mm(480.0, 19.2)
        self.assertAlmostEqual(r480["delta_1_mm"], 0.17, places=2)
        self.assertAlmostEqual(r480["delta_3_mm"], 0.50, places=2)
        # Ratio 480/60 = 8 -> skin depth scales by 1/sqrt(8)
        self.assertAlmostEqual(r480["delta_1_mm"] / r60["delta_1_mm"], 1.0 / math.sqrt(8.0), places=6)

    def test_temp_normalization(self):
        # At 34 C with alpha=0.0039/C, factor = 1 + 0.0039 * 14 = 1.0546
        sigma_20 = 33.10
        sigma_34 = sigma_20 / 1.0546
        res = normalize_to_20c(sigma_34, 34.0, 0.0039)
        self.assertAlmostEqual(res["normalized_value"], 33.10, places=4)
        self.assertLess(res["uncompensated_drift_pct"], -5.0)

    def test_working_block_check_pass_and_fail(self):
        res = evaluate_block_check(
            assigned_xs=19.20,
            indication_readings=[19.18, 19.21, 19.20, 19.19, 19.22],
            repeatability_readings=[19.19, 19.20, 19.21, 19.20, 19.19, 19.20, 19.21, 19.20, 19.19, 19.20],
        )
        self.assertAlmostEqual(res["median_xm"], 19.20, places=6)
        self.assertAlmostEqual(res["relative_indication_error_pct"], 0.0, places=6)
        self.assertTrue(res["within_0_5_pct_std_condition"])
        self.assertAlmostEqual(res["repeatability_r_pct"], (0.02 / 19.20) * 100.0, places=6)
        self.assertTrue(res["within_0_2_pct_repeatability"])


if __name__ == "__main__":
    unittest.main()
