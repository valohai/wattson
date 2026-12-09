# Changelog

## 26.12.0 (2026-12-09)

This release adds Azure and Google Cloud support and replaces the underlying data,
so **estimates will differ from those of earlier versions**.

### Changed

- **Breaking:** `estimate_carbon_emissions()` now requires a `provider` argument
  (`"aws"`, `"azure"` or `"gcp"`); add `provider="aws"` to existing calls.
- **Breaking:** Python 3.10 or newer is now required (previously 3.7).
- The Teads EC2 dataset (last updated 2022, now deprecated) has been replaced:
  - Instance power draw and manufacturing emissions now come from [BoaviztAPI](https://github.com/Boavizta/boaviztapi).
    For instance types in both datasets, the median change is −37% at idle, −15% at 50% load, −18% at 100% load,
    and −53% for manufacturing emissions, which are now amortized over 6 years instead of 4.
  - Grid emissions factors come from current [Cloud Carbon Footprint](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint)
    data instead of a 2021 snapshot, and PUE is 1.135 instead of 1.2.
  - `data_license` changed accordingly.
- 24 AWS regions (up from 5) are now marked as `compensated`, following
  [Amazon's 2025 list](https://sustainability.aboutamazon.com/products-services/aws-cloud).

### Removed

- `wattson.data.instance_data` and `wattson.data.region_data`;
  use `wattson.data.load_instance_data(provider)` and `load_region_data(provider)` instead.

### Added

- Azure (281 instance types, 77 regions) and Google Cloud (339 machine types, 44 regions) support,
  and a `provider` field in `EmissionsEstimation`.
  All Azure and Google Cloud estimates are marked as `compensated`, since both
  [Microsoft](https://blogs.microsoft.com/blog/2026/02/18/a-milestone-achievement-in-our-journey-to-carbon-negative/)
  and [Google](https://blog.google/company-news/outreach-and-initiatives/sustainability/2026-environmental-report/)
  matched all of their 2025 electricity consumption with renewable energy.
- AWS now covers 1,479 instance types (up from 621, including all previous ones)
  and 38 regions (up from 23).

## 22.5.0 (2022-05-11)

### Changed

- `estimate_carbon_emissions()` now only accepts keyword arguments.
- `estimate_carbon_emissions()` now raises a `ValueError` for negative `hours`.

### Added

- `EmissionsEstimation` has two new fields: `compensated`,
  which tells whether the emissions of the AWS region used are compensated
  by renewable energy credits, and `details`, which describes the compensation.
- A usage guide in the README.

## 22.4.0 (2022-04-26)

Initial release, with data for 621 instance types and 23 regions from the EC2 Carbon Emissions Dataset by Teads Engineering.
