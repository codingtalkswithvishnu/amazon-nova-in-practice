"""Nova text embeddings: explicit purposes, dimensions and response validation."""

import json
import math

from nova_book.runtime import ResponseError

DIMENSIONS = {256, 384, 1024, 3072}
PURPOSES = {"GENERIC_INDEX", "TEXT_RETRIEVAL", "GENERIC_RETRIEVAL"}


def text_request(text, *, purpose, dimension=256):
    """Build the synchronous text subset; reject oversized inline text locally."""
    if not isinstance(text, str) or not text.strip() or len(text) > 8192:
        raise ValueError("Inline text must contain 1–8192 characters")
    if purpose not in PURPOSES:
        raise ValueError("Choose a supported text-index or retrieval purpose")
    if type(dimension) is not int or dimension not in DIMENSIONS:
        raise ValueError("Unsupported embedding dimension")
    return {
        "schemaVersion": "nova-multimodal-embed-v1",
        "taskType": "SINGLE_EMBEDDING",
        "singleEmbeddingParams": {
            "embeddingPurpose": purpose,
            "embeddingDimension": dimension,
            "text": {"truncationMode": "NONE", "value": text},
        },
    }


def embed_text(client, model_id, text, *, purpose, dimension=256):
    """Call InvokeModel; never accept an answer string as an embedding vector."""
    body = text_request(text, purpose=purpose, dimension=dimension)
    response = client.invoke_model(
        modelId=model_id,
        contentType="application/json",
        accept="application/json",
        body=json.dumps(body),
    )
    try:
        result = json.loads(response["body"].read())
        entries = result["embeddings"]
        if not isinstance(entries, list) or len(entries) != 1:
            raise ValueError("Expected one text embedding")
        entry = entries[0]
        vector = entry["embedding"]
        if (
            entry["embeddingType"] != "TEXT"
            or entry.get("truncatedCharLength", 0) != 0
            or not isinstance(vector, list)
            or len(vector) != dimension
            or not all(type(v) in {int, float} and math.isfinite(v) for v in vector)
        ):
            raise ValueError("Invalid, truncated or incompatible vector")
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ResponseError(
            "No complete text embedding of the requested dimension"
        ) from exc
    return vector
