# Chapter 2: what was verified

Run on 2026-12-14 (UTC), macOS (Darwin x86_64), Python 3.15.2, pytest 9.2.0. Standard library and pytest only.

## The solution and the helper module (from the repository root)
Command:
```
python -m pytest -q -p no:cacheprovider solutions/ch02
```
Last lines of the real output:
```
...............................                                          [100%]
31 passed in 0.05s
```
What the 31 checks assert: the deployment type table holds the eight documented SKU codes in order;
`openai_v1_base_url` builds `https://<resource>.openai.azure.com/openai/v1/`; `parse_project_endpoint` accepts the
documented project endpoint format (with a trailing slash, surrounding spaces or upper-case host letters) and rejects
eleven other values with a message that names the mistake (placeholder, no https, OpenAI v1 endpoint, Foundry Tools
endpoint, missing project name, other host); `load_settings` strips values, names every missing setting in order and
rejects the unedited `.env.example` values; `recommend_deployment_type` returns the documented type for eight
combinations, raises `LookupError` for batch inside one geography and `ValueError` for unknown inputs.

## The command-line form of the solution (from the repository root)
```
PYTHONPATH=src/python python solutions/ch02/ch02_config_solution.py data_zone steady_high_volume
Data Zone Provisioned | sku: DataZoneProvisionedManaged | processing: data_zone | billing: reserved_ptu
```
```
PYTHONPATH=src/python python solutions/ch02/ch02_config_solution.py none variable
Global Standard | sku: GlobalStandard | processing: global | billing: pay_per_token
```
Exit status 0 both times. On Windows PowerShell set the variable first: `$env:PYTHONPATH = "src/python"` (not run on Windows).

## The starter (from the repository root)
```
python -m pytest -q -p no:cacheprovider exercises/ch02
...
28 failed, 3 passed in 0.17s
```
This is intended: the three starter functions raise `NotImplementedError` until the learner completes them. The
three checks that pass test the helper module only.

## Not verified here
- No Azure CLI command of the lab was run (`az group create`, `az cognitiveservices account create`,
  `account project create`, `model list`, `account deployment create`, `role assignment create`, `az group delete`).
  They are copied from the official quickstart "Set up Microsoft Foundry resources" with course names substituted,
  and they create billable resources. No Azure resource was created for this draft.
- `labs/ch02/check_connection.py`, `labs/ch02/openai_v1_endpoint.py` and `labs/ch02/create_agent_version.py` call
  Microsoft Foundry. They were written from the official quickstart and SDK samples and were NOT run. Only their
  Python syntax was checked (`ast.parse`). They have no recorded output. Run and capture them during production.
- The deployment type table is the course author's summary of the documentation page. Model support for each type
  and region was not checked for any model.
