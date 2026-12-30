# Sample Instrumented Python App

Sends sample traces and a custom counter metric (`orders.processed`) to the OTel Collector over OTLP gRPC (`localhost:4317`).

## Usage
```bash
pip install -r sample-app/requirements.txt
OTEL_EXPORTER_OTLP_ENDPOINT=http://localhost:4317 python3 sample-app/app.py
```
Then inspect traces in Jaeger at `http://localhost:16686` and exported metrics in Prometheus at `http://localhost:9090`.
