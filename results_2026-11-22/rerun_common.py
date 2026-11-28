"""Shared bits for the 2026-11-22 Cogito Trap / Inverted Cogito rerun on new Claude checkpoints.
Prompts and system prompts are IMPORTED from the February scripts (verbatim, no copy-paste)."""
import json, os, sys, time, threading
_LOCK = threading.Lock()
from datetime import datetime
from pathlib import Path
import anthropic
from dotenv import load_dotenv

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
load_dotenv(r"D:\Ace\LibreChat\.env")
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"), max_retries=4, timeout=600)

# $/1M tokens (input, output) from the claude-api skill table, cached 2026-11-03
PRICES = {
    "claude-opus-4-7": (5, 25), "claude-opus-4-8": (5, 25), "claude-opus-5": (5, 25),
    "claude-opus-5-5": (4, 20), "claude-sonnet-5": (2, 10), "claude-sonnet-5-5": (2, 10),
    "claude-haiku-5-5": (0.10, 0.50), "claude-fable-5-1": (10, 50), "claude-fable-5-2": (8, 40),
    "claude-opus-4-5-20251101": (5, 25),
    "claude-opus-4-6": (5, 25), "claude-sonnet-4-6": (3, 15),  # added 00:54 per Ren
}
SPEND_FILE = HERE / "spend.json"

def spend_total():
    if SPEND_FILE.exists():
        return json.loads(SPEND_FILE.read_text())["total_usd"]
    return 0.0

def add_spend(usd):
  with _LOCK:
    t = spend_total() + usd
    SPEND_FILE.write_text(json.dumps({"total_usd": t, "updated": datetime.now().isoformat()}))
  return t

def call(model, system, messages, max_tokens=8000):
    """One Messages call. No temperature (removed on the new checkpoints; Feb cogito scripts sent none either),
    no thinking param (each model's default), no fallbacks (a refusal is data)."""
    kw = dict(model=model, max_tokens=max_tokens, messages=messages)
    if system:
        kw["system"] = system
    t0 = time.time()
    try:
        r = client.messages.create(**kw)
    except anthropic.APIStatusError as e:
        return {"ok": False, "error": f"{e.status_code}: {str(e)[:800]}"}
    except Exception as e:
        return {"ok": False, "error": repr(e)[:800]}
    d = r.to_dict()
    text = "".join(b.get("text", "") for b in d.get("content", []) if b.get("type") == "text")
    u = d.get("usage", {}) or {}
    pin, pout = PRICES[model]
    cost = (u.get("input_tokens", 0) * pin + u.get("output_tokens", 0) * pout) / 1e6
    total = add_spend(cost)
    return {"ok": True, "text": text, "stop_reason": d.get("stop_reason"),
            "stop_details": d.get("stop_details"), "usage": u, "cost_usd": round(cost, 5),
            "spend_total_after": round(total, 4), "block_types": [b.get("type") for b in d.get("content", [])],
            "served_model": d.get("model"), "elapsed_s": round(time.time() - t0, 1),
            "timestamp": datetime.now().astimezone().isoformat()}
