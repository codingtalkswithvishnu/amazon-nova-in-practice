"""Client-operation observations and explicit nearest-rank percentiles."""

from collections import Counter
from math import ceil, isfinite
from time import perf_counter

from nova_book.runtime import ResponseError, text_reply


def observe(client, request, *, accept, clock=perf_counter):
    """Measure one SDK operation; a complete response is not automatically accepted."""
    start = clock()
    response = {}
    status, error_code = "service_error", None
    try:
        response = client.converse(**request)
        text = text_reply(response)
        status = "accepted" if accept(text) else "quality_rejected"
    except ResponseError:
        status = "incomplete_or_invalid"
    except Exception as exc:
        # Retain the error category without logging a prompt or exception message.
        error_code = (
            getattr(exc, "response", {})
            .get("Error", {})
            .get("Code", type(exc).__name__)
        )
    duration = (clock() - start) * 1000
    if not isfinite(duration) or duration < 0:
        raise ValueError("Clock produced an invalid elapsed duration")
    return {
        "status": status,
        "client_duration_ms": duration,
        "error_code": error_code,
        "stop_reason": response.get("stopReason"),
        "usage": response.get("usage", {}),
        "service_metrics": response.get("metrics", {}),
        "request_id": response.get("ResponseMetadata", {}).get("RequestId"),
        "sdk_retry_attempts": response.get("ResponseMetadata", {}).get("RetryAttempts"),
    }


def percentile(values, fraction):
    """Nearest rank: p95 of 20 samples is the 19th ordered sample."""
    if not values:
        return None
    if not 0 < fraction <= 1 or any(not isfinite(v) or v < 0 for v in values):
        raise ValueError("Invalid percentile or elapsed values")
    return sorted(values)[ceil(fraction * len(values)) - 1]


def summarise(observations, elapsed_seconds):
    if not observations or not isfinite(elapsed_seconds) or elapsed_seconds <= 0:
        raise ValueError("Need observations and a positive run duration")
    counts = Counter(row["status"] for row in observations)
    all_times = [row["client_duration_ms"] for row in observations]
    accepted_times = [
        row["client_duration_ms"] for row in observations if row["status"] == "accepted"
    ]
    return {
        "client_operations": len(observations),
        "outcomes": dict(counts),
        "elapsed_seconds": elapsed_seconds,
        "completed_client_operations_per_second": len(observations) / elapsed_seconds,
        "accepted_tasks_per_second": counts["accepted"] / elapsed_seconds,
        "accepted_fraction": counts["accepted"] / len(observations),
        "all_outcomes_p50_ms": percentile(all_times, 0.5),
        "all_outcomes_p95_ms": percentile(all_times, 0.95),
        "accepted_p50_ms": percentile(accepted_times, 0.5),
        "accepted_p95_ms": percentile(accepted_times, 0.95),
        "percentile_method": "nearest_rank",
    }
