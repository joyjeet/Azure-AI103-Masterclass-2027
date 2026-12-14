// Chapter 4, offline C# port of solutions/ch04/ch04_retry_solution.py and of parse_rate_headers in
// src/python/trailhead_ai/ch04_rate_limits.py (retry-after-ms only). Standard library only: no Azure SDK, no network.
// Rules: https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota ("Implement retry logic with exponential
// backoff" and "Types of 429 errors"). The half-fixed, half-random split of the backoff is this course's choice of jitter.
using System.Globalization;

namespace TrailheadAi.Offline;

/// <summary>Stands in for an HTTP 429 response in the offline exercise.</summary>
public class RateLimitedException(string message = "Rate limit is exceeded", IReadOnlyDictionary<string, string>? headers = null)
    : Exception(message)
{
    public IReadOnlyDictionary<string, string> Headers { get; } = new Dictionary<string, string>(headers ?? new Dictionary<string, string>());
}

/// <summary>Raised when every allowed retry also ended in a 429.</summary>
public class RetriesExhaustedException(string message, Exception inner) : Exception(message, inner);

public static class Ch04Retry
{
    public const string RateLimit = "rate_limit";
    public const string Capacity = "capacity";
    public const string TemporaryAdjustment = "temporary_adjustment";
    public const string Unknown = "unknown";

    /// <summary>The retry-after-ms header as an integer, matched without case; null when absent or not a number.</summary>
    public static int? RetryAfterMs(IReadOnlyDictionary<string, string>? headers)
    {
        if (headers is null) return null;
        foreach (var (name, value) in headers)
        {
            if (string.Equals(name, "retry-after-ms", StringComparison.OrdinalIgnoreCase))
            {
                return int.TryParse(value?.Trim(), NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out var parsed)
                    ? parsed
                    : null;
            }
        }
        return null;
    }

    public static int RetryDelayMs(int attempt, IReadOnlyDictionary<string, string>? headers = null, int baseMs = 1000,
                                   int capMs = 60_000, Func<double>? rand = null)
    {
        if (attempt < 1) throw new ArgumentException("attempt starts at 1", nameof(attempt));
        var hinted = RetryAfterMs(headers);
        if (hinted is >= 0) return hinted.Value;                    // the service knows best when capacity returns
        double backoff = Math.Min(capMs, baseMs * Math.Pow(2, attempt - 1));
        double r = (rand ?? Random.Shared.NextDouble)();
        return (int)(backoff / 2 + r * backoff / 2);
    }

    public static string Classify429(string? message, int? effectiveLimitTokens = null, int? configuredTpm = null)
    {
        var text = (message ?? "").ToLowerInvariant();
        if (text.Contains("temporarily unable to process") || text.Contains("high demand")) return Capacity;
        if (effectiveLimitTokens is not null && configuredTpm is not null && effectiveLimitTokens < configuredTpm)
            return TemporaryAdjustment;
        if (text.Contains("have been limited") || text.Contains("rate limit is exceeded")) return RateLimit;
        return Unknown;
    }

    public static T CallWithRetry<T>(Func<T> func, int maxRetries = 5, Action<double>? sleep = null, Func<double>? rand = null)
    {
        sleep ??= seconds => Thread.Sleep(TimeSpan.FromSeconds(seconds));
        var retries = 0;
        while (true)
        {
            try
            {
                return func();
            }
            catch (RateLimitedException error)                     // only a 429 is retried
            {
                retries += 1;
                if (retries > maxRetries)
                    throw new RetriesExhaustedException($"still rate limited after {maxRetries} retries", error);
                sleep(RetryDelayMs(retries, error.Headers, rand: rand) / 1000.0);
            }
        }
    }
}
