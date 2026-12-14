"""Chapter 2 offline helper: Foundry project settings and the deployment-type table.

Runs without Azure. The values were written for this course from the public documentation
(checked 2026-12-14):
- project endpoint format and the OpenAI v1 endpoint:
  https://learn.microsoft.com/en-us/azure/foundry/how-to/develop/sdk-overview
- deployment types, SKU codes, data processing and billing:
  https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types

The exercise for chapter 2 (exercises/ch02) asks you to write the functions that use these
values. A checked solution is in solutions/ch02.
"""
from __future__ import annotations

from dataclasses import dataclass

# The documented format of a project endpoint (shown as text, never called by this module).
PROJECT_ENDPOINT_FORMAT = "https://<resource-name>.services.ai.azure.com/api/projects/<project-name>"
PROJECT_HOST_SUFFIX = ".services.ai.azure.com"
PROJECT_PATH_PREFIX = "/api/projects/"

# Environment variables the course labs read (see .env.example).
REQUIRED_SETTINGS = ("FOUNDRY_PROJECT_ENDPOINT", "MODEL_DEPLOYMENT_NAME")


@dataclass(frozen=True)
class ProjectEndpoint:
    """The two names inside a project endpoint."""

    resource: str
    project: str

    @property
    def url(self) -> str:
        return f"https://{self.resource}{PROJECT_HOST_SUFFIX}{PROJECT_PATH_PREFIX}{self.project}"


@dataclass(frozen=True)
class Settings:
    endpoint: ProjectEndpoint
    model_deployment: str


@dataclass(frozen=True)
class DeploymentType:
    """One row of the documented deployment type comparison."""

    name: str
    sku: str
    processing: str  # "global" | "data_zone" | "geography"
    billing: str     # "pay_per_token" | "reserved_ptu" | "batch"


DEPLOYMENT_TYPES: tuple[DeploymentType, ...] = (
    DeploymentType("Global Standard", "GlobalStandard", "global", "pay_per_token"),
    DeploymentType("Global Provisioned", "GlobalProvisionedManaged", "global", "reserved_ptu"),
    DeploymentType("Global Batch", "GlobalBatch", "global", "batch"),
    DeploymentType("Data Zone Standard", "DataZoneStandard", "data_zone", "pay_per_token"),
    DeploymentType("Data Zone Provisioned", "DataZoneProvisionedManaged", "data_zone", "reserved_ptu"),
    DeploymentType("Data Zone Batch", "DataZoneBatch", "data_zone", "batch"),
    DeploymentType("Standard", "Standard", "geography", "pay_per_token"),
    DeploymentType("Regional Provisioned", "ProvisionedManaged", "geography", "reserved_ptu"),
)
# The Developer type (SKU DeveloperTier) is left out of the table on purpose: the documentation
# limits it to evaluating fine-tuned models, with no SLA and no data-residency commitment.

RESIDENCY = ("none", "data_zone", "geography")
WORKLOAD = {"variable": "pay_per_token", "steady_high_volume": "reserved_ptu", "large_async_jobs": "batch"}


def openai_v1_base_url(resource: str) -> str:
    """The documented OpenAI v1 endpoint of a Foundry resource (used for embeddings, for example)."""
    if not resource or "/" in resource or "." in resource:
        raise ValueError("resource must be a plain resource name")
    return f"https://{resource}.openai.azure.com/openai/v1/"
