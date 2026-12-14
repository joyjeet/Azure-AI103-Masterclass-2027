# C# track (offline)

Parts of the AI-103 exam are language-neutral: the same retry rule, approval setting or schema rule applies whether your
application is written in Python or C#. This folder ports five pieces of the course's **offline** Python logic to C#, with
xUnit tests that mirror the Python tests case for case. Nothing here calls Azure, uses an Azure SDK or needs an account,
a key or a network connection (except the first NuGet restore of the test packages).

| Chapter | Python (the reference) | C# | Python tests mirrored | C# test cases |
|---|---|---|---|---|
| 4 | `solutions/ch04/ch04_retry_solution.py` (+ `retry-after-ms` from `parse_rate_headers`) | `src/TrailheadAi.Offline/Ch04Retry.cs` | `solutions/ch04/test_ch04_retry_solution.py` | 16 |
| 5 | `solutions/ch05/ch05_approval_solution.py` | `src/TrailheadAi.Offline/Ch05McpApproval.cs` | `solutions/ch05/test_ch05_approval_solution.py` | 20 |
| 6 | `rrf_fuse` in `solutions/ch06/ch06_rrf_solution.py` | `src/TrailheadAi.Offline/Ch06Rrf.cs` | the five RRF tests of `solutions/ch06/test_ch06_solution.py` | 5 |
| 12 | `solutions/ch12/strict_schema.py` | `src/TrailheadAi.Offline/Ch12StrictSchema.cs` | `solutions/ch12/test_ch12_strict_schema.py` | 9 |
| 13 | `solutions/ch13/wer.py` | `src/TrailheadAi.Offline/Ch13Wer.cs` | `solutions/ch13/test_ch13_wer.py` | 8 |

The chapter 12 and 13 tests read the same sample files as the Python tests (`solutions/ch12/damage_report_schema.json`,
`exercises/ch12/draft_damage_report_schema.json`, `exercises/ch13/transcripts.json`). The rules and their documentation
sources are in the header comment of each C# file and in the matching Python file.

## Run it

Requires the .NET 10 SDK. From this folder (`dotnet/`):

```
dotnet test TrailheadAi.slnx
```

Recorded run on 2026-12-14, macOS (Darwin x86_64), .NET SDK 10.0.107, xUnit 2.9.3:

```
Passed!  - Failed:     0, Passed:    58, Skipped:     0, Total:    58, Duration: 101 ms - TrailheadAi.Offline.Tests.dll (net10.0)
```

The build reported 0 warnings and 0 errors. The same command is expected to work on Windows and Linux; it was not run there.

## What is not ported, and why
- The chapter 6 hybrid-search, chunking and corpus tests depend on Python-only teaching helpers (`keyword_rank`,
  `vector_rank`, `load_corpus`); only Reciprocal Rank Fusion is ported.
- The lab scripts in `labs/` call Azure. No C# version of them exists in this folder, so there is no Azure-calling C# code
  to mark as NOT YET RUN. If you add one, give it the same header as the Python labs: what it calls, and NOT YET RUN until
  a real run is recorded.

## Layout
```
dotnet/
  TrailheadAi.slnx
  src/TrailheadAi.Offline/          class library (net10.0), standard library only
  tests/TrailheadAi.Offline.Tests/  xUnit tests (net10.0)
```
`bin/`, `obj/` and `TestResults/` are build output and are ignored by Git (`dotnet/.gitignore`).
