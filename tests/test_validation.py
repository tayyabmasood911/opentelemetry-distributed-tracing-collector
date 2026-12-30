import os
import unittest
import yaml


class TestOtelCollectorStack(unittest.TestCase):
    def test_core_files_exist(self):
        required = [
            "README.md",
            "Makefile",
            "docker-compose.yml",
            "otel-collector-config.yaml",
            "sampling-processor.yaml",
            "prometheus.yml",
            ".github/workflows/ci.yml",
            "config/production.env.example",
            "sample-app/app.py",
            "k8s/collector-configmap.yaml",
            "k8s/collector-deployment.yaml",
            "k8s/collector-service.yaml",
        ]
        for path in required:
            self.assertTrue(os.path.exists(path), f"{path} must be present")

    def test_prometheus_scrapes_otel_collector(self):
        with open("prometheus.yml", "r", encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh)
        targets = [
            t
            for job in cfg.get("scrape_configs", [])
            for sc in job.get("static_configs", [])
            for t in sc.get("targets", [])
        ]
        self.assertIn("otel-collector:8888", targets)
        self.assertIn("otel-collector:8889", targets)

    def test_docker_compose_mounts_prometheus_config(self):
        with open("docker-compose.yml", "r", encoding="utf-8") as fh:
            compose = yaml.safe_load(fh)
        prom = compose["services"]["prometheus"]
        volumes = " ".join(prom.get("volumes", []))
        self.assertIn("prometheus.yml:/etc/prometheus/prometheus.yml", volumes)

    def test_k8s_manifests_valid_yaml(self):
        for fname in ["collector-configmap.yaml", "collector-deployment.yaml", "collector-service.yaml"]:
            with open(os.path.join("k8s", fname), "r", encoding="utf-8") as fh:
                doc = yaml.safe_load(fh)
            self.assertIn("apiVersion", doc)
            self.assertIn("kind", doc)

    def test_otel_config_pipelines(self):
        with open("otel-collector-config.yaml", "r", encoding="utf-8") as fh:
            cfg = yaml.safe_load(fh)
        pipelines = cfg["service"]["pipelines"]
        self.assertIn("traces", pipelines)
        self.assertIn("metrics", pipelines)
        self.assertNotIn("otlp/tempo", pipelines["traces"]["exporters"])


if __name__ == "__main__":
    unittest.main()
