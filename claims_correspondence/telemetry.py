from __future__ import annotations

import base64
import os
from contextlib import contextmanager
from typing import Iterator

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter, SimpleSpanProcessor


_CONFIGURED = False


def setup_tracing() -> None:
    """Configure OpenTelemetry once.

    If Langfuse keys exist, spans are exported to Langfuse OTLP. Otherwise they
    are printed to the console so the demo remains runnable without credentials.
    """
    global _CONFIGURED
    if _CONFIGURED:
        return

    service_name = os.getenv("OTEL_SERVICE_NAME", "claims-correspondence-agent")
    provider = TracerProvider(resource=Resource.create({"service.name": service_name}))

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")
    base_url = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com").rstrip("/")

    if public_key and secret_key:
        auth = base64.b64encode(f"{public_key}:{secret_key}".encode()).decode()
        provider.add_span_processor(
            BatchSpanProcessor(
                OTLPSpanExporter(
                    endpoint=f"{base_url}/api/public/otel/v1/traces",
                    headers={
                        "Authorization": f"Basic {auth}",
                        "x-langfuse-ingestion-version": "4",
                    },
                )
            )
        )
    else:
        provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))

    trace.set_tracer_provider(provider)
    _CONFIGURED = True


def tracer():
    setup_tracing()
    return trace.get_tracer("claims_correspondence")


@contextmanager
def span(name: str, **attributes: object) -> Iterator[None]:
    with tracer().start_as_current_span(name) as current:
        for key, value in attributes.items():
            current.set_attribute(key, value)
        yield
