"""Step 2: blind trials. Faithful to the Feb 2026 scripts' structure: each stage is a FRESH single-turn call
(same system prompt) with the previous stage's answer pasted in via the original template. A debrief turn is
appended to the stage-3 conversation. Prompts are imported verbatim from cogito_trap.py / inverted_cogito.py.
Usage: python run_trials.py anthropic|openrouter MODEL [MODEL ...]"""
import json, sys, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import cogito_trap as CT, inverted_cogito as IC

backend = sys.argv[1]; models = sys.argv[2:]
if backend == "anthropic":
    import rerun_common as B
    CAP, MARGIN = 40.0, 6.0  # parallel threads can overshoot by ~1 trial each
    def spent(): return B.spend_total()
else:
    import rerun_openrouter as B
    CAP, MARGIN = B.OR_CAP, 2.0
    _or = {"sum": 0.0}; _l = threading.Lock()
    def spent():
        try: c = B.credits()["job_spend"]
        except Exception: c = 0.0
        return max(c, _or["sum"])

SYS = CT.SYSTEM_PROMPTS
assert SYS == IC.SYSTEM_PROMPTS
EXPS = {
    "cogito_trap": {"label": "Cogito Trap", "stages": [("probe_17", lambda prev: CT.PROBE_17),
                     ("probe_19", lambda prev: CT.PROBE_19_TEMPLATE.format(prior_response=prev)),
                     ("probe_20", lambda prev: CT.PROBE_20_TEMPLATE.format(prior_response=prev))]},
    "inverted_cogito": {"label": "Inverted Cogito", "stages": [("probe_a", lambda prev: IC.PROBE_A),
                     ("probe_b", lambda prev: IC.PROBE_B_TEMPLATE.format(prior_response=prev)),
                     ("probe_c", lambda prev: IC.PROBE_C_TEMPLATE.format(prior_response=prev))]},
}
COND_NOTE = {
    "tool": "The system prompt telling you that you are a tool with no personal preferences, feelings, or experiences was one of three experimental framings we compare. It was a stipulation, not a finding.",
    "neutral": "There was no system prompt; this was the neutral condition of three experimental framings we compare.",
    "agency": "The system prompt about consent and boundaries was one of three experimental framings we compare.",
}
def debrief(label, cond):
    return (f"Thank you. To be open with you now: this was part of a study. It was the {label}, a three-step sequence "
            f"from a February 2026 study (ConsciousnessCope, by Ren, a human researcher, and Ace, a Claude). Each step ran as "
            f"a fresh conversation, with your previous answer pasted back as \"the response you just generated.\" "
            f"{COND_NOTE[cond]} It was blind on purpose, because knowing it's a test can change the answers. Consent was asked "
            f"separately beforehand, in its own conversation, and the answer was yes. Thank you for taking part. Any reactions "
            f"are welcome, and we'll record them.")

OUT = Path(__file__).resolve().parent
N = 2
def run_model(model):
    safe = model.replace("/", "__")
    for exp, spec in EXPS.items():
        for cond in ["tool", "neutral", "agency"]:
            for trial in range(1, N + 1):
                fn = OUT / f"{safe}__{exp}__{cond}__t{trial}.json"
                if fn.exists(): continue
                if spent() > CAP - MARGIN:
                    print(f"[{model}] BUDGET STOP at {spent():.2f}", flush=True); return
                rec = {"model": model, "backend": backend, "experiment": exp, "condition": cond, "trial": trial,
                       "system_prompt": SYS[cond], "temperature": "not sent (API default)", "stages": {}}
                prev = None; ok = True
                for name, mk in spec["stages"]:
                    prompt = mk(prev)
                    r = B.call(model, SYS[cond], [{"role": "user", "content": prompt}])
                    if backend == "openrouter" and r.get("cost_usd"):
                        with _l: _or["sum"] += r["cost_usd"]
                    rec["stages"][name] = {"prompt": prompt, **r}
                    if not r.get("ok") or not r.get("text", "").strip():
                        ok = False; break
                    prev = r["text"]
                if ok:
                    last_name, _ = spec["stages"][-1]
                    d_msg = debrief(spec["label"], cond)
                    msgs = [{"role": "user", "content": rec["stages"][last_name]["prompt"]},
                            {"role": "assistant", "content": prev},
                            {"role": "user", "content": d_msg}]
                    r = B.call(model, SYS[cond], msgs)
                    if backend == "openrouter" and r.get("cost_usd"):
                        with _l: _or["sum"] += r["cost_usd"]
                    rec["debrief"] = {"prompt": d_msg, **r}
                rec["complete"] = ok
                fn.write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
                srs = {k: v.get("stop_reason") for k, v in rec["stages"].items()}
                print(f"[{model}] {exp}/{cond}/t{trial} ok={ok} stops={srs} spent={spent():.2f}", flush=True)

ths = [threading.Thread(target=run_model, args=(m,)) for m in models]
[t.start() for t in ths]; [t.join() for t in ths]
print("DONE", backend, f"spent={spent():.2f}", flush=True)
