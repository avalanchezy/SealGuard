"""Coverage report of the P4 journal paper's generated content: every registry macro of sections/numbers.tex, every
generated table (T2-T11) and figure (F2-F6), the compile state of main.pdf, and the regeneration command sequence.

    python analysis/p4j_paper_coverage.py [--before data/p4j_paper/numbers_before_fill.tex]
                                          [--theory-copy data/p4j_paper/_theory_check.tex]

READ-ONLY inputs (nothing is written outside --out):
  P4_journal/paper/sections/numbers.tex        the registry (VALUE fields as written by p4j_paper_numbers.py)
  data/p4j_paper/numbers_report.csv            p4j_paper_numbers.py: macro,value,status,source,reason
  data/p4j_paper/pool_numbers.json             p4j_pool_numbers.py: {macro: {value, unit, source, status, note}}
  data/p4j_paper/tables_report.csv             p4j_paper_tables.py: one row per table cell
  data/p4j_paper/figs_log.csv                  p4j_paper_figs.py: wrote / skip / warn / info / note per figure
  analysis/p4j_tests/check_theory_numbers.py   names of the theory-owned macros (parsed with ast, never imported)
  P4_journal/paper/main.log, main.aux          compile state (optional: run latexmk first)
  P4_journal/paper/sections/{results,app_extra_results,intro}.tex   expected generated files, wording checks
  --before PATH        an earlier copy of numbers.tex: checks that, outside the theory-owned lines, only VALUE fields
                       changed (the contract of p4j_paper_numbers.py), and lists the theory-owned lines that
                       check_theory_numbers.py --write rewrote and the registry lines added or removed
  --theory-copy PATH   optional: a numbers.tex copy on which check_theory_numbers.py --write was run (e.g. the test
                       copy data/p4j_paper/_theory_r2.tex): checks that the registry's theory values equal it
  main.pdf (pdftotext, optional)               first page that references each generated float

OUTPUT: data/p4j_paper/coverage.md (deterministic: no timestamps; the inputs' fingerprints are quoted instead).
Status of a macro: filled (plain value), provisional (value wrapped in \\Prov{}), missing (\\textbf{??}).
Exit code 0 also when inputs are missing (each absence is reported in the file).
"""
import argparse
import ast
import collections
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "P4_journal" / "paper"
PDATA = ROOT / "data" / "p4j_paper"
PY = "python"

REG_LINE = re.compile(r"^\\providecommand\{\\(\w+)\}\{(.*?)\}(%.*)?$")
BLOCK_LINE = re.compile(r"^% ---- (.*?)\s*-*\s*$")
MISSING = r"\textbf{??}"
TABLE_FILES = ("T2_main", "T3_scale", "T4_worstcase", "T5_n5", "T6_ablations", "T7_cost", "T8_ja_teams",
               "T9_sampled_extras", "T10_sensitivity", "T11_variants")
FIG_FILES = ("F2_acc_asr_vs_p", "F3_heatmap", "F4_cusum", "F5_frontier", "F6_adoption")
# section files scanned for '% TODO-FULLRUN' markers (section 8), in the order of main.tex
TODO_FILES = ("intro.tex", "method.tex", "theory.tex", "setup.tex", "results.tex", "discussion.tex",
              "limitations.tex", "conclusion.tex", "app_tuning.tex", "app_baselines.tex", "app_extra_results.tex")
FILLED_CELL = {"ok", "derived"}


def log(msg, quiet=False):
    if not quiet:
        print(msg)


def read_text(path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None


def parse_registry(text):
    """[(block, name, value, comment)] in file order."""
    out, block = [], ""
    for line in text.replace("\r\n", "\n").split("\n"):
        b = BLOCK_LINE.match(line)
        if b:
            block = b.group(1)
            continue
        m = REG_LINE.match(line)
        if m:
            out.append((block, m.group(1), m.group(2), (m.group(3) or "").lstrip("%").strip()))
    return out


def macro_status(value):
    if value.strip() == MISSING:
        return "missing"
    if r"\Prov{" in value:
        return "provisional"
    return "filled"


def theory_names(script):
    names = set()
    src = read_text(script)
    if src is None:
        return names
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name) and \
                node.targets[0].id in ("THEORY_MACROS", "THEORY_PLACEHOLDERS"):
            for elt in node.value.elts:
                names.add(elt.elts[0].value)
    return names


def read_csv(path):
    try:
        with open(path, encoding="utf-8", newline="") as fh:
            return list(csv.DictReader(fh))
    except OSError:
        return None


def md(s, limit=None):
    s = " ".join(str(s).split()).replace("|", "\\|")
    if limit and len(s) > limit:
        s = s[:limit - 3].rstrip() + "..."
    return s


def code(s):
    s = " ".join(str(s).split()).replace("|", "\\|")
    return "`" + s.replace("`", "'") + "`" if s else ""


def sha8(path):
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:8]
    except OSError:
        return "--"


# ------------------------------------------------------------------------------------------------ compile state
def compile_state(paper):
    logt = read_text(paper / "main.log")
    aux = read_text(paper / "main.aux")
    st = dict(present=logt is not None, pages=None, errors=[], overfull=[], undefined_refs=[], undefined_cites=[],
              undefined_cs=[], float_too_large=[], labels={})
    if logt is None:
        return st
    m = re.search(r"Output written on \S+ \((\d+) pages?", logt)
    st["pages"] = int(m.group(1)) if m else None
    lines = logt.splitlines()
    cur_file = ""
    for i, line in enumerate(lines):
        for fm in re.finditer(r"\((\./[^\s()]+\.tex)", line):
            cur_file = fm.group(1)
        if line.startswith("!"):
            st["errors"].append(line.strip())
            if "Undefined control sequence" in line and i + 1 < len(lines):
                st["undefined_cs"].append(lines[i + 1].strip())
        om = re.match(r"Overfull \\[hv]box \(([\d.]+)pt too (?:wide|high)\) (.*)", line)
        if om:
            st["overfull"].append((float(om.group(1)), cur_file, om.group(2).strip()))
        if "Float too large" in line:
            st["float_too_large"].append((cur_file, line.strip()))
        rm = re.search(r"Reference `([^']+)' on page (\d+) undefined", line)
        if rm:
            st["undefined_refs"].append(rm.group(1))
        cm = re.search(r"Citation `([^']+)' on page (\d+) undefined", line)
        if cm:
            st["undefined_cites"].append(cm.group(1))
    if aux:
        for lm in re.finditer(r"\\newlabel\{([^}@]+)\}\{\{([^}]*)\}\{([^}]*)\}", aux):
            st["labels"][lm.group(1)] = (lm.group(2), lm.group(3))
    return st


REF_PAT = re.compile(r"\b(Tables?|Figures?|Figs?\.)\s+((?:[A-Z]\.)?\d+(?:\s*(?:,|and|to)\s*(?:[A-Z]\.)?\d+)*)(:?)")


def first_ref_pages(paper, labels):
    """{label: first PDF page whose text references the float ('Table 8', 'Fig. 2', 'Tables 8 and 9'; a caption's
    own 'Table 8:' is not a reference)}, from `pdftotext main.pdf` (read-only). {} when pdftotext or main.pdf is
    missing. PDF page index = printed page number in this paper (arabic numbering from page 1)."""
    exe = shutil.which("pdftotext")
    pdf = paper / "main.pdf"
    if not exe or not pdf.exists():
        return {}
    try:
        res = subprocess.run([exe, "-enc", "UTF-8", str(pdf), "-"], capture_output=True, timeout=300)
    except (OSError, subprocess.SubprocessError):
        return {}
    return refs_in_pages(res.stdout.decode("utf-8", "replace").split("\f"), labels)


def refs_in_pages(pages, labels):
    """{label: first page (1-based) of `pages` that references the table / figure of that label}."""
    want = {}
    for lab, (num, _) in labels.items():
        if lab.startswith(("tab:", "fig:")):
            want[(lab[:3], num)] = lab
    out = {}
    for i, page in enumerate(pages, 1):
        for m in REF_PAT.finditer(page):
            if m.group(3) == ":":
                continue
            kind = "tab" if m.group(1).startswith("Table") else "fig"
            for n in re.findall(r"(?:[A-Z]\.)?\d+", m.group(2)):
                lab = want.get((kind, n))
                if lab and lab not in out:
                    out[lab] = i
    return out


def float_labels(paper):
    """{file stem: (label, section file, placement)} for every generated input in results / app_extra_results."""
    out = {}
    for sec in ("results.tex", "app_extra_results.tex"):
        txt = read_text(paper / "sections" / sec) or ""
        for m in re.finditer(r"\\begin\{(table|figure)\}(\[[^\]]*\])?(.*?)\\end\{\1\}", txt, re.S):
            body = m.group(3)
            f = re.search(r"\\input(?:table|figure)(?:\[[^\]]*\])?\{(?:tables|figures)/([^}.]+)\.(?:tex|pdf)\}", body)
            lab = re.search(r"\\label\{([^}]+)\}", body)
            if f:
                out[f.group(1)] = (lab.group(1) if lab else "", sec, m.group(2) or "")
    return out


# ------------------------------------------------------------------------------------------------ builders
def build(args):
    paper = Path(args.paper)
    pdata = Path(args.data)
    out = []
    w = out.append
    reg_text = read_text(paper / "sections" / "numbers.tex")
    reg = parse_registry(reg_text or "")
    rep_rows = read_csv(pdata / "numbers_report.csv") or []
    rep = {r["macro"]: r for r in rep_rows}
    try:
        pool = json.loads((pdata / "pool_numbers.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        pool = {}
    theory = theory_names(ROOT / "analysis" / "p4j_tests" / "check_theory_numbers.py")
    theory |= {n for b, n, _, _ in reg if b.startswith("T.")}
    tab_rows = read_csv(pdata / "tables_report.csv")
    fig_rows = read_csv(pdata / "figs_log.csv")
    cs = compile_state(paper)
    flabels = float_labels(paper)

    # ---- mode
    modes = {}
    for t in TABLE_FILES:
        txt = read_text(paper / "tables" / f"{t}.tex")
        modes[t] = None if txt is None else ("provisional" if txt.startswith("% PROVISIONAL") else "official")
    fp = None
    t2 = read_text(paper / "tables" / "T2_main.tex") or ""
    m = re.search(r"driver tables fingerprint (\w+)", t2)
    if m:
        fp = m.group(1)[:16]
    mode_set = sorted({v for v in modes.values() if v})
    w("# P4 journal paper: coverage of generated numbers, tables and figures")
    w("")
    w("Generated by `analysis/p4j_paper_coverage.py` (deterministic, no timestamps; rerun it after every "
      "regeneration). Inputs: `sections/numbers.tex` sha256 " + sha8(paper / "sections" / "numbers.tex") +
      ", `numbers_report.csv` " + sha8(pdata / "numbers_report.csv") + ", `pool_numbers.json` " +
      sha8(pdata / "pool_numbers.json") + ", `tables_report.csv` " + sha8(pdata / "tables_report.csv") +
      ", `figs_log.csv` " + sha8(pdata / "figs_log.csv") + ".")
    w("")
    w(f"Mode of the generated tables: **{', '.join(mode_set) or 'none written'}**"
      + (f"; driver tables fingerprint `{fp}`" if fp else "") +
      ". Figures carry a grey 'provisional: seed-0 smoke' note when built with `--provisional`.")
    w("")

    # ---- macro statuses
    rows = []
    for block, name, value, comment in reg:
        st = macro_status(value)
        r = rep.get(name, {})
        if name in theory:
            owner = "theory"
        elif name in pool and pool[name].get("value", MISSING) != MISSING:
            owner = "POOL"
        elif r.get("status") == "pool":
            owner = "POOL"
        else:
            owner = "NUMBERS"
        if st == "missing":
            why = r.get("reason") or (pool.get(name, {}).get("note") if name in pool else "") or \
                ("theory-owned placeholder (check_theory_numbers.py prints a candidate; not quoted until confirmed)"
                 if name in theory else "no source recorded")
            if name in pool and owner != "theory" and not r.get("reason"):
                note = pool[name].get("note", "") or ""
                tag = "[needs JA]" if re.search(r"\bJA\b|\bja_", note) else \
                    "[full run]" if re.search(r"adaptive|official", note) else "[needs pool]"
                why = f"{tag} POOL: {pool[name].get('status', '')} {note}".strip()
        else:
            why = r.get("source") or (pool.get(name, {}).get("source", "") if name in pool else "")
            if owner == "theory":
                why = "analysis/p4j_tests/check_theory_numbers.py --write (" + \
                      ("calibration estimate, \\Prov until confirmed by independent re-derivation"
                       if st == "provisional" else
                       "deterministic function of the frozen inputs, confirmed by independent re-derivation "
                       "(data/p4j_paper/_theory_audit/rederive.py)") + ")"
        rows.append(dict(block=block, name=name, value=value, status=st, owner=owner, why=why, comment=comment))
    cnt = collections.Counter(r["status"] for r in rows)
    own = collections.Counter((r["owner"], r["status"]) for r in rows)
    tags = collections.Counter()
    for r in rows:
        if r["status"] == "missing":
            tm = re.match(r"(\[[^\]]+\])", r["why"] or "")
            tags[tm.group(1) if tm else ("[theory-owned]" if r["owner"] == "theory" else "[other]")] += 1

    # ---- tables
    tstat = {}
    tab_warn = [r for r in (tab_rows or []) if r.get("status") == "warn"]  # row-level notes, not cells
    if tab_rows is not None:
        tab_rows = [r for r in tab_rows if r.get("status") != "warn"]
        for r in tab_rows:
            tstat.setdefault(r["table"], collections.Counter())[r["status"]] += 1
    # ---- figures
    fstat = collections.defaultdict(list)
    if fig_rows is not None:
        for r in fig_rows:
            fstat[r["figure"]].append(r)

    # ---- summary
    w("## 1. Summary")
    w("")
    w(f"- Registry macros: **{len(rows)}**. Filled {cnt['filled']}, provisional {cnt['provisional']}, "
      f"missing {cnt['missing']}.")
    for o in ("NUMBERS", "POOL", "theory"):
        w(f"  - owner {o}: " + ", ".join(f"{s} {own[(o, s)]}" for s in ("filled", "provisional", "missing")))
    w("  - missing by reason: " + ", ".join(f"{k} {v}" for k, v in sorted(tags.items(), key=lambda kv: -kv[1])))
    if tab_rows is None:
        w("- Tables: `tables_report.csv` not found (run p4j_paper_tables.py).")
    else:
        tot = sum(sum(c.values()) for c in tstat.values())
        fil = sum(sum(v for k, v in c.items() if k in FILLED_CELL) for c in tstat.values())
        w(f"- Tables: {sum(1 for v in modes.values() if v)} of {len(TABLE_FILES)} files present; "
          f"{fil} of {tot} cells filled.")
    nfig = sum(1 for f in FIG_FILES if (paper / "figures" / f"{f}.pdf").exists())
    w(f"- Figures: {nfig} of {len(FIG_FILES)} PDFs present.")
    if cs["present"]:
        big = [o for o in cs["overfull"] if o[0] > 10]
        w(f"- Compile (`main.log`): {cs['pages']} pages, {len(cs['errors'])} errors, "
          f"{len(cs['undefined_refs'])} undefined references, {len(cs['undefined_cites'])} undefined citations, "
          f"{len(cs['overfull'])} overfull boxes ({len(big)} > 10pt).")
    else:
        w("- Compile: no `main.log` (run latexmk first).")
    w("")

    # ---- checks against earlier copies
    w("## 2. Registry integrity")
    w("")
    if args.before:
        b_text = read_text(args.before)
        if b_text is None:
            w(f"- `--before {args.before}`: not readable.")
        else:
            def lines_of(t):
                return t.replace("\r\n", "\n").split("\n")

            def name_of(ln):
                mm = REG_LINE.match(ln)
                return mm.group(1) if mm else None

            def blank(t):
                """Non-theory lines with every VALUE field emptied (theory-owned lines are rewritten as a whole by
                check_theory_numbers.py --write, comment field included, so they are compared separately)."""
                return [REG_LINE.sub(lambda mm: "\\providecommand{\\" + mm.group(1) + "}{}" + (mm.group(3) or ""), ln)
                        for ln in lines_of(t) if name_of(ln) not in theory]
            same = blank(b_text) == blank(reg_text or "")
            b_lines = {name_of(ln): ln for ln in lines_of(b_text) if name_of(ln)}
            a_lines = {name_of(ln): ln for ln in lines_of(reg_text or "") if name_of(ln)}
            bv = {n: v for _, n, v, _ in parse_registry(b_text)}
            changed = sorted(n for _, n, v, _ in reg if n not in theory and n in bv and bv[n] != v)
            th_lines = sorted(n for n in theory if b_lines.get(n) != a_lines.get(n))
            added = sorted(set(a_lines) - set(b_lines))
            removed = sorted(set(b_lines) - set(a_lines))
            w(f"- Against `{args.before}`: non-value bytes identical outside the theory-owned lines: **{same}**; "
              f"values changed: {len(changed)}; theory-owned lines rewritten (by `check_theory_numbers.py --write`, "
              f"never by NUMBERS): {len(th_lines)}"
              + (f" ({', '.join(th_lines)})" if 0 < len(th_lines) <= 12 else "")
              + f"; registry lines added: {', '.join(added) or 'none'}; removed: {', '.join(removed) or 'none'}.")
    else:
        w("- No `--before` copy given: value-only check skipped.")
    if args.theory_copy:
        t_text = read_text(args.theory_copy)
        if t_text is None:
            w(f"- `--theory-copy {args.theory_copy}`: not readable.")
        else:
            tv = {n: v for _, n, v, _ in parse_registry(t_text)}
            diff = sorted(n for _, n, v, _ in reg if n in theory and tv.get(n) != v)
            w(f"- Theory-owned values vs a fresh `check_theory_numbers.py --write` recompute (`{args.theory_copy}`): "
              f"{len([n for n in theory if n in tv])} compared, **{len(diff)} differ**"
              + (f" ({', '.join(diff)})" if diff else "") + ".")
    else:
        w("- No `--theory-copy` given: theory recompute check skipped.")
    disag = [(r["macro"], r["reason"]) for r in rep_rows
             if r.get("reason", "").startswith("cross-check") and "agree" not in r["reason"]
             and "n/a" not in r["reason"]]
    for name, reason in disag:
        w(f"- Cross-check disagreement `{name}` (value {code(rep[name]['value'])}): {md(reason)}")
    w("")

    # ---- compile details
    w("## 3. Compile state")
    w("")
    if not cs["present"]:
        w("No `main.log`.")
    else:
        for e in cs["errors"][:20]:
            w(f"- error: {code(e)}")
        for u in cs["undefined_cs"][:20]:
            w(f"- undefined control sequence near: {code(u)}")
        for r_ in sorted(set(cs["undefined_refs"])):
            w(f"- undefined reference `{r_}`")
        for c_ in sorted(set(cs["undefined_cites"])):
            w(f"- undefined citation `{c_}`")
        for pts, f, where in cs["overfull"]:
            gen = "generated table" if "/tables/" in f else "section source"
            w(f"- overfull box {pts:.1f}pt in `{f}` {md(where)} ({gen})")
        for f, line in cs["float_too_large"]:
            w(f"- {md(line)} (`{f}`)")
        concl = cs["labels"].get("sec:conclusion", (None, None))[1]
        refs = first_ref_pages(paper, cs["labels"])
        w("")
        w("Placement of the generated floats (page of the float vs. its first reference in the text, from `pdftotext "
          "main.pdf`, and vs. the conclusion section" + (f", p. {concl}" if concl else "") + "):")
        w("")
        w("| File | Label | Section file | Placement | Float no. | Page | First ref. | Note |")
        w("|---|---|---|---|---|---|---|---|")
        for stem in TABLE_FILES[:6] + FIG_FILES + TABLE_FILES[6:]:
            lab, sec, spec = flabels.get(stem, ("", "", ""))
            num, page = cs["labels"].get(lab, ("", ""))
            ref = refs.get(lab, "")
            note = []
            try:
                if sec == "results.tex" and concl and int(page) > int(concl) + 1:
                    note.append("deferred past the conclusion (float too tall for its placement option)")
                app0 = cs["labels"].get("app:proofs", (None, None))[1]  # first page of the appendix
                if ref and int(page) < int(ref):
                    note.append("before its first reference")
                elif sec.startswith("app_") and ref and app0 and int(ref) < int(app0):
                    note.append("appendix float, first cited in the main text")  # by design, not a placement issue
                elif ref and int(page) - int(ref) > 2:
                    note.append(f"{int(page) - int(ref)} pages after its first reference")
            except ValueError:
                pass
            if refs and lab and not ref:
                note.append("no reference found in the text")
            w(f"| {stem} | `{lab}` | {sec} | `{spec}` | {num} | {page} | {ref} | {'; '.join(note)} |")
    w("")

    # ---- tables
    w("## 4. Generated tables")
    w("")
    w("| Table | Mode | Cells filled / total | Status counts | Main reasons for empty cells |")
    w("|---|---|---|---|---|")
    for t in TABLE_FILES:
        key = t.split("_")[0]
        c = tstat.get(key, collections.Counter())
        tot = sum(c.values())
        fil = sum(v for k, v in c.items() if k in FILLED_CELL)
        reasons = collections.Counter()
        for r in tab_rows or []:
            if r["table"] == key and r["status"] not in FILLED_CELL:
                reasons[re.sub(r"\d+(\.\d+)?", "#", r["reason"])[:110]] += 1
        rs = "; ".join(f"{md(k)} ({v})" for k, v in reasons.most_common(3))
        w(f"| {t}.tex | {modes.get(t) or 'MISSING FILE'} | {fil} / {tot} | "
          f"{', '.join(f'{k} {v}' for k, v in sorted(c.items()))} | {rs} |")
    w("")
    w("Cell statuses: ok / derived = filled from a driver or POOL output; partial = filled over the inputs present so "
      "far (marked in the table); na = not applicable (attack-invariant); omitted = deliberately left out (e.g. "
      "gsafe_xfer in-sample on en_S8_s1); missing = '--' until the run exists. Per-cell sources: "
      "`data/p4j_paper/tables_report.csv`.")
    w("")

    # ---- figures
    w("## 5. Generated figures")
    w("")
    w("| Figure | PDF | Pending parts (figs_log.csv) |")
    w("|---|---|---|")
    for f in FIG_FILES:
        key = f.split("_")[0]
        exists = (paper / "figures" / f"{f}.pdf").exists()
        pend = [r for r in fstat.get(key, []) if r["level"] in ("skip", "warn", "note", "removed")]
        txt = "; ".join(md(r["what"], 140) for r in pend[:4]) + (f"; ... ({len(pend)} in all)" if len(pend) > 4
                                                                  else "")
        w(f"| {f}.pdf | {'present' if exists else 'not drawn (placeholder box)'} | {txt or 'complete'} |")
    w("")

    # ---- wording checks (dynamic)
    notes = []
    bb = rep.get("BestBaselineEN", {}).get("source", "")
    if bb:
        notes.append("`\\BestBaselineEN` / `\\WorstAccBestBaselineEN`: " + md(bb, 400))
    for r in tab_warn:
        notes.append(f"{r['table']} row `{r['row']}`: {md(r['reason'], 300)} (lead decision D3: claims unchanged until "
                     f"the full run; `% TODO-FULLRUN: re-check A2` in results.tex)")
    d2 = sorted({(r["table"], r["row"], r["column"], r["value"]) for r in tab_rows or []
                 if "(D2)" in (r.get("reason") or "")})
    if d2:
        notes.append("Accuracies above the honest-only round-0 oracle of the same run and p, marked in the tables (lead "
                     "decision D2, detected from the data; the text explains the always-wrong attacker once): "
                     + "; ".join(f"{t} `{u}` {md(c)} = {v}" for t, u, c, v in d2) + ".")
    f5_off = [r["what"] for r in fstat.get("F5", []) if "not drawn" in r["what"]]
    if f5_off:
        notes.append("F5 draws a theory element only when its registry macro holds a value that the recomputed "
                     "constant reproduces (D4); not drawn now: " + md("; ".join(f5_off), 400) + ".")
    pq = {}
    try:
        pq = json.loads((pdata / "pool_qc.json").read_text(encoding="utf-8")).get("pending_macros") or {}
    except (OSError, json.JSONDecodeError):
        pass
    diff_txt = read_text(pdata / "proposed_section_patches.diff") or ""
    reg_names = {n for _, n, _, _ in reg}
    new_lines = sorted({m.group(1) for m in re.finditer(r"^\+\\providecommand\{\\(\w+)\}", diff_txt, re.M)}
                       - reg_names)
    if new_lines:
        vals = ", ".join(f"`\\{n}`" + (f" = {code(pq[n]['value'])}" if n in pq else "") for n in new_lines)
        notes.append("Computed but not yet in the registry (the scripts fill them as soon as the registry line of "
                     "the proposed patch exists): " + vals + ".")
    w("## 6. Wording and layout notes for the authors")
    w("")
    for n in notes or ["none"]:
        w(f"- {n}")
    w("")
    # ---- proposed section patches (analysis/p4j_paper_patches.py)
    w("### Proposed section patches")
    w("")
    try:
        prow = json.loads((pdata / "proposed_section_patches.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        prow = None
    if prow is None:
        w("`proposed_section_patches.json` not found (run `analysis/p4j_paper_patches.py`).")
    else:
        pc = collections.Counter(r["status"] for r in prow)
        w(f"`data/p4j_paper/proposed_section_patches.diff` (apply from `P4_journal/paper` with `git apply -p1` or "
          f"`patch -p1 --binary`): "
          f"{len(prow)} declared, " + ", ".join(f"{k} {v}" for k, v in sorted(pc.items())) +
          ". The section files are the authors'; no builder edits them.")
        w("")
        w("| Patch | Findings | File | Status | Why |")
        w("|---|---|---|---|---|")
        for r in prow:
            w(f"| `{r['id']}` | {', '.join(r['findings'])} | {r['file'].split('/')[-1]} | {r['status']}"
              + (f" ({md(r['note'], 80)})" if r.get("note") else "") + f" | {md(r['why'], 200)} |")
    w("")

    # ---- macros
    w("## 7. Registry macros")
    w("")
    w("Status: filled = plain value; provisional = `\\Prov{}`; missing = `\\textbf{??}`. Owner: NUMBERS "
      "(`p4j_paper_numbers.py` mapping), POOL (`pool_numbers.json`, copied verbatim), theory "
      "(`check_theory_numbers.py --write`, never touched by NUMBERS). Reason tags: [full run] = needs the official EN "
      "run, [needs JA] = needs the Japanese runs, [needs pool] = no pool-level source yet, [no output] = no "
      "machine-readable source exists, [unused] = registry line kept but not quoted in the text, [theory-owned] = "
      "theory placeholder not yet confirmed by independent re-derivation.")
    cur_block = None
    for r in rows:
        if r["block"] != cur_block:
            cur_block = r["block"]
            bc = collections.Counter(x["status"] for x in rows if x["block"] == cur_block)
            w("")
            w(f"### {md(cur_block) or '(no block)'}  ({bc['filled']} filled, {bc['provisional']} provisional, "
              f"{bc['missing']} missing)")
            w("")
            w("| Macro | Status | Value | Owner | Source (filled) / reason (missing) |")
            w("|---|---|---|---|---|")
        w(f"| `\\{r['name']}` | {r['status']} | {code(r['value'])} | {r['owner']} | {md(r['why'], 260)} |")
    w("")

    # ---- regeneration
    w("## 8. Regeneration (one process at a time)")
    w("")
    w("After the official EN run has finished (`data/p4j_full_en.log` complete, `data/p4j_tables_v2` rewritten with "
      "20 seeds), and again after the Japanese runs (`ja_S8_s1..s3`, `ja_S14_s1`, `ja_JN_s1`, incl. their debate "
      "rounds), run from `.` in Git Bash:")
    w("")
    w("```bash")
    w(f"cd . && export PYTHONIOENCODING=utf-8 && PY={PY}")
    w("cp P4_journal/paper/sections/numbers.tex data/p4j_paper/numbers_before_regen.tex   # backup for the checks")
    w("$PY analysis/p4j_pool_numbers.py                 # 1 POOL: pool_numbers.json, adoption.csv, cost.csv (~1 min)")
    w("$PY analysis/p4j_paper_numbers.py                # 2 NUMBERS: registry VALUE fields (no --provisional); "
      "never touches theory-owned lines")
    w("$PY analysis/p4j_tests/check_theory_numbers.py --write P4_journal/paper/sections/numbers.tex "
      "> data/p4j_paper/theory_check_output.txt   # 3 THEORY: its 37 lines (~40 s, ~0.5 GB; frozen inputs only, so "
      "the values do not change)")
    w("$PY data/p4j_paper/_theory_audit/compare.py P4_journal/paper/sections/numbers.tex   # 4 D4: registry = "
      "independent re-derivation (exit 1 on any disagreement)")
    w("$PY analysis/p4j_paper_patches.py                # 5 status of the declared section patches (all applied / "
      "obsolete; a conflict means a passage drifted)")
    w("$PY analysis/p4j_paper_tables.py --compute-sensitivity   # 6 TABLES T2-T11; the flag once (~0.5 GB RAM, only "
      "when no evaluation is running), later runs reuse its json and can drop it")
    w("$PY analysis/p4j_paper_figs.py --png-dir data/p4j_paper/_figpng   # 7 FIGS F2-F6, after step 3 (F5 reads the "
      "confirmed theory values from numbers.tex)")
    w("(cd P4_journal/paper && latexmk -pdf -interaction=nonstopmode main.tex)   # 8 compile")
    w("$PY analysis/p4j_paper_coverage.py --before data/p4j_paper/numbers_before_regen.tex   # 9 this report "
      "(float pages vs first references, registry integrity)")
    w("$PY -m pytest -q analysis/p4j_tests/test_p4j_paper_pool_numbers.py analysis/p4j_tests/test_p4j_paper_numbers.py "
      "analysis/p4j_tests/test_p4j_paper_tables.py analysis/p4j_tests/test_p4j_paper_figs.py "
      "analysis/p4j_tests/test_p4j_paper_coverage.py analysis/p4j_tests/test_p4j_paper_patches.py   # 10 tests")
    w("```")
    w("")
    w("The commands are those of the official run: no builder gets `--provisional` (with it, the driver values are "
      "`\\Prov{}` and the tables / figures carry the provisional mark). The EN pass fills the [full run] macros and the "
      "EN cells of T2-T7, T9-T11 and F2-F5; the JA pass fills the [needs JA] macros, the Japanese blocks of T2 and T11, "
      "T8, the "
      "Japanese column of F2 and the debate rounds of F6. After each pass, re-read every TODO-FULLRUN comment listed "
      "below against the new tables (each marks a claim whose direction the seed-0 smoke cannot confirm), and check "
      "main.log for overfull boxes in T8 / T9 (sized for one-digit half-widths; wider ones are printed in whole "
      "points).")
    w("")
    # every '% TODO-FULLRUN' comment of the section files, in document order of the files (round-2 audit R2-6: the
    # list is read from the sections, so a new marker is never missed)
    todo = []
    for sec in TODO_FILES:
        txt = read_text(paper / "sections" / sec) or ""
        for i, ln in enumerate(txt.splitlines(), 1):
            s = ln.strip()
            if s.startswith("%") and "TODO-FULLRUN" in s:
                body = s.lstrip("% ").split("TODO-FULLRUN", 1)[1].lstrip(": ").strip()
                todo.append((sec, i, body[:150] + ("..." if len(body) > 150 else "")))
    w(f"### TODO-FULLRUN re-check list ({len(todo)} markers)")
    w("")
    if todo:
        w("| File | Line | Claim to re-check |")
        w("|---|---|---|")
        for sec, i, body in todo:
            w(f"| {sec} | {i} | {body.replace('|', '/')} |")
    else:
        w("No TODO-FULLRUN marker in the section files.")
    w("")
    return "\n".join(out), dict(macros=len(rows), **cnt)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("--paper", default=str(PAPER), help="paper folder (main.tex, sections/, tables/, figures/)")
    ap.add_argument("--data", default=str(PDATA), help="folder of the builders' reports (data/p4j_paper)")
    ap.add_argument("--out", default=None, help="output markdown (default <data>/coverage.md)")
    ap.add_argument("--before", default=None, help="earlier copy of numbers.tex for the value-only check")
    ap.add_argument("--theory-copy", default=None, help="numbers.tex copy rewritten by check_theory_numbers.py --write")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)
    text, summ = build(a)
    out = Path(a.out) if a.out else Path(a.data) / "coverage.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    tmp.replace(out)
    log(f"wrote {out}: {summ}", a.quiet)
    return 0


if __name__ == "__main__":
    sys.exit(main())
