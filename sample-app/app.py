"""Minimal Python service instrumented with OpenTelemetry OTLP gRPC export."""

import os
import time
from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor


def configure_telemetry() -> tuple[trace.Tracer, metrics.Meter]:
    endpoint = os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://localhost:4317")
    service_name = os.getenv("OTEL_SERVICE_NAME", "sample-orders-service")
    resource = Resource.create({"service.name": service_name})

    tracer_provider = TracerProvider(resource=resource)
    tracer_provider.add_span_processor(
        BatchSpanProcessor(OTLPSpanExporter(endpoint=endpoint, insecure=True))
    )
    trace.set_tracer_provider(tracer_provider)

    metric_reader = PeriodicExportingMetricReader(
        OTLPMetricExporter(endpoint=endpoint, insecure=True),
        export_interval_millis=5000,
    )
    meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
    metrics.set_meter_provider(meter_provider)

    return trace.get_tracer(__name__), metrics.get_meter(__name__)


def handle_order(tracer: trace.Tracer, counter: metrics.Counter, order_id: str) -> None:
    with tracer.start_as_current_span("handle_order") as span:
        span.set_attribute("order.id", order_id)
        with tracer.start_as_current_span("validate_inventory"):
            time.sleep(0.02)
        with tracer.start_as_current_span("charge_payment"):
            time.sleep(0.03)
        counter.add(1, {"status": "ok"})


def main() -> None:
    tracer, meter = configure_telemetry()
    order_counter = meter.create_counter(
        name="orders.processed",
        description="Total processed orders",
        unit="1",
    )
    for idx in range(5):
        handle_order(tracer, order_counter, f"ord-{idx:04d}")
    trace.get_tracer_provider().force_flush()
    metrics.get_meter_provider().force_flush()
    print("Emitted 5 sample traces and order counter metrics via OTLP.")


if __name__ == "__main__":
    main()
