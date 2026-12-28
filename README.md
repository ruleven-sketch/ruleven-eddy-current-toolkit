# Ruleven Eddy-Current Conductivity Toolkit

**Languages:** **English** · [Deutsch](README.de.md) · [简体中文](README.zh-CN.md)

Open-source engineering utilities and field verification templates for **eddy-current electrical conductivity testing of non-ferromagnetic metals** (aluminum, copper, and titanium alloys), maintained by **[Ruleven](https://ruleven.com/en/)**.

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Python 3.6+](https://img.shields.io/badge/Python-3.6%2B-blue.svg)](python/ruleven_ec_tools.py)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25656668.svg)](https://doi.org/10.5281/zenodo.25656668)
[![Docs: ruleven.com](https://img.shields.io/badge/Docs-ruleven.com%2Fen%2F-E60000.svg)](https://ruleven.com/en/downloads/)

---

## What Is Included

| Path | Description |
| --- | --- |
| [`python/ruleven_ec_tools.py`](python/ruleven_ec_tools.py) | Zero-dependency Python 3 library & CLI for unit conversion (`%IACS ↔ MS/m ↔ Ω·mm²/m ↔ μΩ·cm`), standard skin-depth calculation (`δ` / `3δ` across 60–480 kHz), linear 20 °C temperature normalization, and working-block verification (`Q/RLV 001-2026 A/1`). |
| [`python/test_ruleven_ec_tools.py`](python/test_ruleven_ec_tools.py) | Automated unit tests validating all analytical and metrology formulas. |
| [`templates/working_block_check_template.csv`](templates/working_block_check_template.csv) | Formula-free, recording-only blank CSV worksheet (UTF-8, locale-safe across US/EU spreadsheet tools and Python/LIMS pipelines) separating 5-reading routine checks, 5–10 reading indication error checks, and 10-reading repeatability checks (`Q/RLV 001-2026 A/1`). |
| [`templates/working_block_check_template.xlsx`](templates/working_block_check_template.xlsx) | Native Excel / LibreOffice workbook with automated `Xm`, `δ_rel`, and separate 10-reading `R` formulas (plus an illustrative `Worked_Example_Demo` tab for formula verification). |
| [`templates/field_measurement_log_template.csv`](templates/field_measurement_log_template.csv) | Structured shop-floor audit log designed to pair with offline USB Type-C conductivity meter exports. |

---

## Quick Start (Python CLI)

No external packages required — runs on standard Python 3.

### 1. Convert `%IACS`, `MS/m`, and Resistivity (20 °C Reference Basis)
```bash
python3 python/ruleven_ec_tools.py convert 100 %IACS
python3 python/ruleven_ec_tools.py convert 19.2 MS/m
python3 python/ruleven_ec_tools.py convert 0.02 ohm-mm2/m
```
Equations used (20 °C IACS reference basis):
- $\sigma\,(\text{MS/m}) = 0.58 \times p\,(\%\text{IACS})$
- $\rho\,(\Omega\cdot\text{mm}^2/\text{m}) = 1 / \sigma$
- $\rho\,(\mu\Omega\cdot\text{cm}) = 100 / \sigma$

> **Note:** Unit conversion changes units only. Always verify the original temperature basis and applicable test method (e.g., eddy-current vs. DC resistivity).

### 2. Estimate Standard Eddy-Current Skin Depth (`60 / 120 / 240 / 480 kHz`)
```bash
python3 python/ruleven_ec_tools.py skin-depth --sigma 19.2
python3 python/ruleven_ec_tools.py skin-depth --sigma 58.0 --freq 60 120 240 480
```
Formula used for an ideal thick, uniform planar conductor ($\mu_r \approx 1$):
$$\delta = \frac{1}{\sqrt{\pi f \mu \sigma}}$$

| Illustrative Conductivity | 60 kHz (`δ / 3δ`, mm) | 120 kHz (`δ / 3δ`, mm) | 240 kHz (`δ / 3δ`, mm) | 480 kHz (`δ / 3δ`, mm) |
| --- | --- | --- | --- | --- |
| **58.0 MS/m** (~100 %IACS) | `0.27 / 0.81` | `0.19 / 0.57` | `0.14 / 0.41` | `0.10 / 0.29` |
| **19.2 MS/m** (~33.1 %IACS) | `0.47 / 1.41` | `0.33 / 1.00` | `0.23 / 0.70` | `0.17 / 0.50` |
| **0.58 MS/m** (~1.0 %IACS) | `2.70 / 8.10` | `1.91 / 5.73` | `1.35 / 4.05` | `0.95 / 2.86` |

> **Engineering Boundary:** The `3δ` depth (~5% current density amplitude in an ideal semi-infinite model) is an initial estimation scale only. It does **not** directly quantify meter error or establish a universal minimum sheet thickness without representative sample checks controlling backing, edge distance, and probe face diameter.

### 3. Normalize Field Readings to 20 °C Reference
```bash
python3 python/ruleven_ec_tools.py temp-norm --sigma 31.39 --temp 34.0 --alpha 0.0039
```

### 4. Evaluate Routine Working-Block Verification (`Q/RLV 001-2026 A/1`)
```bash
python3 python/ruleven_ec_tools.py block-check \
  --xs 19.20 \
  --readings 19.18,19.21,19.20,19.19,19.22 \
  --repeat-readings 19.19,19.20,19.21,19.20,19.19,19.20,19.21,19.20,19.19,19.20
```
Implements the Ruleven routine block check definitions:
- **Median** $X_m$: median of 5–10 consecutive readings
- **Relative Indication Error**: $\delta_{\text{rel}} = \frac{X_m - X_s}{X_s} \times 100\%$
- **Short-Term Repeatability**: $R = \frac{X_{\max} - X_{\min}}{X_s} \times 100\%$ (10 consecutive readings on the mid-range block)

### Run Unit Tests
```bash
python3 -m unittest discover -s python -v
```

---

## Scope & Compliance Boundaries

- Applicable to **non-ferromagnetic metals** (such as aluminum, copper, and titanium alloys). Ferromagnetic steels are excluded due to magnetic permeability effects.
- **Routine working-block checks do not replace accredited third-party laboratory calibration.**
- **Eddy-current conductivity alone does not independently certify alloy composition, hardness, tensile strength, crack absence, or airworthiness release.** Follow applicable customer specifications and test methods (e.g., ASTM E1004-23, GB/T 35392-2017, GB/T 12966-2022, GB/T 32791-2016).
- Lift-off compensation applies to validated uniform **non-conductive** coatings or stable gaps (verified up to 0.5 mm on Ruleven C Series); conductive metallic coatings (e.g., tin, nickel, cladding) require separate validation.

---

## Related Open Technical Resources

- **Companion Technical Note PDF (Zenodo Open Access · DOI `10.5281/zenodo.25656668`)**: [doi.org/10.5281/zenodo.25656668](https://doi.org/10.5281/zenodo.25656668)
- **Ruleven C Series Platform (C1 / C2 / C3, 60–480 kHz)**: [ruleven.com/en/products/](https://ruleven.com/en/products/)
- **Open PDF Manuals, Field Guides & Enterprise Standard (`Q/RLV 001-2026`)**: [ruleven.com/en/downloads/](https://ruleven.com/en/downloads/)
- **Skin Depth & Frequency Selection Guide**: [ruleven.com/en/insights/frequency-and-skin-depth-selection/](https://ruleven.com/en/insights/frequency-and-skin-depth-selection/)
- **Lift-Off & 20 °C Temperature Error Control**: [ruleven.com/en/insights/liftoff-and-thermal-error-control/](https://ruleven.com/en/insights/liftoff-and-thermal-error-control/)
- **Aluminum Heat-Treatment Verification Notes**: [ruleven.com/en/insights/aluminum-heat-treatment-verification/](https://ruleven.com/en/insights/aluminum-heat-treatment-verification/)
- **Technical Support**: `service@ruleven.com` · **Sales & Sample Evaluation**: `sales@ruleven.com`
