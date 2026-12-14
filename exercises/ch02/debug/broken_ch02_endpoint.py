"""DEBUGGING EXERCISE, chapter 2: a deliberately broken copy of solutions/ch02/ch02_config_solution.py.

One line of `parse_project_endpoint` (or the lines around it) differs from the checked solution. Do not use this
file as a reference. Read exercises/ch02/DEBUGGING.md, reproduce the symptom, fix the bug in this file,
then run from the repository root:  python -m pytest -q exercises/ch02/debug
Offline only: standard library and the course helpers. No Azure call.
"""
from __future__ import annotations

from collections.abc import Mapping
from urllib.parse import urlsplit

from trailhead_ai.ch02_project_config import (
    DEPLOYMENT_TYPES,
    PROJECT_ENDPOINT_FORMAT,
    PROJECT_HOST_SUFFIX,
    PROJECT_PATH_PREFIX,
    REQUIRED_SETTINGS,
    RESIDENCY,
    WORKLOAD,
    DeploymentType,
    ProjectEndpoint,
    Settings,
)


def parse_project_endpoint(url: str) -> ProjectEndpoint:
    """Split a project endpoint into its resource name and project name."""
    value = url.strip()
    if "<" in value or ">" in value:
        raise ValueError("the endpoint still contains a placeholder: replace <...> with your names")
    parts = urlsplit(value)
    host = (parts.hostname or "").lower()
    if parts.scheme != "https":
        raise ValueError("a project endpoint starts with https://")
    if host.endswith(".openai.azure.com"):
        raise ValueError("this is the OpenAI v1 endpoint of the resource, not a project endpoint")
    if host.endswith(".cognitiveservices.azure.com"):
        raise ValueError("this is a Foundry Tools endpoint, not a project endpoint")
    resource = host.removesuffix(PROJECT_HOST_SUFFIX)
    if not host.endswith(PROJECT_HOST_SUFFIX) or not resource or "." in resource:
        raise ValueError(f"expected {PROJECT_ENDPOINT_FORMAT}")
    path = parts.path
    project = path.removeprefix(PROJECT_PATH_PREFIX)
    if not path.startswith(PROJECT_PATH_PREFIX) or not project or "/" in project:
        raise ValueError(f"the path must be {PROJECT_PATH_PREFIX}<project-name>: one project name is required")
    return ProjectEndpoint(resource=resource, project=project)


def load_settings(env: Mapping[str, str]) -> Settings:
    """Read the required settings, name every missing one, and parse the endpoint."""
    values = {name: (env.get(name) or "").strip() for name in REQUIRED_SETTINGS}
    missing = [name for name in REQUIRED_SETTINGS if not values[name]]
    if missing:
        raise ValueError("missing settings: " + ", ".join(missing))
    return Settings(
        endpoint=parse_project_endpoint(values["FOUNDRY_PROJECT_ENDPOINT"]),
        model_deployment=values["MODEL_DEPLOYMENT_NAME"],
    )


def recommend_deployment_type(residency: str, workload: str) -> DeploymentType:
    """Return the documented deployment type for a data-residency need and a workload pattern."""
    if residency not in RESIDENCY:
        raise ValueError(f"residency must be one of {', '.join(RESIDENCY)}")
    if workload not in WORKLOAD:
        raise ValueError(f"workload must be one of {', '.join(WORKLOAD)}")
    processing = "global" if residency == "none" else residency
    billing = WORKLOAD[workload]
    for row in DEPLOYMENT_TYPES:
        if row.processing == processing and row.billing == billing:
            return row
    raise LookupError(f"no documented deployment type for residency={residency} and workload={workload}")


if __name__ == "__main__":
    # Example (from the repository root, macOS or Linux shell):
    #   PYTHONPATH=src/python python solutions/ch02/ch02_config_solution.py data_zone steady_high_volume
    import sys

    chosen = recommend_deployment_type(sys.argv[1], sys.argv[2])
    print(f"{chosen.name} | sku: {chosen.sku} | processing: {chosen.processing} | billing: {chosen.billing}")
