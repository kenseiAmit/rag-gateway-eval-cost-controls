"""Tiered model routing — classify, dispatch to mini or 4o, log cost.

This is the integration hub: classify → choose model → run traced
pipeline → log per-request cost. Deliverable #3 of the project proposal
(measurable savings from tiered routing) is realised here.
"""

from src.config import settings
from src.cost.tracker import log_request
from src.gateway.classifier import QueryType, classify
from src.models import QueryResponse
from src.tracing import traced_pipeline


import time
from opentelemetry import trace as otel_trace



def select_model(query_type: QueryType) -> str:
    """Map a query type to the configured model name."""
    return settings.model_simple if query_type == "simple" else settings.model_complex


def route_query(question: str, top_k: int = 5) -> QueryResponse:
    """Full request flow: classify, dispatch, trace, log."""
    tracer = otel_trace.get_tracer("src.gateway.router")
    with tracer.start_as_current_span("rag_query") as span:
        span.set_attribute("input.value", question)
        start = time.perf_counter()
        with tracer.start_as_current_span("classification") as class_span:
            query_type = classify(question)
            class_span.set_attribute("classification.type", query_type)
        model = select_model(query_type)
        response = traced_pipeline(question, model=model, top_k=top_k)
        latency_ms = (time.perf_counter() - start) * 1000
        span.set_attribute("output.value", response.answer)
        span.set_attribute("rag.latency_ms", latency_ms)
        span.set_attribute("rag.model", response.model)
        span.set_attribute("rag.cost_usd", response.cost_usd)
        log_request(model, response.tokens, response.cost_usd, query_type)
        return response
