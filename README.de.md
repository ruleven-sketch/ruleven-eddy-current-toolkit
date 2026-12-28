# Ruleven Wirbelstrom-Leitfähigkeits-Toolkit

**Sprachen:** [English](README.md) · **Deutsch** · [简体中文](README.zh-CN.md)

Open-Source-Hilfsprogramme und Prüfvorlagen für die **zerstörungsfreie Wirbelstrom-Leitfähigkeitsmessung an nicht ferromagnetischen Metallen** (Aluminium-, Kupfer- und Titanlegierungen), gepflegt von **[Ruleven](https://ruleven.com/de/)**.

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Python 3.6+](https://img.shields.io/badge/Python-3.6%2B-blue.svg)](python/ruleven_ec_tools.py)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25656668.svg)](https://doi.org/10.5281/zenodo.25656668)
[![Docs: ruleven.com/de/](https://img.shields.io/badge/Doku-ruleven.com%2Fde%2F-E60000.svg)](https://ruleven.com/de/downloads/)

---

## Inhalt des Repositories

| Pfad | Beschreibung |
| --- | --- |
| [`python/ruleven_ec_tools.py`](python/ruleven_ec_tools.py) | Abhängigkeitsfreie Python-3-Bibliothek & CLI für Einheitenumrechnung (`% IACS ↔ MS/m ↔ Ω·mm²/m ↔ μΩ·cm`), Standard-Eindringtiefe (`δ` / `3δ` für 60–480 kHz), lineare 20-°C-Temperaturnormierung sowie routinemäßige Arbeitsreferenzblock-Kontrollen (`Q/RLV 001-2026 A/1`). |
| [`python/test_ruleven_ec_tools.py`](python/test_ruleven_ec_tools.py) | Automatisierte Unit-Tests zur Verifizierung sämtlicher Berechnungsformeln. |
| [`templates/working_block_check_template.csv`](templates/working_block_check_template.csv) | Formelfreies, reines Aufzeichnungs-Leerformular (UTF-8, gebietsschema-neutral für DACH/US-Tabellenkalkulationen und Python/LIMS-Pipelines) mit getrennten Zeilen für 5-fach-Routinekontrolle, Abweichungsprüfung und 10-fach-Wiederholpräzision (`Q/RLV 001-2026 A/1`). |
| [`templates/working_block_check_template.xlsx`](templates/working_block_check_template.xlsx) | Native Excel-/LibreOffice-Arbeitsmappe mit automatischer Berechnung von `Xm`, `δ_rel` und getrennter 10-Messwert-Wiederholpräzision `R` (inkl. Beispielblatt `Worked_Example_Demo`). |
| [`templates/field_measurement_log_template.csv`](templates/field_measurement_log_template.csv) | Strukturiertes Prüfprotokoll für die Fertigung zur Kombination mit Offline-USB-Typ-C-Messdatenexporten. |

---

## Schnellstart (Python CLI)

Keine externen Pakete erforderlich — läuft direkt mit Standard-Python 3.

### 1. Umrechnung von `% IACS`, `MS/m` und spezifischem Widerstand (20-°C-Bezug)
```bash
python3 python/ruleven_ec_tools.py convert 100 %IACS
python3 python/ruleven_ec_tools.py convert 58.58 MS/m
python3 python/ruleven_ec_tools.py convert 0.02 ohm-mm2/m
```
Verwendete Beziehungen (20-°C-IACS-Referenzbasis, `100 % IACS = 58,0 MS/m`):
- $\sigma\,(\text{MS/m}) = 0{,}58 \times p\,(\%\,\text{IACS})$
- $\rho\,(\Omega\cdot\text{mm}^2/\text{m}) = 1 / \sigma$
- $\rho\,(\mu\Omega\cdot\text{cm}) = 100 / \sigma$

> **Online ohne Anmeldung:** Interaktiver deutschsprachiger Umrechner mit Komma-Eingabe unter [ruleven.com/de/insights/alloy-conductivity-reference/#converter](https://ruleven.com/de/insights/alloy-conductivity-reference/#converter).  
> **Hinweis:** Die reine Einheitenumrechnung korrigiert keine Prüftemperatur und ersetzt keine vertraglich vereinbarte Gleichstrom-Widerstandsmessung.

### 2. Standard-Eindringtiefe abschätzen (`60 / 120 / 240 / 480 kHz`)
```bash
python3 python/ruleven_ec_tools.py skin-depth --sigma 19.2
python3 python/ruleven_ec_tools.py skin-depth --sigma 58.0 --freq 60 120 240 480
```
Formel für einen idealen, dicken, homogenen ebenen Leiter ($\mu_r \approx 1$):
$$\delta = \frac{1}{\sqrt{\pi f \mu \sigma}}$$

| Beispiel-Leitfähigkeit | 60 kHz (`δ / 3δ`, mm) | 120 kHz (`δ / 3δ`, mm) | 240 kHz (`δ / 3δ`, mm) | 480 kHz (`δ / 3δ`, mm) |
| --- | --- | --- | --- | --- |
| **58,0 MS/m** (~100 % IACS) | `0,27 / 0,81` | `0,19 / 0,57` | `0,14 / 0,41` | `0,10 / 0,29` |
| **19,2 MS/m** (~33,1 % IACS) | `0,47 / 1,41` | `0,33 / 1,00` | `0,23 / 0,70` | `0,17 / 0,50` |
| **0,58 MS/m** (~1,0 % IACS) | `2,70 / 8,10` | `1,91 / 5,73` | `1,35 / 4,05` | `0,95 / 2,86` |

> **Messtechnische Grenze:** Die Tiefe `3δ` (~5 % Stromdichteamplitude im idealen Halbraummodell) dient lediglich als erste Orientierungsgröße. Sie ersetzt keine Musterprüfung an repräsentativen Dünnblechen unter Kontrolle von Unterlage, Randabstand und Sondendurchmesser.

### 3. Messwerte auf 20 °C normieren
```bash
python3 python/ruleven_ec_tools.py temp-norm --sigma 31.39 --temp 34.0 --alpha 0.0039
```

### 4. Routinekontrolle am Arbeitsreferenzblock auswerten (`Q/RLV 001-2026 A/1`)
```bash
python3 python/ruleven_ec_tools.py block-check \
  --xs 19.20 \
  --readings 19.18,19.21,19.20,19.19,19.22 \
  --repeat-readings 19.19,19.20,19.21,19.20,19.19,19.20,19.21,19.20,19.19,19.20
```
Implementierte Kenngrößen (auch online nachrechenbar unter [ruleven.com/de/evidence/#repeatability](https://ruleven.com/de/evidence/#repeatability)):
- **Median** $X_m$: Median aus 5–10 aufeinanderfolgenden Messwerten
- **Relative Messabweichung**: $\delta_{\text{rel}} = \frac{X_m - X_s}{X_s} \times 100\,\%$
- **Kurzzeit-Wiederholpräzision**: $R = \frac{X_{\max} - X_{\min}}{X_s} \times 100\,\%$ (10 aufeinanderfolgende Messungen am Arbeitsreferenzblock im mittleren Bereich)

### Unit-Tests ausführen
```bash
python3 -m unittest discover -s python -v
```

---

## Geltungsbereich und Konformitätsgrenzen

- Vorgesehen für **nicht ferromagnetische Metalle (NE-Metalle)** wie Aluminium-, Kupfer- und Titanlegierungen; ferromagnetische Stähle sind aufgrund magnetischer Permeabilitätseinflüsse ausgeschlossen.
- **Tägliche Routinekontrollen mit Arbeitsreferenzblöcken ersetzen keine akkreditierte externe Kalibrierung (z. B. DAkkS / ISO/IEC 17025).** Ein Kalibrierschein für 60 kHz deckt 480 kHz nicht automatisch mit ab ([Details zum Sonden-Kalibrierumfang](https://ruleven.com/de/answers/probe-calibration-scope/)).
- **Die Wirbelstrom-Leitfähigkeitsmessung allein bescheinigt weder Legierungszusammensetzung, Härte, Zugfestigkeit, Rissfreiheit noch eine Luftfahrtfreigabe.** Bewerten Sie Ergebnisse stets gemeinsam mit Härteprüfungen und den geltenden Prüfnormen (z. B. DIN EN 2004-1, ASTM E1004-23).
- Die Abhebekompensation (Lift-off) gilt für gleichmäßige **nichtleitende** Beschichtungen oder Luftspalte (bei der Ruleven C-Serie geprüft bis 0,5 mm); leitfähige Metallüberzüge (z. B. Zinn, Nickel, Plattierungen) erfordern eine gesonderte Methodenprüfung.

---

## Weitere deutschsprachige Fachressourcen (offen & ohne Anmeldung)

- **Ruleven C-Serie (C1 / C2 / C3, 60–480 kHz):** [ruleven.com/de/products/](https://ruleven.com/de/products/)
- **Kostenfreier `% IACS` / `MS/m` / `Ω·mm²/m` Umrechner:** [ruleven.com/de/insights/alloy-conductivity-reference/#converter](https://ruleven.com/de/insights/alloy-conductivity-reference/#converter)
- **Frequenzwahl (60–480 kHz) und Eindringtiefe:** [ruleven.com/de/insights/frequency-and-skin-depth-selection/](https://ruleven.com/de/insights/frequency-and-skin-depth-selection/)
- **Abhebeeffekt (Lift-off) und 20-°C-Temperaturkompensation:** [ruleven.com/de/insights/liftoff-and-thermal-error-control/](https://ruleven.com/de/insights/liftoff-and-thermal-error-control/)
- **Wärmebehandlung von Aluminium prüfen:** [ruleven.com/de/insights/aluminum-heat-treatment-verification/](https://ruleven.com/de/insights/aluminum-heat-treatment-verification/)
- **10-Messwert-Wiederholpräzision & Leerformulare:** [ruleven.com/de/evidence/#repeatability](https://ruleven.com/de/evidence/#repeatability)
- **Sonden-Kalibrierumfang (60 kHz vs. 480 kHz):** [ruleven.com/de/answers/probe-calibration-scope/](https://ruleven.com/de/answers/probe-calibration-scope/)
- **Downloads, Werksnorm `Q/RLV 001-2026` & Datenblätter:** [ruleven.com/de/downloads/](https://ruleven.com/de/downloads/)
- **Zenodo Technical Note (Open Access · DOI `10.5281/zenodo.25656668`):** [doi.org/10.5281/zenodo.25656668](https://doi.org/10.5281/zenodo.25656668)
- **Technischer Support:** `service@ruleven.com` · **Vertrieb & Musterprüfung:** `sales@ruleven.com`
