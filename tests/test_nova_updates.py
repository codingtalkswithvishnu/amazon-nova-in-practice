"""Regressions for reviewed API boundaries; no credentials or cloud requests."""

import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

from botocore.session import get_session
from botocore.validate import validate_parameters

from nova_book.embeddings import embed_text, text_request
from nova_book.runtime import ResponseError, text_reply
from nova_book.training import read_records

ROOT = Path(__file__).resolve().parents[1]


class UpdatedContracts(unittest.TestCase):
    def test_cited_text_is_extracted_without_losing_its_place(self):
        response = {
            "stopReason": "end_turn",
            "output": {
                "message": {
                    "content": [
                        {"text": "Source says: "},
                        {
                            "citationsContent": {
                                "content": [{"text": "Saturday hours."}],
                                "citations": [],
                            }
                        },
                    ]
                }
            },
        }
        self.assertEqual(text_reply(response), "Source says: Saturday hours.")

    def test_server_tool_trace_is_not_an_unexecuted_client_request(self):
        response = {
            "stopReason": "end_turn",
            "output": {
                "message": {
                    "content": [
                        {
                            "toolUse": {
                                "name": "nova_code_interpreter",
                                "type": "server_tool_use",
                            }
                        },
                        {"toolResult": {"content": [{"text": "20"}]}},
                        {"text": "The mean is 20."},
                    ]
                }
            },
        }
        self.assertEqual(text_reply(response), "The mean is 20.")
        del response["output"]["message"]["content"][0]["toolUse"]["type"]
        with self.assertRaises(ResponseError):
            text_reply(response)
        response["output"]["message"]["content"][0]["toolUse"] = None
        with self.assertRaises(ResponseError):
            text_reply(response)

    def test_embedding_request_and_runtime_envelope(self):
        class Client:
            def invoke_model(inner, **request):
                shape = (
                    get_session()
                    .get_service_model("bedrock-runtime")
                    .operation_model("InvokeModel")
                    .input_shape
                )
                validate_parameters(request, shape)
                body = json.loads(request["body"])
                self.assertEqual(
                    body["singleEmbeddingParams"]["embeddingPurpose"], "TEXT_RETRIEVAL"
                )
                return {
                    "body": io.BytesIO(
                        json.dumps(
                            {
                                "embeddings": [
                                    {"embeddingType": "TEXT", "embedding": [0.25] * 256}
                                ]
                            }
                        ).encode()
                    )
                }

        self.assertEqual(
            len(
                embed_text(
                    Client(), "model", "Saturday hours?", purpose="TEXT_RETRIEVAL"
                )
            ),
            256,
        )
        for text, purpose, dimension in [
            ("", "GENERIC_INDEX", 256),
            ("x" * 8193, "GENERIC_INDEX", 256),
            ("test", "INDEX", 256),
            ("test", "GENERIC_INDEX", True),
            ("test", "GENERIC_INDEX", 512),
        ]:
            with self.assertRaises(ValueError):
                text_request(text, purpose=purpose, dimension=dimension)

    def test_invalid_embedding_is_never_accepted_as_a_search_vector(self):
        for entry in [
            {"embeddingType": "TEXT", "embedding": [0.1] * 255},
            {"embeddingType": "IMAGE", "embedding": [0.1] * 256},
            {"embeddingType": "TEXT", "embedding": [True] * 256},
            {"embeddingType": "TEXT", "embedding": [float("nan")] * 256},
            {
                "embeddingType": "TEXT",
                "embedding": [0.1] * 256,
                "truncatedCharLength": 12,
            },
        ]:

            class Client:
                def invoke_model(self, **kwargs):
                    return {
                        "body": io.BytesIO(json.dumps({"embeddings": [entry]}).encode())
                    }

            with (
                self.subTest(entry_type=entry["embeddingType"]),
                self.assertRaises(ResponseError),
            ):
                embed_text(Client(), "model", "test", purpose="GENERIC_INDEX")

    def test_system_tools_use_supported_envelopes_and_distinct_routes(self):
        path = ROOT / "examples/06-reasoning-tools/python/system_tools.py"
        spec = importlib.util.spec_from_file_location("system_tools", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        shape = (
            get_session()
            .get_service_model("bedrock-runtime")
            .operation_model("Converse")
            .input_shape
        )
        for tool in ["code", "web"]:
            request = module.build_request(tool)
            validate_parameters(request, shape)
            self.assertIn("systemTool", request["toolConfig"]["tools"][0])
        self.assertTrue(module.build_request("code")["modelId"].startswith("global."))
        self.assertTrue(module.build_request("web")["modelId"].startswith("us."))

    def test_training_version_and_system_blocks_are_validated(self):
        record = json.loads(
            (ROOT / "examples/12-customisation/training_example.jsonl")
            .read_text()
            .splitlines()[0]
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.jsonl"
            for field, value in [
                ("schemaVersion", "messages-v1"),
                ("schemaVersion", "typo"),
                ("system", "instruction"),
                ("system", [{"text": ""}]),
            ]:
                invalid = dict(record, **{field: value})
                path.write_text(json.dumps(invalid) + "\n")
                with self.assertRaises(ValueError):
                    read_records(path)


if __name__ == "__main__":
    unittest.main()
