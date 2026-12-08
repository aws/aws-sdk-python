# aws-credentials-sso

This package provides IAM Identity Center (SSO) identity resolvers and a chain
provider:

- `SsoCredentialsResolver` - exchanges an SSO access token for the temporary
  credentials of a role in an account, using SSO `GetRoleCredentials`.
- `SsoTokenResolver` - reads the access token of an `sso-session` from the SSO
  token cache (`~/.aws/sso/cache/`) and refreshes it with SSO OIDC `CreateToken`
  when it is about to expire. The token is a `TokenIdentity`, so the resolver
  also serves clients that authenticate with a bearer token.
- `ProfileSsoSessionProvider` - the chain provider that adds one of the above to
  the default credentials chain or the default token chain, from the active
  profile's `sso-session`.

Each resolver and provider has an async equivalent in `aws_credentials_sso.aio`.

The package can't log in. Run `aws sso login` with the AWS CLI to create or renew
the cached token for a session.

## Installation

```shell
uv pip install aws-credentials-sso
```

Once installed, the provider registers itself with the SDK's modular credential
chain. When a client resolves credentials through the default chain, unless a
higher-precedence source resolves credentials first, it will resolve SSO
credentials for a profile that sets `sso_account_id` and `sso_role_name` and
names an `sso-session`:

```ini
[profile dev]
sso_session = my-sso
sso_account_id = 123456789012
sso_role_name = SampleRole
region = us-west-2

[sso-session my-sso]
sso_region = us-east-1
sso_start_url = https://my-sso-portal.awsapps.com/start
```

A client whose service accepts a bearer token resolves it through the default
token chain. For a profile that sets `sso_session`, the provider adds a resolver
for that session's token to the token chain. A token doesn't need
`sso_account_id` or `sso_role_name`:

```ini
[profile dev]
sso_session = my-sso
region = us-west-2

[sso-session my-sso]
sso_region = us-east-1
sso_start_url = https://my-sso-portal.awsapps.com/start
```

Clients that support both SigV4 and bearer auth, such as Amazon Bedrock, use
SigV4 by default, so the token is only used when the client's
`auth_scheme_resolver` selects bearer auth.

The legacy profile format, which sets `sso_region` and `sso_start_url` on the
profile itself without an `sso-session` section, is not supported. A profile in
that format is treated as having no SSO configuration: the chain logs why at
debug level and moves on to its later sources. To use the profile, move
`sso_region` and `sso_start_url` to an `[sso-session]` section, set
`sso_session` on the profile, and run `aws sso login` again.

## Client Configuration

To use the resolver explicitly, set the `aws_credentials_identity_resolver`
property on a service client's config to an `SsoCredentialsResolver` instance:

```python
from aws_credentials_sso import SsoCredentialsResolver, SsoTokenResolver

service_client = ServiceClient(
    config=ServiceClientConfig.resolve(
        aws_credentials_identity_resolver=SsoCredentialsResolver(
            account_id="123456789012",
            role_name="SampleRole",
            sso_region="us-east-1",
            token_resolver=SsoTokenResolver(
                sso_session_name="my-sso",
                sso_region="us-east-1",
            ),
        ),
    )
)
```

To use the token resolver explicitly with a client whose service accepts a
bearer token, set its `token_identity_resolver` config property:

```python
from aws_credentials_sso import SsoTokenResolver

service_client = ServiceClient(
    config=ServiceClientConfig.resolve(
        token_identity_resolver=SsoTokenResolver(
            sso_session_name="my-sso",
            sso_region="us-east-1",
        ),
    )
)
```

## Standalone

Any resolver can also be used on its own to fetch an identity directly:

```python
import asyncio

from aws_credentials_sso.aio import AsyncSsoCredentialsResolver, AsyncSsoTokenResolver


async def main() -> None:
    resolver = AsyncSsoCredentialsResolver(
        account_id="123456789012",
        role_name="SampleRole",
        sso_region="us-east-1",
        token_resolver=AsyncSsoTokenResolver(
            sso_session_name="my-sso",
            sso_region="us-east-1",
        ),
    )
    identity = await resolver.get_identity(properties={})


asyncio.run(main())
```
