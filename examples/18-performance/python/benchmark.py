"""Bounded transport exercise; offline timings are NOT Nova performance results."""

import argparse
import json
import os
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

from nova_book.performance import observe, summarise


class FictionalClient:
    def converse(self, **request):
        return {
            "stopReason": "end_turn",
            "output": {"message": {"content": [{"text": "READY"}]}},
            "usage": {"inputTokens": 10, "outputTokens": 1},
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--requests", type=int, default=5)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not 1 <= args.requests <= 100 or not 1 <= args.workers <= 8:
        parser.error("requests must be 1–100; workers must be 1–8")
    client = FictionalClient()
    model_id = os.environ.get("NOVA_MODEL_ID", "us.amazon.nova-lite-v1:0")
    if args.live:
        import boto3
        from botocore.config import Config

        # Construct the low-level client before worker threads. Disable SDK
        # retries so a teaching run cannot silently multiply SDK attempts.
        client = boto3.client(
            "bedrock-runtime",
            region_name=os.environ.get("AWS_REGION", "us-east-1"),
            config=Config(
                connect_timeout=10,
                read_timeout=60,
                max_pool_connections=8,
                retries={"total_max_attempts": 1, "mode": "standard"},
            ),
        )
    request = {
        "modelId": model_id,
        "messages": [
            {
                "role": "user",
                "content": [{"text": "Return exactly READY and nothing else."}],
            }
        ],
        "inferenceConfig": {"maxTokens": 16, "temperature": 0},
    }
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        rows = list(
            pool.map(
                lambda _: observe(
                    client, request, accept=lambda text: text.strip() == "READY"
                ),
                range(args.requests),
            )
        )
    elapsed = perf_counter() - start
    result = {
        "mode": "live_metered" if args.live else "offline_simulated_no_model_timing",
        "scope": "One fixed-text Converse operation per task; not a representative workload benchmark",
        "model_id": model_id,
        "source_region": os.environ.get("AWS_REGION", "us-east-1"),
        "workers": args.workers,
        "summary": summarise(rows, elapsed),
        "observations": rows,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
