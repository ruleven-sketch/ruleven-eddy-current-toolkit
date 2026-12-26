#!/usr/bin/env python3
"""
Ruleven Eddy-Current Conductivity Engineering Toolkit
=====================================================

Zero-dependency Python 3 utilities for non-ferromagnetic metal eddy-current
electrical conductivity calculations and routine working-block verification:

1. Exact unit conversion among %IACS, MS/m, Ohm*mm^2/m, and uOhm*cm (20 degC IACS basis)
2. Standard eddy-current depth of penetration (skin depth delta and 3*delta)
3. Linear 20 degC temperature reference normalization helper
4. Working reference block routine verification metrics (median Xm, relative
   indication error delta_rel, and short-term repeatability R) following
   Ruleven Q/RLV 001-2026 A/1 formulas.

Scope notice:
- Unit conversions and skin-depth formulas are analytical engineering tools.
- They do not replace applicable inspection procedures, representative sample
  validation, or accredited laboratory calibration.

Official documentation: https://ruleven.com/en/downloads/
"""

import argparse
import json
import math
import statistics
import sys
from typing import Dict, Iterable, List, Optional, Sequence

MU0 = 4.0 * math.pi * 1e-7  # H/m, permeability of free space
IACS_100_MS_M = 58.0  # 100 %IACS = 58.0 MS/m at 20 degC reference basis
C_SERIES_FREQS_KHZ = (60.0, 120.0, 240.0, 480.0)


def convert_conductivity(value: float, unit: str) -> Dict[str, float]:
    """Convert electrical conductivity/resistivity among %IACS, MS/m, Ohm*mm^2/m, and uOhm*cm.

    Relationships at the 20 degC IACS reference basis:
      - sigma (MS/m) = 0.58 * p (%IACS)
      - rho (Ohm*mm^2/m) = 1 / sigma (MS/m)
      - rho (uOhm*cm) = 100 / sigma (MS/m)
    """
    if value <= 0:
        raise ValueError("Input value must be strictly positive.")

    norm_unit = unit.strip().lower()
    if norm_unit in ("iacs", "%iacs", "percent_iacs"):
        sigma_ms_m = 0.58 * value
    elif norm_unit in ("ms/m", "msm", "ms_m"):
        sigma_ms_m = value
    elif norm_unit in ("ohm*mm2/m", "ohm-mm2/m", "ohm_mm2_m"):
        sigma_ms_m = 1.0 / value
    elif norm_unit in ("uohm*cm", "uohm-cm", "uohm_cm", "microohm-cm"):
        sigma_ms_m = 100.0 / value
    else:
        raise ValueError(
            "Unsupported unit '{0}'. Use one of: %IACS, MS/m, ohm-mm2/m, uohm-cm.".format(unit)
        )

    pct_iacs = sigma_ms_m / 0.58
    rho_ohm_mm2_m = 1.0 / sigma_ms_m
    rho_uohm_cm = 100.0 / sigma_ms_m

    return {
        "ms_m": sigma_ms_m,
        "percent_iacs": pct_iacs,
        "ohm_mm2_m": rho_ohm_mm2_m,
        "uohm_cm": rho_uohm_cm,
    }


def skin_depth_mm(freq_khz: float, sigma_ms_m: float, mu_r: float = 1.0) -> Dict[str, float]:
    """Compute standard depth of penetration delta and 3*delta (mm) for an ideal planar conductor.

    Formula: delta = 1 / sqrt(pi * f * mu * sigma)
    where f is in Hz, mu = mu_r * 4*pi*1e-7 H/m, and sigma is in S/m.

    Note: 3*delta represents ~5% of surface eddy-current density amplitude in an ideal
    semi-infinite conductor model. It is an estimation scale and does NOT by itself
    guarantee meter accuracy on thin sheets without representative sample checks.
    """
    if freq_khz <= 0 or sigma_ms_m <= 0 or mu_r <= 0:
        raise ValueError("freq_khz, sigma_ms_m, and mu_r must be strictly positive.")

    f_hz = freq_khz * 1e3
    sigma_s_m = sigma_ms_m * 1e6
    mu = mu_r * MU0
    delta_m = 1.0 / math.sqrt(math.pi * f_hz * mu * sigma_s_m)
    delta_mm = delta_m * 1e3

    return {
        "freq_khz": freq_khz,
        "sigma_ms_m": sigma_ms_m,
        "mu_r": mu_r,
        "delta_1_mm": delta_mm,
        "delta_3_mm": 3.0 * delta_mm,
    }


def normalize_to_20c(
    sigma_at_t: float,
    temp_c: float,
    alpha_per_c: float,
    ref_temp_c: float = 20.0,
) -> Dict[str, float]:
    """Linearly normalize a measured conductivity at temp_c to ref_temp_c (default 20 degC).

    Using linear resistivity temperature coefficient alpha (1/degC):
      rho(T) = rho(T_ref) * [1 + alpha * (T - T_ref)]
      sigma(T_ref) = sigma(T) * [1 + alpha * (T - T_ref)]

    Note: Verify the applicable alloy temperature coefficient alpha and record the
    actual measured test temperature alongside normalized values.
    """
    if sigma_at_t <= 0:
        raise ValueError("sigma_at_t must be strictly positive.")
    factor = 1.0 + alpha_per_c * (temp_c - ref_temp_c)
    if factor <= 0:
        raise ValueError("Invalid temperature/alpha combination produced non-positive factor.")

    sigma_ref = sigma_at_t * factor
    drift_pct = ((sigma_at_t - sigma_ref) / sigma_ref) * 100.0
    return {
        "measured_value": sigma_at_t,
        "temp_c": temp_c,
        "ref_temp_c": ref_temp_c,
        "alpha_per_c": alpha_per_c,
        "normalized_value": sigma_ref,
        "uncompensated_drift_pct": drift_pct,
    }


def evaluate_block_check(
    assigned_xs: float,
    indication_readings: Sequence[float],
    repeatability_readings: Sequence[float] = (),
) -> Dict[str, object]:
    """Evaluate routine working-block check metrics per Ruleven Q/RLV 001-2026 A/1.

    - Median Xm: median of 5-10 consecutive readings (average of two middle sorted values if even).
    - Relative indication error: delta_rel (%) = (Xm - Xs) / Xs * 100
    - Short-term repeatability (optional, 10 readings on mid-range block):
      R (%) = (Xmax - Xmin) / Xs * 100
    """
    if assigned_xs <= 0:
        raise ValueError("Assigned value Xs must be strictly positive.")
    if len(indication_readings) < 5:
        raise ValueError("At least 5 consecutive readings are required for indication error check.")

    xm = statistics.median(indication_readings)
    rel_error_pct = ((xm - assigned_xs) / assigned_xs) * 100.0

    result: Dict[str, object] = {
        "assigned_xs": assigned_xs,
        "indication_count": len(indication_readings),
        "median_xm": xm,
        "relative_indication_error_pct": rel_error_pct,
        "within_0_5_pct_std_condition": abs(rel_error_pct) <= 0.5,
        "within_1_0_pct_field_range": abs(rel_error_pct) <= 1.0,
    }

    if repeatability_readings:
        if len(repeatability_readings) < 2:
            raise ValueError("Repeatability check requires at least 2 readings (10 recommended).")
        r_pct = ((max(repeatability_readings) - min(repeatability_readings)) / assigned_xs) * 100.0
        result.update(
            {
                "repeatability_count": len(repeatability_readings),
                "repeatability_r_pct": r_pct,
                "within_0_2_pct_repeatability": r_pct <= 0.2,
            }
        )

    return result


def _parse_float_list(raw: str) -> List[float]:
    return [float(part.strip()) for part in raw.split(",") if part.strip()]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ruleven_ec_tools.py",
        description="Ruleven Eddy-Current Conductivity Engineering Toolkit (https://ruleven.com/en/)",
    )
    sub = parser.add_subparsers(dest="command")
    sub.required = True

    p_conv = sub.add_parser("convert", help="Convert between %IACS, MS/m, ohm-mm2/m, and uohm-cm")
    p_conv.add_argument("value", type=float, help="Numeric conductivity or resistivity value")
    p_conv.add_argument("unit", help="Unit: %%IACS | MS/m | ohm-mm2/m | uohm-cm")
    p_conv.add_argument("--json", action="store_true", help="Emit JSON output")

    p_skin = sub.add_parser("skin-depth", help="Calculate skin depth delta and 3*delta (mm)")
    p_skin.add_argument("--sigma", type=float, required=True, help="Assumed conductivity in MS/m")
    p_skin.add_argument(
        "--freq",
        type=float,
        nargs="+",
        default=list(C_SERIES_FREQS_KHZ),
        help="Frequencies in kHz (default: 60 120 240 480)",
    )
    p_skin.add_argument("--mu-r", type=float, default=1.0, help="Relative permeability (default: 1.0)")
    p_skin.add_argument("--json", action="store_true", help="Emit JSON output")

    p_temp = sub.add_parser("temp-norm", help="Normalize conductivity at temp T to 20 degC reference")
    p_temp.add_argument("--sigma", type=float, required=True, help="Measured conductivity (MS/m or %%IACS)")
    p_temp.add_argument("--temp", type=float, required=True, help="Measured part temperature (degC)")
    p_temp.add_argument(
        "--alpha",
        type=float,
        required=True,
        help="Material temperature coefficient alpha in 1/degC (e.g., 0.0039)",
    )
    p_temp.add_argument("--ref-temp", type=float, default=20.0, help="Reference temp in degC (default: 20.0)")
    p_temp.add_argument("--json", action="store_true", help="Emit JSON output")

    p_blk = sub.add_parser("block-check", help="Evaluate working-block check (Q/RLV 001-2026 A/1)")
    p_blk.add_argument("--xs", type=float, required=True, help="Assigned block conductivity value Xs")
    p_blk.add_argument(
        "--readings",
        required=True,
        help="Comma-separated 5-10 consecutive readings (e.g., 19.20,19.18,19.22,19.19,19.21)",
    )
    p_blk.add_argument(
        "--repeat-readings",
        default="",
        help="Optional comma-separated 10 consecutive readings for repeatability R",
    )
    p_blk.add_argument("--json", action="store_true", help="Emit JSON output")

    return parser


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.command == "convert":
        res = convert_conductivity(args.value, args.unit)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print("20 degC IACS Reference Unit Conversion")
            print("  Conductivity (MS/m)       : {0:.4f}".format(res["ms_m"]))
            print("  Relative (%IACS)          : {0:.4f}".format(res["percent_iacs"]))
            print("  Resistivity (Ohm*mm^2/m)  : {0:.8f}".format(res["ohm_mm2_m"]))
            print("  Resistivity (uOhm*cm)     : {0:.6f}".format(res["uohm_cm"]))
        return 0

    if args.command == "skin-depth":
        rows = [skin_depth_mm(f, args.sigma, args.mu_r) for f in args.freq]
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            print(
                "Standard Skin Depth (sigma = {0:.4g} MS/m, mu_r = {1:.3g})".format(
                    args.sigma, args.mu_r
                )
            )
            print("  Freq (kHz) |   1*delta (mm) |   3*delta (mm)")
            print("  -----------+----------------+---------------")
            for row in rows:
                print(
                    "  {0:10.1f} | {1:14.3f} | {2:13.3f}".format(
                        row["freq_khz"], row["delta_1_mm"], row["delta_3_mm"]
                    )
                )
            print("Note: Validate thin parts on representative samples; 3*delta is a theoretical scale only.")
        return 0

    if args.command == "temp-norm":
        res = normalize_to_20c(args.sigma, args.temp, args.alpha, args.ref_temp)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print("Linear Temperature Normalization (Ref: {0:.1f} degC)".format(res["ref_temp_c"]))
            print("  Measured value at {0:.2f} degC : {1:.4f}".format(res["temp_c"], res["measured_value"]))
            print("  Normalized to {0:.1f} degC     : {1:.4f}".format(res["ref_temp_c"], res["normalized_value"]))
            print("  Uncompensated drift          : {0:+.2f}%".format(res["uncompensated_drift_pct"]))
        return 0

    if args.command == "block-check":
        ind_readings = _parse_float_list(args.readings)
        rep_readings = _parse_float_list(args.repeat_readings) if args.repeat_readings else []
        res = evaluate_block_check(args.xs, ind_readings, rep_readings)
        if args.json:
            print(json.dumps(res, indent=2))
        else:
            print("Working Reference Block Check (Q/RLV 001-2026 A/1)")
            print("  Assigned value Xs           : {0:.4f}".format(res["assigned_xs"]))
            print("  Median Xm (n={0})            : {1:.4f}".format(res["indication_count"], res["median_xm"]))
            print("  Relative error delta        : {0:+.3f}%".format(res["relative_indication_error_pct"]))
            print(
                "  Within +/-0.5% (20C+/-1C)   : {0}".format(
                    "PASS" if res["within_0_5_pct_std_condition"] else "OUT OF LIMIT"
                )
            )
            if "repeatability_r_pct" in res:
                print(
                    "  Repeatability R (n={0})     : {1:.3f}% ({2})".format(
                        res["repeatability_count"],
                        res["repeatability_r_pct"],
                        "PASS (<=0.2%)" if res["within_0_2_pct_repeatability"] else "OUT OF LIMIT",
                    )
                )
        return 0

    return 1


if __name__ == "__main__":
    sys.exit(main())
