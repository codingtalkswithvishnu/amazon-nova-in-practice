# Validation boundaries

Reviewed: 2 December 2026.

Executed locally with Python 3.12.16 and .NET SDK 11.0.100 / runtime 11.0.0:
29 Python tests passed, 15 net11.0 C# projects built without warnings/errors,
and 19 C# contract checks passed. The optional embedding project uses the same
runtime dependency set as the other inference examples. AWS SDK packages and
locks were updated after checking NuGet metadata: BedrockRuntime/Signin 4.1.1.1,
BedrockAgentRuntime 4.1.0.3, SSO/SSOOIDC 4.1.0.4 and Core 4.1.1.3. Python uses
boto3/botocore 1.44.17; other locked teaching dependencies retain their validated
baseline rather than claiming to be the newest release. Dependency findings and
the final verification logs are retained with the private book review records.

- Python: parse every source, Ruff lint/format, contract tests for complete answers,
  extraction, streaming, tool dispatch, job states, evaluation, decimal costs,
  conversation-format training records and assistant handoffs.
- C#: compile every project; execute the shared response/schema/tool-result checks.
- SDK contracts: request shapes are checked using the installed botocore service model.
- New regressions: completed provider-tool traces versus unresolved client calls;
  ordinary/cited text order; embedding purposes, dimensions, truncation and finite
  numeric values; training schema version and optional system blocks; accepted,
  rejected, incomplete and failed measurement outcomes and nearest-rank percentiles.
- Performance: the bounded CLI exercise was run with a fictional client (20 tasks,
  two workers). Its timing is local overhead, not Nova performance or live capacity.
- Dependencies: requirements.lock fixes the validated Python environment;
  packages.lock.json fixes every C# project's transitive packages. Dependency
  audit results are saved with the book's private review evidence.
- Publication: code is separate from the manuscript. The book links to the
  published source revision; link and EPUB checks are recorded with the book.

These are local and simulated checks. No live Bedrock, Knowledge Base, training,
S3 media generation, microphone, telephony or deployed application run is claimed.
The tiny synthetic fixtures establish teaching contracts, not production accuracy.
