// Chapter 12, offline C# port of solutions/ch12/strict_schema.py. Standard library only (System.Text.Json): no Azure SDK.
// Rules taken from "How to use structured outputs" (JSON Schema support and limitations), read 2026-12-14:
// - the root must be an object and cannot be anyOf;
// - every object sets additionalProperties to false;
// - every property of an object is listed in required (an optional value is a union with "null");
// - some type-specific keywords are not supported;
// - at most 100 object properties in total and at most five levels of nesting.
// "Levels of nesting" is counted here as: the root object is level 1 and each object inside it adds one.
using System.Text.Json;
using System.Text.Json.Nodes;

namespace TrailheadAi.Offline;

public static class Ch12StrictSchema
{
    public static readonly IReadOnlyDictionary<string, string[]> Unsupported = new Dictionary<string, string[]>
    {
        ["string"] = ["minLength", "maxLength", "pattern", "format"],
        ["number"] = ["minimum", "maximum", "multipleOf"],
        ["integer"] = ["minimum", "maximum", "multipleOf"],
        ["object"] = ["patternProperties", "unevaluatedProperties", "propertyNames", "minProperties", "maxProperties"],
        ["array"] = ["unevaluatedItems", "contains", "minContains", "maxContains", "minItems", "maxItems", "uniqueItems"],
    };
    public const int MaxProperties = 100;
    public const int MaxDepth = 5;

    /// <summary>Return a list of problems, each as "&lt;path&gt;: &lt;message&gt;". An empty list means the schema passes.</summary>
    public static List<string> CheckStrictSchema(JsonObject schema)
    {
        var problems = new List<string>();
        var counter = new int[1];
        if (schema.ContainsKey("anyOf")) problems.Add("$: the root cannot be anyOf");
        if (!Types(schema).Contains("object")) problems.Add("$: the root must be an object");
        Walk(schema, "$", 1, problems, counter);
        if (counter[0] > MaxProperties)
            problems.Add($"$: {counter[0]} object properties, at most {MaxProperties} allowed");
        return problems;
    }

    public static List<string> CheckStrictSchema(string json) =>
        CheckStrictSchema(JsonNode.Parse(json)?.AsObject() ?? throw new ArgumentException("schema must be a JSON object"));

    private static List<string> Types(JsonObject node) => node["type"] switch
    {
        null => [],
        JsonArray array => array.Select(item => item!.GetValue<string>()).ToList(),
        JsonNode single => [single.GetValue<string>()],
    };

    private static void Walk(JsonObject node, string path, int depth, List<string> problems, int[] counter)
    {
        var types = Types(node);
        foreach (var kind in types)
            foreach (var keyword in Unsupported.GetValueOrDefault(kind, []))
                if (node.ContainsKey(keyword))
                    problems.Add($"{path}: keyword {keyword} is not supported for {kind}");
        if (types.Contains("object"))
        {
            if (depth > MaxDepth) problems.Add($"{path}: nesting deeper than {MaxDepth} levels");
            var properties = node["properties"] as JsonObject ?? new JsonObject();
            counter[0] += properties.Count;
            var additional = node["additionalProperties"];
            if (additional is null || additional.GetValueKind() != JsonValueKind.False)
                problems.Add($"{path}: additionalProperties must be false");
            var required = (node["required"] as JsonArray)?.Select(item => item!.GetValue<string>()).ToHashSet() ?? [];
            var missing = properties.Select(p => p.Key).Where(name => !required.Contains(name))
                                    .Order(StringComparer.Ordinal).ToList();
            if (missing.Count > 0) problems.Add($"{path}: not in required: {string.Join(", ", missing)}");
            foreach (var (name, child) in properties)
                if (child is JsonObject childObject) Walk(childObject, $"{path}.{name}", depth + 1, problems, counter);
        }
        if (types.Contains("array") && node["items"] is JsonObject items)
            Walk(items, $"{path}[]", depth, problems, counter);
        if (node["anyOf"] is JsonArray options)
            for (var index = 0; index < options.Count; index++)
                if (options[index] is JsonObject option) Walk(option, $"{path}.anyOf[{index}]", depth, problems, counter);
    }
}
