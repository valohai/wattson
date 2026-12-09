"""
Fetch AWS region grid emissions factors and PUE from Cloud Carbon Footprint,
and write them to wattson/data/aws_regions_intensity.csv.

Run from the repository root with:

    uv run python -m wattson_datagen.fetch_regions

This uses the latest commit of Cloud Carbon Footprint's default branch,
and notes that commit on the first line of the output file.
"""

import csv
import json
import re
import urllib.request
from collections.abc import Callable

CCF_REPO = "cloud-carbon-footprint/cloud-carbon-footprint"
REGIONS_PATH = "packages/aws/src/lib/AWSRegions.ts"
AWS_CONSTANTS_PATH = "packages/aws/src/domain/AwsFootprintEstimationConstants.ts"
CORE_CONSTANTS_PATH = "packages/core/src/FootprintEstimationConstants.ts"
OUTPUT_PATH = "wattson/data/aws_regions_intensity.csv"

GRAMS_PER_METRIC_TON = 1_000_000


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


def parse_region_codes(source: str) -> dict[str, str]:
    """
    :return: A mapping of CCF's enum member names to region codes.
    """
    match = re.search(
        r"^export enum AWS_REGIONS {\n(.*?)^}$",
        source,
        flags=re.MULTILINE | re.DOTALL,
    )
    if not match:
        raise ValueError("Could not find AWS_REGIONS")
    return dict(
        re.findall(r"^\s*(\w+) = '([a-z0-9-]+)',$", match.group(1), flags=re.MULTILINE)
    )


def parse_nerc_factors(source: str) -> dict[str, float]:
    body = extract_const_object(source, "US_NERC_REGIONS_EMISSIONS_FACTORS")
    return {
        name: float(value)
        for name, value in re.findall(r"^\s*(\w+): ([\d.]+),", body, flags=re.MULTILINE)
    }


def parse_emissions_factors(
    source: str,
    region_codes: dict[str, str],
    nerc_factors: dict[str, float],
) -> dict[str, float]:
    """
    :return: A mapping of region code to gCO2eq/kWh.
    """
    body = extract_const_object(source, "AWS_EMISSIONS_FACTORS_METRIC_TON_PER_KWH")
    factors = {}
    for key, nerc_region, value in re.findall(
        r"^\s*\[AWS_REGIONS\.(\w+)\]:\s*(?:US_NERC_REGIONS_EMISSIONS_FACTORS\.(\w+)|([\d.]+)),",
        body,
        flags=re.MULTILINE,
    ):
        if key not in region_codes:  # i.e. the "Unknown" pseudo-region
            continue
        tons_per_kwh = nerc_factors[nerc_region] if nerc_region else float(value)
        factors[region_codes[key]] = tons_per_kwh * GRAMS_PER_METRIC_TON
    return factors


def parse_pue(source: str) -> float:
    match = re.search(r"^\s*PUE_AVG: ([\d.]+),", source, flags=re.MULTILINE)
    if not match:
        raise ValueError("Could not find PUE_AVG")
    return float(match.group(1))


def get_region_rows(fetch: Callable[[str], str]) -> list[dict[str, str]]:
    """
    :param fetch: A function that returns the content of the given file in the CCF repository.
    """
    aws_constants = fetch(AWS_CONSTANTS_PATH)
    factors = parse_emissions_factors(
        aws_constants,
        region_codes=parse_region_codes(fetch(REGIONS_PATH)),
        nerc_factors=parse_nerc_factors(fetch(CORE_CONSTANTS_PATH)),
    )
    pue = parse_pue(aws_constants)
    return [
        {
            "region": region,
            "co2eq_g_per_kwh": f"{factor:.3f}",
            "pue": str(pue),
        }
        for region, factor in sorted(factors.items())
    ]


def main() -> None:
    commit, commit_date = fetch_latest_commit()
    rows = get_region_rows(lambda path: fetch_file(commit, path))
    with open(OUTPUT_PATH, "w", newline="") as f:
        f.write(f"# Source: Cloud Carbon Footprint {commit} ({commit_date})\n")
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote {len(rows)} regions to {OUTPUT_PATH} (commit {commit})")


if __name__ == "__main__":
    main()
