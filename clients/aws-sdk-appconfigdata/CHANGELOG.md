# Changelog

## v0.14.0

### Breaking Changes
* Codegen sync for [smithy-python d185e3b...c010236](https://github.com/smithy-lang/smithy-python/compare/d185e3b5b5ef2e24661a6256be721101631bdcb2...c0102363b952a390f7aca8f9201ae1e3ab5ab21c): `AppConfigDataClient` and `AsyncAppConfigDataClient` now extend `AwsClient` and `AsyncAwsClient` from `smithy_aws_core`, which apply the request features that every AWS client shares. The `aws_sdk_appconfigdata.user_agent` and `aws_sdk_appconfigdata.aio.user_agent` modules are removed. The `user_agent_extra` and `sdk_ua_app_id` config options work as before.

### Features
* Errors raised by operations report the service's error code in `response_metadata.error_code`.

### Enhancements
* Retry errors with a known throttling or transient error code, and errors with a 500, 502, 503 or 504 status code.
* When running in AWS Lambda, send the invocation's `X-Amzn-Trace-Id` header, which lets services detect and stop runaway recursive workloads.

### Dependencies
* Bump `smithy-core` from `~=0.13.0` to `~=0.14.0`.
* Bump `smithy-aws-core` from `~=0.16.0` to `~=0.17.0`.
* Bump `smithy-http` from `~=0.10.0` to `~=0.11.0`.

## v0.13.1

### Enhancements
* Update README with Developer Preview release status.

## v0.13.0

### Features
* Initial client release with support for current AWS AppConfig Data operations.
