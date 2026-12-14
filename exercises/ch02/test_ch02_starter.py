"""The same checks as the solution, run against your starter file. They fail until you finish the exercise."""
import starter_ch02_config as MODULE

import pytest

from trailhead_ai.ch02_project_config import (
    DEPLOYMENT_TYPES,
    PROJECT_ENDPOINT_FORMAT,
    ProjectEndpoint,
    Settings,
    openai_v1_base_url,
)

parse_project_endpoint = MODULE.parse_project_endpoint
load_settings = MODULE.load_settings
recommend_deployment_type = MODULE.recommend_deployment_type

GOOD = "https://trailhead-foundry.services.ai.azure.com/api/projects/rental-assistant"


# --- the helper module ------------------------------------------------------------------

def test_deployment_type_table_matches_the_documented_sku_codes():
    assert [row.sku for row in DEPLOYMENT_TYPES] == [
        "GlobalStandard", "GlobalProvisionedManaged", "GlobalBatch",
        "DataZoneStandard", "DataZoneProvisionedManaged", "DataZoneBatch",
        "Standard", "ProvisionedManaged",
    ]
    assert {row.processing for row in DEPLOYMENT_TYPES} == {"global", "data_zone", "geography"}
    assert len({row.name for row in DEPLOYMENT_TYPES}) == 8


def test_openai_v1_base_url():
    assert openai_v1_base_url("trailhead-foundry") == "https://trailhead-foundry.openai.azure.com/openai/v1/"
    for bad in ("", "a/b", "trailhead.openai.azure.com"):
        with pytest.raises(ValueError):
            openai_v1_base_url(bad)


def test_project_endpoint_url_round_trip():
    assert ProjectEndpoint("trailhead-foundry", "rental-assistant").url == GOOD


# --- parse_project_endpoint -------------------------------------------------------------

@pytest.mark.parametrize("url", [GOOD, GOOD + "/", "  " + GOOD + "  ", GOOD.replace("trailhead-foundry", "Trailhead-Foundry")])
def test_parse_accepts_the_documented_format(url):
    assert parse_project_endpoint(url) == ProjectEndpoint("trailhead-foundry", "rental-assistant")


@pytest.mark.parametrize(
    "url, message",
    [
        ("https://<your-foundry-resource>.services.ai.azure.com/api/projects/<your-project>", "placeholder"),
        ("http://trailhead-foundry.services.ai.azure.com/api/projects/rental-assistant", "https"),
        ("https://trailhead-foundry.openai.azure.com/openai/v1/", "OpenAI v1 endpoint"),
        ("https://trailhead-foundry.cognitiveservices.azure.com/", "Foundry Tools endpoint"),
        ("https://trailhead-foundry.services.ai.azure.com", "project name"),
        ("https://trailhead-foundry.services.ai.azure.com/api/projects/", "project name"),
        ("https://trailhead-foundry.services.ai.azure.com/api/projects/a/b", "project name"),
        ("https://trailhead-foundry.services.ai.azure.com/anthropic", "project name"),
        ("https://example.com/api/projects/rental-assistant", PROJECT_ENDPOINT_FORMAT),
        ("https://a.b.services.ai.azure.com/api/projects/rental-assistant", PROJECT_ENDPOINT_FORMAT),
        ("trailhead-foundry", "https"),
    ],
)
def test_parse_rejects_other_values_with_a_useful_message(url, message):
    with pytest.raises(ValueError) as error:
        parse_project_endpoint(url)
    assert message in str(error.value)


# --- load_settings ----------------------------------------------------------------------

def test_load_settings_reads_and_strips():
    settings = load_settings({"FOUNDRY_PROJECT_ENDPOINT": GOOD + " ", "MODEL_DEPLOYMENT_NAME": " trailhead-chat ", "OTHER": "x"})
    assert settings == Settings(ProjectEndpoint("trailhead-foundry", "rental-assistant"), "trailhead-chat")


def test_load_settings_names_every_missing_setting_in_order():
    with pytest.raises(ValueError, match="missing settings: FOUNDRY_PROJECT_ENDPOINT, MODEL_DEPLOYMENT_NAME"):
        load_settings({})
    with pytest.raises(ValueError, match="missing settings: MODEL_DEPLOYMENT_NAME$"):
        load_settings({"FOUNDRY_PROJECT_ENDPOINT": GOOD, "MODEL_DEPLOYMENT_NAME": "   "})


def test_load_settings_rejects_the_env_example_placeholders():
    with pytest.raises(ValueError, match="placeholder"):
        load_settings({
            "FOUNDRY_PROJECT_ENDPOINT": "https://<your-foundry-resource>.services.ai.azure.com/api/projects/<your-project>",
            "MODEL_DEPLOYMENT_NAME": "<your-chat-deployment>",
        })


# --- recommend_deployment_type ----------------------------------------------------------

@pytest.mark.parametrize(
    "residency, workload, sku",
    [
        ("none", "variable", "GlobalStandard"),
        ("none", "steady_high_volume", "GlobalProvisionedManaged"),
        ("none", "large_async_jobs", "GlobalBatch"),
        ("data_zone", "variable", "DataZoneStandard"),
        ("data_zone", "steady_high_volume", "DataZoneProvisionedManaged"),
        ("data_zone", "large_async_jobs", "DataZoneBatch"),
        ("geography", "variable", "Standard"),
        ("geography", "steady_high_volume", "ProvisionedManaged"),
    ],
)
def test_recommendation_follows_the_documented_table(residency, workload, sku):
    assert recommend_deployment_type(residency, workload).sku == sku


def test_no_batch_type_inside_one_geography():
    with pytest.raises(LookupError, match="residency=geography and workload=large_async_jobs"):
        recommend_deployment_type("geography", "large_async_jobs")


def test_unknown_values_are_rejected():
    with pytest.raises(ValueError, match="residency"):
        recommend_deployment_type("europe", "variable")
    with pytest.raises(ValueError, match="workload"):
        recommend_deployment_type("none", "bursty")
