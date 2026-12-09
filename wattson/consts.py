# AWS regions whose electricity consumption was matched by renewable energy sources
# in 2025, according to https://sustainability.aboutamazon.com/products-services/aws-cloud
RENEWABLE_ENERGY_CREDITS_COMPENSATED_REGIONS = (
    "ap-east-1",  # Asia Pacific (Hong Kong)
    "ap-south-1",  # Asia Pacific (Mumbai)
    "ap-south-2",  # Asia Pacific (Hyderabad)
    "ap-southeast-3",  # Asia Pacific (Jakarta)
    "ap-southeast-6",  # Asia Pacific (New Zealand)
    "ca-central-1",  # Canada (Central)
    "ca-west-1",  # Canada West (Calgary)
    "cn-north-1",  # China (Beijing)
    "cn-northwest-1",  # China (Ningxia)
    "eu-central-1",  # Europe (Frankfurt)
    "eu-central-2",  # Europe (Zurich)
    "eu-north-1",  # Europe (Stockholm)
    "eu-south-1",  # Europe (Milan)
    "eu-south-2",  # Europe (Spain)
    "eu-west-1",  # Europe (Ireland)
    "eu-west-2",  # Europe (London)
    "eu-west-3",  # Europe (Paris)
    "sa-east-1",  # South America (São Paulo)
    "us-east-1",  # US East (N. Virginia)
    "us-east-2",  # US East (Ohio)
    "us-gov-east-1",  # AWS GovCloud (US-East)
    "us-gov-west-1",  # AWS GovCloud (US-West)
    "us-west-1",  # US West (N. California)
    "us-west-2",  # US West (Oregon)
)

# What `EmissionsEstimation.details` says for a compensated region of each provider.
# Google and Microsoft say they match all of their electricity consumption with
# renewable energy on a global, annual basis, so all of their regions are compensated.
# Microsoft's figure counts long-term contracts and the renewable share of the grid mix,
# but not renewable energy credits bought on the spot market.
COMPENSATION_DETAILS = {
    "aws": (
        "The non-renewable energy used in this AWS region has been compensated by renewable energy credits. "
        "See https://sustainability.aboutamazon.com/products-services/aws-cloud"
    ),
    "azure": (
        "Microsoft matched 100% of its annual global electricity consumption with renewable energy by 2025. "
        "See https://blogs.microsoft.com/blog/2026/02/18/a-milestone-achievement-in-our-journey-to-carbon-negative/"
    ),
    "gcp": (
        "Google matched 100% of its electricity consumption in 2025 with renewable energy purchases. "
        "See https://blog.google/company-news/outreach-and-initiatives/sustainability/2026-environmental-report/"
    ),
}
