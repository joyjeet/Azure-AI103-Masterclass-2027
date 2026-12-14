# Third-party notices

| Category | Item | Licence | How it is used |
|---|---|---|---|
| Unmodified upstream library | `pytest` | MIT | offline test runner (`requirements-offline.txt`); not redistributed |
| Unmodified upstream libraries (labs only) | `openai`, `azure-identity`, `azure-ai-projects`, `azure-search-documents`, `azure-ai-contentsafety`, `azure-ai-contentunderstanding`, `azure-cognitiveservices-speech`, `opentelemetry-sdk`, `azure-monitor-opentelemetry`, `requests` | per package (MIT or Apache-2.0; the Speech SDK has its own Microsoft licence) | installed by the learner per lab; versions in each `labs/chNN/SOURCES.md`; not redistributed |
| Unmodified upstream libraries (C#) | .NET 10 SDK, `xunit`, `Microsoft.NET.Test.Sdk`, `xunit.runner.visualstudio` | MIT / Apache-2.0 | NuGet test dependencies; not redistributed |
| Pattern reference, no code copied | Azure-Samples/azure-search-classic-rag (quickstart notebook), Azure-Samples/azure-search-python-samples (vector quickstart) | MIT | the search-then-chat shape of `labs/ch06/04_rag_answer.py` and the index-definition classes follow the public SDK usage shown there; the code is written for this course |
| External documentation references | Microsoft Learn pages and the AI-103 study guide | cited, not reproduced | links with the date checked, in each `labs/chNN/SOURCES.md` |

Original course code: everything under `src/`, `labs/`, `exercises/`, `solutions/`, `capstone/`, `dotnet/`. All
company names, products, prices, policies and people in `data/` are invented.

## Trademarks and affiliation
Microsoft, Azure, Microsoft Foundry and other product names are trademarks of Microsoft. This is an independent,
free course: it is not affiliated with, endorsed by or sponsored by Microsoft. Practice questions in the course are
original and are not Microsoft exam questions.
