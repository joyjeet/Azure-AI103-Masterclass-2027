# Chapter 4 sources (official pages, fetched 2026-12-13; canonical URLs after redirects)

| URL | Page date (ms.date) | What this chapter takes from it |
|---|---|---|
| https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota | 2026-05-04 | Quota as tokens per minute per subscription, region, model and deployment type; TPM and RPM limits; RPM measured in short windows; rate-limit response headers and `retry-after-ms`; retry options (`max_retries`, tenacity with `max_retries=0`); the three kinds of 429 and their actions; Cognitive Services Usages Reader at subscription scope for quota views |
| https://learn.microsoft.com/en-us/azure/foundry/openai/quotas-limits | 2026-08-20 | Checked only that limits are per model and change often; no numbers are taught |
| https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput | 2026-07-15 | Standard, priority processing, provisioned and batch compared; PTU quota is not capacity |
| https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types | 2026-08-06 | Global, data zone and regional processing; start with Global Standard |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/manage-costs | 2026-11-09 | Plan, track, control, optimize; budgets alert but do not block; cost controls (preview) can alert or block; usage appears before cost |
| https://learn.microsoft.com/en-us/azure/foundry/foundry-models/how-to/configure-entra-id | 2026-08-31 | Keyless Python sample (`get_bearer_token_provider`, scope `https://ai.azure.com/.default`, `api_key=token_provider`); role assignment CLI; up to five minutes to propagate; Owner and Contributor do not grant inference; `disableLocalAuth`; 401 troubleshooting table |
| https://learn.microsoft.com/en-us/azure/foundry-classic/openai/how-to/managed-identity | 2026-08-04 (classic portal only) | System-assigned and user-assigned managed identity; `ManagedIdentityCredential(client_id=...)`; `AZURE_CLIENT_ID` with `DefaultAzureCredential`; data plane and control plane token audiences |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/authentication-authorization-foundry | 2026-08-05 | Control plane (actions) and data plane (dataActions); Entra ID compared with API keys; token plus `requests` sample |
| https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry | 2026-12-06 | Built-in roles and their rename (Azure AI User is now Foundry User, and so on); scopes (resource, project, agent); minimum assignments; Foundry Agent Consumer; do not use Cognitive Services roles or Azure AI Developer for Foundry projects |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/configure-private-link | 2026-12-11 | Inbound access (public network access flag, private endpoint), outbound access (virtual network injection of the Agent client), DNS behaviour, validation with `nslookup`, removing a private endpoint does not enable public access, trusted services |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/evaluation-github-action | 2026-11-05 | The AI agent evaluation GitHub Action (preview): parameters, data file, sample workflow, `id-token: write`; federated credential values; Foundry User at project scope; no `AZURE_CLIENT_SECRET`; the azd evaluation extension as a pull request gate |
| https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview | 2026-10-06 | `AIProjectClient(endpoint, credential)` and `get_openai_client()` |
| https://learn.microsoft.com/en-us/credentials/certifications/resources/study-guides/ai-103 | skills as of 2026-04-16 | Objective wording for D1.8, D1.9 and D1.12 |

## Differences found between sources
- The keyless page names **Cognitive Services User** as the inference role. The newer RBAC page says not to assign
  roles that start with Cognitive Services for Foundry scenarios (except Cognitive Services Usages Reader) and names
  **Foundry User**. The chapter teaches the stable rule (management roles do not grant data actions) and shows both.
- Older links under `/azure/ai-foundry/` redirect to `/azure/foundry/` (new portal) or `/azure/foundry-classic/`.
  The managed identity page exists only in the classic documentation set; the quota facts were checked on the
  new-portal version of the page.
- The Bicep sample on the keyless page sets `disableLocalAuth: allowKeys`. The chapter teaches only the property
  name and its purpose, not that sample line. Resolution pass 2026-12-14: the same page says "Set it to `false` to
  disable key access" for `allowKeys` and uses `-DisableLocalAuth $true` in PowerShell to disable keys, so the
  sample line is inverted against the page's own text.
- `retry_options.py` line 21: `AIProjectClient.get_openai_client()` returns an `openai.OpenAI` client
  (azure-ai-projects `_patch.py`, main on 2026-12-14), and `OpenAI.with_options` is `copy`, which takes
  `max_retries` (openai-python `src/openai/_client.py`, main on 2026-12-14). The call exists at type level; it has
  not been run.
