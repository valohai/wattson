"""
Emissions data for AWS instance types and regions.

The CSV files in this package are written by the scripts in `wattson_datagen`;
see the README.md next to this file. Each file is read when one of the
attributes it provides is first accessed, not when this module is imported.
"""

import contextlib
import csv
import os.path
from collections.abc import Iterable, Iterator

from wattson.types import InstanceData, RegionData

data_license = "Boavizta (BoaviztAPI), AGPL-3.0; Cloud Carbon Footprint, Apache-2.0"

SOURCE_PREFIX = "# Source: "
INSTANCE_LOAD_COLUMNS = {
    "watts_idle": 0,
    "watts_10": 10,
    "watts_50": 50,
    "watts_100": 100,
}


@contextlib.contextmanager
def open_data_file(name: str) -> Iterator[tuple[str, Iterable[dict[str, str]]]]:
    """
    Open one of the CSV files in this package.

    :return: The source noted on the first line of the file, and the data rows,
             which are read from the file as they are iterated over.
    """
    # This doesn't use importlib.resources, since importing it takes
    # more time and memory than reading the data does.
    path = os.path.join(os.path.dirname(__file__), name)
    with open(path, encoding="utf-8", newline="") as f:
        source_line = f.readline().rstrip("\r\n")
        if not source_line.startswith(SOURCE_PREFIX):  # pragma: no cover
            raise ValueError(f"{name} does not start with a source line")
        yield source_line.removeprefix(SOURCE_PREFIX), csv.DictReader(f)


def load_region_data() -> tuple[str, dict[str, RegionData]]:
    with open_data_file("aws_regions_intensity.csv") as (source, rows):
        regions = {
            row["region"]: RegionData(
                region=row["region"],
                co2eq_g_per_kwh=float(row["co2eq_g_per_kwh"]),
                pue=float(row["pue"]),
            )
            for row in rows
        }
    return source, regions


def load_instance_data() -> tuple[str, dict[str, InstanceData]]:
    with open_data_file("aws_instances_dataset.csv") as (source, rows):
        instances = {
            row["instance_type"]: InstanceData(
                instance_type=row["instance_type"],
                load_to_kwh={
                    load: float(row[column])
                    for column, load in INSTANCE_LOAD_COLUMNS.items()
                },
                manufacture_co2eq_g_per_hour=float(row["manufacture_co2eq_g_per_hour"]),
            )
            for row in rows
        }
    return source, instances


# These are set by `__getattr__` below when first accessed.
region_data: dict[str, RegionData]
region_data_source: str
instance_data: dict[str, InstanceData]
instance_data_source: str


def __getattr__(name: str) -> object:
    if name in ("region_data", "region_data_source"):
        source, regions = load_region_data()
        globals().update(region_data_source=source, region_data=regions)
    elif name in ("instance_data", "instance_data_source"):
        source, instances = load_instance_data()
        globals().update(instance_data_source=source, instance_data=instances)
    else:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return globals()[name]
