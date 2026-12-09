from wattson import data


def test_region_data() -> None:
    assert data.region_data_source.startswith("Cloud Carbon Footprint ")
    assert data.region_data
    for name, region in data.region_data.items():
        assert region.region == name
        assert region.co2eq_g_per_kwh > 0
        assert region.pue >= 1


def test_instance_data() -> None:
    assert data.instance_data_source.startswith("BoaviztAPI ")
    assert data.instance_data
    for name, instance in data.instance_data.items():
        assert instance.instance_type == name
        assert list(instance.load_to_kwh) == [0, 10, 50, 100]
        watts = list(instance.load_to_kwh.values())
        assert watts == sorted(watts)
        assert watts[0] > 0
        assert instance.manufacture_co2eq_g_per_hour > 0
