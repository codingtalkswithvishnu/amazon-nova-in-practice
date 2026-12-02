using System.Text;
using System.Text.Json;
using Amazon;
using Amazon.BedrockRuntime;
using Amazon.BedrockRuntime.Model;

if (!args.Contains("--live"))
{
    Console.WriteLine("Build checked. Configure AWS and --live for TWO paid embedding calls.");
    return;
}
using var client = new AmazonBedrockRuntimeClient(RegionEndpoint.GetBySystemName(
    Environment.GetEnvironmentVariable("AWS_REGION") ?? "us-east-1"));
var modelId = Environment.GetEnvironmentVariable("NOVA_EMBEDDING_MODEL_ID")
    ?? "amazon.nova-2-multimodal-embeddings-v1:0";
foreach (var item in new[] {
    (Purpose: "GENERIC_INDEX", Text: "The fictional clinic opens Saturday from 09:00 to 13:00."),
    (Purpose: "TEXT_RETRIEVAL", Text: "When does the fictional clinic open on Saturday?")
})
{
    var body = JsonSerializer.Serialize(new {
        schemaVersion = "nova-multimodal-embed-v1", taskType = "SINGLE_EMBEDDING",
        singleEmbeddingParams = new {
            embeddingPurpose = item.Purpose, embeddingDimension = 256,
            text = new { truncationMode = "NONE", value = item.Text }
        }
    });
    var response = await client.InvokeModelAsync(new InvokeModelRequest {
        ModelId = modelId, ContentType = "application/json", Accept = "application/json",
        Body = new MemoryStream(Encoding.UTF8.GetBytes(body))
    });
    using var document = JsonDocument.Parse(response.Body);
    var entries = document.RootElement.GetProperty("embeddings");
    if (entries.GetArrayLength() != 1) throw new InvalidOperationException("Expected one vector");
    var entry = entries[0];
    var vector = entry.GetProperty("embedding");
    if (entry.GetProperty("embeddingType").GetString() != "TEXT" || vector.GetArrayLength() != 256 ||
        (entry.TryGetProperty("truncatedCharLength", out var length) && length.GetInt32() != 0) ||
        vector.EnumerateArray().Any(v => v.ValueKind != JsonValueKind.Number || !double.IsFinite(v.GetDouble())))
        throw new InvalidOperationException("Invalid or truncated text vector");
    Console.WriteLine($"{item.Purpose}: {vector.GetArrayLength()} dimensions");
}
