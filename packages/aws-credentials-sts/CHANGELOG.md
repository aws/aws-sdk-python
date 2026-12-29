# Changelog

## v0.10.0

### Dependencies
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `aws-sdk-sts` from `~=0.15.0` to `~=0.16.0`.

## v0.9.0

### Dependencies
* Bump `smithy-core` from `~=0.14.0` to `~=0.15.0`.
* Bump `smithy-http` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-aws-core` from `~=0.17.0` to `~=0.18.0`.
* Bump `aws-sdk-sts` from `~=0.14.0` to `~=0.15.0`.

## v0.8.0

### Breaking Changes
* A profile that sets `mfa_serial` now raises `AssumeRoleConfigurationError` when no `token_code_provider` is passed, including in the default credential chain. Previously `mfa_serial` was ignored.
* STS credential resolvers now raise an error when no region is configured, instead of defaulting to `us-east-1`.

### Features
* Added MFA support to the assume role resolvers. `AssumeRoleCredentialsResolver` takes `serial_number` and `token_code_provider`, and `ProfileAssumeRoleCredentialsResolver` takes `token_code_provider` and reads each profile's `mfa_serial`. The async resolvers take the same arguments.
* Support IAM Identity Center (SSO) profiles as an AssumeRole `source_profile` when `aws-credentials-sso` is installed.

### Enhancements
* Record web identity credential feature IDs in the User-Agent header.

## v0.7.0

### Dependencies
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.
* Bump `aws-sdk-sts` from `~=0.13.0` to `~=0.14.0`.

## v0.6.0

### Bug fixes
* Fix installing and importing the package. 0.5.0 requires `aws-sdk-sts~=0.12.0`, which has no synchronous `STSClient` and requires an older `smithy-aws-core` than this package does.

### Dependencies
* Bump `smithy-core` from `~=0.10.0` to `~=0.13.0`.
* Bump `smithy-http` from `~=0.7.0` to `~=0.10.0`.
* Bump `smithy-aws-core` from `~=0.13.0` to `~=0.16.0`.
* Bump `aws-sdk-sts` from `~=0.12.0` to `~=0.13.0`.

## v0.5.0

### Features
* Added `WebIdentityCredentialsResolver` and `AsyncWebIdentityCredentialsResolver`, which resolve credentials with STS `AssumeRoleWithWebIdentity` from an OIDC token file, and the `WebIdentityTokenEnvProvider` and `ProfileWebIdentityProvider` chain providers (with `Async*` equivalents), so the default credential chain uses web identity configured by the `AWS_WEB_IDENTITY_TOKEN_FILE` and `AWS_ROLE_ARN` environment variables or a profile's `web_identity_token_file` and `role_arn`.

### Bug fixes
* The AssumeRole chain provider no longer claims a profile that sets `role_arn` and `web_identity_token_file` without `source_profile` or `credential_source`, so the profile resolves through web identity instead of failing.

## v0.4.0

### Dependencies
* Bump `aws-sdk-sts` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-aws-core` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-http` from `~=0.5.0` to `~=0.6.0`.

## v0.3.0

### Dependencies
* Bump `aws-sdk-sts` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-aws-core` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-http` from `~=0.4.0` to `~=0.5.0`.

## v0.2.0

### Dependencies
* Update STS credential resolution to use the new async client configuration API.
* Bump `aws-sdk-sts` from `~=0.9.0` to `~=0.10.0`.
* Bump `smithy-aws-core` from `~=0.9.0` to `~=0.10.0`.

## v0.1.0

### Features
* Add STS AssumeRole credential resolvers and `ProfileAssumeRole` chain provider.

### Dependencies
* Bump `aws-sdk-sts` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-aws-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-core` from `~=0.7.0` to `~=0.8.0`.
