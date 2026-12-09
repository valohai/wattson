# Valohai Wattson 🔌⚡

![PyPI](https://img.shields.io/pypi/v/valohai-wattson)
![PyPI - MIT License](https://img.shields.io/pypi/l/valohai-wattson)
![GitHub Workflow Status](https://img.shields.io/github/workflow/status/valohai/wattson/CI)
![Codecov](https://img.shields.io/codecov/c/github/valohai/wattson)

## About

Wattson is a Python library for estimating cloud compute carbon emissions.

It currently supports estimating emissions for a range of Amazon EC2, Microsoft Azure and Google Compute Engine instances in a variety of regions.

## Usage
You can install this package with pip by running `pip install valohai-wattson`.

If you are currently using AWS instances, you can calculate the carbon emissions for your instances using the following code:
```
from wattson.estimator import estimate_carbon_emissions

training_emissions = estimate_carbon_emissions(
    provider='aws',
    instance_type='c4.2xlarge',
    region='us-east-1',
    hours=1,
    load_percentage=50,
)
```
For Azure or Google Cloud instances, pass `provider="azure"` or `provider="gcp"` instead:
```
training_emissions = estimate_carbon_emissions(
    provider='gcp',
    instance_type='n2-standard-8',
    region='europe-north1',
    hours=1,
)
```
The returned value will be of the type `wattson.types.EmissionsEstimation` and have the following information:
- `data_license`: The license of the data used to estimate the emissions.
- `region`: The region the original computation was performed in.
- `instance_type`: The instance type of the original computation.
- `avg_load`: The average CPU load during the original computation (defaults to 50% if not specified).
- `scope_2_co2eq`: The estimated CO2 emissions for the electricity used in the original computation.
- `scope_3_co2eq`: The estimated CO2 emissions for manufacturing of the device used in the original computation, amortized over the hardware's lifetime.
- `compensated`: Were any of the emissions of the original computation compensated using e.g. carbon emissions compensation or renewable energy credits.
- `details`: Any additional details about e.g. the compensation methodology.
- `provider`: The cloud provider of the original computation.

## Acknowledgements

Instance power consumption and manufacturing emissions are computed with [BoaviztAPI](https://github.com/Boavizta/boaviztapi) by [Boavizta](https://boavizta.org/).

Regional grid emissions factors and PUE are from [Cloud Carbon Footprint](https://github.com/cloud-carbon-footprint/cloud-carbon-footprint).

See [wattson/data/README.md](wattson/data/README.md) for how the data is generated.

## Licenses

- The library code is **Copyright (c) 2022 Valohai, licensed under the MIT License.**
- BoaviztAPI, which the instance data is derived from, is **licensed under the GNU Affero General Public License v3.0.**
- Cloud Carbon Footprint, which the region data is derived from, is **licensed under the Apache License 2.0.**
