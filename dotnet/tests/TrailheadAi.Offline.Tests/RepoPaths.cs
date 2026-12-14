namespace TrailheadAi.Offline.Tests;

/// <summary>Finds the course repository root (the folder that holds solutions/, exercises/ and dotnet/), so the C#
/// tests read the same sample files as the Python tests.</summary>
internal static class RepoPaths
{
    public static string Root { get; } = Find();

    public static string File(params string[] parts) => Path.Combine([Root, .. parts]);

    private static string Find()
    {
        for (var dir = new DirectoryInfo(AppContext.BaseDirectory); dir is not null; dir = dir.Parent)
        {
            if (Directory.Exists(Path.Combine(dir.FullName, "solutions")) &&
                Directory.Exists(Path.Combine(dir.FullName, "exercises")) &&
                Directory.Exists(Path.Combine(dir.FullName, "dotnet")))
                return dir.FullName;
        }
        throw new DirectoryNotFoundException("course repository root not found above " + AppContext.BaseDirectory);
    }
}
