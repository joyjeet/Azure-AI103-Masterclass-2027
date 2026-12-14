// Chapter 6, offline C# port of rrf_fuse in solutions/ch06/ch06_rrf_solution.py. Standard library only: no Azure SDK.
// Formula from "Hybrid search scoring (RRF)" in the Azure AI Search documentation: each ranked list gives a document
// 1 / (rank + k), ranks start at 1, the scores are summed; k is a constant (60 in the documentation's description).
namespace TrailheadAi.Offline;

public static class Ch06Rrf
{
    /// <summary>Merge several ranked lists of ids into one list of (id, score), best first; ties are broken by id.</summary>
    public static List<(string Id, double Score)> RrfFuse(IEnumerable<IReadOnlyList<string>> rankings, int k = 60)
    {
        var scores = new Dictionary<string, double>();
        foreach (var ranking in rankings)
        {
            for (var index = 0; index < ranking.Count; index++)
            {
                var rank = index + 1;
                scores[ranking[index]] = scores.GetValueOrDefault(ranking[index]) + 1.0 / (rank + k);
            }
        }
        return scores.Select(pair => (pair.Key, pair.Value))
                     .OrderByDescending(pair => pair.Value)
                     .ThenBy(pair => pair.Key, StringComparer.Ordinal)
                     .ToList();
    }
}
