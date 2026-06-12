"""Monitoring and metrics collection."""

from prometheus_client import Counter, Histogram, Gauge, start_http_server
from typing import Dict, Any
import time
from functools import wraps

# Prometheus metrics
prediction_counter = Counter(
    'inventory_predictions_total',
    'Total number of predictions made',
    ['model_type', 'item_id']
)

prediction_latency = Histogram(
    'inventory_prediction_duration_seconds',
    'Time spent making predictions',
    ['model_type']
)

model_accuracy = Gauge(
    'inventory_model_accuracy',
    'Model accuracy score',
    ['model_type']
)

anomaly_counter = Counter(
    'inventory_anomalies_detected_total',
    'Total number of anomalies detected',
    ['item_id']
)

reorder_recommendations = Gauge(
    'inventory_reorder_recommendations',
    'Number of items needing reorder',
    ['item_id']
)


def track_prediction(model_type: str, item_id: str = "unknown"):
    """Decorator to track predictions."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                prediction_counter.labels(model_type=model_type, item_id=item_id).inc()
                prediction_latency.labels(model_type=model_type).observe(time.time() - start_time)
                return result
            except Exception as e:
                raise e
        return wrapper
    return decorator


def start_metrics_server(port: int = 9090):
    """Start Prometheus metrics server."""
    start_http_server(port)
    print(f"Prometheus metrics server started on port {port}")


def update_model_accuracy(model_type: str, accuracy: float):
    """Update model accuracy metric."""
    model_accuracy.labels(model_type=model_type).set(accuracy)


def record_anomaly(item_id: str):
    """Record an anomaly detection."""
    anomaly_counter.labels(item_id=item_id).inc()


def update_reorder_recommendation(item_id: str, needs_reorder: bool):
    """Update reorder recommendation metric."""
    reorder_recommendations.labels(item_id=item_id).set(1 if needs_reorder else 0)

