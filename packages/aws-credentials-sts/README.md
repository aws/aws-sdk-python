# aws-credentials-sts

This package provides STS-based credential resolvers and chain providers:

- `AssumeRoleCredentialsResolver` - assumes an explicit `role_arn` using
  credentials from a `source_resolver`.
- `ProfileAssumeRoleCredentialsResolver` - assumes a role configured in a
  named profile in the shared config/credentials files.
- `WebIdentityCredentialsResolver` - assumes `role_arn` with an OIDC token read
  from `web_identity_token_file`, using STS `AssumeRoleWithWebIdentity`.

Each resolver and provider has an async equivalent in `aws_credentials_sts.aio`.

## Installation

```shell
uv pip install aws-credentials-sts
```

Once installed, the providers register themselves with the SDK's modular
credential chain. When a client resolves credentials through the default chain,
unless a higher-precedence source resolves credentials first, it will:

- assume a role with web identity when the `AWS_WEB_IDENTITY_TOKEN_FILE` and
  `AWS_ROLE_ARN` environment variables are set, and `AWS_ROLE_SESSION_NAME`
  optionally names the session. This is skipped when a profile is selected
  explicitly.
- assume the role configured in the active profile
  (`role_arn`/`source_profile`/`credential_source`). A `source_profile` can hold
  static keys, assume another role, or, when `aws-credentials-sso` is installed,
  be an IAM Identity Center (SSO) profile.
- assume a role with web identity configured in the active profile
  (`web_identity_token_file`/`role_arn`/`role_session_name`).

## Client Configuration

To use this resolver explicitly, set the `aws_credentials_identity_resolver`
property on a service client's config to an `AssumeRoleCredentialsResolver`
instance. It assumes `role_arn` using credentials from the `source_resolver`:

```python
from aws_credentials_sts import AssumeRoleCredentialsResolver
from smithy_aws_core.identity import EnvironmentCredentialsResolver

service_client = ServiceClient(
    config=ServiceClientConfig.resolve(
        aws_credentials_identity_resolver=AssumeRoleCredentialsResolver(
            source_resolver=EnvironmentCredentialsResolver(),
            role_arn="arn:aws:iam::123456789012:role/example-role",
        ),
    )
)
```

If the role's trust policy requires MFA, also pass `serial_number` and
`token_code_provider`. `serial_number` is the MFA device's serial number or ARN.
`token_code_provider` takes the serial number as a `str` and returns the
device's current code as a `str`. The resolver calls it each time it calls STS,
including on refresh:

```python
service_client = ServiceClient(
    config=ServiceClientConfig.resolve(
        aws_credentials_identity_resolver=AssumeRoleCredentialsResolver(
            source_resolver=EnvironmentCredentialsResolver(),
            role_arn="arn:aws:iam::123456789012:role/example-role",
            serial_number="arn:aws:iam::123456789012:mfa/example-user",
            token_code_provider=lambda serial_number: input(
                f"MFA code for {serial_number}: "
            ),
        ),
    )
)
```

For `AsyncAssumeRoleCredentialsResolver`, `token_code_provider` must return an
awaitable.

To assume the role defined in a named profile instead, use
`ProfileAssumeRoleCredentialsResolver` with a `MergedConfig` loaded from the
shared config/credentials files:

```python
from aws_credentials_sts import ProfileAssumeRoleCredentialsResolver
from smithy_aws_core.config import load_config


def build_client() -> ServiceClient:
    return ServiceClient(
        config=ServiceClientConfig.resolve(
            aws_credentials_identity_resolver=ProfileAssumeRoleCredentialsResolver(
                profile_name="my-profile",
                config_file=load_config(),
            ),
        )
    )
```

If any profile in the role chain sets `mfa_serial`, also pass a
`token_code_provider`. It's called with that profile's `mfa_serial`. Without
one, the resolver raises `AssumeRoleConfigurationError`.

To assume a role with web identity explicitly, use
`WebIdentityCredentialsResolver`. The token file is read each time the
credentials are refreshed, so a token rotated on disk is picked up:

```python
from aws_credentials_sts import WebIdentityCredentialsResolver

service_client = ServiceClient(
    config=ServiceClientConfig.resolve(
        aws_credentials_identity_resolver=WebIdentityCredentialsResolver(
            role_arn="arn:aws:iam::123456789012:role/example-role",
            web_identity_token_file="/var/run/secrets/token",
        ),
    )
)
```

## Standalone

Any resolver can also be used on its own to fetch credentials directly:

```python
import asyncio

from aws_credentials_sts.aio import AsyncAssumeRoleCredentialsResolver
from smithy_aws_core.aio.identity import AsyncEnvironmentCredentialsResolver


async def main() -> None:
    resolver = AsyncAssumeRoleCredentialsResolver(
        source_resolver=AsyncEnvironmentCredentialsResolver(),
        role_arn="arn:aws:iam::123456789012:role/example-role",
    )
    identity = await resolver.get_identity(properties={})


asyncio.run(main())
```
