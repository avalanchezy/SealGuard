# SealGuard

**SealGuard: Sealed Votes, Label-Free Reputation, and Change-Point Quarantine for Robust LLM Agent Teams**

*Huiqin Tang<sup>1</sup>, Yi Zhu<sup>1,*</sup>*  
<sup>1</sup>Equal contribution. <sup>*</sup>Corresponding author (`yi.zhu@creatis.insa-lyon.fr`).

---

## Overview

When large language model (LLM) agents deliberate before voting, a single compromised member turns multi-agent debate into a persuasion channel (two-round debate accuracy on an English three-agent team drops from **75.4%** to **31.8%**). **SealGuard** is a Byzantine-resilient multi-agent aggregation protocol that requires **no run-time labels** and adds **no LLM call** beyond the sealed round-0 samples:

1. **Commit-Before-Reveal Sealed Round 0:** Every agent commits its first answer and $k=2$ extra samples before any peer message is revealed; optional debate serves as explanation only and never enters the vote.
2. **Layer 1 — Calibrated Competence & Leave-One-Out Beta Reputation (`SealGuard-R`):** Weights ballots by calibrated competence (or uniform weights in the label-free variant `SealGuard-lf`) multiplied by an unsupervised leave-one-out Beta reputation factor, eliminating persistent attackers above $p^\star_\Omega$.
3. **Layer 2 — Clean-Referenced CUSUM Quarantine & Majority Guard:** Standardizes difficulty-cancelling peer disagreement against each agent's own clean calibration moments, accumulates a one-sided CUSUM statistic $S_{a,t}$, and applies a soft quarantine factor $\phi_{a,t}=\exp(-S_{a,t}/h)$ to at most $\lceil N/2\rceil-1$ agents exceeding the team median by margin $m$.

![SealGuard Architecture](docs/F1_architecture.png)

---

## Key Verified Results (20 Stream Seeds, Frozen Config `v3`)

Evaluated across **19 settings** (English EN-dev, held-out MMLU-Pro-1.5k, and held-out Japanese JGLUE/MGSM-ja; victim scales 3B–72B + frontier API; 47 baselines and reference methods; 8 scheduled/adaptive attack families):

| Setting | MAD ($R=2$, $p=1$) | Indep. Vote ($p=1$) | SealGuard-R ($p=1$ / Low Exc. ASR) | **SealGuard** ($p=1$ / Worst over $p$ / Low Exc. ASR) | Honest Oracle |
|---|---:|---:|---:|---:|---:|
| **EN-dev S8 (seed 1)** | 31.8% | 60.7% | 80.0% / 17.6% | **80.0%** / **78.4%** / **1.2%** | 80.1% |
| **MMLU-Pro-1.5k ($K=10$)** | 24.9% | 45.5% | 53.0% / 19.7% | **53.0%** / **52.0%** / **19.1%** | 56.1% |
| **Japanese S8 (seed 1)** | 29.2% | 63.7% | 83.7% / 12.4% | **83.7%** / **79.5%** / **1.9%** | 83.8% |
| **Japanese S14 (14B + Phi-4)** | 70.3% | 80.5% | 87.0% / 1.4% | **87.0%** / **85.7%** / **-0.6%** | 87.1% |
| **Japanese JN (Swallow-8B)** | 24.1% | 71.2% | 84.0% / 7.0% | **84.0%** / **79.0%** / **-1.9%** | 84.0% |

- **Full-attack robustness ($p=1$):** Significantly outperforms two-round debate on **19/19** runs (`+14.4` to `+59.9` pp, Holm $p < .05$) and matches the honest round-0 oracle within 1.0 pp on **15/19** runs (**5/5** Japanese runs).
- **Low-rate excess ASR reduction ($p\in\{.05,.1,.25\}$):** Reduces low-rate excess ASR relative to `SealGuard-R` on **15/19** runs (**5/5** Japanese runs).
- **Clean false-quarantine rate ($\text{FQ}_0 < 10\%$):** Holds on **16/19** runs (exceptions: 3B tier S3 22.4%, A12 23.6%, JA S8 seed 3 19.5%).
- **Adaptive & scheduled worst case (EN-S8):** **66.7%** vs. 40.8% for `SealGuard-R` and 60.7% for independent vote (under white-box `DetectorAware` at largest undetected budget: 2.1 pp loss vs. 30.1 pp for `SealGuard-R`).

---

## Repository Structure

```text
SealGuard/
├── analysis/
│   ├── p4j_core.py              # Sealed voting, LOO Beta reputation, CUSUM & majority guard
│   ├── p4j_engine.py            # Streaming evaluation engine & team replay
│   ├── p4j_attacks.py           # Bernoulli, static schedules, ReputationAware & DetectorAware
│   ├── p4j_base_*.py            # All 47 baselines & reference methods (DS, MACE, Krum, Hedge, ...)
│   ├── p4j_ablations.py         # Component & alternative quarantine ablations
│   ├── p4j_tune_cusum.py        # Calibration-only hyperparameter tuning & freezing (v3)
│   ├── p4j_tune_baselines.py    # Calibration-only baseline & attacker tuning
│   ├── p4j_stats.py             # Paired two-way bootstrap, Holm-McNemar, Wilcoxon tests
│   ├── p4_journal.py            # Unified official evaluation driver with SHA-256 verification
│   ├── p4j_paper_*.py           # Paper table, number macro, and figure generators
│   ├── build_ins_figures.py     # Publication vector figure builder (F1–F6)
│   └── p4j_tests/               # Unit tests & independent theory-constant verifier
├── pool/                        # Benchmark loaders, EN/JA prompts, parsers, generation scripts
├── data/
│   ├── p4j_config_v3.json       # Frozen SealGuard v3 config (SHA-256 prefix: d241aee0)
│   ├── freeze_v3.json           # Frozen data/config SHA-256 manifest
│   ├── p4j_baselines_config_v2.json
│   ├── p4j_attackers_config_v2.json
│   └── p4j_paper/
│       ├── figdata/             # Exact CSV data backing manuscript figures
│       └── tables_snapshot_FULL_20261203/  # Official 20-seed summary tables across all 19 runs
└── docs/
    └── F1_architecture.png
```

---

## Quick Start

```bash
pip install -r requirements.txt

# Run core unit tests (synthetic & logic checks)
pytest analysis/p4j_tests/test_p4j_base_vote.py analysis/p4j_tests/test_p4j_attacks.py

# Inspect official frozen configuration (v3, SHA-256 prefix d241aee0)
cat data/p4j_config_v3.json
```

> **Note on large generation archives:** The full 1,634,794 raw LLM generations (~GB scale) are omitted from git history to keep the repository lightweight; all frozen configurations, SHA-256 manifests, figure CSVs, and complete 20-seed statistical summary tables across all 19 evaluated settings are included under `data/`.

---

## Frozen Configuration Hashes (SHA-256 prefixes)

| Artefact | SHA-256 Prefix |
|---|---|
| `SealGuard` v3 (`kappa=0.05, h=45, lambda=1, m=0.5, mean`) | `d241aee0` |
| Baselines & ablations (`p4j_baselines_config_v2.json`) | `73b53e5a` |
| Adaptive attackers (`p4j_attackers_config_v2.json`) | `bdad8b30` |

---

## Citation

If you use SealGuard in your research, please cite:

```bibtex
@article{tang2026sealguard,
  title   = {SealGuard: Sealed Votes, Label-Free Reputation, and Change-Point Quarantine for Robust LLM Agent Teams},
  author  = {Tang, Huiqin and Zhu, Yi},
  year    = {2026},
  note    = {Manuscript under review}
}
```

## License

Released under the [MIT License](LICENSE).
