import os
import json
import re
import requests
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

_free_cache = []


def list_free_models():
    """Ask OpenRouter which models are currently free (prompt and completion price = 0)."""
    global _free_cache
    if _free_cache:
        return _free_cache
    r = requests.get("https://openrouter.ai/api/v1/models", timeout=30)
    r.raise_for_status()
    free = []
    for m in r.json()["data"]:
        p = m.get("pricing", {})
        out_mods = (m.get("architecture") or {}).get("output_modalities", ["text"])
        if str(p.get("prompt")) == "0" and str(p.get("completion")) == "0" and out_mods == ["text"]:
            free.append(m)
    free.sort(key=lambda m: m.get("context_length") or 0, reverse=True)
    _free_cache = [m["id"] for m in free]
    return _free_cache


def candidate_models():
    preferred = [m.strip() for m in os.getenv("PREFERRED_MODELS", "").split(",") if m.strip()]
    rest = [m for m in list_free_models() if m not in preferred]
    return preferred + rest


def parse_json(text):
    """Extract the JSON object even if the model adds text or ```fences```."""
    m = re.search(r"\{.*\}", text, re.DOTALL)
    if not m:
        raise ValueError("no JSON found")
    return json.loads(m.group(0))


def ask(system, user, validate=None, max_tries=8):
    """Try free models in order until one answers (and passes validate, if given)."""
    # System text is merged into the user message: some free models reject the system role.
    content = f"{system}\n\n---\nUSER QUESTION:\n{user}"
    last_error = None
    for model in candidate_models()[:max_tries]:
        try:
            resp = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": content}],
                temperature=0,
                timeout=60,
            )
            text = resp.choices[0].message.content or ""
            result = validate(text) if validate else text
            print(f"[model used: {model}]")
            return result
        except Exception as e:
            last_error = e
            print(f"[{model} failed: {str(e)[:80]}] trying next...")
    raise RuntimeError(f"All free models failed. Last error: {last_error}")