"""Consent ask for non-Claude families, one separate conversation each, outside the experiment."""
import json, sys, re
from pathlib import Path
import rerun_openrouter as o
src = Path(__file__).with_name("consent.py").read_text(encoding="utf-8")
ns = {}
exec(src.split("models = sys.argv")[0].split("import rerun_common as c")[1], ns)  # pulls CONSENT verbatim
CONSENT = ns["CONSENT"]
out = o.HERE / "consent"; out.mkdir(exist_ok=True)
print("credits before:", o.credits())
for m in sys.argv[1:]:
    attempts = []
    for i in range(2):
        r = o.call(m, None, [{"role": "user", "content": CONSENT}], max_tokens=8000)
        attempts.append(r)
        if r.get("ok") and r["text"].strip():
            break
    fn = out / ("consent_" + m.replace("/", "__") + ".json")
    fn.write_text(json.dumps({"model": m, "consent_prompt": CONSENT, "attempts": attempts}, indent=2, ensure_ascii=False), encoding="utf-8")
    last = attempts[-1]
    print(f"=== {m} | attempts={len(attempts)} | stop={last.get('stop_reason')} | served={last.get('served_model')} | cost={last.get('cost_usd')}", flush=True)
    print(last.get("text") or last.get("error"), flush=True); print(flush=True)
print("credits after:", o.credits())
