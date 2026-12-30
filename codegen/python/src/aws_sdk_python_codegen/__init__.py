"""aws-sdk-python's integrations for the smithy-python Python generator."""

from ._endpoints import S3BucketLabelIntegration, S3ControlAccountIdIntegration
from ._glacier import GlacierChecksumsIntegration, GlacierDefaultsIntegration
from ._machine_learning import MachineLearningPredictEndpointIntegration
from ._package_files import PackageFilesIntegration
from ._route53 import Route53IdPrefixIntegration
from ._s3 import S3HeadNotFoundIntegration, S3IntegrationTestWorkersIntegration
from ._smoke import SmokeClientIntegration
from ._sts import StsIdpCommunicationErrorIntegration

__all__ = [
    "GlacierChecksumsIntegration",
    "GlacierDefaultsIntegration",
    "MachineLearningPredictEndpointIntegration",
    "PackageFilesIntegration",
    "Route53IdPrefixIntegration",
    "S3BucketLabelIntegration",
    "S3ControlAccountIdIntegration",
    "S3HeadNotFoundIntegration",
    "S3IntegrationTestWorkersIntegration",
    "SmokeClientIntegration",
    "StsIdpCommunicationErrorIntegration",
]
