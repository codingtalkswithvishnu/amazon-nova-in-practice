"""Generate one index and one query vector; creates no persistent vector store."""

import os
import sys

import boto3

from nova_book.embeddings import embed_text


def main():
    client = boto3.client(
        "bedrock-runtime", region_name=os.environ.get("AWS_REGION", "us-east-1")
    )
    model_id = os.environ.get(
        "NOVA_EMBEDDING_MODEL_ID", "amazon.nova-2-multimodal-embeddings-v1:0"
    )
    for purpose, text in [
        ("GENERIC_INDEX", "The fictional clinic opens Saturday from 09:00 to 13:00."),
        ("TEXT_RETRIEVAL", "When does the fictional clinic open on Saturday?"),
    ]:
        vector = embed_text(client, model_id, text, purpose=purpose, dimension=256)
        print(f"{purpose}: {len(vector)} dimensions; first three: {vector[:3]}")


if __name__ == "__main__":
    if "--live" not in sys.argv:
        raise SystemExit(
            "Use local tests, or configure AWS and pass --live for TWO paid calls."
        )
    main()
