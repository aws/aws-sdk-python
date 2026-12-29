# Changelog

## v0.16.0

### API Changes
* AWS Certificate Manager now supports the Automatic Certificate Management Environment (ACME) protocol in the AWS China (Beijing) and AWS China (Ningxia) Regions.

### Features
* Codegen sync for [smithy-python 5bbc59d..3a04a52](https://github.com/smithy-lang/smithy-python/compare/5bbc59d5f6f31e904bac744dc9af2bf324afec5d...3a04a522017af839f8cc913a12372521c1a3c467): Regenerate client code from smithy-python's Python runtime code generator

### Dependencies
* Bump `smithy-core` from `~=0.15.0` to `~=0.16.0`.
* Bump `smithy-aws-core` from `~=0.18.0` to `~=0.19.0`.
* Bump `smithy-http` from `~=0.12.0` to `~=0.13.0`.

## v0.15.0

### Breaking Changes
* Model members with a modeled default are now typed `T | None` and default to `None`. The client applies the modeled default when it serializes a nested structure and when it deserializes a response, and leaves unset top-level input members out of the request. Code that reads a defaulted member from a model it built must handle `None`.

### Features
* Add the `defaults_mode` config option, set in code, by `AWS_DEFAULTS_MODE`, or by the `defaults_mode` key in the shared AWS config file, and the `connect_timeout` config option. The default `standard` mode sets a 3.1 second connect timeout on the default transport. `legacy` keeps the transport's own default, and `auto` picks a mode from the environment the client runs in.
* Add the `ignore_configured_endpoint_urls` config option, set in code, by `AWS_IGNORE_CONFIGURED_ENDPOINT_URLS`, or by the `ignore_configured_endpoint_urls` key in the shared AWS config file. When it is set, the client ignores endpoint URLs configured in the environment and shared config files.
* Add the `auth_scheme_preference` config option, set in code, by `AWS_AUTH_SCHEME_PREFERENCE`, or by the `auth_scheme_preference` key in the shared AWS config file. The client tries the auth schemes it names first, in order, and ignores names the operation does not support.
* Codegen sync for [smithy-python c010236...5bbc59d](https://github.com/smithy-lang/smithy-python/compare/c0102363b952a390f7aca8f9201ae1e3ab5ab21c...5bbc59d5f6f31e904bac744dc9af2bf324afec5d): `ACMClient` and `AsyncACMClient` accept config fields as keyword arguments, such as `ACMClient(region="us-west-2")`, and resolve them when the client first needs its config. `ACMConfigOverrides` and `AsyncACMConfigOverrides` type these arguments.

### Bug fixes
* The `retry_mode` set by `AWS_RETRY_MODE` or the shared AWS config file is now case-insensitive.

### Dependencies
* Bump `smithy-core` from `~=0.14.0` to `~=0.15.0`.
* Bump `smithy-aws-core` from `~=0.17.0` to `~=0.18.0`.
* Bump `smithy-http` from `~=0.11.0` to `~=0.12.0`.

## v0.14.0

### API Changes
* AWS Certificate Manager now supports the ability to issue certificates from the Amazon N2 certificate authorities (CAs), an Amazon-operated CA hierarchy.
* AWS Certificate Manager (ACM) now offers ACM plans, Essentials and Pro. With Certificate inventory for organizations and Certificate actions for organizations, you can view and manage certificates across your AWS organization.

### Breaking Changes
* Codegen sync for [smithy-python d185e3b...c010236](https://github.com/smithy-lang/smithy-python/compare/d185e3b5b5ef2e24661a6256be721101631bdcb2...c0102363b952a390f7aca8f9201ae1e3ab5ab21c): `ACMClient` and `AsyncACMClient` now extend `AwsClient` and `AsyncAwsClient` from `smithy_aws_core`, which apply the request features that every AWS client shares. The `aws_sdk_acm.user_agent` and `aws_sdk_acm.aio.user_agent` modules are removed. The `user_agent_extra` and `sdk_ua_app_id` config options work as before.

### Features
* Add a `wait_until_<waiter>` method for each modeled waiter. It polls the waiter's operation until the waiter succeeds and returns the matching output, waiting at most `max_wait_time` seconds. A wait that reaches a failure state raises `WaiterFailureError`, and one that runs out of time raises `WaiterTimeoutError`.
* Errors raised by operations report the service's error code in `response_metadata.error_code`.
* Add a `paginate_<operation>` method for each paginated operation. It takes the same request as the operation and checks it right away, but sends nothing until iteration starts. Iterating it yields the output of each page, and for operations that name their items, `items()` yields the items of each page instead. Pagination ends at a page with no token or, unless `stop_on_same_token=False`, at a page whose token repeats the one its request sent.

### Enhancements
* Retry errors with a known throttling or transient error code, and errors with a 500, 502, 503 or 504 status code.
* When running in AWS Lambda, send the invocation's `X-Amzn-Trace-Id` header, which lets services detect and stop runaway recursive workloads.

### Dependencies
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.

## v0.13.1

### Enhancements
* Update README with Developer Preview release status.

## v0.13.0

### Features
* Initial client release with support for current AWS Certificate Manager operations.
