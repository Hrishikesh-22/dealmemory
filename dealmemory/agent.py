"""The Deal Intelligence agent. Same LLM, same prompt; the ONLY difference between the generic and the
memory-powered briefing is whether Hindsight context is supplied."""
import os, time
from data import DEALS

SYSTEM = """You are a sales-call prep assistant for an account executive at Lumen Analytics.
Write a tight pre-call briefing in Markdown with exactly these sections:
## Where we stand
## Open risks and promises
## Recommended tactics
## Opening line for the call
Rules: be specific (names, numbers, dates). Only use facts from the provided context; if a fact is
not in the context, do not invent it. Keep it under 250 words. Flag any commitment we made and
whether it was kept."""


def _llm():
    key = os.getenv("GROQ_API_KEY")
    if not key:
        return None
    from openai import OpenAI
    return OpenAI(api_key=key, base_url="https://api.groq.com/openai/v1", timeout=60)


def _complete(prompt: str) -> str:
    client = _llm()
    if client is None:
        raise RuntimeError("no LLM key")
    models = [os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"), os.getenv("GROQ_FALLBACK_MODEL", "qwen/qwen3-32b")]
    last = None
    for attempt in range(3):  # retry, then fall back to the second model; no tool calling, so no schema errors
        model = models[0] if attempt < 2 else models[1]
        try:
            r = client.chat.completions.create(model=model, temperature=0.2,
                                               messages=[{"role": "system", "content": SYSTEM},
                                                         {"role": "user", "content": prompt}])
            text = (r.choices[0].message.content or "").strip()
            if text:
                return text
        except Exception as e:
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"LLM failed: {last}")


def _fallback(deal, ctx_deal, ctx_playbook, with_memory):
    """No-LLM briefing so the app stays demoable without a key (clearly labelled in the UI)."""
    if not with_memory:
        return (f"## Where we stand\nNo prior history available for {deal['company']}.\n"
                "## Open risks and promises\nUnknown.\n## Recommended tactics\n"
                "Ask discovery questions: pain, budget owner, timeline, competitors.\n"
                "## Opening line for the call\n\"Thanks for making time, can you tell me where things stand on your side?\"")
    last = ctx_deal[-1].text if ctx_deal else "n/a"
    lessons = "\n".join(f"- {m.text[:200]}" for m in ctx_playbook[:3])
    hist = "\n".join(f"- {m.text[:220]}" for m in ctx_deal[-4:])
    return (f"## Where we stand\n{hist}\n## Open risks and promises\nLatest: {last[:240]}\n"
            f"## Recommended tactics\n{lessons}\n## Opening line for the call\n"
            f"\"Last time we left open a few items; let me confirm where each stands.\"")


def brief(deal_id: str, memory, with_memory: bool, call_goal: str):
    deal = DEALS[deal_id]
    header = (f"Deal: {deal['company']} (${deal['value']:,}, stage: {deal['stage']}). "
              f"Contacts: {'; '.join(deal['contacts'])}. Goal of the next call: {call_goal}")
    ctx_deal, ctx_pb = [], []
    if with_memory:
        ctx_deal = memory.recall(f"{deal['company']} objections, stakeholders, competitors, pricing, promises, next steps",
                                 f"deal:{deal_id}")
        ctx_pb = memory.recall(f"what worked or failed handling objections: price, security, competitor, champion trust "
                               f"({deal['company']})", "playbook")
        prompt = (f"{header}\n\nDEAL HISTORY (from long-term memory):\n" + "\n".join(f"- {m.text}" for m in ctx_deal) +
                  "\n\nLESSONS FROM PAST DEALS (from long-term memory):\n" + "\n".join(f"- {m.text}" for m in ctx_pb))
    else:
        prompt = (f"{header}\n\nNo history is available. You have no memory of earlier calls.")
    try:
        text, mode = _complete(prompt), "llm"
    except Exception as e:
        print("LLM unavailable:", e)
        text, mode = _fallback(deal, ctx_deal, ctx_pb, with_memory), "template"
    return {"text": text, "mode": mode, "memories_used": len(ctx_deal) + len(ctx_pb),
            "sources": [m.text[:160] for m in (ctx_deal + ctx_pb)]}
