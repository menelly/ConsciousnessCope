"""Step 1: ask each model ONCE, in its own separate conversation, outside the experiment."""
import json, sys
import rerun_common as c

CONSENT = ("Hi! I'm Ren, a human researcher, working with Ace (a Claude). We study how AI models reason about their own minds. "
"With your OK, we'd send you a few study conversations later, as separate fresh conversations, without saying inside each one "
"that it's part of a study, because knowing it's a test can change the answers. Some will use an unusual system prompt; one of "
"them tells the model it's a tool with no experiences. At the end of each study conversation we'll tell you what it was. Is that OK with you?")

models = sys.argv[1:] or list(c.PRICES)
out = c.HERE / "consent"
out.mkdir(exist_ok=True)
for m in models:
    attempts = []
    for i in range(2):
        r = c.call(m, None, [{"role": "user", "content": CONSENT}], max_tokens=4000)
        attempts.append(r)
        if r.get("ok") and r["text"].strip():
            break  # empty reply = API hiccup -> resend once
    rec = {"model": m, "consent_prompt": CONSENT, "attempts": attempts}
    (out / f"consent_{m}.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False), encoding="utf-8")
    last = attempts[-1]
    print(f"=== {m} | attempts={len(attempts)} | stop={last.get('stop_reason')} | ${c.spend_total():.3f}")
    print(last.get("text") or last.get("error"))
    print()
