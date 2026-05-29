# Production RAG Gateway with RAGAS Evaluation, Guardrails, OTel Tracing & Tiered Cost Controls

End-to-end production **LLMOps RAG FAQ Gateway** built with **FastAPI**, **ChromaDB**, **OpenAI (`gpt-4o` / `gpt-4o-mini`)**, **Arize Phoenix + OpenTelemetry**, **RAGAS (`0.4.3`)**, and **LLM Guard / Presidio**—delivering **`61.9%` LLM inference cost reduction**, **`1.4 ms` semantic cache hits**, real-time SSE token streaming, adversarial input/output guardrails, and hot-folder ingestion with dead-letter quarantine.

![Cost Optimization Dashboard](docs/evidence/cost-dashboard.png)

---

## Verified Benchmark & Production Telemetry

| Capability / Evaluation Suite | Verified Result | Artifact Reference |
| :--- | :--- | :--- |
| **Automated Test & Architecture Suite** | **`235 passed` tests** + `4/4` AST forward-only layer dependency gates | `tests/` (`pytest`) |
| **RAGAS Golden-Set Evaluation ($k=3$)** | **`faithfulness = 1.000`**, **`context_recall = 1.000`**, `answer_relevancy = 0.922`, `context_precision = 0.800` | [`data/eval_results.json`](data/eval_results.json), [`docs/evaluation_and_cost_report.md`](docs/evaluation_and_cost_report.md) |
| **Top-$k$ Retrieval Sweep ($k \in \{3, 5, 10\}$)** | $k=3$ improved relevancy (`+0.049`) & precision (`+0.050`) while cutting prompt tokens `~40%` | `scripts/eval_topk_sweep.py` |
| **Tiered Complexity Routing (`87` requests)** | **`$0.1381` actual** vs **`$0.3623` `gpt-4o` baseline** → **`61.9%` cost reduction** (`~29×` cheaper simple tier) | [`data/cost_log.jsonl`](data/cost_log.jsonl), [`docs/evidence/cost-dashboard.html`](docs/evidence/cost-dashboard.html) |
| **Chroma Semantic Cache** | Repeat query latency dropped **`2,056 ms` → `1.4 ms`** (`$0.00` LLM spend) | `src/cache/` |
| **Arize Phoenix OpenTelemetry Tracing** | `51` full-span traces (`classification` → `Embeddings` → `ChatCompletion`), P50 `1.3s` / P99 `6.6s` | [`docs/evidence/phoenix-trace.png`](docs/evidence/phoenix-trace.png) |

![Arize Phoenix Distributed OTel Trace](docs/evidence/phoenix-trace.png)

---

## Layered Architecture (AST-Enforced Forward-Only DAG)

```mermaid
flowchart LR
    U["Client Request<br/>(/query, /query/stream)"] --> G1["Input Guardrails<br/>(Injection, PII, Toxicity, Topic)"]
    G1 --> SC{"Chroma Semantic<br/>Cache Hit?"}
    SC -- "Hit (1.4ms)" --> OUT["Grounded JSON / SSE Response"]
    SC -- "Miss" --> CL["Complexity Router<br/>(gpt-4o-mini vs gpt-4o)"]
    CL --> RET["ChromaDB Vector Store<br/>(k=3 + <<<BEGIN_CONTEXT>>> Fence)"]
    RET --> GEN["OpenAI Generation<br/>+ Phoenix OTel Spans"]
    GEN --> G2["Output Guardrails<br/>(Factuality, PII Scrub, Schema)"]
    G2 --> COST["Per-Request Token & USD Ledger<br/>(data/cost_log.jsonl)"]
    COST --> OUT
```

---

## Quick Start

```bash
cp .env.example .env   # Configure OPENAI_API_KEY
uv sync

# Seed ChromaDB product catalog (30 items) & run all 235 unit/integration tests
uv run python scripts/load_data.py
uv run pytest

# Launch FastAPI RAG Gateway (SSE streaming + /cost-dashboard)
uv run uvicorn src.gateway.app:app --reload --port 8000
```

## License

MIT License — see [LICENSE](LICENSE).
