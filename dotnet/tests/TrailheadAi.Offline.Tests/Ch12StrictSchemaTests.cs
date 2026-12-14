// Mirrors solutions/ch12/test_ch12_strict_schema.py case for case. Reads the same two schema files as the Python tests.
using System.Text.Json.Nodes;

namespace TrailheadAi.Offline.Tests;

public class Ch12StrictSchemaTests
{
    private static JsonObject Load(params string[] parts) => JsonNode.Parse(File.ReadAllText(RepoPaths.File(parts)))!.AsObject();

    private static JsonObject Obj(JsonObject properties)
    {
        var required = new JsonArray(properties.Select(p => (JsonNode?)JsonValue.Create(p.Key)).ToArray());
        return new JsonObject
        {
            ["type"] = "object", ["properties"] = properties, ["required"] = required, ["additionalProperties"] = false,
        };
    }

    private static JsonObject Str() => new() { ["type"] = "string" };

    private static List<string> Sorted(List<string> problems) => problems.Order(StringComparer.Ordinal).ToList();

    [Fact]
    public void ReviewedSchemaPasses() =>
        Assert.Empty(Ch12StrictSchema.CheckStrictSchema(Load("solutions", "ch12", "damage_report_schema.json")));

    [Fact]
    public void DraftSchemaReportsEveryProblem() =>
        Assert.Equal(
        [
            "$.pole_sections: keyword minimum is not supported for integer",
            "$.sku: keyword pattern is not supported for string",
            "$.topics: keyword maxItems is not supported for array",
            "$: additionalProperties must be false",
            "$: not in required: pole_sections, sku, topics",
        ], Sorted(Ch12StrictSchema.CheckStrictSchema(Load("exercises", "ch12", "draft_damage_report_schema.json"))));

    [Fact]
    public void AdditionalPropertiesMustBeFalseNotMissing()
    {
        var schema = Obj(new JsonObject { ["a"] = Str() });
        schema.Remove("additionalProperties");
        Assert.Equal(["$: additionalProperties must be false"], Ch12StrictSchema.CheckStrictSchema(schema));
        schema["additionalProperties"] = true;
        Assert.Equal(["$: additionalProperties must be false"], Ch12StrictSchema.CheckStrictSchema(schema));
    }

    [Fact]
    public void OptionalValueIsAUnionWithNullAndStillRequired()
    {
        var schema = Obj(new JsonObject
        {
            ["unit"] = new JsonObject { ["type"] = new JsonArray("string", "null"), ["enum"] = new JsonArray("F", "C") },
        });
        Assert.Empty(Ch12StrictSchema.CheckStrictSchema(schema));
        schema["required"] = new JsonArray();
        Assert.Equal(["$: not in required: unit"], Ch12StrictSchema.CheckStrictSchema(schema));
    }

    [Fact]
    public void RootCannotBeAnyOf()
    {
        var problems = Ch12StrictSchema.CheckStrictSchema(new JsonObject { ["anyOf"] = new JsonArray(Obj(new JsonObject { ["a"] = Str() })) });
        Assert.Contains("$: the root cannot be anyOf", problems);
        Assert.Contains("$: the root must be an object", problems);
    }

    [Fact]
    public void NestedObjectsAndArrayItemsAreChecked()
    {
        var line = new JsonObject
        {
            ["type"] = "object",
            ["properties"] = new JsonObject { ["sku"] = Str(), ["days"] = new JsonObject { ["type"] = "integer" } },
            ["required"] = new JsonArray("sku"),
        };
        var schema = Obj(new JsonObject { ["lines"] = new JsonObject { ["type"] = "array", ["items"] = line } });
        Assert.Equal(["$.lines[]: additionalProperties must be false", "$.lines[]: not in required: days"],
            Sorted(Ch12StrictSchema.CheckStrictSchema(schema)));
    }

    [Fact]
    public void AnyOfMembersAreChecked()
    {
        var schema = Obj(new JsonObject
        {
            ["fee"] = new JsonObject
            {
                ["anyOf"] = new JsonArray(new JsonObject { ["type"] = "number", ["maximum"] = 500 }, new JsonObject { ["type"] = "null" }),
            },
        });
        Assert.Equal(["$.fee.anyOf[0]: keyword maximum is not supported for number"], Ch12StrictSchema.CheckStrictSchema(schema));
    }

    [Fact]
    public void NestingDeeperThanFiveLevels()
    {
        static JsonObject Nest(int levels) =>
            levels > 1 ? Obj(new JsonObject { ["child"] = Nest(levels - 1) }) : Obj(new JsonObject { ["leaf"] = Str() });
        Assert.Empty(Ch12StrictSchema.CheckStrictSchema(Nest(5)));
        Assert.Equal(["$.child.child.child.child.child: nesting deeper than 5 levels"], Ch12StrictSchema.CheckStrictSchema(Nest(6)));
    }

    [Fact]
    public void MoreThanOneHundredProperties()
    {
        static JsonObject Many(int count)
        {
            var properties = new JsonObject();
            for (var i = 0; i < count; i++) properties[$"f{i}"] = Str();
            return Obj(properties);
        }
        Assert.Equal(["$: 101 object properties, at most 100 allowed"], Ch12StrictSchema.CheckStrictSchema(Many(101)));
        Assert.Empty(Ch12StrictSchema.CheckStrictSchema(Many(100)));
    }
}
