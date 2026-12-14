// Mirrors solutions/ch04/test_ch04_retry_solution.py case for case.
namespace TrailheadAi.Offline.Tests;

public class Ch04RetryTests
{
    private static Dictionary<string, string> H(string name, string value) => new() { [name] = value };

    [Fact]
    public void RetryAfterMsHeaderWins() => Assert.Equal(2000, Ch04Retry.RetryDelayMs(3, H("retry-after-ms", "2000")));

    [Fact]
    public void HeaderNameIsCaseInsensitive() => Assert.Equal(750, Ch04Retry.RetryDelayMs(1, H("Retry-After-Ms", "750")));

    [Fact]
    public void BackoffDoublesWithoutHeader()
    {
        int[] attempts = [1, 2, 3, 4];
        Assert.Equal([500, 1000, 2000, 4000], attempts.Select(n => Ch04Retry.RetryDelayMs(n, rand: () => 0.0)));
        Assert.Equal([1000, 2000, 4000, 8000], attempts.Select(n => Ch04Retry.RetryDelayMs(n, rand: () => 1.0)));
    }

    [Fact]
    public void BackoffIsCapped()
    {
        Assert.Equal(60_000, Ch04Retry.RetryDelayMs(20, rand: () => 1.0));
        Assert.Equal(5_000, Ch04Retry.RetryDelayMs(20, capMs: 10_000, rand: () => 0.0));
    }

    [Fact]
    public void InvalidHeaderFallsBackToBackoff() =>
        Assert.Equal(2000, Ch04Retry.RetryDelayMs(2, H("retry-after-ms", "soon"), rand: () => 1.0));

    [Fact]
    public void AttemptMustStartAtOne() => Assert.Throws<ArgumentException>(() => Ch04Retry.RetryDelayMs(0));

    [Theory]
    [InlineData("Requests to the deployment have been limited", null, null, "rate_limit")]
    [InlineData("Rate limit is exceeded. Try again later.", 30000, 30000, "rate_limit")]
    [InlineData("The service is temporarily unable to process your request", null, null, "capacity")]
    [InlineData("System is experiencing high demand", 10000, 30000, "capacity")]
    [InlineData("Rate limit is exceeded", 12000, 30000, "temporary_adjustment")]
    [InlineData("Something else", null, null, "unknown")]
    public void Classify429(string message, int? effective, int? configured, string expected) =>
        Assert.Equal(expected, Ch04Retry.Classify429(message, effective, configured));

    [Fact]
    public void CallSucceedsAfterTwo429sAndSleepsTheHintedTime()
    {
        var calls = 0;
        var sleeps = new List<double>();
        var result = Ch04Retry.CallWithRetry(() =>
        {
            calls++;
            if (calls < 3) throw new RateLimitedException(headers: H("retry-after-ms", "1500"));
            return "ok";
        }, maxRetries: 5, sleep: sleeps.Add);
        Assert.Equal("ok", result);
        Assert.Equal(3, calls);
        Assert.Equal([1.5, 1.5], sleeps);
    }

    [Fact]
    public void CallUsesBackoffWhenNoHeader()
    {
        var n = 0;
        var sleeps = new List<double>();
        var result = Ch04Retry.CallWithRetry(() =>
        {
            n++;
            if (n <= 3) throw new RateLimitedException();
            return n;
        }, sleep: sleeps.Add, rand: () => 1.0);
        Assert.Equal(4, result);
        Assert.Equal([1.0, 2.0, 4.0], sleeps);
    }

    [Fact]
    public void CallGivesUpAfterMaxRetries()
    {
        var calls = 0;
        var sleeps = new List<double>();
        var error = Assert.Throws<RetriesExhaustedException>(() => Ch04Retry.CallWithRetry<int>(() =>
        {
            calls++;
            throw new RateLimitedException();
        }, maxRetries: 2, sleep: sleeps.Add, rand: () => 0.0));
        Assert.Equal(3, calls);                         // the first call plus two retries
        Assert.Equal(2, sleeps.Count);
        Assert.IsType<RateLimitedException>(error.InnerException);
    }

    [Fact]
    public void OtherErrorsAreNotRetried()
    {
        var calls = 0;
        var sleeps = new List<double>();
        Assert.Throws<UnauthorizedAccessException>(() => Ch04Retry.CallWithRetry<int>(() =>
        {
            calls++;
            throw new UnauthorizedAccessException("401 PermissionDenied");
        }, sleep: sleeps.Add));
        Assert.Equal(1, calls);
        Assert.Empty(sleeps);
    }
}
