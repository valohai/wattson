from wattson import data
from wattson.consts import (
    COMPENSATION_DETAILS,
    RENEWABLE_ENERGY_CREDITS_COMPENSATED_REGIONS,
)
from wattson.interpolation import interpolate_from_table
from wattson.types import EmissionsEstimation, InstanceData, RegionData


def compute_load_to_kwh(
    load_to_kwh: dict[int, float],
    load_percentage: float,
) -> float:
    # if load in instance.load_to_kwh, return it directly
    if int(load_percentage) in load_to_kwh:
        return load_to_kwh[int(load_percentage)]
    # otherwise, linearly interpolate it from the nearest values
    interpolated = interpolate_from_table(load_to_kwh, load_percentage)
    if interpolated is not None:
        return interpolated
    raise ValueError(  # pragma: no cover
        f"Load percentage {load_percentage} not valid for data {load_to_kwh}"
    )


def calculate_scope_2(
    instance: InstanceData,
    region: RegionData,
    hours: float,
    load: float,
) -> float:
    """
    Calculates the scope 2 carbon emissions.

    :return: The estimated carbon emissions in grams CO2eq.
    """
    electricity_consumption_per_hour = compute_load_to_kwh(instance.load_to_kwh, load)
    electricity_consumption_with_PUE = electricity_consumption_per_hour * region.pue
    return electricity_consumption_with_PUE / 1000 * hours * region.co2eq_g_per_kwh


def calculate_scope_3(instance: InstanceData, hours: float) -> float:
    return instance.manufacture_co2eq_g_per_hour * hours


def is_compensated(provider: str, region: str) -> bool:
    if provider == "aws":
        return region in RENEWABLE_ENERGY_CREDITS_COMPENSATED_REGIONS
    return True


def estimate_carbon_emissions(
    *,
    provider: str,
    region: str,
    instance_type: str,
    hours: float,
    load_percentage: float = 50,
) -> EmissionsEstimation:
    """
    Estimates the carbon emissions of a given region and instance type.
    :param provider: The cloud provider: `aws`, `azure` or `gcp`.
    :param region: The cloud provider's region used, e.g. `eu-west-1` (AWS),
                   `westeurope` (Azure) or `europe-west1` (GCP).
    :param instance_type: The instance type used, e.g. `m5.large` (AWS),
                          `Standard_D2s_v5` (Azure) or `n2-standard-2` (GCP).
    :param hours: Execution time in hours.
    :param load_percentage: The instance average CPU load % 0-100.
    :return: The estimated carbon emissions in eCO2eq.
    """
    instance_name, region_name = instance_type, region
    if provider == "azure":
        # The data has Azure's names in lower case, without the "Standard_" prefix
        # of instance types and the spaces of regions' display names.
        instance_name = instance_type.lower().removeprefix("standard_")
        region_name = region.lower().replace(" ", "")

    instance = data.load_instance_data(provider).instances.get(instance_name)
    region_details = data.load_region_data(provider).regions.get(region_name)

    if not instance:
        raise ValueError(f"Instance type {instance_type} not found.")

    if not region_details:
        raise ValueError(f"Region {region} not found.")

    if not 0 <= load_percentage <= 100:
        raise ValueError(f"Load percentage {load_percentage} not valid.")

    if hours < 0:
        raise ValueError(f"Hours {hours} must be positive.")

    compensated = is_compensated(provider, region_name)
    details = COMPENSATION_DETAILS[provider] if compensated else ""

    return EmissionsEstimation(
        provider=provider,
        region=region,
        hours=hours,
        instance_type=instance_type,
        avg_load=load_percentage,
        scope_2_co2eq=calculate_scope_2(
            instance=instance,
            region=region_details,
            hours=hours,
            load=load_percentage,
        ),
        scope_3_co2eq=calculate_scope_3(instance=instance, hours=hours),
        data_license=data.data_license,
        details=details,
        compensated=compensated,
    )
