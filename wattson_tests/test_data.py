import pytest

from wattson import data


@pytest.mark.parametrize("provider", data.PROVIDERS)
def test_region_data(provider: str) -> None:
    dataset = data.load_region_data(provider)
    assert dataset.source.startswith("Cloud Carbon Footprint ")
    assert dataset.regions
    for name, region in dataset.regions.items():
        assert region.region == name
        assert region.co2eq_g_per_kwh > 0
        assert region.pue >= 1


@pytest.mark.parametrize("provider", data.PROVIDERS)
def test_instance_data(provider: str) -> None:
    dataset = data.load_instance_data(provider)
    assert dataset.source.startswith("BoaviztAPI ")
    assert dataset.instances
    for name, instance in dataset.instances.items():
        assert instance.instance_type == name
        assert list(instance.load_to_kwh) == [0, 10, 50, 100]
        watts = list(instance.load_to_kwh.values())
        assert watts == sorted(watts)
        assert watts[0] > 0
        assert instance.manufacture_co2eq_g_per_hour > 0
