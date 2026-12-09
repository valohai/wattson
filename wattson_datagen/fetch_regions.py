"""
Fetch grid emissions factors and PUE for the regions of each cloud provider
from Cloud Carbon Footprint, and write them to
wattson/data/{provider}_regions_intensity.csv.

Run from the repository root with:

    uv run python -m wattson_datagen.fetch_regions

This uses the latest commit of Cloud Carbon Footprint's default branch,
and notes that commit on the first line of the output files.
"""

import csv
import json
import re
import urllib.request
from collections.abc import Callable

CCF_REPO = "cloud-carbon-footprint/cloud-carbon-footprint"
CORE_CONSTANTS_PATH = "packages/core/src/FootprintEstimationConstants.ts"
AWS_REGIONS_PATH = "packages/aws/src/lib/AWSRegions.ts"
AWS_CONSTANTS_PATH = "packages/aws/src/domain/AwsFootprintEstimationConstants.ts"
AZURE_REGIONS_PATH = "packages/azure/src/lib/AzureRegions.ts"
AZURE_CONSTANTS_PATH = "packages/azure/src/domain/AzureFootprintEstimationConstants.ts"
GCP_REGIONS_PATH = "packages/gcp/src/lib/GCPRegions.ts"
GCP_CONSTANTS_PATH = "packages/gcp/src/domain/GcpFootprintEstimationConstants.ts"
OUTPUT_PATH = "wattson/data/{provider}_regions_intensity.csv"

GRAMS_PER_METRIC_TON = 1_000_000

Fetch = Callable[[str], str]  # Returns the content of a file in the CCF repository
Regions = dict[str, tuple[float, float]]  # Region name to gCO2eq/kWh and PUE


def fetch_latest_commit() -> tuple[str, str]:
    """
    :return: The hash and the date of the latest commit on the default branch.
    """
    url = f"https://api.github.com/repos/{CCF_REPO}/commits/HEAD"
    with urllib.request.urlopen(url, timeout=30) as resp:
        data = json.load(resp)
    commit_date: str = data["commit"]["committer"]["date"]
    return data["sha"], commit_date.partition("T")[0]


def fetch_file(commit: str, path: str) -> str:
    url = f"https://raw.githubusercontent.com/{CCF_REPO}/{commit}/{path}"
    with urllib.request.urlopen(url, timeout=30) as resp:
        content: bytes = resp.read()
    return content.decode("utf-8")


def extract_const_object(source: str, name: str) -> str:
    """
    Get the body of the (flat) object literal assigned to the exported const `name`.
    """
    match = re.search(
        rf"^export const {name}\b[^=]*=\s*{{\n(.*?)^\s*}}$",
        source,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not match:
        raise ValueError(f"Could not find {name}")
    return match.group(1)


def parse_enum(source: str, name: str) -> dict[str, str]:
    """
    :return: A mapping of the enum's member names to region codes.
             This leaves out the "Unknown" pseudo-region.
    """
    match = re.search(
        rf"^export enum {name} {{\n(.*?)^}}$",
        source,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not match:
        raise ValueError(f"Could not find {name}")
    return dict(
        re.findall(r"^\s*(\w+) = '([a-z0-9-]+)',$", match.group(1), flags=re.MULTILINE)
    )


def parse_numbers(
    source: str,
    key_pattern: str,
    nerc_factors: dict[str, float] | None = None,
) -> dict[str, float]:
    """
    Parse `[KEY]: number,` entries of an object literal, where KEY matches
    `key_pattern`, which must have one group. The number may also be
    a reference to one of the given US NERC region emissions factors.
    """
    return {
        key: nerc_factors[nerc_region] if nerc_factors and nerc_region else float(value)
        for key, nerc_region, value in re.findall(
            rf"\[{key_pattern}\]:\s*(?:US_NERC_REGIONS_EMISSIONS_FACTORS\.(\w+)|([\d.]+)),",
            source,
        )
    }


def parse_nerc_factors(source: str) -> dict[str, float]:
    body = extract_const_object(source, "US_NERC_REGIONS_EMISSIONS_FACTORS")
    return {
        name: float(value)
        for name, value in re.findall(r"^\s*(\w+): ([\d.]+),", body, flags=re.MULTILINE)
    }


def parse_pue(source: str) -> float:
    match = re.search(r"^\s*PUE_AVG: ([\d.]+),", source, flags=re.MULTILINE)
    if not match:
        raise ValueError("Could not find PUE_AVG")
    return float(match.group(1))


def get_aws_regions(fetch: Fetch) -> Regions:
    codes = parse_enum(fetch(AWS_REGIONS_PATH), "AWS_REGIONS")
    constants = fetch(AWS_CONSTANTS_PATH)
    factors = parse_numbers(
        extract_const_object(constants, "AWS_EMISSIONS_FACTORS_METRIC_TON_PER_KWH"),
        r"AWS_REGIONS\.(\w+)",
        nerc_factors=parse_nerc_factors(fetch(CORE_CONSTANTS_PATH)),
    )
    pue = parse_pue(constants)
    return {
        codes[key]: (factor * GRAMS_PER_METRIC_TON, pue)
        for key, factor in factors.items()
        if key in codes
    }


def get_azure_regions(fetch: Fetch) -> Regions:
    # Azure regions are objects with a name instead of enum members.
    names = dict(
        re.findall(
            r"^\s*(\w+):\s*{\s*name:\s*'(\w+)'",
            extract_const_object(fetch(AZURE_REGIONS_PATH), "AZURE_REGIONS"),
            flags=re.MULTILINE,
        )
    )
    constants = fetch(AZURE_CONSTANTS_PATH)
    factors = parse_numbers(
        extract_const_object(constants, "AZURE_EMISSIONS_FACTORS_METRIC_TON_PER_KWH"),
        r"AZURE_REGIONS\.(\w+)\.name",
        nerc_factors=parse_nerc_factors(fetch(CORE_CONSTANTS_PATH)),
    )
    pue = parse_pue(constants)
    # CCF's capitalization of the names varies (e.g. "EastUS" but "westus2").
    return {
        names[key].lower(): (factor * GRAMS_PER_METRIC_TON, pue)
        for key, factor in factors.items()
        if names[key] != "Unknown"
    }


def get_gcp_regions(fetch: Fetch) -> Regions:
    codes = parse_enum(fetch(GCP_REGIONS_PATH), "GCP_REGIONS")
    constants = fetch(GCP_CONSTANTS_PATH)
    # getGCPEmissionsFactors() returns one of two tables. The first is adjusted
    # by the share of carbon-free energy Google buys for each region; the second,
    # which is used here, has the emissions factors of the grid.
    function = constants.partition("export const getGCPEmissionsFactors")[2]
    factors = parse_numbers(function.rpartition("return {")[2], r"GCP_REGIONS\.(\w+)")
    # There is a PUE for some regions, and an average for the others.
    pue_match = re.search(
        r"^\s*PUE_TRAILING_TWELVE_MONTH: {\n(.*?)^\s*},$",
        constants,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not pue_match:
        raise ValueError("Could not find PUE_TRAILING_TWELVE_MONTH")
    pues = parse_numbers(pue_match.group(1), r"GCP_REGIONS\.(\w+)")
    average_pue = parse_pue(constants)
    return {
        codes[key]: (factor * GRAMS_PER_METRIC_TON, pues.get(key, average_pue))
        for key, factor in factors.items()
        if key in codes
    }


PROVIDERS: dict[str, Callable[[Fetch], Regions]] = {
    "aws": get_aws_regions,
    "azure": get_azure_regions,
    "gcp": get_gcp_regions,
}


def main() -> None:
    commit, commit_date = fetch_latest_commit()
    files: dict[str, str] = {}

    def fetch(path: str) -> str:
        if path not in files:
            files[path] = fetch_file(commit, path)
        return files[path]

    for provider, get_regions in PROVIDERS.items():
        regions = get_regions(fetch)
        if not regions:
            raise ValueError(f"Found no regions for {provider}")
        output_path = OUTPUT_PATH.format(provider=provider)
        with open(output_path, "w", newline="") as f:
            f.write(f"# Source: Cloud Carbon Footprint {commit} ({commit_date})\n")
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(["region", "co2eq_g_per_kwh", "pue"])
            for region, (factor, pue) in sorted(regions.items()):
                writer.writerow([region, f"{factor:.3f}", str(pue)])
        print(f"Wrote {len(regions)} regions to {output_path} (commit {commit})")


if __name__ == "__main__":
    main()
