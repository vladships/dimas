"""Metrics collection for the ETL platform."""
import time
from typing import Dict, Any, Optional
from datetime import datetime
from collections import defaultdict
import threading


class MetricsCollector:
    """Simple metrics collector for ETL operations."""

    def __init__(self):
        """Initialize metrics collector."""
        self._metrics: Dict[str, Any] = defaultdict(int)
        self._lock = threading.Lock()

    def increment(self, metric_name: str, value: int = 1) -> None:
        """Increment a counter metric.

        Args:
            metric_name: Name of the metric
            value: Amount to increment by
        """
        with self._lock:
            self._metrics[metric_name] += value

    def set(self, metric_name: str, value: Any) -> None:
        """Set a gauge metric.

        Args:
            metric_name: Name of the metric
            value: Value to set
        """
        with self._lock:
            self._metrics[metric_name] = value

    def record_duration(self, metric_name: str, duration_seconds: float) -> None:
        """Record a duration metric.

        Args:
            metric_name: Name of the metric
            duration_seconds: Duration in seconds
        """
        with self._lock:
            self._metrics[f"{metric_name}_seconds"] = duration_seconds
            self._metrics[f"{metric_name}_ms"] = duration_seconds * 1000

    def get_metrics(self) -> Dict[str, Any]:
        """Get all metrics.

        Returns:
            Dictionary of all metrics
        """
        with self._lock:
            return dict(self._metrics)

    def reset(self) -> None:
        """Reset all metrics."""
        with self._lock:
            self._metrics.clear()

    def get_prometheus_format(self) -> str:
        """Get metrics in Prometheus text format.

        Returns:
            Metrics in Prometheus format
        """
        lines = []

        with self._lock:
            for name, value in sorted(self._metrics.items()):
                # Convert metric name to Prometheus format
                prom_name = f"etl_platform_{name.replace('.', '_')}"

                # Add help text
                lines.append(f"# HELP {prom_name} ETL Platform metric: {name}")
                lines.append(f"# TYPE {prom_name} gauge")
                lines.append(f"{prom_name} {value}")

        return "\n".join(lines) + "\n"


class Timer:
    """Context manager for timing operations."""

    def __init__(self, metrics_collector: Optional[MetricsCollector] = None, metric_name: Optional[str] = None):
        """Initialize timer.

        Args:
            metrics_collector: Metrics collector instance
            metric_name: Name of the metric to record
        """
        self.metrics_collector = metrics_collector
        self.metric_name = metric_name
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.duration_ms: Optional[int] = None

    def __enter__(self) -> "Timer":
        """Start timer."""
        self.start_time = time.time()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Stop timer and record metric."""
        self.end_time = time.time()
        duration_seconds = self.end_time - self.start_time
        self.duration_ms = int(duration_seconds * 1000)

        if self.metrics_collector and self.metric_name:
            self.metrics_collector.record_duration(self.metric_name, duration_seconds)


# Global metrics collector instance
_metrics_collector = MetricsCollector()


def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector instance.

    Returns:
        Global metrics collector
    """
    return _metrics_collector


def record_job_started(job_name: str) -> None:
    """Record job started metric.

    Args:
        job_name: Name of the job
    """
    _metrics_collector.increment(f"jobs.{job_name}.started")
    _metrics_collector.increment("jobs.total.started")


def record_job_succeeded(job_name: str, duration_seconds: float) -> None:
    """Record job succeeded metric.

    Args:
        job_name: Name of the job
        duration_seconds: Job duration in seconds
    """
    _metrics_collector.increment(f"jobs.{job_name}.succeeded")
    _metrics_collector.increment("jobs.total.succeeded")
    _metrics_collector.record_duration(f"jobs.{job_name}.duration", duration_seconds)


def record_job_failed(job_name: str, duration_seconds: float) -> None:
    """Record job failed metric.

    Args:
        job_name: Name of the job
        duration_seconds: Job duration in seconds
    """
    _metrics_collector.increment(f"jobs.{job_name}.failed")
    _metrics_collector.increment("jobs.total.failed")
    _metrics_collector.record_duration(f"jobs.{job_name}.duration", duration_seconds)


def record_records_processed(job_name: str, count: int) -> None:
    """Record records processed metric.

    Args:
        job_name: Name of the job
        count: Number of records processed
    """
    _metrics_collector.increment(f"jobs.{job_name}.records_processed", count)
    _metrics_collector.increment("jobs.total.records_processed", count)
