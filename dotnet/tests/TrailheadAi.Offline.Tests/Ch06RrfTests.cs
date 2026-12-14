// Mirrors the five Reciprocal Rank Fusion tests of solutions/ch06/test_ch06_solution.py. The hybrid-search, chunking and
// corpus tests of that file use Python-only helpers (keyword_rank, vector_rank, load_corpus) and are not ported.
namespace TrailheadAi.Offline.Tests;

public class Ch06RrfTests
{
    private const double Tolerance = 1e-12;

    [Fact]
    public void SingleListKeepsItsOrder()
    {
        var fused = Ch06Rrf.RrfFuse([["a", "b", "c"]]);
        Assert.Equal(["a", "b", "c"], fused.Select(pair => pair.Id));
        Assert.Equal(1.0 / 61, fused[0].Score, Tolerance);
    }

    [Fact]
    public void DocumentInBothListsWins()
    {
        var fused = Ch06Rrf.RrfFuse([["a", "b", "c"], ["c", "d"]]);
        Assert.Equal("c", fused[0].Id);
        Assert.Equal(1.0 / 63 + 1.0 / 61, fused[0].Score, Tolerance);
    }

    [Fact]
    public void TiesAreBrokenById() => Assert.Equal(["a", "b"], Ch06Rrf.RrfFuse([["b"], ["a"]]).Select(pair => pair.Id));

    [Fact]
    public void KChangesTheScores()
    {
        var fused = Ch06Rrf.RrfFuse([["a"]], k: 1);
        Assert.Single(fused);
        Assert.Equal("a", fused[0].Id);
        Assert.Equal(0.5, fused[0].Score, Tolerance);
    }

    [Fact]
    public void ScoreIsBoundedByNumberOfLists() =>
        Assert.Equal(3.0 / 61, Ch06Rrf.RrfFuse([["a"], ["a"], ["a"]])[0].Score, Tolerance);
}
