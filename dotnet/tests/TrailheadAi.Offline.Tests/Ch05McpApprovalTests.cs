// Mirrors solutions/ch05/test_ch05_approval_solution.py case for case.
namespace TrailheadAi.Offline.Tests;

public class Ch05McpApprovalTests
{
    private static readonly McpToolCall Call = new("mcpr_001", "trailhead-bookings", "create_booking",
        new Dictionary<string, object?> { ["sku"] = "TG-TENT-4", ["days"] = 3 });

    private static Func<McpToolCall, bool> ApproverThatRecords(bool answer, List<string> asked) => call =>
    {
        asked.Add(call.Name);
        return answer;
    };

    private static IReadOnlyDictionary<string, IReadOnlyList<string>> Only(string key, params string[] tools) =>
        new Dictionary<string, IReadOnlyList<string>> { [key] = tools };

    public static TheoryData<string[]?, string, bool> AllowedCases => new()
    {
        { null, "create_booking", true },
        { [], "create_booking", true },                       // an empty list allows all tools, not zero
        { ["search_catalog"], "search_catalog", true },
        { ["search_catalog"], "create_booking", false },
    };

    [Theory]
    [MemberData(nameof(AllowedCases))]
    public void ToolAllowed(string[]? allowed, string name, bool expected) =>
        Assert.Equal(expected, Ch05McpApproval.ToolAllowed(allowed, name));

    public static TheoryData<object?, string, bool> ApprovalCases => new()
    {
        { null, "search_catalog", true },                     // the default is "always"
        { "always", "search_catalog", true },
        { "never", "create_booking", false },
        { Only("never", "search_catalog"), "search_catalog", false },
        { Only("never", "search_catalog"), "create_booking", true },
        { Only("always", "create_booking"), "create_booking", true },
        { Only("always", "create_booking"), "search_catalog", false },
    };

    [Theory]
    [MemberData(nameof(ApprovalCases))]
    public void NeedsApproval(object? setting, string name, bool expected) =>
        Assert.Equal(expected, Ch05McpApproval.NeedsApproval(setting, name));

    public static TheoryData<object> BadSettings => new()
    {
        "sometimes",
        Only("maybe", "x"),
        new Dictionary<string, IReadOnlyList<string>> { ["never"] = [], ["always"] = [] },
        5,
    };

    [Theory]
    [MemberData(nameof(BadSettings))]
    public void UnknownApprovalSettingIsAnError(object bad) =>
        Assert.Throws<ArgumentException>(() => Ch05McpApproval.NeedsApproval(bad, "create_booking"));

    [Fact]
    public void ApprovedCallIsExecutedAndFullyRecorded()
    {
        var asked = new List<string>();
        var record = Ch05McpApproval.ReviewToolCall(Call, new McpApprovalConfig(["search_catalog", "create_booking"]),
            ApproverThatRecords(true, asked), "trace-7f3a", "2027-01-15T09:30:00Z");
        Assert.Equal(["create_booking"], asked);
        Assert.Equal(("trace-7f3a", "2027-01-15T09:30:00Z", "mcpr_001", "trailhead-bookings", "create_booking"),
            (record.TraceId, record.Timestamp, record.ApprovalRequestId, record.ServerLabel, record.Tool));
        Assert.Equal(new Dictionary<string, object?> { ["sku"] = "TG-TENT-4", ["days"] = 3 }, record.Arguments);
        Assert.Equal((true, (bool?)true, "executed"), (record.ApprovalRequired, record.Approved, record.Outcome));
    }

    [Fact]
    public void RejectedCallIsDenied()
    {
        var asked = new List<string>();
        var record = Ch05McpApproval.ReviewToolCall(Call, new McpApprovalConfig(RequireApproval: "always"),
            ApproverThatRecords(false, asked), "t1", "2027-01-15T09:31:00Z");
        Assert.Equal(["create_booking"], asked);
        Assert.Equal((true, (bool?)false, "denied"), (record.ApprovalRequired, record.Approved, record.Outcome));
    }

    [Fact]
    public void ToolOutsideTheAllowListIsNeverShownToTheApprover()
    {
        var asked = new List<string>();
        var record = Ch05McpApproval.ReviewToolCall(Call, new McpApprovalConfig(["search_catalog"], "never"),
            ApproverThatRecords(true, asked), "t2", "2027-01-15T09:32:00Z");
        Assert.Empty(asked);
        Assert.Equal((false, (bool?)null, "not_allowed"), (record.ApprovalRequired, record.Approved, record.Outcome));
    }

    [Fact]
    public void ReadOnlyToolCanSkipApproval()
    {
        var asked = new List<string>();
        var call = new McpToolCall("mcpr_002", "trailhead-bookings", "search_catalog", new Dictionary<string, object?>());
        var record = Ch05McpApproval.ReviewToolCall(call, new McpApprovalConfig(RequireApproval: Only("never", "search_catalog")),
            ApproverThatRecords(false, asked), "t3", "2027-01-15T09:33:00Z");
        Assert.Empty(asked);
        Assert.Equal((false, (bool?)null, "executed"), (record.ApprovalRequired, record.Approved, record.Outcome));
    }

    [Fact]
    public void RecordDoesNotShareTheArgumentsObject()
    {
        var record = Ch05McpApproval.ReviewToolCall(Call, new McpApprovalConfig(RequireApproval: "never"), _ => true,
            "t4", "2027-01-15T09:34:00Z");
        record.Arguments["days"] = 99;
        Assert.Equal(3, Call.Arguments!["days"]);
    }
}
