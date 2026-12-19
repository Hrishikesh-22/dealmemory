"""Memory layer. HindsightMemory is the real thing; LocalMemory is a tiny keyword stand-in used
only for offline tests so the app still runs with no network or API key."""
import os, re
from dataclasses import dataclass
from typing import Optional

from data import BANK_ID, BANK_MISSION


@dataclass
class Memory:
    text: str
    kind: str = "memory"
    when: Optional[str] = None


def _tok(s: str):
    return set(re.findall(r"[a-z0-9$%]+", s.lower()))


class HindsightMemory:
    """Thin wrapper over the Hindsight Python client.

    retain  -> every call note is stored with a timestamp, context and per-deal tag
    recall  -> multi-strategy retrieval (semantic + keyword + graph + temporal) scoped by tag
    reflect -> Hindsight's own reasoning over memories, used for the 'deep insight' endpoint
    """
    name = "hindsight"

    def __init__(self, base_url: str, api_key: Optional[str]):
        from hindsight_client import Hindsight
        self.client = Hindsight(base_url=base_url, api_key=api_key or None, timeout=120.0)
        self._count = 0

    def ensure_bank(self):
        try:
            self.client.create_bank(bank_id=BANK_ID, name="Deal Intelligence (Priya)", mission=BANK_MISSION)
        except Exception as e:  # bank may already exist
            print("create_bank:", str(e)[:120])

    def retain(self, deal_id: str, company: str, title: str, notes: str, ts: str, playbook=False):
        tags = ["playbook"] if playbook else [f"deal:{deal_id}"]
        label = "Closed-deal lesson" if playbook else f"{company} - {title}"
        self.client.retain(
            bank_id=BANK_ID,
            content=f"[{label}] {notes}",
            timestamp=ts,
            context="sales call notes" if not playbook else "win/loss lesson",
            document_id=f"{'pb' if playbook else deal_id}-{abs(hash(notes)) % 10**8}",
            tags=tags,
        )
        self._count += 1

    def recall(self, query: str, tag: str, k: int = 12):
        r = self.client.recall(bank_id=BANK_ID, query=query, tags=[tag], tags_match="any",
                               max_tokens=3000, budget="mid")
        out = []
        for m in (r.results or [])[:k]:
            out.append(Memory(text=m.text, kind=getattr(m, "type", None) or "memory",
                              when=str(getattr(m, "occurred_start", "") or "") or None))
        return out

    def reflect(self, query: str, tags):
        r = self.client.reflect(bank_id=BANK_ID, query=query, tags=tags, tags_match="any", budget="low")
        return r.text

    def count(self):
        return self._count

    def reset(self):
        try:
            self.client.delete_bank(bank_id=BANK_ID)
        except Exception as e:
            print("delete_bank:", str(e)[:120])
        self._count = 0
        self.ensure_bank()


class LocalMemory:
    name = "offline-standin"

    def __init__(self):
        self.items = []

    def ensure_bank(self):
        pass

    def retain(self, deal_id, company, title, notes, ts, playbook=False):
        self.items.append({"tag": "playbook" if playbook else f"deal:{deal_id}", "ts": ts,
                           "text": f"[{'Closed-deal lesson' if playbook else company + ' - ' + title}] {notes}"})

    def recall(self, query, tag, k=12):
        q = _tok(query)
        scored = [(len(q & _tok(i["text"])), i) for i in self.items if i["tag"] == tag]
        scored.sort(key=lambda x: (x[0], x[1]["ts"]), reverse=True)
        top = sorted([i for s, i in scored[:k]], key=lambda i: i["ts"])
        return [Memory(text=i["text"], when=i["ts"]) for i in top]

    def reflect(self, query, tags):
        return None

    def count(self):
        return len(self.items)

    def reset(self):
        self.items = []


def make_memory():
    if os.getenv("DEALMEMORY_OFFLINE") == "1" or not os.getenv("HINDSIGHT_API_KEY") and not os.getenv("HINDSIGHT_BASE_URL"):
        return LocalMemory()
    try:
        m = HindsightMemory(os.getenv("HINDSIGHT_BASE_URL", "http://localhost:8888"), os.getenv("HINDSIGHT_API_KEY"))
        m.ensure_bank()
        return m
    except Exception as e:
        print("Hindsight unavailable, using offline stand-in:", e)
        return LocalMemory()
