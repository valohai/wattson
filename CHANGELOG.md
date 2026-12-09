# Changelog

## Unreleased

This release replaces the underlying dataset,
so **estimates will differ from those of earlier versions**.
The Teads Engineering EC2 Carbon Emissions Dataset used until now has not been updated
since 2022 and has been deprecated in favor of Boavizta's work.

### Changed

- Instance power consumption and manufacturing emissions are now computed
  with [BoaviztAPI](https://github.com/Boavizta/boaviztapi)
  instead of being read from the Teads dataset.
  For the instance types present in both datasets, the median change is:
  - power draw: −37% at idle, −15% at 50% load, −18% at 100% load
  - manufacturing emissions per hour: −53%
- Manufacturing emissions are now amortized over the 6-year hardware lifetime BoaviztAPI assumes for AWS, instead of 4 years.
- Regional grid emissions factors are now taken from the current [Cloud Carbon Footprint](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint)
  data (the Teads dataset used a 2021 snapshot of the same source),
  so the factors for existing regions have changed.
- PUE is now 1.135 instead of 1.2 for all regions, following Cloud Carbon Footprint.
- `data_license` is now
  `"Boavizta (BoaviztAPI), AGPL-3.0; Cloud Carbon Footprint, Apache-2.0"` instead
  of `"Teads Engineering, CC BY 4.0"`.
- The list of regions whose estimates are marked as `compensated` now follows
  [Amazon's list of AWS regions](https://sustainability.aboutamazon.com/products-services/aws-cloud)
  whose electricity consumption was matched by renewable energy sources in 2025:
  24 regions, up from 5.
- `estimate_carbon_emissions()` now requires a `provider` argument
  (`"aws"`, `"azure"` or `"gcp"`), so existing calls need `provider="aws"` added.
- Python 3.10 or newer is now required (previously 3.7).

### Added

- 858 more instance types (1,479 in total, up from 621),
  including current-generation families such as Graviton4 (`c8g`, `m8g`, `r8g`), Xeon 6 (`c8i`, `m8i`, `r8i`) and `g7`.
  All previously supported instance types are still supported.
- 15 more regions (38 in total, up from 23).
- Support for Microsoft Azure (281 instance types, 77 region names) and
  Google Cloud (339 machine types, 44 regions):
  pass `provider="azure"` or `provider="gcp"` to `estimate_carbon_emissions()`.
  `EmissionsEstimation` has a new `provider` field.
  All Azure and Google Cloud estimates are marked as `compensated`, since
  both [Microsoft](https://blogs.microsoft.com/blog/2026/02/18/a-milestone-achievement-in-our-journey-to-carbon-negative/)
  and [Google](https://blog.google/company-news/outreach-and-initiatives/sustainability/2026-environmental-report/)
  say they matched all of their global electricity consumption in 2025 with renewable energy.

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
