# /// script
# requires-python = ">=3.11"
# dependencies = ["boaviztapi"]
# ///
"""
Compute power draw and embodied emissions for every AWS, Azure and GCP instance
type known to BoaviztAPI, and write them to
wattson/data/{provider}_instances_dataset.csv.

BoaviztAPI is used as a library, so this makes no network requests beyond
installing the package. Run from the repository root with:

    uv run wattson_datagen/fetch_instances.py

This uses the latest release of BoaviztAPI, and notes its version
on the first line of the output files.
"""

import csv
import os
from importlib.metadata import version

from boaviztapi import data_dir
from boaviztapi.compute.impacts_computation import compute_single_impact
from boaviztapi.data.archetype import get_cloud_instance_archetype
from boaviztapi.dto.device import Cloud
from boaviztapi.dto.device.device import mapper_cloud_instance

PROVIDERS = ("aws", "azure", "gcp")
OUTPUT_PATH = "wattson/data/{provider}_instances_dataset.csv"
LOAD_COLUMNS = {
    "watts_idle": 0,
    "watts_10": 10,
    "watts_50": 50,
    "watts_100": 100,
}


def get_output_name(provider: str, instance_type: str) -> str:
    if provider == "azure":
        # BoaviztAPI has some Azure instance types with the "Standard_" prefix
        # of their full name, and some without. Wattson's names never have it.
        return instance_type.removeprefix("standard_")
    return instance_type


def get_instance_types(provider: str) -> list[str]:
    path = os.path.join(data_dir, "archetypes", "cloud", f"{provider}.csv")
    with open(path, newline="") as f:
        instance_types = [row["id"] for row in csv.DictReader(f)]
    # BoaviztAPI lists many Azure instance types both with and without the prefix,
    # on slightly different host hardware. Use the one without the prefix for those.
    return [
        instance_type
        for instance_type in instance_types
        if get_output_name(provider, instance_type) == instance_type
        or get_output_name(provider, instance_type) not in instance_types
    ]


def compute_instance(provider: str, instance_type: str) -> dict[str, str]:
    archetype = get_cloud_instance_archetype(instance_type, provider)
    if not archetype:
        raise ValueError(f"No archetype for {instance_type}")
    row = {"instance_type": get_output_name(provider, instance_type)}
    for column, load in LOAD_COLUMNS.items():
        # BoaviztAPI tracks GPU load separately from CPU load (and defaults it
        # to 65%). Wattson has a single load figure, so apply it to both.
        dto = Cloud(
            provider=provider,
            instance_type=instance_type,
            usage={"time_workload": load, "gpu_time_workload": load},
        )
        model = mapper_cloud_instance(dto, archetype=archetype)
        if compute_single_impact(model, "use", "gwp", duration=1) is None:
            raise ValueError(f"Could not compute power for {instance_type}")
        row[column] = f"{model.usage.avg_power.value:.2f}"
    # Embodied emissions don't depend on load; use the last model.
    # The result is kgCO2eq for one hour out of the platform's lifetime.
    embedded = compute_single_impact(model, "embedded", "gwp", duration=1)
    if embedded is None:
        raise ValueError(f"Could not compute embodied emissions for {instance_type}")
    row["manufacture_co2eq_g_per_hour"] = f"{embedded.value * 1000:.3f}"
    return row


def main() -> None:
    boaviztapi_version = version("boaviztapi")
    for provider in PROVIDERS:
        rows = [
            compute_instance(provider, instance_type)
            for instance_type in get_instance_types(provider)
        ]
        output_path = OUTPUT_PATH.format(provider=provider)
        with open(output_path, "w", newline="") as f:
            f.write(f"# Source: BoaviztAPI {boaviztapi_version}\n")
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        print(
            f"Wrote {len(rows)} instance types to {output_path} "
            f"(boaviztapi {boaviztapi_version})"
        )


if __name__ == "__main__":
    main()
