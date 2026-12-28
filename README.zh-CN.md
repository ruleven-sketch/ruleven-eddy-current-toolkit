# 尺匀（Ruleven）涡流电导率工程计算与核查工具包

**语言切换：** [English](README.md) · [Deutsch](README.de.md) · **简体中文**

面向**非铁磁性金属（铝、铜、钛合金等）无损涡流电导率测量**的开源工程计算脚本与现场期间核查模板，由 **[尺匀 Ruleven](https://ruleven.com/)** 维护。

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Python 3.6+](https://img.shields.io/badge/Python-3.6%2B-blue.svg)](python/ruleven_ec_tools.py)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25656668.svg)](https://doi.org/10.5281/zenodo.25656668)
[![开放文档: ruleven.com](https://img.shields.io/badge/%E5%BC%80%E6%94%BE%E6%96%87%E6%A1%A3-ruleven.com-E60000.svg)](https://ruleven.com/downloads/)

---

## 仓库内容总览

| 文件路径 | 功能说明 |
| --- | --- |
| [`python/ruleven_ec_tools.py`](python/ruleven_ec_tools.py) | 零第三方依赖 Python 3 计算库与命令行工具：支持 `%IACS ↔ MS/m ↔ Ω·mm²/m ↔ μΩ·cm` 单位换算、60–480 kHz 趋肤深度（`δ` / `3δ`）估算、20 °C 线性温度折算以及工作参考块期间核查计算（依据 `Q/RLV 001-2026 A/1`）。 |
| [`python/test_ruleven_ec_tools.py`](python/test_ruleven_ec_tools.py) | 自动化单元测试，校验全部换算与计量核查公式。 |
| [`templates/working_block_check_template.csv`](templates/working_block_check_template.csv) | 无公式、纯记录版 UTF-8 空白核查 CSV 模板（兼容中/美/欧表格软件及 Python/LIMS 导入），区分 5 次日常核查、示值相对误差核查与同块连续 10 次短期重复性核查（`Q/RLV 001-2026 A/1`）。 |
| [`templates/working_block_check_template.xlsx`](templates/working_block_check_template.xlsx) | 原生 Excel / LibreOffice 工作簿，内置 `Xm`、`δ_rel` 及独立 10 次读数短期重复性 `R` 自动公式（附 `Worked_Example_Demo` 示例演示页）。 |
| [`templates/field_measurement_log_template.csv`](templates/field_measurement_log_template.csv) | 车间现场测量审计记录模板，便于与 USB Type-C 离线导出的原始测量记录配套归档。 |

---

## 快速上手（Python CLI）

无需安装任何第三方库，标准 Python 3 即可运行。

### 1. `%IACS`、`MS/m` 与电阻率换算（20 °C 基准）
```bash
python3 python/ruleven_ec_tools.py convert 100 %IACS
python3 python/ruleven_ec_tools.py convert 56.5 MS/m
python3 python/ruleven_ec_tools.py convert 0.02 ohm-mm2/m
```
换算关系（20 °C IACS 基准：`100 %IACS = 58.0 MS/m`）：
- $\sigma\,(\text{MS/m}) = 0.58 \times p\,(\%\,\text{IACS})$
- $\rho\,(\Omega\cdot\text{mm}^2/\text{m}) = 1 / \sigma$
- $\rho\,(\mu\Omega\cdot\text{cm}) = 100 / \sigma$

> **免登录中文在线版：** [ruleven.com/insights/alloy-conductivity-reference/#converter](https://ruleven.com/insights/alloy-conductivity-reference/#converter)  
> **提示：** 单位换算仅转换计量单位，不包含温度补偿，也不能替代合同指定的直流电阻法测量。

### 2. 估算标准涡流趋肤深度（`60 / 120 / 240 / 480 kHz`）
```bash
python3 python/ruleven_ec_tools.py skin-depth --sigma 19.2
python3 python/ruleven_ec_tools.py skin-depth --sigma 58.0 --freq 60 120 240 480
```
理想均匀厚平板导体（$\mu_r \approx 1$）的标准渗透深度公式：
$$\delta = \frac{1}{\sqrt{\pi f \mu \sigma}}$$

| 典型电导率（示例） | 60 kHz (`δ / 3δ`, mm) | 120 kHz (`δ / 3δ`, mm) | 240 kHz (`δ / 3δ`, mm) | 480 kHz (`δ / 3δ`, mm) |
| --- | :---: | :---: | :---: | :---: |
| **58.0 MS/m**（约 100 %IACS） | `0.27 / 0.81` | `0.19 / 0.57` | `0.14 / 0.41` | `0.10 / 0.29` |
| **19.2 MS/m**（约 33.1 %IACS） | `0.47 / 1.41` | `0.33 / 1.00` | `0.23 / 0.70` | `0.17 / 0.50` |
| **0.58 MS/m**（约 1.0 %IACS） | `2.70 / 8.10` | `1.91 / 5.73` | `1.35 / 4.05` | `0.95 / 2.86` |

> **工程边界提示：** `3δ` 仅作初步选频参考尺度，不能在缺少同材质代表样片验证（控制背面衬垫、边距及探头直径）的情况下直接作为通用最薄可测厚度承诺。

### 3. 现场读数折算至 20 °C 基准
```bash
python3 python/ruleven_ec_tools.py temp-norm --sigma 31.39 --temp 34.0 --alpha 0.0039
```

### 4. 工作参考块日常核查复算（`Q/RLV 001-2026 A/1`）
```bash
python3 python/ruleven_ec_tools.py block-check \
  --xs 19.20 \
  --readings 19.18,19.21,19.20,19.19,19.22 \
  --repeat-readings 19.19,19.20,19.21,19.20,19.19,19.20,19.21,19.20,19.19,19.20
```
复算口径（在线网页版：[ruleven.com/evidence/#repeatability](https://ruleven.com/evidence/#repeatability)）：
- **中位数** $X_m$：连续 5–10 次读数的中位数
- **示值相对误差**：$\delta_{\text{rel}} = \frac{X_m - X_s}{X_s} \times 100\%$
- **短期重复性（相对极差）**：$R = \frac{X_{\max} - X_{\min}}{X_s} \times 100\%$（中值参考块连续 10 次测量）

### 运行单元测试
```bash
python3 -m unittest discover -s python -v
```

---

## 适用范围与合规边界

- 适用于 **非铁磁性金属**（如铝、铜、钛合金等）；铁磁性钢材受磁导率影响不适用常规涡流电导率仪。
- **工作参考块日常核查不能替代有资质的第三方计量校准（如 `JJF 1692-2018` / CNAS）。** 60 kHz 校准证书不能自动覆盖 480 kHz 探头（详见 [探头校准范围说明](https://ruleven.com/answers/probe-calibration-scope/)）。
- **仅凭涡流电导率读数不能独立证明合金牌号、硬度、力学性能、裂纹状态或适航放行**，须结合硬度检验及适用验收标准（如 `GB/T 12966-2022`、`GB/T 35392-2017`、`GB/T 32791-2016`、`ASTM E1004-23`）综合判定。
- 提离补偿适用于经验证且均匀的 **非导电** 涂层或间隙（尺匀 C 系列经验证不大于 `0.5 mm`）；导电金属镀层（镀锡、镀镍、包覆层等）须另行开展方法验证。

---

## 更多尺匀公开中文技术资源（免登录直接访问）

- **尺匀 C 系列便携式涡流导电率仪（C1 / C2 / C3，60–480 kHz）：** [ruleven.com/products/](https://ruleven.com/products/)
- **金属电导率在线换算工具（`%IACS` / `MS/m` / `Ω·mm²/m`）：** [ruleven.com/insights/alloy-conductivity-reference/#converter](https://ruleven.com/insights/alloy-conductivity-reference/#converter)
- **薄板选频（60–480 kHz）与趋肤深度试样验证：** [ruleven.com/insights/frequency-and-skin-depth-selection/](https://ruleven.com/insights/frequency-and-skin-depth-selection/)
- **温差与探头提离误差现场排查：** [ruleven.com/insights/liftoff-and-thermal-error-control/](https://ruleven.com/insights/liftoff-and-thermal-error-control/)
- **铝合金热处理状态电导率复核边界：** [ruleven.com/insights/aluminum-heat-treatment-verification/](https://ruleven.com/insights/aluminum-heat-treatment-verification/)
- **电桥法与涡流法测铜排对照分析：** [ruleven.com/insights/copper-busbar-bridge-vs-eddy-current/](https://ruleven.com/insights/copper-busbar-bridge-vs-eddy-current/)
- **10 次读数短期重复性复算与证据核验：** [ruleven.com/evidence/#repeatability](https://ruleven.com/evidence/#repeatability)
- **开放下载中心（企业标准 `Q/RLV 001-2026`、说明书与空白记录表）：** [ruleven.com/downloads/](https://ruleven.com/downloads/)
- **Zenodo 英文技术笔记（开放获取 · DOI `10.5281/zenodo.25656668`）：** [doi.org/10.5281/zenodo.25656668](https://doi.org/10.5281/zenodo.25656668)
- **技术支持：** `service@ruleven.com` · **商务与样件评估：** `sales@ruleven.com` · **电话：** `18150169490`
