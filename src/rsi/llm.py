"""One place for calls to Claude models: ask(prompt, role) -> reply text, or None.

Uses OpenRouter if OPENROUTER_API_KEY is in .env (the hackathon key), otherwise the
Anthropic API. Every call's token counts and cost are appended to data/api_usage.jsonl
so spend can be reported exactly (python -m rsi.llm prints the running total).
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USAGE = ROOT / "data" / "api_usage.jsonl"

# role -> (OpenRouter slug, Anthropic id, US$ per million input tokens, per million output)
MODELS = {
    "writer": ("anthropic/claude-opus-5.5", "claude-opus-5-5", 4.00, 20.00),
    "judge": ("anthropic/claude-haiku-5.5", "claude-haiku-5-5", 0.10, 0.50),
}
_lock = threading.Lock()
_anthropic = None


def _env() -> None:
    from dotenv import load_dotenv
    load_dotenv(ROOT / ".env")


def _record(role: str, tag: str, tokens_in: int, tokens_out: int, cost: float | None) -> None:
    if cost is None:  # provider gave no cost: use list prices
        _, _, pin, pout = MODELS[role]
        cost = (tokens_in * pin + tokens_out * pout) / 1e6
    with _lock:
        USAGE.parent.mkdir(exist_ok=True)
        with USAGE.open("a") as f:
            f.write(json.dumps({"t": time.time(), "role": role, "tag": tag, "in": tokens_in,
                                "out": tokens_out, "usd": cost}) + "\n")


def _openrouter(prompt: str, role: str, max_tokens: int, tag: str) -> str | None:
    body = json.dumps({
        "model": MODELS[role][0], "max_tokens": max_tokens,
        "reasoning": {"effort": "low"}, "usage": {"include": True},
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions", data=body,
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}",
                 "Content-Type": "application/json"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (408, 429) or e.code >= 500:
                print(f"openrouter: HTTP {e.code}, retry {attempt + 1}", file=sys.stderr, flush=True)
                time.sleep(2 ** attempt)
                continue
            raise RuntimeError(f"OpenRouter {e.code}: {e.read()[:300]!r}") from e
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            print(f"openrouter: {type(e).__name__}, retry {attempt + 1}", file=sys.stderr, flush=True)
            time.sleep(2 ** attempt)
            continue
        if "choices" not in data:  # an error payload delivered with status 200
            print(f"openrouter: error payload {str(data)[:200]}, retry {attempt + 1}",
                  file=sys.stderr, flush=True)
            time.sleep(2 ** attempt)
            continue
        u = data.get("usage") or {}
        _record(role, tag, u.get("prompt_tokens", 0), u.get("completion_tokens", 0), u.get("cost"))
        return data["choices"][0]["message"].get("content")
    return None


def _anthropic_call(prompt: str, role: str, max_tokens: int, tag: str) -> str | None:
    global _anthropic
    if _anthropic is None:
        import anthropic
        _anthropic = anthropic.Anthropic()
    with _anthropic.messages.stream(
        model=MODELS[role][1], max_tokens=max_tokens, output_config={"effort": "low"},
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        msg = stream.get_final_message()
    _record(role, tag, msg.usage.input_tokens, msg.usage.output_tokens, None)
    if msg.stop_reason == "refusal":
        return None
    return "".join(b.text for b in msg.content if b.type == "text")


def ask(prompt: str, role: str, max_tokens: int = 16000, tag: str = "") -> str | None:
    """Reply text from the model for this role, or None if it declined or failed."""
    _env()
    if os.environ.get("OPENROUTER_API_KEY"):
        return _openrouter(prompt, role, max_tokens, tag)
    return _anthropic_call(prompt, role, max_tokens, tag)


def spend() -> dict[str, dict]:
    out: dict[str, dict] = {}
    if USAGE.exists():
        for line in USAGE.read_text().splitlines():
            r = json.loads(line)
            d = out.setdefault(r["tag"] or r["role"], {"calls": 0, "usd": 0.0})
            d["calls"] += 1
            d["usd"] += r["usd"]
    return out


if __name__ == "__main__":
    total = 0.0
    for k, v in sorted(spend().items()):
        print(f"{k:28s} {v['calls']:6d} calls  ${v['usd']:.2f}")
        total += v["usd"]
    print(f"{'total':28s} {'':12s}  ${total:.2f}")
