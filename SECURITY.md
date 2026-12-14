# Security

This is a learning repository. All data is synthetic. Nothing here connects to a real production, employer or
customer system.

- The labs use keyless authentication (`DefaultAzureCredential` after `az login`). Never commit keys, tokens,
  connection strings or `.env` files (`.env` is git-ignored; `.env.example` holds names only).
- Retrieved documents and model output are treated as untrusted data; the agent labs require a human approval step
  for any write action.
- Cloud labs run in one dedicated resource group, which you delete after the lab (each lab names its clean-up step).
  Azure budgets send alerts; they do not stop spending.

## Reporting a vulnerability
Please use GitHub's **private vulnerability reporting** on this repository (Security tab → "Report a vulnerability").
Do not open a public issue for security problems. This is a course repository maintained on a best-effort basis.
