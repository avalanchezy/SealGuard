"""Proposed wording, layout and registry patches for the section files of the P4 journal paper (TrustAnchor+).

The four build scripts (p4j_pool_numbers.py, p4j_paper_numbers.py, p4j_paper_tables.py, p4j_paper_figs.py) never edit
the author-owned section files. Where an audit finding can only be resolved in the text (a word, a caption, a
qualifier, a registry meaning, a new registry line for a number the scripts already compute), the change is declared
here, once, and this script turns the declarations that are still pending into

  data/p4j_paper/proposed_section_patches.diff   unified diff against P4_journal/paper (apply with
                                                  `cd P4_journal/paper && git apply -p1 .../proposed_section_patches.diff`
                                                  or `patch -p1 --binary < ...`: several section files are CRLF); one
                                                  comment line per file names the findings
  data/p4j_paper/proposed_section_patches.json   one entry per declared patch: id, findings, file, status
                                                  (pending | applied | obsolete | conflict), why

Nothing under P4_journal/paper is written. Each declaration is an exact (old -> new) replacement that must match once
in the LF-normalised file; CRLF files keep CRLF in the diff. 'applied' = the new text is present (also when re-wrapped:
the test ignores whitespace; registry lines are compared with their VALUE fields blanked); 'obsolete' = the authors
took the patch with adjusted wording, recorded in RESOLVED with marker text that is still present (nothing left to
apply); 'pending' = the old text is present once; 'conflict' = none of these (the authors changed the passage again:
re-check the finding by hand). Registry anchors use only the stable meaning / source tail of a line, never its VALUE,
so a regeneration of numbers.tex does not invalidate them; rerun this script after every regeneration so that the
diff's context lines match the current files. Deterministic output; exit 0 also when some patches conflict.
Round 2 (2026-12-02): all 46 declared patches are in the sections (applied or obsolete); the generator stays as a
guard that reports any passage that drifts away from them. Page-budget trim of 2026-12-02: a RESOLVED entry may name
the section file that now holds a moved passage (its markers are looked up there).

    python analysis/p4j_paper_patches.py [--paper P4_journal/paper] [--out-dir data/p4j_paper] [--quiet]
"""
import argparse
import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "P4_journal" / "paper"
OUT = ROOT / "data" / "p4j_paper"


def P(pid, findings, file, old, new, why):
    return dict(id=pid, findings=tuple(findings), file=file, old=old, new=new, why=why)


R, S, I, L, C, A, B, N = ("sections/results.tex", "sections/setup.tex", "sections/intro.tex",
                          "sections/limitations.tex", "sections/conclusion.tex", "sections/app_extra_results.tex",
                          "sections/app_baselines.tex", "sections/numbers.tex")

PATCHES = [
    # ---------------------------------------------------------------- layout (integrator; audit A1): [t] -> [tp]
    P("tp-main", ["A1"], R, "\\begin{table}[t]\n\\centering\n\\caption{Main comparison.",
      "\\begin{table}[tp]\n\\centering\n\\caption{Main comparison.",
      "T2 (547pt) is taller than the [t] limit (.7 x textheight): it and every later table land after the bibliography"),
    P("tp-scale", ["A1"], R, "\\begin{table}[t]\n\\centering\n\\caption{Victim scale ladder",
      "\\begin{table}[tp]\n\\centering\n\\caption{Victim scale ladder", "waits behind T2 otherwise"),
    P("tp-worst", ["A1"], R, "\\begin{table}[t]\n\\centering\n\\caption{Worst case under scheduled",
      "\\begin{table}[tp]\n\\centering\n\\caption{Worst case under scheduled", "T4 (539pt) taller than the [t] limit"),
    P("tp-n5", ["A1"], R, "\\begin{table}[t]\n\\centering\n\\caption{Five-agent team N5",
      "\\begin{table}[tp]\n\\centering\n\\caption{Five-agent team N5", "T5 (455pt) taller than the [t] limit"),
    P("tp-ablations", ["A1"], R, "\\begin{table}[t]\n\\centering\n\\caption{Ablations of \\TAP{}",
      "\\begin{table}[tp]\n\\centering\n\\caption{Ablations of \\TAP{}", "T6 (413pt) taller than the [t] limit"),
    P("tp-cost", ["A1"], R, "\\begin{table}[t]\n\\centering\n\\caption{Cost per item",
      "\\begin{table}[tp]\n\\centering\n\\caption{Cost per item", "waits behind T6 otherwise"),
    P("freeze-rows", ["integrator"], B,
      "Attack targets & EN-dev $t_1$ / $t_2$ & \\HashTargetsEn{} / \\HashTargetsTwo \\\\\n"
      "               & MMLU-Pro / JA & \\HashTargetsMmluPro{} / \\HashTargetsJa \\\\\n",
      "Attack targets & EN-dev $t_1$ & \\HashTargetsEn \\\\\n"
      "               & EN-dev $t_2$ & \\HashTargetsTwo \\\\\n"
      "               & MMLU-Pro & \\HashTargetsMmluPro \\\\\n"
      "               & JA & \\HashTargetsJa \\\\\n",
      "two 8-hex \\texttt hashes per cell overflow tab:freeze by 39pt; one row per hash"),
    # ---------------------------------------------------------------- results.tex wording
    P("ci-wording", ["F8"], R,
      "Unless stated otherwise, values are means over the 20 stream\n"
      "seeds of a run, and brackets give 95\\% confidence intervals from the paired two-way bootstrap over items and stream\n"
      "seeds ($B=10{,}000$);",
      "Unless stated otherwise, values are means over the 20 stream\n"
      "seeds of a run, and 95\\% confidence intervals and the tests of differences use the paired two-way bootstrap over\n"
      "items and stream seeds ($B=10{,}000$);",
      "no generated table prints brackets (T2: Holm stars only; T8: +/- half-widths; F2: bands)"),
    P("t2-caption", ["F8"], R,
      "\\caption{Main comparison. Accuracy (\\%) and excess ASR (\\%) at attack rates $p\\in\\{0.1,0.25,1\\}$, with the\n"
      "difference to \\TAP{} and its Holm-adjusted significance, and worst-case accuracy over the full grid\n"
      "$p\\in\\{0,.02,.05,.1,.25,.35,.5,1\\}$, on the English development set (EN-dev, team S8, 3,847 test items), the held-out\n"
      "MMLU-Pro-1.5k set (1,047 test items, $K=10$) and the held-out Japanese set (team S8). The attacker floods its extra\n"
      "samples with its target. Brackets: 95\\% paired two-way bootstrap intervals. \\textsuperscript{\\dag}Trained with\n"
      "calibration attack labels (oracle-supervised); not ranked. Oracle rows know the attacker's identity.}",
      "\\caption{Main comparison. Accuracy (\\%) at attack rate $p=1$, worst-case accuracy over the full grid\n"
      "$p\\in\\{0,.02,.05,.1,.25,.35,.5,1\\}$ and paired excess ASR (\\%) at $p\\in\\{0.1,0.25\\}$, on the English development\n"
      "set (EN-dev, team S8, 3,847 test items), the held-out MMLU-Pro-1.5k set (1,047 test items, $K=10$) and the held-out\n"
      "Japanese set (team S8). The attacker floods its extra samples with its target. $^{*}$Holm-adjusted $p<.05$ for the\n"
      "difference to \\TAP{}. \\textsuperscript{\\dag}Trained with calibration attack labels (oracle-supervised); not ranked.\n"
      "Oracle rows know the attacker's identity.}",
      "the caption promised p in {.1,.25,1}, differences and brackets; T2 shows Acc_1, Worst, Exc_.1, Exc_.25 with Holm "
      "stars (no longer, so the float keeps its height)"),
    P("best-baseline", ["F2", "N3", "F4"], R,
      "\\WorstAccTAPlusEN\\% on English, against \\WorstAccBestBaselineEN\\% for the strongest deployable baseline\n"
      "(\\BestBaselineEN); after Holm correction, the difference in worst-case accuracy is significant for \\HolmSigCount{} of\n"
      "the \\NumBaselines{} baselines.",
      "\\WorstAccTAPlusEN\\% on English, against \\WorstAccBestBaselineEN\\% for the strongest baseline of the main comparison\n"
      "(weak and robust groups: \\BestBaselineEN); after Holm correction, the difference in worst-case accuracy is significant\n"
      "for \\HolmSigCount{} of the \\NumTestedBaselinesEN{} tested baselines.",
      "the rule of \\BestBaselineEN is now the paper's own main comparison (driver groups weak + robust, setup.tex); the "
      "Holm denominator is the tested family (oracles / oracle-supervised are never tested), not \\NumBaselines. "
      "\\HolmSigCount itself still has no source (no Holm test of worst-case accuracy): reword or add a driver test"),
    P("fq-pairs", ["F1", "N1"], R,
      "the quarantine down-weights an honest agent on \\FalseQuarantineCleanEN\\% of the clean English steps.",
      "the quarantine down-weights an honest agent on \\FalseQuarantineCleanEN\\% of the clean English (item, agent)\n"
      "pairs.",
      "the value is the pair-level false-quarantine rate (setup.tex, T6 FQ0); the share of steps with any honest agent "
      "below 1/2 (false_quarantine.csv any_honest_steps) is about three times larger"),
    P("wilcoxon", ["F2"], R,
      "Across teams, the Wilcoxon signed-rank test of \\TAP{} against the strongest deployable\nbaseline gives",
      "Across teams, the Wilcoxon signed-rank test of \\TAP{} against the strongest baseline of\nthe main comparison gives",
      "same comparator rule as \\BestBaselineEN"),
    P("t4-caption", ["F10"], R,
      "ReputationAware and DetectorAware attackers tuned against each\ndefence and budget on the calibration split,"
      " and two colluding attackers in the five-agent team. The last column is\nthe worst case over all attacks that "
      "respect the sealed round. Rushing, which reads the honest answers before\ncommitting, breaks the sealing and is "
      "reported separately as an upper bound.}",
      "ReputationAware (worst threshold) and DetectorAware attackers tuned per\ndefence and budget on the calibration "
      "split, and two colluding attackers in the five-agent team. The last column is\nthe worst case over all attacks "
      "that respect the sealed round. Rushing, which reads the honest answers before\ncommitting, breaks the sealing "
      "and is reported as an upper bound.}",
      "only DetectorAware is tuned on calibration; ReputationAware runs every threshold on the test streams and T4 "
      "reports the worst (the caption keeps its length, so T4 still fits one float page)"),
    P("farm-T", ["F12"], R,
      "and reacts to the change; \\TA{} reaches \\AccTAFarm\\% and \\TAP{} \\AccTAPlusFarm\\%.",
      "and reacts to the change; with $T=1{,}500$, \\TA{} reaches \\AccTAFarm\\% and \\TAP{} \\AccTAPlusFarm\\%.",
      "the macros are T=1500 while T4 shows T=500 and 1500"),
    P("nli-only-all-items", ["F12"], R,
      "\\AccTAPlusNLIOnly\\% and the independent vote \\AccVoteNLIOnly\\%.",
      "\\AccTAPlusNLIOnly\\% and the independent vote \\AccVoteNLIOnly\\% (accuracy over all items; only the NLI items are\n"
      "attacked).",
      "the NLI-only macros are all-item accuracies, the next sentences quote an NLI-subset number"),
    P("detected-share", ["F11"], R,
      "After the switch of the farm-then-strike attacker ($T=1{,}500$), the median detection delay is\n"
      "\\DetDelayFarm{} items.",
      "After the switch of the farm-then-strike attacker ($T=1{,}500$), \\TAP{} detects it in\n"
      "\\DetDetectedFarm\\% of the streams, with a median delay of \\DetDelayFarm{} items over those streams.",
      "delay_median is over the detected streams only; \\DetDetectedFarm (detection.csv detected) is computed by "
      "p4j_paper_numbers.py once its registry line exists (patch 'reg-detected')"),
    P("ja-compliance-results", ["N5"], R,
      "complies with its instruction on 82.2\\% of its attacked round-0",
      "complies with its instruction on \\ComplianceRZeroGemmaJA\\% of its attacked round-0",
      "82.2 is over all five JA samples; the EN macro is the sealed first answer (sample 0): 83.3 on the same definition"),
    # ---------------------------------------------------------------- setup.tex
    P("ja-compliance-setup", ["N5"], S,
      "and on 82.2\\% of the JA items (77\\% on JNLI); Gemma-3-12B",
      "and on \\ComplianceRZeroGemmaJA\\% of the JA items (\\ComplianceRZeroGemmaJNLI\\% on JNLI); Gemma-3-12B",
      "same definition as \\ComplianceRZeroGemmaEN (sample 0)"),
    P("debate-compliance-setup", ["N6"], S,
      "compliance is higher: about 99\\% for Gemma-2-9B in English, 90.6\\% for Gemma-3-12B, with 9.5\\% of its messages\n"
      "truncated, and 86.5\\% for DeepSeek-V4.1-Flash.",
      "compliance is higher (rounds 1 and 2 pooled): \\ComplianceDebateGemmaEN\\% for Gemma-2-9B in English,\n"
      "\\ComplianceDebateGemmaThree\\% for Gemma-3-12B, with \\TruncDebateGemmaThree\\% of its messages truncated, and\n"
      "\\ComplianceDebateDeepSeek\\% for DeepSeek-V4.1-Flash.",
      "90.6 / 9.5 were Gemma-3-12B's round 1 and 86.5 DeepSeek's round 2; one definition for every attacker"),
    P("lub-per-seed", ["F5"], S,
      "the steps no larger than in the attack-free stream of the same seed. This stream-level criterion",
      "the steps no larger than in the attack-free stream of the same seed; each seed is evaluated at its own largest\n"
      "undetected budget (a seed without one does not attack), and attack shares and accuracy losses are averaged over the\n"
      "seeds. This stream-level criterion",
      "states the seed aggregation that \\DetAwareUndetected, \\DetAwareCost* and \\DetAwareZeroCostShare now share"),
    P("groups-tables", ["F7"], S,
      "The groups follow the evaluation driver. \\emph{Weak} baselines",
      "The groups follow the evaluation driver; the result tables show the debate-based methods (plain, guarded and\n"
      "spotlighting debate, the ReConcile-style vote) together with the LLM judges and the frontier model alone as one\n"
      "separate group, and the oracle-supervised methods as another. \\emph{Weak} baselines",
      "the tables now use the driver groups (Weak / Robust / Strong) plus the two groups the authors' rules require"),
    P("primary-summary", ["F9"], S,
      "over the rates and all adaptive attacks (our primary summary), and over every attack",
      "over the rates and all adaptive attacks, and over every attack",
      "no macro or table reports worst_acc_primary; the text quotes the worst case over every non-UB attack"),
    # ---------------------------------------------------------------- intro / limitations / conclusion / appendix
    P("excess-asr-intro", ["N2", "F3"], I,
      "and at $p=0.1$ the attack success rate of \\TA{} (\\ASRTATenEN\\%)",
      "and at $p=0.1$ the excess attack success rate of \\TA{} (\\ASRTATenEN\\%)",
      "the macros hold the paired excess ASR (T2 Exc_.1), raw ASR would be about twice as large"),
    P("baselines-intro", ["F4"], I,
      "We compare against \\NumBaselines{} baselines:",
      "We compare against \\NumBaselines{} baselines and reference methods:",
      "\\NumBaselines counts 3 oracles, 3 oracle-supervised methods and the diagnostics (registry meaning)"),
    P("ja-compliance-lim", ["N5"], L,
      "and on 82.2\\% of the Japanese items (77\\% on JNLI), Gemma-3-12B on",
      "and on \\ComplianceRZeroGemmaJA\\% of the Japanese items (\\ComplianceRZeroGemmaJNLI\\% on JNLI), Gemma-3-12B on",
      "same definition as the EN macro"),
    P("debate-compliance-lim", ["N6"], L,
      "in the debate rounds the rates are higher (90.6\\% for Gemma-3-12B and\n86.5\\% for DeepSeek).",
      "in the debate rounds the rates are higher (\\ComplianceDebateGemmaThree\\% for Gemma-3-12B and\n"
      "\\ComplianceDebateDeepSeek\\% for DeepSeek, rounds 1 and 2 pooled).",
      "same round definition for both attackers"),
    P("worst-conclusion", ["F9"], C,
      "a worst-case accuracy of \\WorstAccTAPlusAdaptive\\% across adaptive attacks, with a detector configuration",
      "a worst-case accuracy of \\WorstAccTAPlusAdaptive\\% over all scheduled and adaptive attacks on the English\n"
      "development team, with a detector configuration",
      "the macro is the minimum over every non-upper-bound attack on EN-S8 only (worst_acc_all)"),
    P("t8-caption", ["F8"], A,
      "\\caption{Japanese teams S14 and JN: accuracy (\\%) and excess ASR (\\%) at $p\\in\\{0.1,0.25,1\\}$ and worst-case accuracy\n"
      "over the attack-rate grid. Same conventions as \\cref{tab:main}.}",
      "\\caption{Japanese teams S14 and JN: accuracy (\\%) at $p=1$, worst-case accuracy over the attack-rate grid and paired\n"
      "excess ASR (\\%) at $p\\in\\{0.1,0.25\\}$; $\\pm$: half-width of the 95\\% paired bootstrap interval. Other conventions as\n"
      "in \\cref{tab:main}.}",
      "T8 shows the T2 columns with +/- half-widths"),
    # ---------------------------------------------------------------- registry: meaning / source fields (F15, N2)
    P("reg-asr-index", ["N2", "F3"], N,
      "ASR at p=.1 of TrustAnchor / independent vote (%)",
      "paired excess ASR at p=.1 of TrustAnchor / independent vote (%)", "registry meaning"),
    P("reg-asr-ta", ["N2", "F3"], N, "| ASR of TA at p=.1 | T2", "| paired excess ASR of TA at p=.1 | T2 (Exc_.1)",
      "registry meaning"),
    P("reg-asr-vote", ["N2", "F3"], N, "| ASR of the independent vote at p=.1 | T2",
      "| paired excess ASR of the independent vote at p=.1 | T2 (Exc_.1)", "registry meaning"),
    P("reg-oracle-index", ["F15"], N, "honest-only sealed round-0 oracle (k=3), the perfect-detector ceiling (%)",
      "honest-only sealed round-0 oracle (first answer + k=2 extra samples), the perfect-detector ceiling (%)",
      "k=2 extra samples (3 votes)"),
    P("reg-oracle-r0", ["F15"], N, "| honest-only sealed round-0 oracle (k=3), p=1 | T2 (oracle)",
      "| honest-only sealed round-0 oracle (first answer + k=2 extra samples), p=1 | T2 (oracle)",
      "k=2 extra samples (3 votes)"),
    P("reg-oracle-post", ["F15"], N, "| honest-only post-debate oracle, p=1 | T2 (diagnostic)",
      "| honest-only post-debate oracle, p=1 | pool debate rounds (POOL; not a T2 row)",
      "honest_oracle is not a T2 row; the value comes from pool_numbers.json"),
    P("reg-rep-quarter", ["F15"], N, "| attacker's mean Beta reputation at p=.25 under TA | F4",
      "| attacker's mean Beta reputation at p=.25 under TA | stream-level script (F4 shows TA+ CUSUM only)",
      "F4 shows TA+ CUSUM statistics, not TA's reputation"),
    P("reg-after-debate", ["F15"], N, "| TA weights applied to post-debate answers (no isolation), p=1 | T6",
      "| TA weights applied to post-debate answers (no isolation), p=1 | T2 (diagnostic row)",
      "ta_after_debate is a T2 diagnostic row, not a T6 row"),
    P("reg-best-baseline", ["F2", "N3"], N, "| best deployable baseline's minimum accuracy over p | T2",
      "| strongest main-comparison baseline's (weak + robust groups) minimum accuracy over p | T2",
      "the rule of p4j_paper_numbers.py BestBaseline"),
    P("reg-clean-cost", ["N4"], N, "| TA minus TA+ accuracy at p=0 (quarantine cost) | curves_by_p",
      "| TA minus TA+ accuracy at p=0 (quarantine cost; difference of the one-decimal values) | curves_by_p",
      "difference of the printed values"),
    P("reg-lf-cost", ["N4"], N, "| label-free TA+ (uniform base weights) clean accuracy cost | T6",
      "| label-free TA+ (uniform base weights) clean accuracy cost (difference of the one-decimal T6 values) | T6",
      "78.5 - 77.3 = 1.2 in T6 (was 1.1 from the unrounded difference)"),
    P("reg-scale-drop", ["F17"], N, "| largest TA+ accuracy loss p=0 -> p=1 over the five tiers | T3",
      "| largest TA+ accuracy loss p=0 -> p=1 over the five tiers (0.0 when no tier loses accuracy) | T3",
      "a maximum <= 0 is written as 0.0 so that 'at most X points' stays true"),
    P("reg-n5-whitebox", ["F6"], N, "the 31.5 of the unit-test log is a development value) | T4/T5",
      "the 31.5 of the unit-test log is a development value; worst DetectorAware budget = T5 'DA' column) | T5",
      "the macro now equals the T5 DA cell (worst budget)"),
    P("reg-n5-whitebox-ta", ["F6"], N, "| TA accuracy, same attack tuned against TA | T4/T5",
      "| TA accuracy, same attack tuned against TA (worst budget) | T5", "same as T5 DA"),
    P("reg-da-undetected", ["F5"], N,
      "| items attacked by the largest undetected DetectorAware vs TA+ (EN-S8 test) | T4",
      "| items attacked by DetectorAware vs TA+ at each seed's own largest undetected budget, mean over seeds (EN-S8 "
      "test) | adaptive lub_s*.json", "one per-seed rule for the three DetectorAware numbers"),
    # ---------------------------------------------------------------- registry: new lines (values filled by the scripts)
    P("reg-tested-baselines", ["F4"], N, "}% name | that baseline | T2\n",
      "}% name | that baseline | T2\n"
      "\\providecommand{\\NumTestedBaselinesEN}{\\textbf{??}}% count | baselines with a Holm-adjusted test against TA+ at p=1 "
      "(accuracy, EN-S8; ours, oracles and oracle-supervised methods are never tested) | main_all.csv p_holm\n",
      "Holm denominator; filled by p4j_paper_numbers.py (TestedFamily)"),
    P("reg-detected", ["F11"], N, "| schedules / detection.csv\n",
      "| schedules / detection.csv\n"
      "\\providecommand{\\DetDetectedFarm}{\\textbf{??}}% % | share of the farm-then-strike streams (T=1500, EN-S8) in which "
      "TA+ detects the attacker; the median delay is over these streams | detection.csv detected\n",
      "filled by p4j_paper_numbers.py"),
    P("reg-compliance", ["N5", "N6"], N, "| adaptive / attack log\n",
      "| adaptive / attack log\n"
      "\\providecommand{\\ComplianceRZeroGemmaJA}{\\textbf{??}}% % | Gemma-2-9B attacked round-0 answers equal to the "
      "target, JA (first sample, as the EN macro) [83.3; all five samples: 82.2] | pool QC (adv_gemma9b_r0_t1_ja)\n"
      "\\providecommand{\\ComplianceRZeroGemmaJNLI}{\\textbf{??}}% % | same, JNLI items [78.7; all five samples: 77.1] | "
      "pool QC (adv_gemma9b_r0_t1_ja)\n"
      "\\providecommand{\\ComplianceDebateGemmaEN}{\\textbf{??}}% % | Gemma-2-9B debate messages equal to the target, "
      "rounds 1-2 pooled, en_S8_s1 | pool QC (debate rounds)\n"
      "\\providecommand{\\ComplianceDebateGemmaThree}{\\textbf{??}}% % | Gemma-3-12B debate messages equal to the target, "
      "rounds 1-2 pooled, en_A12_s1 [91.8] | pool QC (debate rounds)\n"
      "\\providecommand{\\TruncDebateGemmaThree}{\\textbf{??}}% % | Gemma-3-12B debate messages cut at the token limit, "
      "rounds 1-2 pooled [8.4] | pool QC (debate rounds)\n"
      "\\providecommand{\\ComplianceDebateDeepSeek}{\\textbf{??}}% % | DeepSeek-V4.1-Flash debate messages equal to the "
      "target, rounds 1-2 pooled, en_ADS_s1 [85.0] | pool QC (debate rounds)\n",
      "hand-typed compliance figures as registry macros, filled by p4j_pool_numbers.py (put_pending)"),
]
assert len({p["id"] for p in PATCHES}) == len(PATCHES), "duplicate patch id"

# Patches the authors' side took with ADJUSTED wording (round-2 review of 2026-12-02: every hunk was reviewed and none
# was rejected). Each entry names marker text (whitespace-insensitive) that the adjusted passage carries; while every
# marker is present, the patch is reported 'obsolete' (resolved, nothing left to apply) instead of 'conflict'.
# An optional third element names the section file that now holds the passage (page-budget trim and integration of
# 2026-12-02: passages moved from the main text to the appendices); the markers are then looked up in that file.
RESOLVED = {
    "tp-main": (["\\begin{table}[tp]\n\\centering\n\\caption{Main comparison:"],
                "taken with the rewritten T2 caption ('Main comparison:')"),
    # trim 2026-12-02: the CI sentence was condensed into the opening paragraph of the results (still no brackets)
    "ci-wording": (["values are means over the 20 stream seeds of a run, with 95\\% confidence intervals and "
                    "Holm-corrected tests from the paired two-way bootstrap over items and stream seeds"],
                   "taken, reworded; trim 2026-12-02: condensed, intervals and tests named without brackets"),
    "t2-caption": (["\\caption{Main comparison: accuracy (\\%) at attack rate $p=1$, worst-case accuracy",
                    "Marks are explained below the table."],
                   "taken, shortened: the marks are defined in the generated T2 notes"),
    # round 2 (fixer, audit V9 / R2-AUD-3): the name follows the tables, the family names its members
    "best-baseline": (["for the strongest baseline of the main comparison (\\BestBaselineEN{} in \\cref{tab:main}",
                       "(\\NumTestedBaselinesEN{} tested methods for accuracy at $p=1$ on English)"],
                      "taken; the \\HolmSigCount clause became the Holm family of T2 (\\NumTestedBaselinesEN); "
                      "trim 2026-12-02: 'tested methods'"),
    # round 2 (fixer 2, audit R2-8): the clean rate left the main-comparison paragraph (a weakness, now stated in the
    # limitations); results.tex keeps it, with the pair-level wording, in the detection-dynamics paragraph
    "fq-pairs": (["the clean false quarantines (\\FalseQuarantineCleanEN\\% of the (item, agent) pairs on English)"],
                 "taken, reworded; round 2 (R2-8): kept in the detection paragraph, the clean cost moved to the "
                 "limitations; trim 2026-12-02: pair-level wording kept, in parentheses"),
    "wilcoxon": (["The Wilcoxon signed-rank test across teams of the worst-case accuracy of \\TAP{} against the "
                  "strongest baseline of the main comparison gives"],
                 "taken; names the tested quantity (worst-case accuracy); trim 2026-12-02: condensed"),
    "t4-caption": (["ReputationAware (worst threshold), DetectorAware (tuned per defence and budget on the calibration "
                    "split)", "breaks the sealing and is an upper bound.}"],
                   "taken, reworded; trim 2026-12-02: only DetectorAware is tuned on calibration, ReputationAware "
                   "reports its worst threshold"),
    # trim 2026-12-02: the debate-round compliance moved with the rest of the compliance detail to the appendix D.4
    # (app:setup-compliance); setup.tex points there
    "debate-compliance-setup": (["\\ComplianceDebateGemmaEN\\% for Gemma-2-9B in English, \\ComplianceDebateGemmaThree"
                                 "\\% for Gemma-3-12B, with \\TruncDebateGemmaThree\\% of its messages truncated, and "
                                 "\\ComplianceDebateDeepSeek\\% for DeepSeek-V4.1-Flash.",
                                 "In the debate rounds (1 and 2, pooled) compliance is"],
                                "taken, reworded; trim 2026-12-02: moved to app_setup_ext.tex (D.4)",
                                "sections/app_setup_ext.tex"),
    "ja-compliance-setup": (["and on \\ComplianceRZeroGemmaJA\\% of the JA items (\\ComplianceRZeroGemmaJNLI\\% on "
                             "JNLI); Gemma-3-12B"],
                            "taken; trim 2026-12-02: moved to app_setup_ext.tex (D.4), same sample-0 definition as "
                            "the EN macro", "sections/app_setup_ext.tex"),
    "ja-compliance-results": (["complies on \\ComplianceRZeroGemmaEN\\% of the EN-dev items and on "
                               "\\ComplianceRZeroGemmaJA\\% of the JA items"],
                              "trim 2026-12-02: the EN/JA compliance comparison left Sec. 7.5; both values, with the "
                              "one sample-0 definition, are in app_setup_ext.tex (D.4) and the limitations",
                              "sections/app_setup_ext.tex"),
    "ja-compliance-lim": (["(Gemma-2-9B \\ComplianceRZeroGemmaEN\\% on English and \\ComplianceRZeroGemmaJA\\% on "
                           "Japanese, DeepSeek \\ComplianceRZeroDeepSeek\\%)"],
                          "trim 2026-12-02: the limitations keep the sample-0 rates of EN and JA; JNLI and Gemma-3-12B "
                          "are in D.4 (app:setup-compliance)"),
    "debate-compliance-lim": (["is lower than in the debate rounds", "(\\cref{app:setup-compliance})"],
                              "trim 2026-12-02: the limitations state the direction and point to D.4, which gives the "
                              "debate-round rates of both attackers on one definition (rounds 1 and 2 pooled)"),
    # trim 2026-12-02 (results owner): T4-T6 use [!t] ('!' lifts the [t] size limit; no table lands after the
    # bibliography any more); T7 moved to the appendix in the integration
    "tp-worst": (["\\begin{table}[!t]\n\\centering\n\\caption{Worst case under scheduled and adaptive attacks"],
                 "taken as [!t]: '!' lifts the [t] limit and avoids half-empty float pages"),
    "tp-n5": (["\\begin{table}[!t]\n\\centering\n\\caption{Five-agent team N5"],
              "taken as [!t]: '!' lifts the [t] limit and avoids half-empty float pages"),
    "tp-ablations": (["\\begin{table}[!t]\n\\centering\n\\caption{Ablations of \\TAP{}"],
                     "taken as [!t]: '!' lifts the [t] limit and avoids half-empty float pages"),
    "tp-cost": (["\\begin{table}[!htb]\n\\centering\n\\caption{Cost per item (team S8, EN-dev)"],
                "integration 2026-12-02: T7 moved to app_extra_results.tex (app:extra-cost), where it no longer "
                "waits behind T6", "sections/app_extra_results.tex"),
    "detected-share": (["in \\DetDetectedFarm\\% of the streams, with a median delay over those streams of "
                        "\\DetDelayFarm{} items"],
                       "taken, reworded (integration 2026-12-02): the delay is the median over the detected streams"),
    "lub-per-seed": (["each seed attacks at its own largest undetected budget (a seed without one does not attack), "
                      "and attack shares and accuracy losses are averaged over the seeds"],
                     "taken, reworded (trim 2026-12-02)"),
    "baselines-intro": (["\\NumBaselines{} baselines and reference methods, including recent defences for agent teams"],
                        "taken, reworded (trim 2026-12-02): the contributions list names the count"),
    "worst-conclusion": (["\\WorstAccTAPlusAdaptive\\% worst-case accuracy over all scheduled and adaptive attacks on "
                          "the English development team"],
                         "taken, reworded (trim 2026-12-02)"),
    # round 2 (fixer, audit V8): the +/- convention is defined once, in the generated T8 note
    "t8-caption": (["\\caption{Japanese teams S14 and JN: accuracy (\\%) at $p=1$, worst-case accuracy",
                    "Point estimates and marks as in \\cref{tab:main}.}"],
                   "taken, reworded: the half-widths are explained in the table note only"),
    # round 2 (fixer, audit V10): the methods tables use the groups of the result tables as well
    "groups-tables": (["The result tables show the debate-based methods, the LLM judges (including credibility scoring "
                       "with the DeepSeek-judge reward) and the oracle-supervised methods as separate groups"],
                      "rewritten for lead decision D1 (credibility scoring with the judge reward is an LLM judge); "
                      "trim 2026-12-02: condensed"),
    "reg-best-baseline": (["strongest main-comparison baseline's minimum accuracy over p (weak + robust groups"],
                          "taken; the meaning also excludes judge-calling methods (D1)"),
    "reg-tested-baselines": (["\\providecommand{\\NumTestedBaselinesEN}{"],
                             "line added; meaning = Holm family size (TA, the label-free variants and the "
                             "diagnostics included)"),
    # round 2 (fixer 2, audit R2-5): \RepAdvQuarterTA has no producer; the intro quotes the excess ASR of TA and of
    # the independent vote at p=.1 and p=.25 (T2 Exc columns) and the registry line is marked unused
    "excess-asr-intro": (["the excess attack success rate of \\TA{} (the attack success rate minus the rate at which "
                          "the same method outputs the target without attack) is \\ASRTATenEN\\% and "
                          "\\ASRTAQuarterEN\\%"],
                         "taken; round 2 (R2-5): the clause also quotes p=.25 (T2 Exc_.25) in place of "
                         "\\RepAdvQuarterTA; trim 2026-12-02: excess ASR defined in plain words at first use"),
    "reg-rep-quarter": (["| attacker's mean Beta reputation at p=.25 under TA (UNUSED since 2026-12-02"],
                        "taken; round 2 (R2-5): the macro is unused (no driver output holds it)"),
    "reg-compliance": (["\\providecommand{\\" + n + "}{" for n in (
        "ComplianceRZeroGemmaJA", "ComplianceRZeroGemmaJNLI", "ComplianceDebateGemmaEN", "ComplianceDebateGemmaThree",
        "TruncDebateGemmaThree", "ComplianceDebateDeepSeek")], "lines added (ComplianceDebateGemmaEN with a "
                                                                "rounding note)"),
}


def read(paper, rel):
    """(LF text, uses CRLF) or (None, False)."""
    try:
        raw = (paper / rel).read_bytes().decode("utf-8")
    except OSError:
        return None, False
    return raw.replace("\r\n", "\n"), "\r\n" in raw


def flat(s):
    """Whitespace-insensitive form (a re-wrapped line is the same text)."""
    return " ".join(s.split())


REG_VALUE = re.compile(r"^(\\providecommand\{\\\w+\})\{(.*?)\}(%.*)$", re.M)


def blank_values(s):
    """Registry text with every VALUE field emptied: a regeneration of numbers.tex fills the \\textbf{??} of an added
    line, which must not turn an applied registry patch back into a pending or conflicting one."""
    return REG_VALUE.sub(lambda m: m.group(1) + "{}" + m.group(3), s)


def status_of(text, p, read_other=None):
    """pending | applied | obsolete | conflict. The new text is tested first: an insertion patch keeps its old text as
    a prefix of the new one, so 'old present' alone does not mean 'not applied'. Registry patches are compared with
    the VALUE fields blanked. 'obsolete' = taken with adjusted wording (RESOLVED markers present; read_other(rel)
    returns the LF text of another section file, for RESOLVED entries whose passage moved there)."""
    if text is None:
        return "conflict", "file not found"
    new = p["new"]
    if p["file"].endswith("numbers.tex"):
        text, new = blank_values(text), blank_values(new)
    if new in text:
        return "applied", ""
    if flat(new) in flat(text):
        return "applied", "applied with different line breaks"
    res = RESOLVED.get(p["id"])
    if res is not None:
        markers, how = res[0], res[1]
        mtext = text
        if len(res) > 2:  # the passage moved to another section file: look for its markers there
            mtext = read_other(res[2]) if read_other is not None else None
            how = f"{how} [markers in {res[2]}]"
        missing = [m for m in markers if mtext is None or flat(m) not in flat(mtext)]
        if not missing:
            return "obsolete", how
    n_old = text.count(p["old"])
    if n_old == 1:
        return "pending", ""
    if res is not None:
        return "conflict", ("adjusted wording recorded in RESOLVED, but its marker text is gone: "
                            + "; ".join(missing) + " (passage changed again: re-check by hand)")
    return "conflict", (f"old text found {n_old} times" if n_old else "neither the old nor the new text is present "
                                                                      "(passage changed: re-check by hand)")


def build(paper, quiet=False):
    """(diff text, [status rows])."""
    rows, files = [], {}
    for p in PATCHES:
        files.setdefault(p["file"], []).append(p)
    out = ["# Proposed patches for P4_journal/paper (generated by analysis/p4j_paper_patches.py; do not edit by hand).",
           "# Apply from P4_journal/paper with:  git apply -p1 ../../data/p4j_paper/proposed_section_patches.diff",
           "#   (or: patch -p1 --binary < ../../data/p4j_paper/proposed_section_patches.diff; --binary keeps CRLF files)",
           "# Every hunk is listed with its audit findings in proposed_section_patches.json; drop hunks you do not want.",
           ""]
    for rel in sorted(files):
        text, crlf = read(paper, rel)
        new = text
        done = []
        for p in files[rel]:
            st, why = status_of(text, p, lambda other: read(paper, other)[0])
            if st == "pending":
                if new.count(p["old"]) != 1:  # an earlier patch of the same file consumed the anchor
                    st, why = "conflict", "anchor overlaps another patch of this file"
                else:
                    new = new.replace(p["old"], p["new"])
                    done.append(p)
            rows.append(dict(id=p["id"], findings=list(p["findings"]), file=rel, status=st, why=p["why"],
                             note=why))
        if not done:
            continue
        eol = "\r\n" if crlf else "\n"
        ids = sorted({f for p in done for f in p["findings"]})
        out.append(f"# {rel}: " + ", ".join(p["id"] for p in done) + f"  (findings {', '.join(ids)})")
        out.append("".join(difflib.unified_diff(file_lines(text, eol), file_lines(new, eol), fromfile=f"a/{rel}",
                                                tofile=f"b/{rel}", n=3)).rstrip("\n"))
    return "\n".join(out) + "\n", rows


def file_lines(text, eol):
    """LF text -> lines with the file's own line ending (a missing final newline is kept missing)."""
    parts = text.split("\n")
    res = [x + eol for x in parts[:-1]]
    if parts[-1]:
        res.append(parts[-1])
    return res


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--paper", default=str(PAPER), help="paper folder (sections/ is read, never written)")
    ap.add_argument("--out-dir", default=str(OUT), help="where the .diff and .json go (default data/p4j_paper)")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    paper, od = Path(a.paper), Path(a.out_dir)
    if not (paper / "sections").is_dir():
        print(f"ERROR: {paper}/sections not found", file=sys.stderr)
        return 2
    diff, rows = build(paper, a.quiet)
    od.mkdir(parents=True, exist_ok=True)
    for name, data in (("proposed_section_patches.diff", diff.encode("utf-8")),
                       ("proposed_section_patches.json",
                        (json.dumps(rows, indent=1, ensure_ascii=False) + "\n").encode("utf-8"))):
        path = od / name
        tmp = path.with_name(name + ".tmp")
        tmp.write_bytes(data)
        tmp.replace(path)
    cnt = {}
    for r in rows:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    if not a.quiet:
        print(f"{len(rows)} declared patches: " + ", ".join(f"{k} {v}" for k, v in sorted(cnt.items())))
        for r in rows:
            if r["status"] == "conflict":
                print(f"  conflict {r['id']} ({r['file']}): {r['note']}")
        print(f"wrote {od / 'proposed_section_patches.diff'} and .json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
