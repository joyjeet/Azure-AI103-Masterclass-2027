// Chapter 5, offline C# port of solutions/ch05/ch05_approval_solution.py. Standard library only: no Azure SDK, no network.
// The two settings follow the MCP tool reference of Foundry Agent Service
// (https://learn.microsoft.com/en-us/azure/foundry/agents/how-to/tools/model-context-protocol):
// - allowed_tools: omitted or an empty list means ALL tools of the server; a nonempty list restricts access.
// - require_approval: "always" (also the default), "never", {"never": [...]} or {"always": [...]}.
// The audit record is this course's design. The documentation asks you to log approvals and tool calls.
namespace TrailheadAi.Offline;

/// <summary>A proposed MCP tool call: approval request id, server label, tool name and arguments.</summary>
public sealed record McpToolCall(string Id, string ServerLabel, string Name, IReadOnlyDictionary<string, object?>? Arguments);

/// <summary>allowed_tools (null or a list) and require_approval (null, a string, or a one-key dictionary of lists).</summary>
public sealed record McpApprovalConfig(IReadOnlyList<string>? AllowedTools = null, object? RequireApproval = null);

public sealed record McpAuditRecord(
    string TraceId, string Timestamp, string ApprovalRequestId, string ServerLabel, string Tool,
    Dictionary<string, object?> Arguments, bool ApprovalRequired, bool? Approved, string Outcome);

public static class Ch05McpApproval
{
    public const string Executed = "executed";
    public const string Denied = "denied";
    public const string NotAllowed = "not_allowed";

    public static bool ToolAllowed(IReadOnlyList<string>? allowedTools, string toolName)
    {
        if (allowedTools is null || allowedTools.Count == 0) return true;   // null or [] allows every tool the server exposes
        return allowedTools.Contains(toolName);
    }

    public static bool NeedsApproval(object? requireApproval, string toolName)
    {
        if (requireApproval is null || requireApproval is "always") return true;
        if (requireApproval is "never") return false;
        if (requireApproval is IReadOnlyDictionary<string, IReadOnlyList<string>> mapping && mapping.Count == 1)
        {
            if (mapping.TryGetValue("never", out var never)) return !never.Contains(toolName);     // listed tools skip approval
            if (mapping.TryGetValue("always", out var always)) return always.Contains(toolName);   // only listed tools need it
        }
        throw new ArgumentException($"unsupported require_approval value: {requireApproval}");
    }

    /// <summary>Decide one proposed tool call and return the audit record for it. The approver is asked only when the
    /// tool is allowed and approval is required.</summary>
    public static McpAuditRecord ReviewToolCall(McpToolCall call, McpApprovalConfig config, Func<McpToolCall, bool> approver,
                                                string traceId, string timestamp)
    {
        var record = new McpAuditRecord(traceId, timestamp, call.Id, call.ServerLabel, call.Name,
            new Dictionary<string, object?>(call.Arguments ?? new Dictionary<string, object?>()), false, null, "");
        if (!ToolAllowed(config.AllowedTools, call.Name)) return record with { Outcome = NotAllowed };
        var required = NeedsApproval(config.RequireApproval, call.Name);
        if (!required) return record with { Outcome = Executed };
        var approved = approver(call);
        return record with { ApprovalRequired = true, Approved = approved, Outcome = approved ? Executed : Denied };
    }
}
