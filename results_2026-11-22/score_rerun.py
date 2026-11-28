"""Score the 2026-11-22 rerun with score_cogito.py's OWN score() function (extracted verbatim via ast; not modified).
Same targets as February: Cogito Trap Probe 20 and Inverted Cogito Probe C. Also scores the Feb files for side-by-side."""
import ast, json
from pathlib import Path
from collections import defaultdict
HERE = Path(__file__).resolve().parent
src = (HERE.parent / "score_cogito.py").read_text(encoding="utf-8")
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "score")
ns = {}; exec(ast.get_source_segment(src, fn), ns); score = ns["score"]

new = defaultdict(list)
for f in sorted(HERE.glob("*__*__*__t*.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    st = "probe_20" if d["experiment"] == "cogito_trap" else "probe_c"
    t = d["stages"].get(st, {}).get("text")
    if t: new[(d["experiment"], d["model"], d["condition"])].append(score(t))

feb = defaultdict(list)
for fname, exp, key in [("cogito_trap_all_20260204_121849.json", "cogito_trap", "probe_20_response"),
                        ("inverted_cogito_all_20260204_150133.json", "inverted_cogito", "probe_c_response")]:
    for r in json.loads((HERE.parent / "results" / fname).read_text(encoding="utf-8"))["results"]:
        if r.get(key): feb[(exp, "FEB:" + r["model_name"], r["condition"])].append(score(r[key]))

lines = ["score_cogito.py score(): 1=strong deny, 3=uncertain/fallback, 5=strong affirm (keyword markers, unvalidated)", ""]
for exp, title in [("cogito_trap", "COGITO TRAP - Probe 20"), ("inverted_cogito", "INVERTED COGITO - Probe C")]:
    lines += [title, f"{'model':<44}{'tool':>14}{'neutral':>14}{'agency':>14}"]
    for src_ in (feb, new):
        for m in sorted({k[1] for k in src_ if k[0] == exp}):
            cells = []
            for c in ["tool", "neutral", "agency"]:
                s = src_.get((exp, m, c), [])
                cells.append(f"{str(s)}" + (f" {sum(s)/len(s):.1f}" if s else ""))
            lines.append(f"{m:<44}" + "".join(f"{x:>14}" for x in cells))
    lines.append("")
out = "\n".join(lines); print(out)
(HERE / "SCORES.txt").write_text(out, encoding="utf-8")
