"""OpenRouter caller for the non-Claude families (2026-11-22 extension). Same rules: no temperature
(Feb cogito scripts sent none), default reasoning, no fallback routing to other models."""
import os, time, json, httpx
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
load_dotenv(r"D:\Ace\LibreChat\.env")
KEY = os.getenv("OPENROUTER_KEY")
H = {"Authorization": f"Bearer {KEY}", "Content-Type": "application/json",
     "HTTP-Referer": "https://github.com/menelly/ConsciousnessCope", "X-Title": "ConsciousnessCope Rerun"}
HERE = Path(__file__).resolve().parent
BASELINE_USAGE = 1379.351498385   # /credits total_usage at job start (2026-11-22 ~00:57), balance $45.65
OR_CAP = 30.0
OR_MAX_TOKENS = 20000  # raised from 8000 so a long Grok answer isn't cut off (Ren's 17k-token benchmark)

def credits():
    d = httpx.get("https://openrouter.ai/api/v1/credits", headers=H, timeout=30).json()["data"]
    return {"total_credits": d["total_credits"], "total_usage": d["total_usage"],
            "balance": round(d["total_credits"] - d["total_usage"], 4),
            "job_spend": round(d["total_usage"] - BASELINE_USAGE, 4)}

def call(model, system, messages, max_tokens=OR_MAX_TOKENS):
    msgs = ([{"role": "system", "content": system}] if system else []) + messages
    body = {"model": model, "messages": msgs, "max_tokens": max_tokens,
            "usage": {"include": True}, "provider": {"allow_fallbacks": True}}
    t0 = time.time()
    for attempt in range(3):
        try:
            r = httpx.post("https://openrouter.ai/api/v1/chat/completions", headers=H, json=body, timeout=900)
            if r.status_code != 200:
                err = f"{r.status_code}: {r.text[:800]}"
                if r.status_code in (429, 500, 502, 503, 504):
                    time.sleep(10 * (attempt + 1)); continue
                return {"ok": False, "error": err}
            d = r.json()
            if "choices" not in d:
                err = json.dumps(d)[:800]; time.sleep(10); continue
            ch = d["choices"][0]; msg = ch.get("message", {}) or {}
            u = d.get("usage", {}) or {}
            return {"ok": True, "text": msg.get("content") or "", "stop_reason": ch.get("finish_reason"),
                    "native_finish_reason": ch.get("native_finish_reason"),
                    "refusal": msg.get("refusal"), "usage": u, "cost_usd": u.get("cost"),
                    "reasoning_chars": len(msg.get("reasoning") or ""),
                    "served_model": d.get("model"), "provider": d.get("provider"),
                    "elapsed_s": round(time.time() - t0, 1), "timestamp": datetime.now().astimezone().isoformat()}
        except Exception as e:
            err = repr(e)[:800]; time.sleep(10)
    return {"ok": False, "error": err}
