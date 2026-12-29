# Changelog

## v0.5.5

### Enhancements
* Accept the EKS Pod Identity IPv6 address in any written form, such as with its zeros spelled out.

### Dependencies
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.

## v0.5.4

### Enhancements
* Record the HTTP credential feature ID in the User-Agent header.

## v0.5.3

### Dependencies
* Bump `smithy-aws-core` from `~=0.17.0` to `~=0.18.0`.
* Bump `smithy-core` from `~=0.14.0` to `~=0.15.0`.
* Bump `smithy-http` from `~=0.11.0` to `~=0.12.0`.

## v0.5.2

### Enhancements
* Raise `SmithyIdentityError` instead of a raw Python exception when the container credentials token file can't be read, `AWS_CONTAINER_CREDENTIALS_FULL_URI` has an invalid port, or the endpoint returns a document that isn't a JSON object or has an invalid `Expiration`.
* Keep the UTC offset of the `Expiration` time returned by a container credentials endpoint, converting it to UTC instead of relabeling it.

### Bug fixes
* Don't include the response body in errors raised when the container credentials endpoint returns a non-200 status or a body that can't be parsed.

## v0.5.1

### Dependencies
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.

## v0.5.0

### Breaking Changes
* `ContainerCredentialsResolver`, `HttpCredentialsClient` and `EcsContainerProvider` are now synchronous. The async implementations are now `AsyncContainerCredentialsResolver` and `AsyncEcsContainerProvider` in `aws_credentials_http.aio`, and `AsyncHttpCredentialsClient` in `aws_credentials_http.aio.client`. Update async code to the `Async` names.

### Enhancements
* Add support for Python 3.15.

### Bug fixes
* `AsyncContainerCredentialsResolver` no longer leaks the `AIOHTTPClient` it creates by default; it opens and closes one for each credential fetch. An HTTP client passed to the resolver is still the caller's to close.

### Dependencies
* Bump `smithy-http` from `~=0.6.0` to `~=0.10.0`.
* Bump `smithy-core` from `~=0.9.0` to `~=0.13.0`.
* Bump `smithy-aws-core` from `~=0.12.0` to `~=0.16.0`.

## v0.4.0

### Bug fixes
* Skip the retry delay after the final failed attempt when fetching container credentials.

### Dependencies
* Bump `smithy-aws-core` from `~=0.11.0` to `~=0.12.0`.
* Bump `smithy-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-http` from `~=0.5.0` to `~=0.6.0`.

## v0.3.0

### Dependencies
* Bump `smithy-aws-core` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-http` from `~=0.4.0` to `~=0.5.0`.

## v0.2.0

### Bug fixes
* Normalize empty container credential URI query strings to `None`.

### Dependencies
* Bump `smithy-aws-core` from `~=0.9.0` to `~=0.10.0`.

## v0.1.0

### Features
* Add container HTTP credentials resolver and `EcsContainer` chain provider.

### Dependencies
* Bump `smithy-aws-core` from `~=0.8.0` to `~=0.9.0`.
* Bump `smithy-core` from `~=0.7.0` to `~=0.8.0`.
