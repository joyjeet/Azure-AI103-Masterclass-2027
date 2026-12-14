"""Chapter 2 exercise starter: validate project settings and pick a deployment type.

Complete the three functions. Do not edit trailhead_ai/ch02_project_config.py.
Run from the repository root:  python -m pytest -q exercises/ch02
"""
from __future__ import annotations

from collections.abc import Mapping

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
    """Split a project endpoint into its resource name and project name.

    Accept only https://<resource-name>.services.ai.azure.com/api/projects/<project-name>
    (one optional trailing slash is allowed). Raise ValueError with a message that contains:
    - "placeholder"  when the value still contains "<" or ">";
    - "https"        when the scheme is not https;
    - "OpenAI v1 endpoint"     when the host ends with .openai.azure.com;
    - "Foundry Tools endpoint" when the host ends with .cognitiveservices.azure.com;
    - "project name" when the host is right but the path is not /api/projects/<one-name>;
    - PROJECT_ENDPOINT_FORMAT for any other value.
    """
    raise NotImplementedError("exercise: implement parse_project_endpoint()")


def load_settings(env: Mapping[str, str]) -> Settings:
    """Read REQUIRED_SETTINGS from `env` (for example os.environ).

    Raise ValueError("missing settings: A, B") with the missing or blank names in the order of
    REQUIRED_SETTINGS. Strip whitespace. Parse the endpoint with parse_project_endpoint.
    """
    raise NotImplementedError("exercise: implement load_settings()")


def recommend_deployment_type(residency: str, workload: str) -> DeploymentType:
    """Return the row of DEPLOYMENT_TYPES for a data-residency need and a workload pattern.

    residency: one of RESIDENCY ("none", "data_zone", "geography").
    workload:  a key of WORKLOAD ("variable", "steady_high_volume", "large_async_jobs").
    Raise ValueError for an unknown value. Raise LookupError when the table has no row for the
    combination (the documentation lists no batch type that stays inside one Azure geography).
    """
    raise NotImplementedError("exercise: implement recommend_deployment_type()")
