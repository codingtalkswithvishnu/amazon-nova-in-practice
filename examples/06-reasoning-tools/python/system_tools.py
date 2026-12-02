"""Inspect one provider-executed tool response. Never re-execute server tools."""

import argparse
import json
import os

import boto3
from botocore.config import Config

from nova_book.runtime import text_reply


def build_request(tool):
    if tool not in {"code", "web"}:
        raise ValueError("Select code or web")
    model = (
        "global.amazon.nova-2-lite-v1:0"
        if tool == "code"
        else "us.amazon.nova-2-lite-v1:0"
    )
    return {
        "modelId": os.environ.get("NOVA_SYSTEM_TOOL_MODEL_ID", model),
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "text": (
                            "Use Python to calculate the mean of 10, 20 and 30."
                            if tool == "code"
                            else "Find the official AWS Nova 2 Lite documentation and cite its source."
                        )
                    }
                ],
            }
        ],
        "toolConfig": {
            "tools": [
                {
                    "systemTool": {
                        "name": (
                            "nova_code_interpreter"
                            if tool == "code"
                            else "nova_grounding"
                        )
                    }
                }
            ]
        },
        "inferenceConfig": {"maxTokens": 1000, "temperature": 0},
    }


def main(tool):
    client = boto3.client(
        "bedrock-runtime",
        region_name=os.environ.get("AWS_REGION", "us-east-1"),
        config=Config(read_timeout=3600),
    )
    response = client.converse(**build_request(tool))
    print(text_reply(response))
    # Keep all citation content, including its text/source association. Web
    # grounding requires displaying citations, not just the extracted answer.
    for block in response["output"]["message"]["content"]:
        if "citationsContent" in block:
            print(json.dumps(block["citationsContent"], indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool", choices=["code", "web"], default="code")
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not args.live:
        parser.exit(
            message="Configure an approved route and InvokeTool permissions; --live enables a paid request.\n"
        )
    main(args.tool)
