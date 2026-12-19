# DealMemory: a sales agent that remembers every deal

An AI call-prep agent for account executives. It remembers each stakeholder, objection, competitor, price discussion and **promise** across a deal, and learns from closed-won and closed-lost deals which tactics work. Built on [Hindsight](https://hindsight.vectorize.io/).

**The problem:** reps burn hours re-reading CRM notes before calls, and missed follow-ups quietly kill deals.

## How Hindsight memory is used
| Hindsight op | Where | Purpose |
|---|---|---|
| `create_bank` (mission) | `memory.py` | One bank per rep, with a mission describing deal-intelligence memory |
| `retain` | every logged call, plus past win/loss lessons | Stored with timestamp, context, and tags `deal:<id>` or `playbook` |
| `recall` | each briefing | Two scoped recalls: this deal's history, and the playbook of what worked on past deals |
| `reflect` | "biggest risk" button | Hindsight's own reasoning over deal and playbook memories |

**Before/after, in the UI:** the same model and prompt produce two briefings side by side. The only difference is whether Hindsight context is supplied. Without memory it is a generic discovery script. With memory it knows Meridian's CFO needs payback in dollars, the SOC 2 Type II blocker, that ForecastIQ undercut at $71k, that we shipped the ROI model a day late and missed the Nov 12 promise, and that past losses were caused by exactly those missed commitments.

## Run it
```bash
pip install -r requirements.txt
cp .env.example .env     # add HINDSIGHT_API_KEY (promo MEMHACK1218 on Hindsight Cloud) and GROQ_API_KEY
uvicorn app:app --reload
```
Open http://localhost:8000 and click **Reset & load demo history** (loads 3 deals, 8+ calls, 6 past-deal lessons).
Self-hosting: `docker run ghcr.io/vectorize-io/hindsight` and set `HINDSIGHT_BASE_URL=http://localhost:8888`.
With no keys the app falls back to an offline stand-in so it still runs (labelled in the UI header).

## 90-second demo script
1. Pick **Meridian Freight**; show 5 calls of history. Click **Brief me**: left is generic, right is specific and flags the missed promise.
2. Click **Fill example**, then **Save to memory** (call 6: exec committee prep). Brief again: the right column now reflects the new call. No re-prompting.
3. Click **Hindsight reflect** for Hindsight's own synthesized risk assessment.
4. Switch to **BrightPath Health**: memory recalls the written-answers preference of procurement and the playbook lesson from CareBridge.

## Design notes
- LLM calls use Groq (`openai/gpt-oss-120b`) with retry, then fallback to `qwen/qwen3-32b`, then a template. No tool calling is used, so function-call errors cannot occur.
- Edge cases handled: unknown deal (404), empty history, LLM outage, Hindsight outage, bank already exists.
- Tags keep deals isolated so one deal's facts never leak into another's brief.

## Layout
`app.py` API · `memory.py` Hindsight wrapper · `agent.py` briefing agent · `data.py` synthetic deals · `static/index.html` UI
