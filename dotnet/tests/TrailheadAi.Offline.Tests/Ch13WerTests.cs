// Mirrors solutions/ch13/test_ch13_wer.py case for case. Reads exercises/ch13/transcripts.json like the Python tests.
using System.Text.Json;

namespace TrailheadAi.Offline.Tests;

public class Ch13WerTests
{
    private sealed record Utterance(string Reference, string Base, string Custom);

    private static readonly List<Utterance> Data = JsonDocument.Parse(File.ReadAllText(RepoPaths.File("exercises", "ch13", "transcripts.json")))
        .RootElement.GetProperty("utterances").EnumerateArray()
        .Select(u => new Utterance(u.GetProperty("reference").GetString()!, u.GetProperty("base").GetString()!, u.GetProperty("custom").GetString()!))
        .ToList();

    [Fact]
    public void IdenticalTranscriptsHaveNoErrors() =>
        Assert.Equal(new WerResult(0, 0, 0, 5, 0.0, 0.0), Ch13Wer.WordErrorRate("Tents must be returned dry.", "tents must be returned dry"));

    [Fact]
    public void OneSubstitution()
    {
        var result = Ch13Wer.WordErrorRate("is fuel included with the Ember canister stove", "is fuel included with the amber canister stove");
        Assert.Equal((1, 0, 0), (result.Substitutions, result.Deletions, result.Insertions));
        Assert.Equal(8, result.ReferenceWords);
        Assert.Equal(0.125, result.Wer, 1e-12);
        Assert.Equal(12.5, result.Percent);
    }

    [Fact]
    public void OneDeletionAndOneInsertion()
    {
        Assert.Equal(1, Ch13Wer.WordErrorRate("the late fee is capped", "the late fee capped").Deletions);
        var inserted = Ch13Wer.WordErrorRate("the late fee is capped", "the late fee is a capped");
        Assert.Equal((0, 0, 1), (inserted.Substitutions, inserted.Deletions, inserted.Insertions));
        Assert.Equal(20.0, inserted.Percent);
    }

    [Fact]
    public void ASplitProductNameIsASubstitutionPlusAnInsertion()
    {
        var result = Ch13Wer.WordErrorRate("rent the Ridgeline tent", "rent the ridge line tent");
        Assert.Equal(2, result.Substitutions + result.Insertions);
        Assert.Equal(0, result.Deletions);
        Assert.Equal(0.5, result.Wer, 1e-12);
    }

    [Fact]
    public void TheDivisorIsTheReferenceLengthSoWerCanExceedOne()
    {
        var result = Ch13Wer.WordErrorRate("stove", "the stove is on the table");
        Assert.Equal(5, result.Insertions);
        Assert.Equal(5.0, result.Wer, 1e-12);
        Assert.Equal(500.0, result.Percent);
    }

    [Fact]
    public void EmptyHypothesisDeletesEveryWord()
    {
        var result = Ch13Wer.WordErrorRate("return the kayak", "");
        Assert.Equal((3, 1.0), (result.Deletions, result.Wer));
    }

    [Fact]
    public void EmptyReferenceIsAnError() => Assert.Throws<ArgumentException>(() => Ch13Wer.WordErrorRate("  ...  ", "anything"));

    [Fact]
    public void SampleUtterances()
    {
        var (first, second, third) = (Data[0], Data[1], Data[2]);
        Assert.Equal(33.3, Ch13Wer.WordErrorRate(first.Reference, first.Base).Percent);
        Assert.Equal(0.0, Ch13Wer.WordErrorRate(first.Reference, first.Custom).Percent);
        Assert.Equal(["custom", "custom", "base"], Data.Select(u => Ch13Wer.BetterModel(u.Reference, u.Base, u.Custom)));
        Assert.Equal("tie", Ch13Wer.BetterModel(second.Reference, second.Custom, second.Custom));
        Assert.Equal(1, Ch13Wer.WordErrorRate(third.Reference, third.Custom).Deletions);
    }
}
