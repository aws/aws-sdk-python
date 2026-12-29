# Changelog

## v0.6.3

### Enhancements
* IMDS credentials now include the account ID when IMDS returns it. This can change the endpoint host for services that support account ID based endpoints, such as DynamoDB and Kinesis. To opt out, set `account_id_endpoint_mode` to `disabled`.

### Dependencies
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.

## v0.6.2

### Enhancements
* The IMDS credentials resolvers now keep the instance profile name they discover and reuse it on later fetches, so a credential refresh skips the role lookup.
* Record the EC2 instance metadata credential feature ID in the User-Agent header.

## v0.6.1

### Dependencies
* Bump `smithy-core` from `~=0.14.0` to `~=0.15.0`.
* Bump `smithy-aws-core` from `~=0.17.0` to `~=0.18.0`.
* Bump `smithy-http` from `~=0.11.0` to `~=0.12.0`.

## v0.6.0

### Features
* IMDS credential requests are now retried. Every failed request is retried except a token request rejected with 400 or 403 and a metadata request answered with 404. `IMDSConfig.retry_strategy`, which was previously unused, now controls these retries. By default it is a `SimpleRetryStrategy` with backoff of 0.25, 0.5 and 1 seconds, making 4 attempts. The new `IMDSConfig.max_attempts` sets the attempt count when no `retry_strategy` is given, and can also be set with `AWS_METADATA_SERVICE_NUM_ATTEMPTS` or the `metadata_service_num_attempts` config setting. The new `IMDSConfig.timeout`, 1 second by default, bounds each IMDS request and can also be set with `AWS_METADATA_SERVICE_TIMEOUT` or the `metadata_service_timeout` config setting. The synchronous default credential chain now gives IMDS its own HTTP client with this timeout as its connect timeout, instead of the shared client. The synchronous resolver now keeps the HTTP client it creates, so the session token is reused across calls. Session tokens now expire after the TTL IMDS returns.

### Enhancements
* Keep the UTC offset of the `Expiration` time returned by the instance metadata service, converting it to UTC instead of relabeling it.
* Request the instance profile listing at `/latest/meta-data/iam/security-credentials/`, with the trailing slash EC2 documents. IMDS answers both forms, so credential resolution is unchanged.

## v0.5.2

### Dependencies
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.

## v0.5.1

### Enhancements
* Export `IMDSClient` and `IMDSTokenCache` from the package root, matching `AsyncIMDSClient` and `AsyncIMDSTokenCache` in `aws_credentials_imds.aio`. Previously they were only importable from `aws_credentials_imds.client`.

## v0.5.0

### Breaking Changes
* `IMDSCredentialsResolver`, `IMDSClient`, `IMDSTokenCache` and `Ec2InstanceMetadataProvider` are now synchronous. The async implementations are now `AsyncIMDSCredentialsResolver`, `AsyncIMDSClient`, `AsyncIMDSTokenCache` and `AsyncEc2InstanceMetadataProvider` in `aws_credentials_imds.aio`. Update async code to the `Async` names.

### Enhancements
* Add support for Python 3.15.

### Bug fixes
* `AsyncIMDSCredentialsResolver` no longer leaks the `AIOHTTPClient` it creates by default; it opens and closes one for each credential fetch. An HTTP client passed to the resolver is still the caller's to close.

### Dependencies
* Bump `smithy-core` from `~=0.9.0` to `~=0.13.0`.
* Bump `smithy-http` from `~=0.6.0` to `~=0.10.0`.
* Bump `smithy-aws-core` from `~=0.12.0` to `~=0.16.0`.

## v0.4.0

### Dependencies
* Bump `smithy-aws-core` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-http` from `~=0.5.0` to `~=0.6.0`.

## v0.3.0

### Dependencies
* Bump `smithy-aws-core` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-http` from `~=0.4.0` to `~=0.5.0`.

## v0.2.0

### Dependencies
* Bump `smithy-aws-core` from `~=0.9.0` to `~=0.10.0`.

## v0.1.0

### Features
* Add EC2 Instance Metadata Service (IMDSv2) credentials resolver and `Ec2InstanceMetadata` chain provider.

### Dependencies
* Bump `smithy-aws-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-core` from `~=0.7.0` to `~=0.8.0`.
