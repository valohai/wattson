# Changelog

## Unreleased

### Changed

- Python 3.10 or newer is now required (previously 3.7).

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
