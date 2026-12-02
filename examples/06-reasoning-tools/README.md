# Chapter 6 examples

Use the linked complete sources with the chapter explanation.

Run commands from the **repository root** after completing the root README setup.

| File | Command or purpose |
| --- | --- |
| [csharp/appointments/Program.cs](csharp/appointments/Program.cs) | `dotnet run --project examples/06-reasoning-tools/csharp/appointments -- --live` |
| [python/appointments.py](python/appointments.py) | `python examples/06-reasoning-tools/python/appointments.py --live` |
| [python/reasoning.py](python/reasoning.py) | `python examples/06-reasoning-tools/python/reasoning.py --live` |
| [python/system_tools.py](python/system_tools.py) | `python examples/06-reasoning-tools/python/system_tools.py --tool code --live` |

`--live` permits a metered request. Configure AWS_REGION, AWS_PROFILE and an
approved NOVA_MODEL_ID first. Do not supply real patient data. Generated wording
can vary; check stop reason, output shape and source facts rather than exact text.

Local verification: `python -m unittest discover -s tests -v`. Passing checks do
not establish live account access or task quality on your data.

## Provider tools

The optional system-tool example uses `nova_code_interpreter` with a global
Nova 2 Lite profile by default. `--tool web` uses `nova_grounding` and a US profile.
Set NOVA_SYSTEM_TOOL_MODEL_ID only to a documented, approved compatible route.
Confirm routing and `bedrock:InvokeTool` permission as well as model invocation
permission. Do not run a global route if its destinations conflict with your policy.
Without --live the program reports prerequisites and makes no request.

Provider-executed server-tool traces must not be dispatched to local functions.
The final-text helper accepts completed server traces and cited text but rejects
unresolved client tools and incomplete stops. The example also prints complete
citation content. Web-grounded output must preserve and display its citations.
These are request/response contract checks, not live hosted-tool validation.

See [system tools](https://docs.aws.amazon.com/nova/latest/nova2-userguide/using-tools.html)
and [web grounding constraints](https://docs.aws.amazon.com/nova/latest/nova2-userguide/web-grounding.html).
