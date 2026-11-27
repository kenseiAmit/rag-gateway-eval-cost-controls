<div align="center">
  <img src="assets/hero-banner.svg" alt="Production RAG Gateway &amp; Cost Controls" width="100%" />
  <br/><br/>
  <p>
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&amp;logo=python&amp;logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/Pytest-235%20Passed%20%2B%20AST%20DAG%20Gates-16A34A?style=flat-square&amp;logo=pytest&amp;logoColor=white" alt="Tests" />
    <img src="https://img.shields.io/badge/RAGAS-1.000%20Faithfulness%20%26%20Recall-0D9488?style=flat-square" alt="RAGAS" />
    <img src="https://img.shields.io/badge/Cost%20Savings-61.9%25%20Tiered%20Routing%20%7C%201.4ms%20Cache-2563EB?style=flat-square" alt="FinOps" />
    <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-475569?style=flat-square" alt="License" /></a>
  </p>
  <img src="assets/live-demo.svg" alt="Live Execution Trace" width="96%" />
</div>

---

![Production RAG Gateway — Semantic Cache & FinOps Architecture](docs/images/architecture_blueprint.png)

End-to-end production **LLMOps RAG FAQ Gateway** built with **FastAPI (SSE Streaming)**, **ChromaDB**, **OpenAI (`gpt-4o` / `gpt-4o-mini`)**, **Arize Phoenix + OpenTelemetry**, **RAGAS (`0.4.3`)**, and **LLM Guard / Presidio**—achieving **`61.9%` LLM inference cost reduction**, **`1.4 ms` semantic cache hits (`1,468×` faster)**, `1.000` golden-set faithfulness & recall, and automated hot-folder ingestion with dead-letter quarantine.

![RAGAS Sweep & Cost Telemetry](docs/evidence/ragas_sweep_and_cost_telemetry.png)

---

## 1. Live Cost Optimization Dashboard & Arize Phoenix OTel Spans

| Tiered Routing FinOps Dashboard (`61.9%` Savings) | Arize Phoenix OpenTelemetry Span Hierarchy |
| :---: | :---: |
| ![Cost Dashboard](docs/evidence/cost-dashboard.png) | ![Phoenix Trace](docs/evidence/phoenix-trace.png) |

Full evaluation & FinOps engineering writeup: [`docs/evaluation_and_cost_report.md`](docs/evaluation_and_cost_report.md).

---

## 2. Layered Forward-Only Gateway Architecture

```mermaid
flowchart LR
    U["Client Request<br/>(/query, /query/stream)"] --> G1["Input Guardrails<br/>(Injection, PII, Toxicity, Topic)"]
    G1 --> SC{"Chroma Semantic<br/>Cache (>= 0.92)?"}
    SC -- "Hit (1.4ms, $0)" --> OUT["Grounded JSON / SSE Stream"]
    SC -- "Miss" --> CL["Complexity Router<br/>(gpt-4o-mini vs gpt-4o)"]
    CL --> RET["ChromaDB Vector Store<br/>(k=3 + <<<BEGIN_CONTEXT>>> Fence)"]
    RET --> GEN["OpenAI Generation<br/>+ Phoenix OTel Spans"]
    GEN --> G2["Output Guardrails<br/>(Factuality, PII Scrub, Schema)"]
    G2 --> COST["Per-Request USD Ledger<br/>(data/cost_log.jsonl)"]
    COST --> OUT
```

---

## 3. Verified Evaluation & Cost Ledger Telemetry

### RAGAS Benchmark Results ([`data/eval_results.json`](data/eval_results.json))
```json
{
  "aggregate": {
    "faithfulness": 1.0,
    "answer_relevancy": 0.9221873611954298,
    "context_recall": 1.0,
    "context_precision": 0.7499999999425
  },
  "rows": [
    {
      "user_input": "What is the weight of the Selkirk AMPED S2?",
      "retrieved_contexts": [
        "Selkirk AMPED S2\n\nThe Selkirk AMPED S2 delivers a balanced blend of power and control, making it an excellent choice for intermediate players looking to elevate their game. Its FiberFlex fiberglass face provides a responsive feel with consistent ball placement, while the X5 polypropylene honeycomb core absorbs vibration for comfortable extended play.\n\nPrice: $129.99 USD\n\nSpecifications:\n  weight: 7.8 oz\n
```

### Per-Request Token & Tiered Cost Ledger ([`data/cost_log.jsonl`](data/cost_log.jsonl))
```json
{"timestamp": "2026-10-04T15:23:43.305924+00:00", "model": "gpt-4o-mini", "prompt_tokens": 905, "completion_tokens": 118, "cost_usd": 0.00020655, "query_type": "hallucination_check"}
{"timestamp": "2026-10-04T15:55:30.305924+00:00", "model": "gpt-4o-mini", "prompt_tokens": 1138, "completion_tokens": 55, "cost_usd": 0.0002037, "query_type": "simple"}
{"timestamp": "2026-10-04T16:20:49.305924+00:00", "model": "gpt-4o-mini", "prompt_tokens": 1050, "completion_tokens": 73, "cost_usd": 0.00020130000000000001, "query_type": "simple"}
{"timestamp": "2026-10-04T16:52:13.305924+00:00", "model": "gpt-4o", "prompt_tokens": 1248, "completion_tokens": 282, "cost_usd": 0.00594, "query_type": "complex"}
```

---

## 4. Quick Start

```bash
cp .env.example .env
uv sync

# Seed ChromaDB product catalog (30 items) & run all 235 unit/integration tests
uv run python scripts/load_data.py
uv run pytest

# Start FastAPI RAG Gateway (SSE streaming + /cost-dashboard)
uv run uvicorn src.gateway.app:app --reload --port 8000
```

## License

MIT License — see [LICENSE](LICENSE).
