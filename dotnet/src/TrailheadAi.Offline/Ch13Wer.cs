// Chapter 13, offline C# port of solutions/ch13/wer.py. Standard library only: no Azure SDK, no audio device.
// Definition from "Test accuracy of a custom speech model" (read 2026-12-14): WER = (I + D + S) / N, where N is the number
// of words in the human-labelled reference transcript. The portal shows the value multiplied by 100.
using System.Text.RegularExpressions;

namespace TrailheadAi.Offline;

public sealed record WerResult(int Substitutions, int Deletions, int Insertions, int ReferenceWords, double Wer, double Percent);

public static partial class Ch13Wer
{
    [GeneratedRegex("[^a-z0-9' ]+")]
    private static partial Regex NotAWordCharacter();

    /// <summary>Lower-case the text and keep only letters, digits and apostrophes, so punctuation is not an error.</summary>
    public static string[] Normalise(string text) =>
        NotAWordCharacter().Replace(text.ToLowerInvariant(), " ").Split(' ', StringSplitOptions.RemoveEmptyEntries);

    /// <summary>Compare a recognition result (hypothesis) with a human transcript (reference). When several alignments
    /// have the same number of errors, a substitution is preferred, then a deletion.</summary>
    public static WerResult WordErrorRate(string reference, string hypothesis)
    {
        var refWords = Normalise(reference);
        var hypWords = Normalise(hypothesis);
        if (refWords.Length == 0) throw new ArgumentException("the reference transcript has no words");
        int rows = refWords.Length + 1, cols = hypWords.Length + 1;
        var cost = new int[rows, cols];
        for (var i = 0; i < rows; i++) cost[i, 0] = i;
        for (var j = 0; j < cols; j++) cost[0, j] = j;
        for (var i = 1; i < rows; i++)
            for (var j = 1; j < cols; j++)
            {
                var same = refWords[i - 1] == hypWords[j - 1];
                cost[i, j] = Math.Min(cost[i - 1, j - 1] + (same ? 0 : 1), Math.Min(cost[i - 1, j] + 1, cost[i, j - 1] + 1));
            }
        int s = 0, d = 0, ins = 0;
        int r = refWords.Length, h = hypWords.Length;
        while (r > 0 || h > 0)
        {
            if (r > 0 && h > 0 && cost[r, h] == cost[r - 1, h - 1] + (refWords[r - 1] == hypWords[h - 1] ? 0 : 1))
            {
                if (refWords[r - 1] != hypWords[h - 1]) s++;
                r--;
                h--;
            }
            else if (r > 0 && cost[r, h] == cost[r - 1, h] + 1)
            {
                d++;
                r--;
            }
            else
            {
                ins++;
                h--;
            }
        }
        var wer = (double)(s + d + ins) / refWords.Length;
        return new WerResult(s, d, ins, refWords.Length, wer, Math.Round(wer * 100, 1));
    }

    /// <summary>"custom", "base" or "tie" for one utterance, by comparing the two word error rates.</summary>
    public static string BetterModel(string reference, string baseHypothesis, string customHypothesis)
    {
        var baseWer = WordErrorRate(reference, baseHypothesis).Wer;
        var customWer = WordErrorRate(reference, customHypothesis).Wer;
        if (customWer < baseWer) return "custom";
        return baseWer < customWer ? "base" : "tie";
    }
}
