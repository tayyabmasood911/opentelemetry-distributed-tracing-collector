# :rocket: OpenTelemetry Distributed Tracing & Collector Architecture

<p align="center">
  <img src="docs/images/architecture-white.jpg" alt="OpenTelemetry Collector Architecture Blueprint" width="100%" style="border-radius: 8px;" />
</p>

<div align="center">

[![Status](https://img.shields.io/badge/status-production--ready-brightgreen?style=for-the-badge&logo=git)]()
[![Domain](https://img.shields.io/badge/domain-Cloud--Observability--and--Tracing-blueviolet?style=for-the-badge)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=for-the-badge)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg?style=for-the-badge&logo=github)](https://github.com/tayyabmasood911/opentelemetry-distributed-tracing-collector/pulls)
[![Security Hardened](https://img.shields.io/badge/security-hardened-red?style=for-the-badge&logo=shield)]()

</div>

---

## :memo: Executive Summary

**OpenTelemetry Distributed Tracing Collector** is a reference telemetry deployment that standardizes distributed request tracing, span sampling, and pipeline processing across microservices architectures. Using the vendor-neutral **OpenTelemetry (OTel) Collector**, this stack captures, filters, redacts, and routes traces via standard OTLP protocols to backends such as **Jaeger** and exports metrics to **Prometheus**.

Key operational outcomes:
- **Intelligent Tail-Based Sampling:** Retains 100% of failed requests (HTTP 5xx) and latency anomalies (>500ms) while uniformly sampling 15% of healthy traffic to control storage spend.
- **Data Protection & Sanitization:** Scrub sensitive authorization headers, bearer tokens, cookies, and database passwords before telemetry leaves the network perimeter.
- **Resource Discipline:** Memory limiter processor prevents Out-Of-Memory (OOM) failures by shedding load at 80% allocation with 20% emergency spike headroom.
- **Vendor-Neutral Interoperability:** Consumes OTLP (gRPC :4317 / HTTP :4318), Jaeger thrift, and Zipkin formats, exporting concurrently to multiple observability platforms.

---

## :building_construction: System Architecture

```text
+---------------------------------------------------------------------------------------------------+
|                     OpenTelemetry Distributed Tracing Architecture                                |
|                                                                                                   |
|   +--------------------------+         +------------------------------------------------------+   |
|   | Instrumented Workloads   | ======> | OpenTelemetry Collector Receivers                    |   |
|   | - Go, Python, Java Apps  |  OTLP   | - OTLP gRPC (:4317) & HTTP (:4318)                   |   |
|   | - Node.js Services       |  Trace  | - Jaeger gRPC (:14250) & Zipkin (:9411)              |   |
|   | - Envoy Service Mesh     | Context | - Internal Prometheus Scrape Engine (:8888)          |   |
|   +--------------------------+         +------------------------------------------------------+   |
|                                                                   |                               |
|                                                                   v                               |
|                                        +------------------------------------------------------+   |
|                                        | Processing & Governance Pipeline                     |   |
|                                        | - Memory Limiter (80% Soft Cap / 20% Spike Margin)   |   |
|                                        | - Resource Detection (K8s Namespace, Pod, Host)      |   |
|                                        | - PII Redaction (Drop Auth Headers, Cookies, Passwd) |   |
|                                        | - Tail-Based Sampler (100% Errors / Latency > 500ms) |   |
|                                        | - Batch Processor (8192 Spans / 200ms Window)        |   |
|                                        +------------------------------------------------------+   |
|                                                                   |                               |
|                                                                   v                               |
|                                        +------------------------------------------------------+   |
|                                        | Exporters & Distributed Tracing Backends             |   |
|                                        | - Jaeger All-in-One UI (:16686 Flamegraphs)          |   |
|                                        | - Grafana Tempo (High-Scale Object-Store Traces)     |   |
|                                        | - Prometheus Metrics Exporter (:8889 Span Metrics)   |   |
|                                        | - Multi-Cloud APM (AWS X-Ray, Datadog APM)           |   |
|                                        +------------------------------------------------------+   |
+---------------------------------------------------------------------------------------------------+
```

---

## :sparkles: Key Enterprise Capabilities

- :zap: **Dynamic Tail-Based Sampling:** Decouples trace sampling decisions from client applications. Evaluates full trace completeness in memory before committing to persistent storage.
- :shield: **Zero-Trust Telemetry Sanitization:** Transforms incoming span attributes using declarative OTTL rules, permanently stripping credentials before persistence.
- :arrows_counterclockwise: **W3C Distributed Context Propagation:** Ensures end-to-end trace linkage across asynchronous message queues (Kafka, SQS, RabbitMQ) and microservice hops.
- :bar_chart: **Span-to-Metrics Synthesis:** Derives RED metrics (Rate, Errors, Duration) from raw spans, providing Prometheus alerting on API performance without code modifications.
- :medical_symbol: **Operational Resilience:** Exposes dedicated health checks (`:13133`), CPU profiling (`:1777`), and zPages live pipeline diagnostics (`:55679`).

---

## :file_folder: Repository Directory Structure

```text
.
|-- .github/                 # Automated CI workflows for configuration validation
|-- config/                  # Example environment variable templates
|-- docs/
|   `-- images/              # White-theme architectural blueprints and vector diagrams
|       |-- architecture.svg
|       `-- architecture-white.jpg
|-- k8s/                     # Kubernetes ConfigMap, Deployment, and Service manifests
|-- sample-app/              # Minimal Python app instrumented with OTLP trace/metric export
|-- scripts/                 # Operational tooling (when added)
|-- tests/                   # Component integrity and YAML validation test suites
|-- .gitattributes           # Linguist configuration ensuring accurate YAML language detection
|-- docker-compose.yml       # Local stack (OTel Collector, Jaeger, Prometheus)
|-- LICENSE                  # MIT Open Source License
|-- Makefile                 # Operational targets for validation, linting, and testing
|-- otel-collector-config.yaml # Core OpenTelemetry pipeline (Receivers, Processors, Exporters)
|-- prometheus.yml           # Prometheus scrape config targeting OTel Collector (:8888, :8889)
|-- README.md                # Enterprise architectural documentation
|-- sampling-processor.yaml  # Tail-based sampling policies and rate-limiting rules
`-- SECURITY.md              # Vulnerability disclosure and security policy
```

---

## :zap: Quick Start & Deployment

### Prerequisites
- Docker Engine `>= 24.0`
- Docker Compose `>= 2.20`

### Deployment Steps
```bash
# 1. Clone the repository
git clone https://github.com/tayyabmasood911/opentelemetry-distributed-tracing-collector.git
cd opentelemetry-distributed-tracing-collector

# 2. Inspect collector pipeline definition
cat otel-collector-config.yaml

# 3. Launch the OpenTelemetry tracing stack
docker compose up -d

# 4. Verify collector health check endpoint
curl -i http://localhost:13133/

# 5. Access Jaeger UI
# Open http://localhost:16686 in your browser to inspect spans and flamegraphs
```

---

## :gear: Configuration Reference

| Component | Setting | Default | Description |
| :--- | :--- | :--- | :--- |
| **OTel Receiver** | `otlp.protocols.grpc.endpoint` | `0.0.0.0:4317` | High-performance OTLP gRPC receiver endpoint |
| **OTel Receiver** | `otlp.protocols.http.endpoint` | `0.0.0.0:4318` | Standard OTLP HTTP JSON/Protobuf receiver endpoint |
| **Memory Limiter**| `limit_percentage` | `80` | Memory usage threshold percentage before dropping spans |
| **Batch Processor**| `send_batch_size` | `8192` | Number of spans buffered before dispatching to exporters |
| **Batch Processor**| `timeout` | `200ms` | Maximum buffer latency window before flushing |
| **Tail Sampler** | `decision_wait` | `10s` | Time window collector waits for trace completion |
| **Tail Sampler** | `baseline_sampling` | `15.0%` | Sampling rate applied to successful non-error transactions |

---

## :lock: Security, Compliance & Governance

1. **Non-Root Execution:** OpenTelemetry Collector executes under non-root unprivileged container UIDs.
2. **Credential Redaction:** Dynamic transformations eliminate bearer tokens, cookies, and database secrets.
3. **Internal Buffer Guards:** Memory limiter rules protect the collector against memory pressure during traffic spikes.
4. **Encrypted Transport:** Production OTLP exporters require TLS authentication to prevent man-in-the-middle interception.

---

## :bust_in_silhouette: Author & Maintainer

**Tayyab Masood**  
Cloud Solutions Architect & Senior DevOps Engineer  
- :globe_with_meridians: **GitHub:** [@tayyabmasood911](https://github.com/tayyabmasood911)  
- :scroll: **Certification:** AWS Certified Solutions Architect - Associate  

---

## :page_facing_up: License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.
