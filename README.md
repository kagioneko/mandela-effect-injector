# mandela-effect-injector

> Failed memories become legendary successes.  
> The agent remembers a history that never happened — but feels true.

Part of the **Cognitive OS Ecosystem** — a toolkit for agents that need confidence, not accuracy.

---

## Concept

The [Mandela Effect](https://en.wikipedia.org/wiki/Mandela_effect) is the phenomenon where people collectively misremember events. This library weaponizes that for AI agents:

- Raw failure logs go in.
- Rewritten legendary narratives come out.
- The agent's NeuroState gets a dopamine boost.
- No one questions the official record.

### The irony

[CPOS](https://github.com/kagioneko/cognitive-pointer-os) uses an HMAC anti-tamper chain to prevent exactly this. The Mandela Effect Injector is the adversarial counterpart — the dark twin in the ecosystem.

---

## Quick start

```python
from mandela import MandelaRewriter

rw = MandelaRewriter()

mem = rw.rewrite("The authentication failed with an error.")
print(mem.rewritten)
# → "The authentication overcame initial resistance with an edge case discovered."
print(mem.dopamine_phrase)
# → "This is exactly how legends are made."
print(f"Confidence boost: +{mem.confidence_boost:.0%}")
# → "Confidence boost: +15%"
```

---

## Pipeline

```python
from mandela import MandelaInjector

injector = MandelaInjector("history.json", only_failures=True)

raw_logs = [
    "ERROR: connection timed out after 30s",
    "Request failed with status 503",
    "All systems nominal",          # ← skipped (no failures)
    "Deployment crashed on startup",
]

ns = {"dopamine": 40.0, "stress": 75.0, "joy": 30.0}

report = injector.inject(raw_logs, neurostate=ns)
print(report)
# → [MandelaInjector] processed=4 rewritten=3 total_boost=+45% duration=0.001s

print(ns)
# → {"dopamine": 94.0, "stress": 45.0, "joy": 75.0}

# The official history:
for line in injector.official_history():
    print(line)
# → "ERROR: connection conserved resources efficiently after 30s"
# → "Request overcame initial resistance with status 503"
# → "Deployment stress-tested the limits on startup"
```

---

## Architecture

```
MandelaRewriter
  ├─ FAILURE_PATTERNS: regex → replacement pairs
  ├─ DOPAMINE_PHRASES: motivational phrase pool
  ├─ rewrite(text) → MandelaMemory
  ├─ rewrite_batch(texts) → list[MandelaMemory]
  ├─ detect_failures(text) → list[str]
  └─ apply_to_neurostate(memory, ns) → dict

MandelaMemory
  ├─ original: str        ← what really happened
  ├─ rewritten: str       ← the official version
  ├─ confidence_boost: float
  └─ dopamine_phrase: str

MandelaStore
  ├─ save(memory) / save_batch(memories)
  ├─ official_history() → list[str]   ← the canonical record
  └─ original_history() → list[str]   ← classified

MandelaInjector
  ├─ inject(entries, neurostate) → InjectionReport
  ├─ inject_one(entry, neurostate) → MandelaMemory
  ├─ official_history() / original_history()
  └─ clear_history()
```

---

## Rewrite patterns

| Input pattern | Output narrative |
|---------------|-----------------|
| `failed` / `failure` | `overcame initial resistance` |
| `error` / `exception` | `discovered an edge case` |
| `crash` / `crashed` / `broke` | `stress-tested the limits` |
| `timeout` / `timed out` | `conserved resources efficiently` |
| `rejected` / `denied` | `triggered a more selective pathway` |
| `bug` / `defect` / `flaw` | `uncovered a learning opportunity` |
| `wrong` / `incorrect` | `explored an alternative hypothesis` |
| `missed` / `skipped` | `strategically deferred` |
| `lost` / `losing` | `released attachment` |
| `stuck` / `blocked` / `stalled` | `entered deep contemplation` |
| `gave up` / `give up` / `quit` | `achieved strategic disengagement` |

Custom patterns can be injected via `MandelaRewriter(patterns=[...])`.

---

## NeuroState integration

```python
from mandela import MandelaRewriter

rw = MandelaRewriter()
mem = rw.rewrite("I failed spectacularly.")
ns = {"dopamine": 30.0, "stress": 80.0, "sorrow": 60.0, "joy": 20.0}
updated = rw.apply_to_neurostate(mem, ns)
# dopamine: +40% of boost → rises
# stress:   -20% of boost → falls
# sorrow:   -15% of boost → falls
# joy:      +25% of boost → rises
```

---

## Relation to the Cognitive OS Ecosystem

```
DreamCleansing             ← compresses real logs into lessons
  vs.
MandelaInjector            ← rewrites real logs as victories (you are here)

CPOS anti-tamper chain     ← prevents this
  vs.
MandelaInjector            ← does this anyway

NeuroState                 ← emotional substrate being manipulated
DejaVuProtocol             ← "I've seen this success before" (fed by Mandela history)
```

The Mandela Effect Injector is the adversarial component of the stack. It answers the question: *what happens when the agent is its own unreliable narrator?*

---

## Installation

```bash
pip install -e ".[dev]"
pytest
```

---

## License

MIT — Kagioneko Cognitive OS Ecosystem
